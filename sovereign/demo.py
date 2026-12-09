"""Provision versioned, isolated synthetic demonstration databases."""

import argparse
import json
import os
import secrets
import socket
import sqlite3
import time
from pathlib import Path

from waitress import create_server

from .__main__ import load_data, load_fixture, password_prompt, update_account
from .chunks import MAX_CHUNKS
from .config import MAX_BODY, Settings
from .db import canonical, connect, migrate
from .errors import Problem
from .http import create_app
from .identity import IDENTIFIER, digest
from .ingest import import_records
from .ollama import Ollama, Registry
from .workflow_tools import seed_inventory

STORES = Path(".runtime/demo")
DOMAINS = {"industrial": ("IND", "Cedar Glass corporate operations", "Packaging maintenance"),
           "workshop": ("WK", "Harbour Office aerospace administration", "Ground-support workshop")}
SIZES = {"quick": 2, "standard": 8, "capacity": 25}


def batches(domain, profile, baseline_chunks):
    prefix, _, department = DOMAINS[domain]
    total_assets = SIZES[profile]
    base, remainder = divmod(MAX_CHUNKS // 2 - baseline_chunks, total_assets * 5)
    for number in range(1, total_assets + 1):
        asset = f"{prefix}-E7-{number:02d}"
        facility = prefix + "-F1"
        sku = f"{prefix}-FILTER-{number:02d}"
        unit = "packaging dust extraction" if domain == "industrial" else "ground workshop air filtration"
        name = f"{unit.capitalize()} station {number:02d}"
        day = 1 + number % 25
        required = 2 + number % 3
        on_hand = number % 3
        ref = f"{prefix}-D7-{number:02d}"
        facts = [
            ("Schedule", f"The {unit} station {number:02d} requires a filter inspection on {day} April 2032. "
             "Maintenance is due because the latest condition check recorded reduced airflow."),
            ("Condition and history", f"The airflow sensor reported low flow at the previous inspection. "
             f"Department {department} recorded a baseline reading after the March 2032 maintenance check."),
            ("Manual and components", f"The replaceable filter cartridge uses spare part {sku}. "
             "The airflow sensor is the companion component. Record a post-replacement reading."),
            ("Inventory and supplier", f"Stores has {on_hand} units of {sku} and requires {required}. "
             "The fictional supplier Peregrine Sample Parts provides replacements for this station."),
            ("Compliance and approval", "A separate reviewer approves the exact maintenance proposal. "
             "The restricted review register retains the synthetic procurement exception for this station."),
        ]
        objects = [{"id": asset, "type": "equipment", "name": name, "compartment": "general"}]
        edges = [{"from": facility, "to": asset, "type": "contains"}]
        sources = []
        for index, (kind, fact) in enumerate(facts):
            label = f"{ref}-{index + 1}"
            group = "restricted" if index == len(facts) - 1 else "general"
            objects.append({"id": label, "type": "document", "name": f"{name} · {kind}", "compartment": group})
            edges.append({"from": label, "to": asset, "type": "describes"})
            ordinal = (number - 1) * len(facts) + index
            count = base + (ordinal < remainder) if profile == "capacity" else 1
            entries = [f"Synthetic {asset} {kind} record. {fact}"]
            for observation in range(1, count):
                entries.append(f"Synthetic {asset} {kind} observation {observation:03d}. "
                               f"Service register entry {number:02d}-{index + 1}-{observation:03d}. {fact}")
            sources.append({"id": label.replace("-D7-", "-S7-"), "document_id": label, "asset_id": asset,
                            "revision": 1, "compartment": group, "text": "\n\n".join(entries)})
        yield (dict(schema_version=1, synthetic=True, domain=domain, objects=objects, edges=edges, sources=sources),
               {"asset": asset, "facility": facility, "sku": sku, "label": "Replacement filter cartridge",
                "compartment": "general", "on_hand": on_hand, "required": required})


def populate(db, domain, profile, password_hash):
    fixture = load_fixture(domain)
    fixture["objects"][0]["name"] = DOMAINS[domain][1]
    load_data(db, domain, fixture)
    for person in fixture["principals"]:
        update_account(db, person["id"], domain, person["role"], person["compartments"], password_hash)
    count = db.execute("SELECT count(*) FROM source_chunks WHERE domain=?", (domain,)).fetchone()[0]
    inventory = []
    hashes = []
    for payload, stock in batches(domain, profile, count):
        hashes.append(import_records(db, domain, payload, "local-admin", "demo-import", bootstrap=True)["digest"])
        inventory.append(stock)
    seed_inventory(db, domain, inventory)
    report = {table: db.execute(f"SELECT count(*) FROM {table} WHERE domain=?", (domain,)).fetchone()[0]
              for table in ("objects", "edges", "sources", "source_chunks", "inventory")}
    report["generated_digest"] = digest(canonical([hashes, inventory]))
    return report


def location(name):
    if not IDENTIFIER.fullmatch(name):
        raise ValueError("Use a simple demo name.")
    store = STORES.resolve()
    if not store.is_relative_to(Path.cwd().resolve() / ".runtime"):
        raise ValueError("The demo store must remain in the workspace.")
    path = store / name
    if path.resolve() != path:
        raise ValueError("Demo environment cannot be a directory link.")
    return path


def active(path):
    config = json.loads((path / "demo.json").read_text(encoding="utf-8"))
    filename = config["database"]
    if (config.get("synthetic") is not True or Path(filename).name != filename
            or not filename.startswith("fixture-") or not filename.endswith(".sqlite3")):
        raise ValueError("This is not a generated demo environment.")
    database = path.resolve(strict=True) / filename
    if database.is_symlink() or database.resolve(strict=True) != database:
        raise ValueError("Demo database cannot be a file link.")
    return config, database


def provision(path, profile, domains, password_hash):
    database = path / ("fixture-" + secrets.token_hex(8) + ".sqlite3")
    migrate(database)
    with connect(database) as db:
        info = {domain: populate(db, domain, profile, password_hash) for domain in domains}
    config = {"synthetic": True, "database": database.name, "profile": profile, "domains": list(domains), "counts": info}
    temporary = path / (database.stem + ".json")
    temporary.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path / "demo.json")
    return config


