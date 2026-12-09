# SOVEREIGN

**Secure AI Operations Platform · Phase 8 integrated product · 9 December 2026**

A maintenance coordinator needs to know which inspection is due, where that requirement came from, and who can authorize a work order. SOVEREIGN connects those steps in a local Windows application. An operator can trace a recommendation back to a permitted source revision. A separate approver reviews the exact proposal before an administrative work order can be created.

Run the application natively on Windows or under Docker Compose. Start at Overview, select a domain, and explore its visible equipment and document revisions. The object inspector connects to the graph, local assistant and governed workflows. Approvers, auditors and importers have role-specific destinations. [Frontend architecture](docs/architecture/frontend.md) · [Local model setup](docs/architecture/rag.md) · [Setup and deployment](docs/architecture/development.md)

| Start here | What you can inspect |
|---|---|
| [Architecture](ARCHITECTURE.md) and [data contracts](docs/architecture/contracts.md) | Boundaries, storage, permission checks and transactional writes |
| [Industrial case](docs/research/fixtures/industrial.json) and [administrative workshop case](docs/research/fixtures/workshop.json) | Source records, restricted evidence, expected citations and proposed actions |
| [Research](REFERENCES.md) and [selection decisions](docs/research/component-selection.md) | Primary sources, licence boundaries and reasons for choosing each dependency |
| [Hardware and sizing](docs/benchmarks/laptop.md) | Windows measurements, admission limits and verification protocol |
| [Security architecture](SECURITY.md) and [threat model](THREAT_MODEL.md) | Trust assumptions, policy and residual exposure |
| [Phase 5 security evidence](docs/security/phase-5.md) | Findings, regression results, OWASP mapping and instructions for repeating the local assurance run |
| [Requirements](REQUIREMENTS.md), [acceptance](ACCEPTANCE.md) and [traceability](docs/research/requirement-traceability.md) | Which evidence will demonstrate each capability |
| [Roadmap](ROADMAP.md) and [current state](PROJECT_STATE.md) | Build order, validation status and open gates |
| [Licensing](LICENSING.md) and [contributor instructions](AGENTS.md) | Conditions for reuse and for working beside existing personal AI services |

**Try the trusted data slice.** Seed both synthetic workspaces, then sign in to browse an asset and its current source revision. Each account sees only its authorized domain and compartments. [Phase 1 verification](docs/benchmarks/phase-1.md)

Both synthetic domains passed live browser validation with the existing Qwen 2.5 3B model. The native application used a separately launched loopback-only Ollama listener. [Live evidence](docs/benchmarks/frontend-validation.md#phase-6c-live-ollama) · [Listener setup](docs/architecture/rag.md#verified-project-local-listener)

[Launch the two demonstrations](docs/demo/demonstration-guide.md) · [Portfolio walkthrough](docs/portfolio/project-showcase.md) · [Phase 7 verification](docs/benchmarks/demonstration-validation.md)

Open a workspace to search, inspect lineage, download an operations report, review local model metadata or triage notifications. The command palette is available with Ctrl+K or Cmd+K. [Phase 8 feature inventory](docs/portfolio/feature-inventory.md) · [Product integration](docs/architecture/product-integration.md)
