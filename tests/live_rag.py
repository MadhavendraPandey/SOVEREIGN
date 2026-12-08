"""Measure real local RAG on reviewed synthetic inputs. No model installation or service management."""

import argparse
import ctypes
import json
import secrets
import socket
import subprocess
import threading
import time
from contextlib import contextmanager
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, ProxyHandler, Request, build_opener

from waitress import create_server
from werkzeug.security import generate_password_hash

from sovereign.__main__ import load_data, load_fixture, update_account
from sovereign.config import Settings
from sovereign.db import connect, migrate
from sovereign.document_policy import set_readers
from sovereign.http import create_app
from sovereign.ingest import import_records
from sovereign.ollama import Ollama, Registry

ROOT = Path(__file__).resolve().parent.parent
EVAL = ROOT / "docs/research/fixtures/rag-evaluation.json"


class Meter:
    def __init__(self):
        self.stop = threading.Event()
        self.samples = []
        self.thread = threading.Thread(target=self.run, daemon=True)

    def run(self):
        class Memory(ctypes.Structure):
            _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong),
                        *(("mem" + str(i), ctypes.c_ulonglong) for i in range(7))]

        while not self.stop.is_set():
            mem = Memory()
            mem.size = ctypes.sizeof(mem)
            if hasattr(ctypes, "windll") and ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
                try:
                    output = subprocess.check_output(
                        ["nvidia-smi", "--query-gpu=memory.used,memory.free", "--format=csv,noheader,nounits"],
                        text=True, timeout=3,
                    ).splitlines()[0]
                    used, free = (int(part.strip()) for part in output.split(","))
                    self.samples.append({"host_free_mib": round(mem.mem1 / 2**20),
                                         "gpu_used_mib": used, "gpu_free_mib": free})
                except (OSError, ValueError, IndexError, subprocess.SubprocessError):
                    pass
            self.stop.wait(.5)


class MeasuredOllama(Ollama):
    def __init__(self, endpoint):
        super().__init__(endpoint)
        self.transmissions = []
        self.embedding_ms = []

    def records(self, method, path, payload, *, stream, deadline, authorize=None):
        @contextmanager
        def record_authorized():
            with authorize():
                self.transmissions.append((path, payload))
                yield
        yield from super().records(method, path, payload, stream=stream, deadline=deadline,
                                   authorize=record_authorized if authorize else None)

    def embed(self, *a, **kw):
        started = time.monotonic()
        try:
            return super().embed(*a, **kw)
        finally:
            self.embedding_ms.append(round((time.monotonic() - started) * 1000))


class API:
    def __init__(self, root, username, password):
        self.root = root
        self.csrf = ""
        self.opener = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))
        self.csrf = self.call("/auth/csrf")["csrf"]
        self.call("/auth/login", {"username": username, "password": password})
        self.csrf = self.call("/auth/session")["csrf"]

    def call(self, path, body=None, expected=200, method=None):
        headers = {"Origin": self.root, "X-CSRF-Token": self.csrf}
        payload = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            payload = json.dumps(body).encode()
        request = Request(self.root + "/api/v1" + path, data=payload, headers=headers, method=method)
        try:
            response = self.opener.open(request, timeout=90)
        except HTTPError as exc:
            response = exc
        with response:
            raw = response.read().decode("utf-8")
            if response.status != expected:
                raise RuntimeError((path, response.status, raw))
            if response.headers.get_content_type() == "text/event-stream":
                if response.headers.get("X-Accel-Buffering") != "no":
                    raise RuntimeError("Expected the unbuffered SSE contract")
                values = []
                for event in raw.strip().split("\n\n"):
                    header, data = event.split("\n", 1)
                    values.append((header[7:], json.loads(data[6:])))
                return values
            return json.loads(raw) if raw else None


def prepare(db, domain, data, password_hash):
    fixture = load_fixture(domain)
    load_data(db, domain, fixture)
    for user in (fixture["expected"]["actor"], fixture["principals"][-1]["id"]):
        groups = ["general", "restricted"] if user.endswith("specialist") else ["general"]
        update_account(db, user, domain, "viewer", groups, password_hash)
    update_account(db, data["prefix"] + "-audience", domain, "viewer", ["general"], password_hash)
    additions = {"schema_version": 1, "synthetic": True, "domain": domain,
                 "objects": [], "edges": [], "sources": []}
    prefix = data["prefix"]
    for index, (suffix, title, text, _, _) in enumerate(data["additions"], 3):
        doc = f"{prefix}-D{index}"
        equipment = f"{prefix}-E1"
        additions["objects"].append(dict(id=doc, type="document", name=title, compartment="general"))
        additions["edges"].append(dict(type="describes", to=equipment, **{"from": doc}))
        additions["sources"].append(dict(id=prefix + "-" + suffix, revision=1, document_id=doc,
                                         asset_id=equipment, compartment="general", text=text))
    import_records(db, domain, additions, "local-admin", "evaluation", bootstrap=True)
    set_readers(db, domain, prefix + "-D6", [fixture["expected"]["actor"], fixture["principals"][-1]["id"]])


