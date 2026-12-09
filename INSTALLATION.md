# Installation and operations

## Windows setup

`.\scripts\setup.ps1` validates CPython 3.13.14 x64, creates a project-local virtual environment, installs the hash-locked binary wheels and runs `pip check`. If the required interpreter is outside PATH, pass its full executable path with `-Python`. On first creation the script restricts the runtime directory to the current Windows account, SYSTEM and Administrators. For an existing runtime directory review its ACL with `icacls .runtime`.

For offline installation, prepare a wheelhouse on an approved connected Windows x64 machine using the same Python build. Transfer the eight wheel files without modifying the lock.

```powershell
python -m pip download --only-binary=:all: --require-hashes -r docs/architecture/windows-cp313.lock -d wheelhouse
.\scripts\setup.ps1 -Offline -Wheelhouse wheelhouse
```

Run launcher commands from PowerShell. If the local execution policy restricts scripts, inspect the file and follow the host's approved procedure or use the [foreground Python commands](docs/demo/demonstration-guide.md).

| Setting | Purpose and default |
|---|---|
| `SOVEREIGN_PORT` | Loopback app port, default `8765`. Set the same value for start, doctor and stop. |
| `SOVEREIGN_OLLAMA_ENDPOINT` | Literal loopback IP and port, application default `127.0.0.1:11434`. Use the actual existing listener. |
| `SOVEREIGN_MODEL_REGISTRY` | Path to an operator-reviewed TOML registry. Without it the application supports non-inference workflows and browsing. |
| `SOVEREIGN_DB` | Native non-demo SQLite path. Named demos use their own snapshot under `.runtime/demo/<name>`. |

## Demo operation

Use a unique `-Name` for each snapshot family. `init` accepts `-Environment both|industrial|workshop` and `-Size quick|standard|capacity`. Capacity requires both domains. `start` waits for the managed instance to become ready. `stop` signals that named instance on the selected port and waits for its control lock to release. It leaves any foreground process or unrelated port owner alone. Stop each managed instance of a demo before resetting its active snapshot.

`status` prints the active profile, domains, and launcher readiness. `doctor` adds a loopback Ollama and optional pinned chat check. Use `check-model` before initializing a demo if you only need model diagnostics. Start-up logs are in `.runtime/demo/<name>/launcher-<port>/server.log`. If a port is occupied use another free port and keep the setting consistent. Launch with `-OpenBrowser` or use the `open` action later.

The repository plus the locked wheels can be copied to another Windows x64 host with the required Python build. Build a new virtual environment there. Install and license models separately. A sample registry, development, Compose, verification and operator instructions are available in [deployment](docs/architecture/development.md) and [local inference](docs/architecture/rag.md).

After initializing a demo, use `.\scripts\new-shortcut.ps1 -Name showcase` to create `.runtime/SOVEREIGN-showcase.lnk`. Double-click the link locally or copy it to the desktop. Its target is the current checkout. A shortcut started from Explorer inherits Explorer's environment. To use a registry configured only in your current PowerShell session, start the app from that session first.

## Development checks

```powershell
.venv/Scripts/python -m pip check
.venv/Scripts/python -m unittest discover -q
```

Use disposable demo names and data for development. The installed browser driver and evidence commands are documented in [Phase 9 validation](docs/benchmarks/delivery-validation.md).
