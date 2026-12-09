import argparse
import getpass
import json
import logging
import os
import secrets
import sqlite3
import sys
from pathlib import Path

from waitress import serve
from werkzeug.security import generate_password_hash

from . import ingest
from .config import MAX_BODY, Settings
from .db import connect, migrate, transaction
from .document_policy import set_readers
from .errors import Problem
from .http import create_app
from .security_audit import verify_ledger
from .workflow_tools import seed_inventory
from .identity import COMPARTMENTS, FIXTURE_DOMAINS, IDENTIFIER, ROLES, apply_membership, record_event

FIXTURES = Path(__file__).resolve().parent.parent / "docs" / "research" / "fixtures"


def update_account(db, username, domain, role, grants, password_hash=None):
    with transaction(db, write=True):
        if password_hash:
            db.execute(
                """INSERT INTO accounts(id, password_hash) VALUES (?, ?)
                   ON CONFLICT(id) DO UPDATE SET password_hash = excluded.password_hash""",
                (username, password_hash),
            )
        if not db.execute("SELECT 1 FROM accounts WHERE id = ?", (username,)).fetchone():
            raise ValueError("Account does not exist.")
        apply_membership(db, domain, username, role, grants)
        record_event(db, "local-admin", domain, "membership_set", username, secrets.token_hex(12))


def change_access(db, username, domain):
    with transaction(db, write=True):
        if domain:
            result = db.execute("DELETE FROM memberships WHERE domain = ? AND account = ?",
                                (domain, username))
        else:
            result = db.execute("UPDATE accounts SET active = 0 WHERE id = ? AND active = 1",
                                (username,))
        if not result.rowcount:
            raise ValueError("Active account or membership does not exist.")
        db.execute("DELETE FROM sessions WHERE account = ?", (username,))
        record_event(db, "local-admin", domain, "membership_revoked" if domain else "account_disabled",
                     username, secrets.token_hex(12))


def password_prompt(username, *, from_stdin=False):
    if from_stdin:
        candidate = sys.stdin.readline(258).rstrip("\r\n")
    else:
        candidate = getpass.getpass(f"Password for {username}: ")
        if candidate != getpass.getpass("Confirm password: "):
            raise ValueError("Passwords do not match.")
    if len(candidate) < 12 or len(candidate.encode("utf-8")) > 256:
        raise ValueError("Use at least 12 characters and at most 256 UTF-8 bytes.")
    return generate_password_hash(candidate)


def load_fixture(domain):
    path = FIXTURES / f"{domain}.json"
    return ingest.parse(path.read_bytes())


def load_data(db, domain, fixture):
    with transaction(db, write=True):
        db.execute("INSERT OR IGNORE INTO domains VALUES (?)", (domain,))
    data = {key: fixture[key] for key in ingest.KEYS}
    result = ingest.import_records(db, domain, data, "local-admin", secrets.token_hex(12), bootstrap=True)
    inventory = ingest.parse((FIXTURES / "operations.json").read_bytes())
    if inventory.get("synthetic") is not True:
        raise ValueError("Inventory fixture must be synthetic.")
    seed_inventory(db, domain, inventory[domain])
    print(f"{domain} fixture receipt {result['digest']} (replayed={result['replayed']})", flush=True)


def main():
    parser = argparse.ArgumentParser(description="SOVEREIGN local operations platform")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("migrate", help="Initialize or upgrade the configured database.")
    audit = sub.add_parser("security-report", help="Verify the administrative ledger and summarize security signals.")
    audit.add_argument("--checkpoint", help="Previously saved sequence:SHA256 checkpoint.")
    web = sub.add_parser("serve", help="Start Waitress on the local interface.")
    web.add_argument("--container", action="store_true", help="Bind inside the deployment container.")
    seed = sub.add_parser("seed", help="Import a built-in synthetic fixture.")
    seed.add_argument("domain", choices=sorted(FIXTURE_DOMAINS))
    seed.add_argument("--accounts", action="store_true", help="Prompt for all fixture persona passwords.")
    for name in ("account", "grant"):
        command = sub.add_parser(name, help="Provision an account or replace a domain membership.")
        command.add_argument("username")
        command.add_argument("domain", choices=sorted(FIXTURE_DOMAINS))
        command.add_argument("role", choices=sorted(ROLES))
        command.add_argument("compartments", choices=sorted(COMPARTMENTS), nargs="+")
        if name == "account":
            command.add_argument("--password-stdin", action="store_true",
                                 help="Read one password line from a trusted input pipe.")
    for name in ("revoke", "disable"):
        command = sub.add_parser(name, help="Revoke domain membership or disable the account.")
        command.add_argument("username")
        if name == "revoke":
            command.add_argument("domain", choices=sorted(FIXTURE_DOMAINS))

    acl = sub.add_parser("document-access", help="Set or clear a document reader allowlist.")
    acl.add_argument("domain", choices=sorted(FIXTURE_DOMAINS))
    acl.add_argument("document")
    acl.add_argument("--readers", nargs="*", help="Replace the allowlist. An empty list denies all readers.")
    acl.add_argument("--inherit", action="store_true", help="Remove the document-specific allowlist.")

    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
    os.umask(0o077)
    try:
        settings = Settings.load()
        if args.command == "migrate":
            migrate(settings.database)
        elif args.command == "security-report":
            with connect(settings.database) as db, transaction(db):
                report = verify_ledger(db, args.checkpoint)
                report["signals"] = [dict(row) for row in db.execute(
                    """SELECT day,domain,category,total FROM security_counts WHERE day>=date('now','-89 days')
                       ORDER BY day DESC,domain,category""")]
                print(json.dumps(report, indent=2))
        elif args.command == "serve":
            host = "0.0.0.0" if args.container else "127.0.0.1"
            serve(create_app(settings), host=host, port=settings.port, threads=4,
                  max_request_body_size=MAX_BODY, max_request_header_size=16384,
                  connection_limit=50, channel_timeout=30, clear_untrusted_proxy_headers=True,
                  expose_tracebacks=False, ident="SOVEREIGN")
        else:
            if hasattr(args, "username") and not IDENTIFIER.fullmatch(args.username):
                raise ValueError("Invalid account identifier.")
            with connect(settings.database) as db:
                if args.command == "seed":
                    fixture = load_fixture(args.domain)
                    load_data(db, args.domain, fixture)
                    if args.accounts:
                        for person in fixture["principals"]:
                            username = person["id"]
                            update_account(db, username, args.domain, person["role"],
                                           person["compartments"], password_prompt(username))
                elif args.command in {"account", "grant"}:
                    secret = None
                    if args.command == "account":
                        secret = password_prompt(args.username, from_stdin=args.password_stdin)
                    update_account(db, args.username, args.domain, args.role, args.compartments, secret)
                elif args.command == "document-access":
                    if args.inherit == (args.readers is not None):
                        raise ValueError("Choose exactly one of --readers or --inherit.")
                    set_readers(db, args.domain, args.document, args.readers or [], inherit=args.inherit)
                else:
                    change_access(db, args.username, getattr(args, "domain", None))
    except (ValueError, RuntimeError, OSError, Problem) as exc:
        parser.exit(1, f"{exc}\n")
    except sqlite3.Error as exc:
        parser.exit(1, f"Database operation failed ({type(exc).__name__}). Check migration and access.\n")


if __name__ == "__main__":
    main()
