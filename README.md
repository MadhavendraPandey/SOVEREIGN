# SOVEREIGN

**Secure AI Operations Platform for local maintenance decisions**

SOVEREIGN connects equipment, service records and stock to an AI-assisted maintenance proposal. Operators can inspect the source behind a recommendation, request work and follow a separate review through to an audited work order. It runs on a single laptop with synthetic data and an existing local Ollama service.

![SOVEREIGN operations overview with equipment and workspace navigation](docs/screenshots/phase10a/after/operations.png)

[Quick start](QUICKSTART.md) · [Current interface and visual validation](docs/benchmarks/visual-validation.md) · [Architecture](docs/architecture/system-overview.md) · [Portfolio gallery](docs/portfolio/showcase-gallery.md)

## From service record to approved work

1. **Find the asset.** Search authorised records across workspaces or use the keyboard command palette. Inspect equipment, inventory, current document revisions and typed graph relationships.
2. **Read the evidence.** Ask the local assistant a focused question and follow its verified quotation back to the exact source. Use the report or lineage view to see what supports the record.
3. **Stage a proposal.** A predefined workflow can assemble a local-model draft with visible evidence. The agent has fixed tools and acts within the caller's permission scope.
4. **Review the action.** A separate approver reviews the exact proposal. The application rechecks both roles and current evidence before committing a work order and audit event.
5. **Follow the result.** The approval receipt links the proposal, the resulting order and its audit event. Scoped notifications preserve each account's read state.

## Architecture and governance

Waitress serves a Flask application with Jinja and same-origin JavaScript. SQLite stores versioned records, typed relationships, FTS5 search, workflow state and evidence. The application sends bounded, permission-filtered context to a pinned Ollama model over loopback. A server-side policy applies session identity, role, organisation, compartment and document grants before evidence enters a prompt or a view. Human approval and the operational effect share a SQLite transaction with the audit append. [Eleven system diagrams](docs/architecture/system-diagrams.md) · [Security controls](SECURITY.md) · [Threat model](THREAT_MODEL.md)

The project draws on public Foundry and AIP architecture ideas for connecting records and operational decisions. The facilities and users are fictional. It is an independent portfolio prototype. [Technical overview and source provenance](docs/portfolio/technical-overview.md)

## Try a demonstration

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

- All **78 Python tests passed**. Both fictional domains and the integrated browser journey passed in Edge using local Qwen2.5 3B. Windows installation from eight hash-locked wheels passed during Phase 9. [Visual and functional validation](docs/benchmarks/visual-validation.md) · [Delivery evidence](docs/benchmarks/delivery-validation.md)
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

Original project materials have no public licence grant. Bundled fonts and separately installed dependencies retain their upstream terms. AI assistance contributed to the engineering and documentation. [Licence status](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Provenance](LICENSING.md)
