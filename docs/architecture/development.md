# Development and deployment

Use CPython 3.13.14 x64 from the project root. The [Windows lock](windows-cp313.lock) and [Linux lock](linux-cp313.lock) pin the eight packages and their wheel hashes. The [roadmap](../../ROADMAP.md) includes the offline wheelhouse commands. Use `python` below from the activated project virtual environment, or invoke its executable directly.

## Native Windows

Create and restrict the runtime directory before provisioning data. Run this in PowerShell from the project root. If using an alternate database directory, apply an equivalent ACL there and review it before migration.

```powershell
New-Item -ItemType Directory -Force -Path .runtime | Out-Null
$owner = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
icacls .runtime /grant:r "*${owner}:(OI)(CI)(F)" '*S-1-5-18:(OI)(CI)(F)' '*S-1-5-32-544:(OI)(CI)(F)'
if ($LASTEXITCODE -ne 0) { throw "Runtime grant failed" }
icacls .runtime /inheritance:r
if ($LASTEXITCODE -ne 0) { throw "Runtime inheritance change failed" }
icacls .runtime
python -m sovereign migrate
python -m sovereign seed industrial
python -m sovereign seed workshop
python -m sovereign account IND-requester industrial requester general
python -m sovereign account WK-requester workshop requester general
python -m sovereign serve
```

Open [the application](http://127.0.0.1:8765/) and use a password you entered at the prompt. Use `seed DOMAIN --accounts` to provision all reviewed personas interactively. Provision a dedicated import account with `account NAME DOMAIN importer general restricted` when exercising the API. The importer role has no browsing capability. `grant NAME DOMAIN ROLE COMPARTMENT ...` replaces membership and revokes active sessions. `revoke NAME DOMAIN` removes a membership, and `disable NAME` disables the account. Account provisioning and grant changes are recorded in the database. Synthetic test automation may pass a password through an explicit trusted input pipe using `account ... --password-stdin`. Keep credentials out of command-line arguments, logs and fixtures.

| Setting | Default |
|---|---|
| `SOVEREIGN_DB` | `.runtime/sovereign.sqlite3` in the project root |
| `SOVEREIGN_PORT` | `8765`, changes both listener port and Host validation on native Windows |

Apply migrations with `python -m sovereign migrate` while the app is stopped. Liveness responds even when the store is missing. Readiness requires the expected schema.

## Docker Compose

Docker Engine and Compose are required for this optional deployment. Start a single app for its SQLite volume. The image is Linux amd64, runs as UID/GID 10001, and starts with a read-only root and a dedicated writable data volume. The host port publishes only on loopback. The service binds inside its container to support that port mapping. Use the Compose default port unless changing the internal setting, healthcheck and host mapping together.

```sh
docker compose up --build --wait
docker compose exec app python -m sovereign seed industrial
docker compose exec app python -m sovereign seed workshop
docker compose exec app python -m sovereign account IND-requester industrial requester general
docker compose exec app python -m sovereign account WK-requester workshop requester general
```

Open the same local URL above. `docker compose down` stops the project and keeps its named volume. Protect the host Docker account and its volumes as privileged. Ordinary imports are short, bounded and atomic in the request. Phase 1 requires no separate background worker.

## Test environments

```sh
python -m pip check
python -m unittest discover -v
python -m tests.live_smoke --native .runtime/smoke-fresh --port 8766
```

The tests use temporary databases with their own fixture identities. Run the smoke against a **new** subdirectory of the protected runtime directory. It starts and stops a real Waitress process, including a restart between requests. Docker smoke modifies the named database, so use a disposable Compose project.

```sh
docker compose -p sovereign-smoke up --build --wait
python -m tests.live_smoke --docker sovereign-smoke
docker compose -p sovereign-smoke down
```

GitHub Actions provisions each pinned Python environment, runs the unit and integration suite on Windows and Linux, and exercises the live Docker deployment and data persistence. [Workflow](../../.github/workflows/ci.yml) · [API reference](api-v1.md)
