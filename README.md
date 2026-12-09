# <img src="sovereign/static/sovereign.svg" width="38" height="38" alt=""> SOVEREIGN

**Sovereign Operational Intelligence Platform**

**Operational Intelligence. Governed by Design.**

SOVEREIGN is a self-hosted operational intelligence platform integrating local AI, organisational ontology, permission-aware RAG, governed workflows and auditable decision-making. It connects equipment, service records and stock so operators can trace a maintenance recommendation to its source, obtain independent approval and inspect the resulting work order.

![SOVEREIGN operations dashboard with condition evidence, inventory and workflow status](docs/screenshots/preview/operations.png)

[Project website](https://madhavendrapandey.github.io/SOVEREIGN/) · [SOVEREIGN Showcase](https://madhavendrapandey.github.io/SOVEREIGN/showcase.html) · [Guided browser demo](https://madhavendrapandey.github.io/SOVEREIGN/demo.html?guided=1) · [Documentation](https://madhavendrapandey.github.io/SOVEREIGN/docs.html) · [Quick start](QUICKSTART.md) · [v0.1.0 release](https://github.com/MadhavendraPandey/SOVEREIGN/releases/tag/v0.1.0)

## From service record to approved work

1. **Find the asset.** Search authorised records across workspaces or use the keyboard command palette. Inspect equipment, inventory, current document revisions and typed graph relationships.
2. **Read the evidence.** Ask the local assistant a focused question and follow its verified quotation back to the exact source. Use the report or lineage view to see what supports the record.
3. **Stage a proposal.** A predefined workflow can assemble a local-model draft with visible evidence. The agent has fixed tools and acts within the caller's permission scope.
4. **Review the action.** A separate approver reviews the exact proposal. The application rechecks both roles and current evidence before committing a work order and audit event.
5. **Follow the result.** The approval receipt links the proposal, the resulting order and its audit event. Scoped notifications preserve each account's read state.

## Architecture and governance

Waitress serves a Flask application with Jinja and same-origin JavaScript. SQLite stores versioned records, typed relationships, FTS5 search, workflow state and evidence. The application sends bounded, permission-filtered context to a pinned Ollama model over loopback. A server-side policy applies session identity, role, organisation, compartment and document grants before evidence enters a prompt or a view. Human approval and the operational effect share a SQLite transaction with the audit append. [Eleven system diagrams](docs/architecture/system-diagrams.md) · [Security controls](SECURITY.md) · [Threat model](THREAT_MODEL.md)

The original application implements policy, ontology, retrieval, workflow orchestration and audit in Python. Flask, Waitress, SQLite and Ollama provide the web, storage and inference layer. Jinja and browser JavaScript render the interface. Python regression tests, Playwright and Pydantic Evals support verification. The project draws on public Foundry and AIP concepts and uses fictional facilities and accounts. It is an independent, AI-assisted portfolio prototype. [Technical overview and source provenance](docs/portfolio/technical-overview.md)

## Try a demonstration

The public demo uses synthetic equipment records, scripted answers and simulated approvals. Live Ollama inference and server-side policy enforcement are available in the installed application.

| Walkthrough | What to show |
|---|---|
| [Cedar Glass corporate operations](docs/demo/corporate-walkthrough.md) | A stock shortage, cited maintenance evidence, an exact proposal and an approved work order |
| [Harbour Office aerospace administration](docs/demo/aerospace-walkthrough.md) | Fictional workshop documents, scoped evidence, equipment relationships and reporting |
| [AI security and governance](docs/demo/security-walkthrough.md) | Separate identities, denied access, restricted tools, independent approval and assurance records |

### Launch on Windows

From the repository root, use PowerShell with CPython 3.13.14 x64.

```powershell
.\scripts\setup.ps1
.\scripts\sovereign.ps1 init -Name showcase -Environment both
.\scripts\sovereign.ps1 start -Name showcase -OpenBrowser
```

Sign in as `IND-requester` or `WK-requester` with the synthetic password set during initialization. The default browser address is `http://127.0.0.1:8765/`. For live inference configure the existing loopback Ollama endpoint and reviewed model registry. The launcher also provides `stop`, `status`, `doctor`, `check-model`, `reset` and `open`. [Model setup and quick start](QUICKSTART.md) · [Offline installation and operations](INSTALLATION.md)

## Verified results and limits

- All **79 Python tests passed**. Both fictional domains and the integrated browser journey passed in Edge using local Qwen2.5 3B. Windows installation from eight hash-locked wheels passed during Phase 9. [Visual and functional validation](docs/benchmarks/visual-validation.md) · [Delivery evidence](docs/benchmarks/delivery-validation.md)
- All 42 fixed synthetic defensive assurance cases matched the recorded expectations at the Phase 5 checkpoint. [Case evidence](docs/security/phase-5.md)
- **AC-06 remains open.** The frozen live evaluation recorded 14/20 correct grounded answers and 9/10 correct abstentions. **AC-14 remains open.** Host-uplink-off validation and the full laptop resource protocol remain pending. [Acceptance](ACCEPTANCE.md) · [Known limitations](docs/portfolio/known-limitations.md)

## Repository map

| Path | Contents |
|---|---|
| [sovereign/](sovereign) | Application services, migrations, templates, static assets and local CLI |
| [scripts/](scripts) | Windows installation and synthetic demo launcher |
| [tests/](tests) | Python regression, browser, live integration and defensive assurance harnesses |
| [docs/architecture/](docs/architecture) | System diagrams, APIs, data contracts, configuration and locked dependency manifests |
| [docs/demo/](docs/demo) and [docs/portfolio/](docs/portfolio) | Reproducible walkthroughs, feature evidence, interview guide and role-specific CV material |
| [docs/benchmarks/](docs/benchmarks) | Application, security-adjacent and model integration evidence with test scope |

[Project state](PROJECT_STATE.md) · [Roadmap](ROADMAP.md) · [Contributing locally](CONTRIBUTING.md)

Eligible original materials are licensed under Apache 2.0. Bundled fonts and separately installed dependencies retain their upstream terms. [Licence](LICENSE) · [Notice](NOTICE) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Provenance](LICENSING.md)
