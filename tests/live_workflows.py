"""Native loopback verification of both synthetic operational workspaces."""

import argparse
import json
import secrets
import threading
import time
from pathlib import Path

from waitress import create_server
from werkzeug.security import generate_password_hash

from sovereign.__main__ import load_data, load_fixture, update_account
from sovereign.config import Settings
from sovereign.db import connect, migrate
from sovereign.http import create_app
from sovereign.ollama import Registry
from tests.live_rag import API, ROOT

CASES = ("maintenance-assessment", "inventory-availability", "document-compliance",
         "maintenance-request", "administrative-report")


def run(base, domain, prefix, password, local_ai):
    owner = API(base, prefix + "-requester", password)
    reviewer = API(base, prefix + "-approver", password)
    other = API(base, ("WK" if prefix == "IND" else "IND") + "-requester", password)
    root = f"/domains/{domain}/workflows"
    definitions = {item["id"]: item for item in owner.call(root + "/definitions")["items"]}
    evidence = []
    for name in CASES:
        started = time.perf_counter()
        inputs = {"asset": prefix + "-E1"}
        if name == "maintenance-request" and local_ai:
            inputs["draft"] = "local_ai"
        data = owner.call(root + "/runs", {"definition": name, "input": inputs}, expected=201)
        path = root + "/runs/" + data["id"]
        for _ in definitions[name]["steps"]:
            advancement = owner.call(path + "/advance", method="POST")
        assert advancement["state"] in ("completed", "awaiting_approval"), advancement
        other.call(path, expected=404)
        detail = owner.call(path)
        assert detail["audit"]["valid"]
        origin = None
        if name == "maintenance-request":
            proposal = detail["proposal"]
            assert proposal["state"] == "pending"
            decision = root + f"/proposals/{proposal['id']}/decision"
            payload = {"digest": proposal["digest"], "choice": "approve"}
            owner.call(decision, payload, expected=404)
            other.call(decision, payload, expected=404)
            private = reviewer.call(root + f"/proposals/{proposal['id']}")
            assert private["work_order"] is None
            executed = reviewer.call(decision, payload)
            origin = executed["draft_origin"]
            assert executed["state"] == "executed" and executed["work_order"]
            assert reviewer.call(decision, payload)["work_order"] == executed["work_order"]
            graph = owner.call(f"/domains/{domain}/objects/{executed['work_order']}")
            assert graph["nodes"][0]["type"] == "work_order"
            assert owner.call(path)["state"] == "completed"
        evidence.append({"domain": domain, "workflow": name, "elapsed_ms": round((time.perf_counter() - started) * 1000),
                         "draft_origin": origin, "tool_ms": [row["elapsed_ms"] for row in detail["tasks"]]})
        print(json.dumps(evidence[-1]), flush=True)
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path)
    parser.add_argument("--port", type=int, default=8768)
    parser.add_argument("--endpoint", help="An already running cloud-disabled loopback Ollama service.")
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=False)
    db = args.directory / "workflow.sqlite3"
    migrate(db)
    password = secrets.token_urlsafe(24)
    password_hash = generate_password_hash(password)
    with connect(db) as connection:
        for domain in ("industrial", "workshop"):
            fixture = load_fixture(domain)
            load_data(connection, domain, fixture)
            for person in fixture["principals"]:
                if person["role"] in ("requester", "approver"):
                    update_account(connection, person["id"], domain, person["role"], person["compartments"],
                                   password_hash)
    settings = Settings(db, args.port, ollama_endpoint=args.endpoint or "127.0.0.1:11434")
    models = Registry.load(ROOT / "docs" / "architecture" / "models.example.toml") if args.endpoint else Registry()
    server = create_server(create_app(settings, registry=models), host="127.0.0.1", port=settings.port, threads=4)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        records = [item for domain, prefix in (("industrial", "IND"), ("workshop", "WK"))
                   for item in run(settings.origin, domain, prefix, password, args.endpoint is not None)]
        with connect(db) as connection:
            count = connection.execute("SELECT count(*) FROM maintenance_orders").fetchone()[0]
            assert count == 2
        (args.directory / "result.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
        print(f"{len(records)} workflow runs completed with {count} authorized work orders.")
    finally:
        server.close()


if __name__ == "__main__":
    main()
