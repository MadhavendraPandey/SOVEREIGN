"""Run bounded real HTTP checks against a disposable, bootstrapped deployment."""

import argparse
import json
import os
import re
import secrets
import statistics
import subprocess
import sys
import time
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parent.parent
API = "/api/v1"
DOMAINS = ("industrial", "workshop")


def serve_and_measure(base, action, restart):
    opener = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))

    def http(route, *, body=None, csrf=None, status=200):
        headers = {"Origin": base}
        if csrf:
            headers["X-CSRF-Token"] = csrf
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode()
        request = Request(base + route, data=data, headers=headers)
        try:
            response = opener.open(request, timeout=4)
        except HTTPError as exc:
            response = exc
        with response:
            assert response.status == status, (route, status, response.status, response.read())
            return response.read().decode()

    assert json.loads(http("/healthz"))["status"] == "alive"
    assert json.loads(http("/readyz"))["status"] == "ready"
    measurements = []
    for domain in DOMAINS:
        fixture_path = ROOT / "docs" / "research" / "fixtures" / f"{domain}.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        demo = fixture["expected"]
        action("seed", domain)
        action("seed", domain)
        password = secrets.token_urlsafe(24)
        action("account", demo["actor"], domain, "requester", "general", secret=password)
        challenge = json.loads(http(API + "/auth/csrf"))
        http(API + "/auth/login", body={"username": demo["actor"], "password": password},
             csrf=challenge["csrf"])
        asset = demo["proposed_action"]["target"]
        graph = f"/domains/{domain}/objects/{asset}"
        source = f"/domains/{domain}/sources/{demo['visible_source']}/1"
        for route in ("/", f"/domains/{domain}/assets", graph, source):
            assert re.search(r"<main\b", http(route))
        assert demo["answer_contains"] in http(source)
        assert demo["answer_contains"] in json.loads(http(API + source))["text"]
        assert demo["hidden_source"] not in http(API + graph)
        http(f"{API}/domains/{domain}/sources/{demo['hidden_source']}/1", status=404)
        sibling = next(name for name in DOMAINS if name != domain)
        http(f"{API}/domains/{sibling}/assets", status=404)
        for _ in range(50):
            start = time.perf_counter_ns()
            http(API + graph)
            measurements.append((time.perf_counter_ns() - start) / 1e6)

    restart()
    assert json.loads(http("/readyz"))["status"] == "ready"
    assert demo["answer_contains"] in http(source)
    print(f"HTTP smoke passed: both fixture domains, hidden sources and cross-domain denial, "
          f"durable source and session after restart. Graph reads n={len(measurements)}, "
          f"median={statistics.median(measurements):.2f} ms, "
          f"p95={sorted(measurements)[94]:.2f} ms.", flush=True)


def run_container(project, base):
    command = ["docker", "compose", "-p", project]


    def action(*args, secret=None):
        kwargs = {}
        if secret:
            args = (*args, "--password-stdin")
            kwargs = {"input": (secret + "\n").encode(), "stdout": subprocess.DEVNULL}
        subprocess.run([*command, "exec", "-T", "app", "python", "-m", "sovereign", *args],
                       check=True, timeout=25, **kwargs)

    def restart():
        subprocess.run([*command, "restart", "app"], check=True, timeout=25)
        subprocess.run([*command, "up", "--wait", "--wait-timeout", "30"], check=True, timeout=40)

    serve_and_measure(base, action, restart)
    container = subprocess.check_output([*command, "ps", "-q", "app"], text=True).strip()
    subprocess.run(["docker", "stats", "--no-stream", "--format",
                    "Container memory {{.MemUsage}}, CPU {{.CPUPerc}}", container],
                   check=True, timeout=15)


def run_native(directory, port):
    directory.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, SOVEREIGN_DB=str(directory.resolve() / "smoke.sqlite3"),
               SOVEREIGN_PORT=str(port))
    command = [sys.executable, "-m", "sovereign"]
    base = f"http://127.0.0.1:{port}"
    if os.name == "nt":
        # The enclosing .runtime directory is protected by the operator.
        subprocess.run(["icacls", str(directory)], check=True, timeout=10)

    def action(*args, secret=None):
        kwargs = {}
        if secret:
            args = (*args, "--password-stdin")
            kwargs = {"input": (secret + "\n").encode(), "stdout": subprocess.DEVNULL}
        subprocess.run([*command, *args], env=env, cwd=ROOT, check=True, timeout=25, **kwargs)

    process = None
    opener = build_opener(ProxyHandler({}))

    def start(log):
        nonlocal process
        start_time = time.perf_counter()
        process = subprocess.Popen([*command, "serve"], env=env, cwd=ROOT, stdout=log, stderr=log)
        for _ in range(120):
            if process.poll() is not None:
                raise RuntimeError(f"Waitress exited. See {directory / 'server.log'}.")
            try:
                with opener.open(base + "/readyz", timeout=1):
                    print(f"Ready in {(time.perf_counter() - start_time) * 1000:.0f} ms.", flush=True)
                    return
            except OSError:
                time.sleep(.1)
        raise RuntimeError("Readiness probe timed out.")

    def stop():
        if process and process.poll() is None:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                               check=True, capture_output=True, timeout=10)
            else:
                process.terminate()
            process.wait(timeout=5)

    action("migrate")
    with (directory / "server.log").open("w", encoding="utf-8") as log:
        try:
            start(log)
            def restart():
                stop()
                start(log)

            serve_and_measure(base, action, restart)
            if os.name == "nt":
                ps = (f"$listener = Get-NetTCPConnection -State Listen -LocalPort {port}; "
                      "$p = Get-Process -Id $listener.OwningProcess; " +
                      "Write-Output ('Working set {0:N1} MiB, peak working set {1:N1} MiB, "
                      "private bytes {2:N1} MiB' -f ($p.WorkingSet64/1MB), "
                      "($p.PeakWorkingSet64/1MB), ($p.PrivateMemorySize64/1MB))")
                subprocess.run(["pwsh", "-NoProfile", "-Command", ps], check=True, timeout=10)
        finally:
            stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--docker", metavar="COMPOSE_PROJECT")
    options.add_argument("--native", metavar="NEW_RUNTIME_DIRECTORY", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.docker:
        run_container(args.docker, f"http://127.0.0.1:{args.port}")
    else:
        run_native(args.native, args.port)


if __name__ == "__main__":
    main()
