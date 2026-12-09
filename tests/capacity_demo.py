"""Measure authenticated keyword search and graph reads at the demo corpus limit."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import secrets
import statistics
import sys
import tempfile
from threading import Thread
import time

from waitress import create_server
from werkzeug.security import generate_password_hash

from sovereign.config import Settings
from sovereign.db import connect, migrate
from sovereign.demo import DOMAINS, populate
from sovereign.http import create_app
from tests.browser_frontend import application_memory, permit_loopback
from tests.live_rag import API, Meter


def stats(values):
    return {"p50_ms": round(statistics.median(values), 2), "p95_ms": round(sorted(values)[94], 2),
            "maximum_ms": round(max(values), 2)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--port", type=int, default=18776)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sys.addaudithook(permit_loopback)
    with tempfile.TemporaryDirectory(dir=args.output.parent.resolve()) as directory:
        database = Path(directory) / "capacity.sqlite3"
        settings = Settings(database, args.port)
        password = secrets.token_urlsafe(24)
        started = time.perf_counter()
        migrate(database)
        hashed = generate_password_hash(password)
        with connect(database) as db:
            data = {domain: populate(db, domain, "capacity", hashed) for domain in DOMAINS}
        ingest_ms = (time.perf_counter() - started) * 1000
        assert sum(row["source_chunks"] for row in data.values()) == 10_000
        started = time.perf_counter()
        server = create_server(create_app(settings), host="127.0.0.1", port=settings.port, threads=4)
        Thread(target=server.run, daemon=True).start()
        meter = Meter()
        meter.thread.start()
        cpu_start = time.process_time()
        try:
            clients = [(domain, DOMAINS[domain][0], API(settings.origin, DOMAINS[domain][0] + "-requester", password))
                       for domain in DOMAINS for _ in range(2)]
            startup_ms = (time.perf_counter() - started) * 1000

            def sample(client, index, graph=False):
                domain, prefix, api = client
                asset = f"{prefix}-E7-{index % 25 + 1:02d}"
                started = time.perf_counter()
                if graph:
                    response = api.call(f"/domains/{domain}/objects/{asset}")
                    assert response["root"] == asset
                else:
                    response = api.call(f"/domains/{domain}/ai/search",
                                        {"anchor": asset, "query": f"{asset} filter inspection", "mode": "keyword"})
                    assert response["items"]
                    assert all(item["compartment"] == "general" for item in response["items"])
                return (time.perf_counter() - started) * 1000

            for client in clients:
                sample(client, 0)
            series = [sample(clients[index % 4], index) for index in range(100)]
            graph = [sample(clients[index % 4], index, graph=True) for index in range(100)]
            started = time.perf_counter()
            with ThreadPoolExecutor(max_workers=4) as pool:
                groups = list(pool.map(lambda worker: [sample(clients[worker], index) for index in range(25)], range(4)))
            concurrent = [value for group in groups for value in group]
            requests_per_second = 100 / (time.perf_counter() - started)
            clients[0][2].call("/domains/industrial/sources/IND-S7-01-5/1", expected=404)
            result = {"dataset": data, "database_bytes": database.stat().st_size, "ingest_ms": round(ingest_ms),
                      "startup_and_login_ms": round(startup_ms), "search": stats(series), "graph_api": stats(graph),
                      "concurrent_search": stats(concurrent), "concurrent_requests_per_second": round(requests_per_second, 1),
                      "application_cpu_seconds": round(time.process_time() - cpu_start, 3),
                      "application_memory": application_memory(), "samples": meter.samples[:]}
            args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        finally:
            meter.stop.set()
            meter.thread.join(4)
            server.close()


if __name__ == "__main__":
    main()
