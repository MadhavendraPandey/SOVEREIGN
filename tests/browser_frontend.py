"""Run the Phase 6 browser journey against a disposable loopback instance."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time
from threading import Thread

from waitress import create_server
from werkzeug.security import generate_password_hash

from sovereign.__main__ import load_data, load_fixture, update_account
from sovereign.config import Settings
from sovereign.db import connect, migrate
from sovereign.demo import populate
from sovereign.errors import Problem
from sovereign.http import create_app
from sovereign.ingest import KEYS
from sovereign.ollama import Ollama, Registry
from tests.live_rag import Meter
from tests.test_rag import CHAT


def permit_loopback(event, args):
    if event == "socket.connect" and isinstance(args[1], tuple) and args[1][0] not in {"127.0.0.1", "::1"}:
        raise RuntimeError("Demonstration validation only permits loopback.")


class BrowserFixtureModel:
    def chat(self, model, messages, schema, deadline, authorize):
        if "fixture offline" in messages[-1]["content"]:
            raise Problem(503, "model_unavailable", "Local runtime unavailable.")
        with authorize():
            evidence = json.loads(messages[-1]["content"])["evidence"][0]["text"]
        sentence = next(line for line in evidence.split(". ") if " is due on " in line) + "."
        result = json.dumps({"citations": [{"ref": "E1", "quote": sentence}]})
        yield {"message": {"content": result}, "done": True}


class BrowserLiveModel(Ollama):
    def __init__(self, endpoint):
        super().__init__(endpoint)
        self.responses = []

    def records(self, method, path, payload, **options):
        if path == "/api/chat":
            prompt = json.dumps(payload["messages"])
            if "INDIGO-FABLE" in prompt or "PAPER-LANTERN" in prompt:
                raise AssertionError("Restricted fixture evidence reached the inference boundary.")
        for row in super().records(method, path, payload, **options):
            if path == "/api/chat" and row.get("done") is True:
                keys = ("model", "load_duration", "total_duration", "prompt_eval_count",
                        "prompt_eval_duration", "eval_count", "eval_duration")
                self.responses.append({key: row.get(key) for key in keys})
            yield row


def application_memory():
    if os.name != "nt":
        return None
    from ctypes import wintypes

    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD),
                    *((key, ctypes.c_size_t) for key in
                      ("peak", "working", "peak_paged", "paged", "peak_nonpaged", "nonpaged",
                       "pagefile", "peak_pagefile"))]

    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    process = ctypes.windll.kernel32.GetCurrentProcess
    process.restype = wintypes.HANDLE
    measure = ctypes.windll.psapi.GetProcessMemoryInfo
    measure.argtypes = (wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD)
    measure.restype = wintypes.BOOL
    if measure(process(), ctypes.byref(counters), counters.cb):
        return {"working_mib": round(counters.working / 2**20, 1), "peak_mib": round(counters.peak / 2**20, 1)}
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", required=True, type=Path)
    parser.add_argument("--browser", required=True, type=Path)
    parser.add_argument("--screenshots", required=True, type=Path)
    parser.add_argument("--port", type=int, default=18768)
    parser.add_argument("--live", action="store_true", help="Use the configured Ollama listener.")
    parser.add_argument("--demo", action="store_true", help="Populate the integrated Phase 7 demonstration pack.")
    parser.add_argument("--product", action="store_true", help="Exercise the Phase 8 integrated workspace journey.")
    parser.add_argument("--visual", action="store_true", help="Capture the visual review route matrix.")
    parser.add_argument("--record", choices=("showcase", "technical"), help="Record a live portfolio walkthrough.")
    parser.add_argument("--unavailable-endpoint", help="Unused loopback endpoint for the live outage test.")
    parser.add_argument("--metrics", type=Path)
    options = parser.parse_args()
    if options.record and (not options.live or options.product or options.demo or options.visual):
        parser.error("--record requires --live and its own disposable browser journey")
    if options.demo:
        sys.addaudithook(permit_loopback)
    scratch_root = Path(".runtime/phase6")
    scratch_root.mkdir(parents=True, exist_ok=True)
    options.screenshots.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch_root) as directory:
        scratch = Path(directory).resolve()
        configured = Settings.load()
        settings = Settings(scratch / "browser.sqlite3", options.port, configured.model_registry,
                            configured.ollama_endpoint)
        password = secrets.token_urlsafe(24)
        password_hash = generate_password_hash(password)
        migrate(settings.database)
        with connect(settings.database) as db:
            for domain in ("industrial", "workshop"):
                fixture = load_fixture(domain)
                if options.demo:
                    populate(db, domain, "standard", password_hash)
                    fixture["objects"][0]["name"] = db.execute(
                        "SELECT name FROM objects WHERE domain=? AND id=?", (domain, fixture["objects"][0]["id"])
                    ).fetchone()[0]
                else:
                    load_data(db, domain, fixture)
                (scratch / f"{domain}.json").write_text(
                    json.dumps({name: fixture[name] for name in KEYS}), encoding="utf-8")
                for persona in fixture["principals"]:
                    update_account(db, persona["id"], domain, persona["role"], persona["compartments"], password_hash)
                update_account(db, domain + "-importer", domain, "importer", ("general", "restricted"), password_hash)
            if options.visual:
                update_account(db, "MULTI-viewer", "industrial", "viewer", ("general",), password_hash)
                update_account(db, "MULTI-viewer", "workshop", "approver", ("general",), password_hash)
        live = BrowserLiveModel(settings.ollama_endpoint) if options.live else None
        registry = Registry.load(settings.model_registry) if live else Registry([CHAT], CHAT.id)
        if live:
            live.check(registry.chat(), time.monotonic() + 10)
            version = live.json("GET", "/api/version", None, time.monotonic() + 10)["version"]
        app = create_app(settings, registry=registry, model_client=live or BrowserFixtureModel())
        server = create_server(app, host="127.0.0.1", port=settings.port, threads=4)
        thread = Thread(target=server.run, daemon=True)
        thread.start()
        env = dict(os.environ, SOVEREIGN_FIXTURE_PASSWORD=password)
        if options.demo:
            env["SOVEREIGN_BROWSER_DEMO"] = "1"
        script = Path(__file__).with_name("browser_product.cjs") if options.product else Path(__file__).with_suffix(".cjs")
        if options.visual:
            script = Path(__file__).with_name("browser_visual.cjs")
        if options.record:
            script = Path(__file__).with_name("browser_record.cjs")
            env["SOVEREIGN_RECORDING"] = options.record
        outage = None
        meter = None
        try:
            if live:
                env["SOVEREIGN_BROWSER_LIVE"] = "1"
                if options.unavailable_endpoint:
                    failure = Settings(settings.database, settings.port + 1, settings.model_registry,
                                       options.unavailable_endpoint)
                    outage = create_server(create_app(failure, registry=registry), host="127.0.0.1", port=failure.port)
                    Thread(target=outage.run, daemon=True).start()
                    env["SOVEREIGN_BROWSER_OUTAGE_ORIGIN"] = failure.origin
                meter = Meter()
                meter.thread.start()
            cpu_started = time.process_time()
            subprocess.run(["node", str(script), str(options.driver.resolve()),
                            str(options.browser.resolve()), settings.origin, str(options.screenshots.resolve()),
                            str(scratch)], env=env, check=True)
            if options.visual:
                if live and len(live.responses) != 2:
                    raise RuntimeError("The visual route matrix must observe one live answer per domain.")
                return
            with connect(settings.database) as db:
                orders = dict(db.execute("SELECT domain,count(*) FROM maintenance_orders GROUP BY domain"))
                expected_orders = {"industrial": 1} if options.product or options.record else {"industrial": 1, "workshop": 1}
                if orders != expected_orders:
                    raise RuntimeError(f"Unexpected approved work orders: {orders}.")
                if live:
                    rows = [dict(row) for row in db.execute(
                        """SELECT s.domain,r.state,r.outcome,r.first_token_ms,r.generation_ms,r.elapsed_ms,r.output_tokens
                           FROM ai_runs r JOIN ai_sessions s ON s.id=r.session_id ORDER BY r.rowid""")]
                    outage_domains = {row["domain"] for row in rows if row["outcome"] == "model_unavailable"}
                    expected = 2 if options.product or options.record else 12 if options.demo else 8
                    if len(live.responses) != expected or (outage and outage_domains != set(orders)):
                        raise RuntimeError(f"Expected {expected} live completions and both outage results.")
                    if options.metrics:
                        result = {"ollama_version": version, "model": registry.default,
                                  "completions": live.responses, "ai_runs": rows,
                                  "application_cpu_seconds": round(time.process_time() - cpu_started, 3),
                                  "application_memory": application_memory(), "resource_samples": meter.samples[:]}
                        if options.demo:
                            result["demo"] = json.loads((scratch / "browser-evidence.json").read_text(encoding="utf-8"))
                        options.metrics.parent.mkdir(parents=True, exist_ok=True)
                        options.metrics.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        finally:
            if meter:
                meter.stop.set()
                meter.thread.join(timeout=4)
            if outage:
                outage.close()
            server.close()


if __name__ == "__main__":
    main()