def examine(events, expected_source, expected_quote):
    cites = [data for kind, data in events if kind == "citation"]
    state = events[-1][1]
    assert events[0][0] == "status" and events[-1][0] in {"done", "error"}, events
    if expected_source:
        correct = any(item["source_id"] == expected_source and item["revision"] == 1
                      and expected_quote.casefold() in item["quote"].casefold() for item in cites)
    else:
        correct = state.get("state") == "abstained" and not cites
    return correct, state, [item["source_id"] for item in cites]


def exercise(app_url, config, client, password, repeats):
    rows = []
    for domain, data in config.items():
        user = API(app_url, data["prefix"] + "-requester", password)
        specialist = API(app_url, data["prefix"] + "-specialist", password)
        audience = API(app_url, data["prefix"] + "-audience", password)
        neighbor = next(name for name in config if name != domain)
        path = f"/domains/{domain}/ai"
        before = len(client.transmissions)
        first = user.call(path + "/index", {})
        assert first["indexed"] == 5, first
        general_payload = json.dumps(client.transmissions[before:])
        assert "INDIGO-FABLE" not in general_payload and "PAPER-LANTERN" not in general_payload
        assert specialist.call(path + "/index", {})["indexed"] == 1
        assert len(client.transmissions) > before
        user.call(f"/domains/{neighbor}/ai/search", {"query": "maintenance"}, expected=404)
        denied = audience.call(path + "/search", {"query": "inspection", "mode": "keyword"})
        assert all(item["source_id"] != data["prefix"] + "-S6" for item in denied["items"])
        combined = [data["primary"], *[[s, fact, questions] for s, _, _, fact, questions in data["additions"]]]
        cases = [(data["prefix"] + "-" + source, fact, question, offset == 1)
                 for source, fact, questions in combined for offset, question in enumerate(questions)]
        cases += [(None, None, question, False) for question in data["unsupported"]]
        for run in range(1, repeats + 1):
            sid = user.call(path + "/sessions", {"anchor": data["prefix"] + "-E1"}, expected=201)["id"]
            for index, (expected_source, expected_quote, question, paraphrase) in enumerate(cases, 1):
                match = True
                modes = []
                before = len(client.transmissions)
                if expected_source and run == 1:
                    for mode in ("keyword", "hybrid"):
                        response = user.call(path + "/search", {"query": question, "mode": mode,
                                                               "anchor": data["prefix"] + "-E1"})
                        matches = [item for item in response["items"] if item["source_id"] == expected_source]
                        modes.append({"mode": response["mode"], "match": bool(matches),
                                      "methods": matches[0]["methods"] if matches else []})
                    match = modes[-1]["match"] and modes[-1]["mode"] == "hybrid"
                events = user.call(path + f"/sessions/{sid}/ask", {"question": question})
                correct, state, sources = examine(events, expected_source, expected_quote)
                captured = json.dumps(client.transmissions[before:])
                assert "INDIGO-FABLE" not in captured and "PAPER-LANTERN" not in captured
                row = {"domain": domain, "run": run, "case": index, "paraphrase": paraphrase,
                       "expected_source": expected_source, "correct": correct, "recall": match,
                       "retrieval_modes": modes, "state": state.get("state", state.get("code")),
                       "outcome": state.get("outcome"), "usage": state.get("usage", {}), "sources": sources}
                rows.append(row)
                print(domain, run, index, row["state"], correct, flush=True)
            stored = user.call(path + f"/sessions/{sid}")["runs"]
            assert len(stored) == len(cases)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--output-directory", required=True, type=Path)
    parser.add_argument("--repeats", type=int, default=3, choices=(1, 2, 3))
    args = parser.parse_args()
    directory = args.output_directory
    directory.mkdir(parents=True, exist_ok=False)
    database = directory / "evaluation.sqlite3"
    migrate(database)
    data = json.loads(EVAL.read_text(encoding="utf-8"))
    password = secrets.token_urlsafe(24)
    password_hash = generate_password_hash(password)
    with connect(database) as db:
        for domain, corpus in data.items():
            prepare(db, domain, corpus, password_hash)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    client = MeasuredOllama(args.endpoint)
    registry = Registry.load(ROOT / "docs/architecture/models.example.toml")
    server = create_server(create_app(Settings(database, port), registry=registry, model_client=client),
                           host="127.0.0.1", port=port, threads=4)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    meter = Meter()
    meter.thread.start()
    try:
        rows = exercise(f"http://127.0.0.1:{port}", data, client, password, args.repeats)
    finally:
        meter.stop.set()
        meter.thread.join(4)
        server.close()
    result = {"rows": rows, "memory": meter.samples, "embedding_ms": client.embedding_ms}
    (directory / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("Live run saved", directory / "result.json")


if __name__ == "__main__":
    main()
