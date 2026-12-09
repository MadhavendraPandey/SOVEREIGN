"""Run the Phase 6 browser journey against a disposable loopback instance."""
import argparse
import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
from threading import Thread

from waitress import create_server
from werkzeug.security import generate_password_hash

from sovereign.__main__ import load_data, load_fixture, update_account
from sovereign.config import Settings
from sovereign.db import connect, migrate
from sovereign.errors import Problem
from sovereign.http import create_app
from sovereign.ingest import KEYS
from sovereign.ollama import Registry
from tests.test_rag import CHAT


class BrowserFixtureModel:
    def chat(self, model, messages, schema, deadline, authorize):
        if "fixture offline" in messages[-1]["content"]:
            raise Problem(503, "model_unavailable", "Local runtime unavailable.")
        with authorize():
            evidence = json.loads(messages[-1]["content"])["evidence"][0]["text"]
        sentence = next(line for line in evidence.split(". ") if " is due on " in line) + "."
        result = json.dumps({"citations": [{"ref": "E1", "quote": sentence}]})
        yield {"message": {"content": result}, "done": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", required=True, type=Path)
    parser.add_argument("--browser", required=True, type=Path)
    parser.add_argument("--screenshots", required=True, type=Path)
    parser.add_argument("--port", type=int, default=18768)
    options = parser.parse_args()
    scratch_root = Path(".runtime/phase6")
    scratch_root.mkdir(parents=True, exist_ok=True)
    options.screenshots.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch_root) as directory:
        scratch = Path(directory).resolve()
        settings = Settings(scratch / "browser.sqlite3", options.port)
        password = secrets.token_urlsafe(24)
        password_hash = generate_password_hash(password)
        migrate(settings.database)
        with connect(settings.database) as db:
            for domain in ("industrial", "workshop"):
                fixture = load_fixture(domain)
                load_data(db, domain, fixture)
                (scratch / f"{domain}.json").write_text(
                    json.dumps({name: fixture[name] for name in KEYS}), encoding="utf-8")
                for persona in fixture["principals"]:
                    update_account(db, persona["id"], domain, persona["role"], persona["compartments"], password_hash)
                update_account(db, domain + "-importer", domain, "importer", ("general", "restricted"), password_hash)
        app = create_app(settings, registry=Registry([CHAT], CHAT.id), model_client=BrowserFixtureModel())
        server = create_server(app, host="127.0.0.1", port=settings.port, threads=4)
        thread = Thread(target=server.run, daemon=True)
        thread.start()
        env = dict(os.environ, SOVEREIGN_FIXTURE_PASSWORD=password)
        try:
            subprocess.run(["node", str(Path(__file__).with_suffix(".cjs")), str(options.driver.resolve()),
                            str(options.browser.resolve()), settings.origin, str(options.screenshots.resolve()),
                            str(scratch)], env=env, check=True)
            with connect(settings.database) as db:
                orders = dict(db.execute("SELECT domain,count(*) FROM maintenance_orders GROUP BY domain"))
                if orders != {"industrial": 1, "workshop": 1}:
                    raise RuntimeError(f"Expected one approved work order in each domain, observed {orders}.")
        finally:
            server.close()


if __name__ == "__main__":
    main()