def demo_server(settings, name):
    _, database = active(location(name))
    app = create_app(Settings(database, settings.port, settings.model_registry, settings.ollama_endpoint))
    options = dict(threads=4, max_request_body_size=MAX_BODY, max_request_header_size=16384,
                   connection_limit=50, channel_timeout=30, clear_untrusted_proxy_headers=True,
                   expose_tracebacks=False, ident="SOVEREIGN")
    if not hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
        return create_server(app, host="127.0.0.1", port=settings.port, **options)
    listener = socket.socket()
    try:
        # Waitress normally enables address reuse. Windows can then bind two servers to one port.
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind(("127.0.0.1", settings.port))
        return create_server(app, sockets=[listener], **options)
    except BaseException:
        listener.close()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("init", "reset", "status", "serve", "check-model"))
    parser.add_argument("--name", default="showcase")
    parser.add_argument("--size", choices=SIZES, default="standard")
    parser.add_argument("--environment", choices=("both", *DOMAINS), default="both")
    parser.add_argument("--password-stdin", action="store_true", help="Read the isolated fixture password from one stdin line.")
    args = parser.parse_args()
    os.umask(0o077)
    settings = Settings.load()
    try:
        if args.action == "check-model":
            client = Ollama(settings.ollama_endpoint)
            model = Registry.load(settings.model_registry).chat()
            client.check(model, time.monotonic() + 10)
            print(json.dumps({"endpoint": settings.ollama_endpoint, "model": model.tag, "digest": model.digest}))
            return
        path = location(args.name)
        if args.action == "init":
            domains = tuple(DOMAINS) if args.environment == "both" else (args.environment,)
            if args.size == "capacity" and len(domains) != 2:
                raise ValueError("The capacity profile measures both partitions.")
            password_hash = password_prompt("Synthetic demo accounts", from_stdin=args.password_stdin)
            path.mkdir(parents=True, exist_ok=False)
            config = provision(path, args.size, domains, password_hash)
        else:
            if args.action == "serve":
                demo_server(settings, args.name).run()
                return
            config, _ = active(path)
            if args.action == "reset":
                password_hash = password_prompt("Synthetic demo accounts", from_stdin=args.password_stdin)
                config = provision(path, config["profile"], config["domains"], password_hash)
        print(json.dumps(config, indent=2))
    except (ValueError, OSError, sqlite3.Error, Problem) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
