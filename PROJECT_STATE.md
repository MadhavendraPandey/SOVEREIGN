# Project state · 8 December 2026

**Current phase.** Phase 1 trusted data foundation complete. Phase 2 is the next planned phase. [Roadmap](ROADMAP.md)

| Topic | State |
|---|---|
| Completed work | Phase 0 research and architecture baseline. Phase 1 Flask application, Waitress serving, SQLite migrations and persistent records, local identity and scoped import, an operator UI, JSON API and probes, Docker deployment, development instructions and CI. |
| Architecture decisions | One web process and database per deployment. Native loopback is the primary Windows mode. The optional Linux Compose profile runs the same service with a persistent volume and publishes only to host loopback. Imports run as bounded transactions. Phase 1 workloads require no background queue. |
| Selected components | CPython 3.13.14, SQLite, Flask 3.1.3, Jinja 3.1.6, Werkzeug 3.1.9 and Waitress 3.0.2. Runtime wheels are hash-pinned for both platforms. Ollama remains a Phase 2 dependency. [Development](docs/architecture/development.md) |
| Known limitations | Local trusted host, two synthetic domains and current-source browsing. Phase 1 records administrative and ingest audits without a verified audit chain or auditor UI. GitHub Actions is configured and hosted execution remains pending. |
| Outstanding tasks | For Phase 2, verify Ollama's listener and server version, confirm the model digest and licence, and recheck memory and GPU headroom. Full application benchmark and release advisory, notices and project-licence decisions remain on the roadmap. |
| Validation status | 24 tests passed on Windows and 24 inside the Linux image. Both live deployments passed fixture-isolation and restart checks. The Phase 1 portions of AC-01–04 passed. [Acceptance](ACCEPTANCE.md) · [Evidence](docs/benchmarks/phase-1.md) |
| Next implementation phase | Partitioned FTS, cited retrieval, durable inference jobs and local AI telemetry. Begin upon owner direction. |

The [Phase 0 hardware record](docs/benchmarks/laptop.md) contains the model manifest observation and planned inference admission limits. The [reference register](REFERENCES.md) records the public research and upstream evidence. Phase 1 used the existing host Python and an isolated Docker project. Both deployment variants were exercised without relying on Ollama.
