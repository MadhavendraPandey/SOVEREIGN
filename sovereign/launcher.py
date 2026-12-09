"""Manage a named local demo without stopping processes by PID or port."""

import argparse
from contextlib import contextmanager
from http.client import HTTPConnection, HTTPException
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread
import time
import webbrowser

from . import demo
from .config import Settings
from .errors import Problem
from .ollama import Ollama, Registry


@contextmanager
def lock(path):
    import msvcrt

    with path.open("a+b") as stream:
        stream.seek(0)
        try:
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as error:
            if error.errno != 13:
                raise
            yield False
        else:
            try:
                yield True
            finally:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def ready(settings):
    connection = HTTPConnection("127.0.0.1", settings.port, timeout=1)
    try:
        connection.request("GET", "/readyz")
        return connection.getresponse().status == 200
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def wait_until(predicate, timeout=15):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.15)
    return False


def check_model(settings):
    client = Ollama(settings.ollama_endpoint)
    deadline = time.monotonic() + 4
    version = client.json("GET", "/api/version", None, deadline).get("version", "unknown")
    print(f"Ollama {version} responds at {settings.ollama_endpoint}.")
    if settings.model_registry:
        model = Registry.load(settings.model_registry).chat()
        client.check(model, deadline)
        print(f"Pinned chat model available: {model.tag}.")
    else:
        print("No model registry configured. Browsing and manual workflows are available.")


def worker(settings, name, state):
    with lock(state / "server.lock") as acquired:
        if not acquired:
            raise ValueError("The named demo already has a launcher process.")
        server = demo.demo_server(settings, name)
        thread = Thread(target=server.run, daemon=True)
        thread.start()
        try:
            if not wait_until(lambda: ready(settings) or (state / "stop").exists()):
                raise ValueError("Application readiness did not pass.")
            (state / "running").touch()
            while thread.is_alive() and not (state / "stop").exists():
                thread.join(0.2)
        finally:
            server.task_dispatcher.shutdown()
            server.close()
            (state / "running").unlink(missing_ok=True)


def running(state):
    with lock(state / "server.lock") as acquired:
        return not acquired


def manage(settings, args):
    name = args.name
    path = demo.location(name)
    state = path / f"launcher-{settings.port}"
    if args.action == "check-model":
        check_model(settings)
        return
    if args.action == "init":
        command = [sys.executable, "-m", "sovereign.demo", "init", "--name", name,
                   "--environment", args.environment, "--size", args.size]
        if args.password_stdin:
            command.append("--password-stdin")
        return subprocess.run(command).returncode
    demo.active(path)
    if state.resolve() != state:
        raise ValueError("Launcher state must stay inside the demo directory.")
    state.mkdir(exist_ok=True)
    if args.action == "_worker":
        return worker(settings, name, state)
    with lock(path / "launcher.lock") as acquired:
        if not acquired:
            raise ValueError("Another launcher command is in progress for this demo.")
        active = running(state)
        available = active and (state / "running").exists() and ready(settings)
        if args.action == "reset":
            if any(running(item) for item in path.glob("launcher-*") if item.is_dir()):
                raise ValueError("Stop the named demo on each managed port before resetting it.")
            command = [sys.executable, "-m", "sovereign.demo", "reset", "--name", name]
            if args.password_stdin:
                command.append("--password-stdin")
            return subprocess.run(command).returncode
        if args.action == "stop":
            if active:
                (state / "stop").touch()
                if not wait_until(lambda: not running(state)):
                    raise ValueError("Shutdown is still in progress. Check the launcher log.")
            print(f"{name} launcher stopped on port {settings.port}.")
            return
        if args.action == "start" and not available:
            if active:
                raise ValueError("The named launcher is busy or unready. Check its log.")
            (state / "stop").unlink(missing_ok=True)
            (state / "running").unlink(missing_ok=True)
            log_path = state / "server.log"
            with log_path.open("wb") as log:
                process = subprocess.Popen(
                    [sys.executable, "-m", "sovereign.launcher", "_worker", "--name", name],
                    stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
            if not wait_until(lambda: process.poll() is not None or (state / "running").exists()) or (
                    process.poll() is not None or not ready(settings)):
                (state / "stop").touch()
                raise ValueError(f"Start did not reach readiness. See {log_path.relative_to(Path.cwd())}.")
            available = True
        print(f"{name}: {'ready' if available else 'not ready'} at {settings.origin}/")
        if args.action == "status":
            config, _ = demo.active(path)
            print(f"Profile: {config['profile']}. Domains: {', '.join(config['domains'])}.")
        if args.action == "doctor":
            check_model(settings)
        if args.action == "open" or (args.action == "start" and args.open_browser):
            if not available:
                raise ValueError("Start this named demo before opening it.")
            if not webbrowser.open(settings.origin + "/"):
                raise ValueError(f"Open {settings.origin}/ manually.")
        return 1 if args.action == "doctor" and not available else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("init", "reset", "status", "start", "stop", "doctor", "open",
                                           "check-model", "_worker"))
    parser.add_argument("--name", default="showcase")
    parser.add_argument("--environment", choices=("both", *demo.DOMAINS), default="both")
    parser.add_argument("--size", choices=demo.SIZES, default="standard")
    parser.add_argument("--open-browser", action="store_true")
    parser.add_argument("--password-stdin", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if sys.platform != "win32":
            raise ValueError("The managed launcher requires Windows. Use sovereign.demo on other platforms.")
        return manage(Settings.load(), args)
    except (ValueError, OSError, Problem) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    sys.exit(main())
