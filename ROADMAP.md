# Phased delivery backlog

| Phase | Dependencies and ordered work | Exit evidence |
|---|---|---|
| 0 · Research and planning | Inspect host and read primary sources. Select components, establish scope, create synthetic case files, model threats and define test oracles. | [State and evidence](PROJECT_STATE.md) |
| 1 · Trusted data slice · complete | Provision isolated environment. Build migrations, scoped storage, sessions and importer. Deliver searchable-by-ID asset detail, graph links and curated document revisions in the browser. | AC-01 through AC-04. A working allowed and denied route in each domain, duplicate import and rollback evidence. |
| Phase 3 · Sovereign AI and RAG, per owner scope | Delivers the previously planned grounded assistant plus vector indexing, hybrid retrieval, document-specific allowlists and sessions. | [AC-05–07 and AC-11 results](ACCEPTANCE.md). |
| Phase 4 · Agent orchestration and operational workflows | Five synthetic workflows, fixed agent permissions, local read-only MCP, independent approval and recovery. | [AC-08–AC-10 evidence](docs/benchmarks/workflows.md). |
| Phase 5 · Cybersecurity, governance and AI security assurance | Review application boundaries, strengthen authorization, input admission and audit, verify artifacts, and run fixed policy evaluations. | [AC-12 cases, security findings and control evidence](docs/security/phase-5.md). |
| Phase 8 · Product integration · complete | Connect search, evidence, reporting, lineage, review, audit, agents, models, access and notifications in the native frontend. | [Phase 8 product validation](docs/benchmarks/product-validation.md). |
| Phase 9 · Local portfolio delivery · complete | Verify Windows installation and launch, rehearse both domains, and prepare reproducible demonstrations, media, diagrams, notices and recruitment materials. | [Delivery evidence](docs/benchmarks/delivery-validation.md). |
| Phase 10A · Design refinement · complete | Refine the native interface, brand, operations overview, intelligence, graph and governance workspaces. | [Visual comparison and regressions](docs/benchmarks/visual-validation.md). |
| Deferred qualification | Retrieval quality, full disconnected resource protocol, extensive reliability engineering and independent evaluation. | [Open acceptance gates](ACCEPTANCE.md). |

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

Phase 1 has no dependency on Docker or a running model. Live generation is verified separately for Sovereign AI and RAG.
