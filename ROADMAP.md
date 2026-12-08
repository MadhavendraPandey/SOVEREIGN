# Phased delivery backlog

| Phase | Dependencies and ordered work | Exit evidence |
|---|---|---|
| 0 · Research and planning | Inspect host and read primary sources. Select components, establish scope, create synthetic case files, model threats and define test oracles. | [State and evidence](PROJECT_STATE.md) |
| 1 · Trusted data slice · complete | Provision isolated environment. Build migrations, scoped storage, sessions and importer. Deliver searchable-by-ID asset detail, graph links and curated document revisions in the browser. | AC-01 through AC-04. A working allowed and denied route in each domain, duplicate import and rollback evidence. |
| 2 · Grounded local assistant | After Phase 1 gates, implement scoped FTS, cited source drawer, durable jobs, Ollama adapter and metrics. Run offline/degraded paths first. | AC-05, AC-06, AC-07 and AC-11. Capture separate test-adapter and local-model results. |
| 3 · Governed work order | Bind exact proposals, target versions and expiry. Add independent approval, audit chain, decision reconciliation and restore rehearsal. | AC-08 through AC-10 including duplicate approval and crash recovery. |
| 4 · Portfolio validation | Freeze evaluation fixtures, harden UI, run access and capacity suites, rehearse both cases, package offline installation evidence and notices. | AC-12 through AC-14, all earlier gates rerun on the release candidate, published limitations and measured benchmark. |

## Phase 1 execution order

1. Create ignore rules for project-local runtime, venv, wheelhouse, secrets and backups. Confirm CPython 3.13.14 x64, FTS5 and the hash lock. Provision only within this project. Record the exact interpreter build and installed package inventory.
2. Establish versioned SQLite migrations and a single application factory. Bind Waitress to loopback. Validate request limits, host and effective file ACLs. Use disposable databases in tests.
3. Build local account provisioning, password and session handling, deny-by-default policy and administrative membership audit. Seed fixture principals from trusted bootstrap and set credentials interactively.
4. Implement type validation, composite foreign keys, immutable revisions and import receipts. Load both reviewed fixture envelopes through the restricted data projection. Prove a rejected batch leaves the database unchanged.
5. Render an asset, visible relationships and source revisions using the scoped service. Exercise direct IDs, filtered counts, revoked sessions and cross-domain access through normal routes.
6. Record AC-01–04 results, fixture digests, dependency inventory and first screenshots. Update PROJECT_STATE before taking up inference.

**Reproducible provisioning for the implementation phase.** In the project root on Windows with the specified interpreter, run the following. The first download needs PyPI or an approved mirror. Transfer the verified wheelhouse alongside the lock for an offline install. Check package advisories at release time.

```powershell
py -3.13 -c "import sys; assert sys.version_info[:3] == (3, 13, 14) and sys.maxsize > 2**32"
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip download --only-binary=:all: --require-hashes -r docs/architecture/windows-cp313.lock -d wheelhouse
.\.venv\Scripts\python.exe -m pip install --no-index --find-links wheelhouse --only-binary=:all: --require-hashes -r docs/architecture/windows-cp313.lock
.\.venv\Scripts\python.exe -m pip check
```

Phase 1 has no dependency on Docker or a running model. Live generation first becomes a dependency of the Phase 2 quality gate.
