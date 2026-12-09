import hashlib
import re
import secrets
import time
from dataclasses import dataclass
from functools import cache

from werkzeug.security import check_password_hash, generate_password_hash

from .db import transaction
from .errors import Problem, missing
from .security_audit import record_event

ROLES = {
    "viewer": {"browse", "workflow_run"},
    "requester": {"browse", "workflow_run", "workflow_propose"},
    "approver": {"browse", "workflow_run", "workflow_decide"},
    "auditor": {"security_report"},
    "importer": {"import"},
}
FIXTURE_DOMAINS = frozenset({"industrial", "workshop"})
COMPARTMENTS = frozenset({"general", "restricted"})
IDLE = 30 * 60
ABSOLUTE = 8 * 60 * 60
IDENTIFIER = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", re.ASCII)
TOKEN = re.compile(r"[a-zA-Z0-9_-]{43}", re.ASCII)


@dataclass(frozen=True)
class Access:
    domain: str
    compartments: tuple[str, ...]
    account: str


def scope(db, account, domain, capability):
    row = db.execute(
        """SELECT m.role FROM memberships m JOIN accounts a ON a.id = m.account
           WHERE m.domain = ? AND m.account = ? AND a.active = 1""",
        (domain, account),
    ).fetchone()
    if row is None or capability not in ROLES.get(row["role"], ()):
        raise missing()
    grants = db.execute(
        "SELECT compartment FROM grants WHERE domain = ? AND account = ? ORDER BY compartment",
        (domain, account),
    )
    return Access(domain, tuple(row[0] for row in grants), account)


def list_domains(db, account):
    rows = db.execute(
        "SELECT domain, role FROM memberships WHERE account = ? ORDER BY domain", (account,),
    )
    return [row["domain"] for row in rows if "browse" in ROLES[row["role"]]]


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@cache
def dummy_hash():
    return generate_password_hash(secrets.token_urlsafe(32))


def authenticate(db, username, password):
    now = int(time.time())
    valid_name = bool(IDENTIFIER.fullmatch(username))
    bucket = digest(username) if valid_name else "invalid"
    with transaction(db, write=True):
        db.execute("DELETE FROM login_limits WHERE expires <= ?", (now,))
        # The global limit bounds work even when requests vary the account identifier.
        for key, limit in (("global", 30), (bucket, 5)):
            row = db.execute("SELECT attempts FROM login_limits WHERE bucket = ?", (key,)).fetchone()
            if row and row[0] >= limit:
                raise Problem(429, "login_limited", "Sign-in temporarily unavailable. Try again later.")
        for key in ("global", bucket):
            db.execute(
                """INSERT INTO login_limits VALUES (?, ?, 1)
                   ON CONFLICT(bucket) DO UPDATE SET attempts = attempts + 1""",
                (key, now + 60),
            )
    account = db.execute(
        "SELECT password_hash FROM accounts WHERE id = ? AND active = 1",
        (username if valid_name else "",),
    ).fetchone()
    password_hash = account["password_hash"] if account else dummy_hash()
    if not check_password_hash(password_hash, password) or account is None:
        raise Problem(401, "invalid_credentials", "Sign-in failed.")
    return password_hash


def open_session(db, username, password_hash, prior, request_id):
    now = int(time.time())
    token = secrets.token_urlsafe(32)
    with transaction(db, write=True):
        current = db.execute(
            "SELECT 1 FROM accounts WHERE id = ? AND active = 1 AND password_hash = ?",
            (username, password_hash),
        ).fetchone()
        if not current:
            raise Problem(401, "invalid_credentials", "Sign-in failed.")
        revoke(db, prior)
        db.execute("DELETE FROM sessions WHERE issued <= ? OR last_seen <= ?",
                   (now - ABSOLUTE, now - IDLE))
        db.execute("INSERT INTO sessions VALUES (?, ?, ?, ?)",
                   (digest(token), username, now, now))
        db.execute("DELETE FROM login_limits WHERE bucket = ?", (digest(username),))
        record_event(db, username, None, "session_opened", "session", request_id)
    return token


def session_account(db, token, now=None, *, touch=True):
    if not TOKEN.fullmatch(token):
        return None
    now = int(time.time()) if now is None else now
    key = digest(token)
    row = db.execute(
        """SELECT s.account, s.last_seen FROM sessions s JOIN accounts a ON a.id = s.account
           WHERE token_hash = ? AND a.active = 1 AND issued > ? AND last_seen > ?""",
        (key, now - ABSOLUTE, now - IDLE),
    ).fetchone()
    if row is None:
        return None
    if touch:
        db.execute("UPDATE sessions SET last_seen = ? WHERE token_hash = ? AND last_seen < ?",
                   (now, key, now))
    return row["account"]


def revoke(db, token):
    if TOKEN.fullmatch(token):
        db.execute("DELETE FROM sessions WHERE token_hash = ?", (digest(token),))


OPERATIONS_PER_MINUTE = 240


def admit_operation(db, account):
    now = int(time.time())
    with transaction(db, write=True):
        changed = db.execute(
            """INSERT INTO operation_limits VALUES (?,?,1)
               ON CONFLICT(account) DO UPDATE SET
                 attempts=CASE WHEN expires<=? THEN 1 ELSE attempts+1 END,
                 expires=CASE WHEN expires<=? THEN excluded.expires ELSE expires END
               WHERE expires<=? OR attempts<?""",
            (account, now + 60, now, now, now, OPERATIONS_PER_MINUTE),
        )
        if not changed.rowcount:
            raise Problem(429, "operation_limited", "Request limit reached. Try again later.")


def apply_membership(db, domain, username, role, compartments):
    db.execute("INSERT INTO domains VALUES (?) ON CONFLICT DO NOTHING", (domain,))
    db.execute(
        """INSERT INTO memberships VALUES (?, ?, ?)
           ON CONFLICT(domain, account) DO UPDATE SET role = excluded.role""",
        (domain, username, role),
    )
    db.execute("DELETE FROM grants WHERE domain = ? AND account = ?", (domain, username))
    db.executemany("INSERT INTO grants VALUES (?, ?, ?)",
                   [(domain, username, group) for group in sorted(compartments)])
    db.execute("DELETE FROM sessions WHERE account = ?", (username,))
