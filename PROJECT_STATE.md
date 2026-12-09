# Project state · 9 December 2026

**Current milestone.** Phase 9 local portfolio delivery is complete. The Windows setup and launcher, demonstration walkthroughs, system diagrams, gallery, recordings and recruitment materials are ready for local review. External release requires the owner's approval, a project licensing decision and a rights review for model-backed media. AC-06 and AC-14 remain open. [Delivery evidence](docs/benchmarks/delivery-validation.md) · [Roadmap](ROADMAP.md)

| Topic | Observed state |
|---|---|
| Application | Five versioned agents operate on synthetic equipment, maintenance documents, stock and administrative work orders across two domains. API, browser, and read-only MCP use server-owned identity and scoped services. |
| Governance | Role, domain, compartment, document allowlist, object ownership and agent tool limits govern reads and actions. Work orders require a separately authorized human decision over the exact current proposal. |
| Security changes | Schema 004 seals administrative audit records, records session changes atomically, and supports domain-scoped security counts. Authenticated mutations share an account budget. Login uses a closed input schema and scoped imports recheck the session in the write transaction. |
| Local verification | 66/66 regression tests and 42/42 Pydantic Evals cases passed. Ten native Waitress workflows produced two independently approved work orders. Eight runtime wheels, 193 installed wheel members, two model manifests and nine model blobs verified. [Observed cases](docs/security/phase-5-results.json) |
| Acceptance | AC-12 passed for the fixed synthetic cases. Phase 6C restored live generation through a separate project loopback listener. AC-06 remains open at 14/20 correct answers and 9/10 correct abstentions across three Phase 7 repeats. AC-14 search p95 was 145.19 ms at 10,000 chunks. The host-uplink-off condition and full resource protocol remain pending. [Acceptance](ACCEPTANCE.md) |

[Workflow and MCP design](docs/architecture/workflows.md) · [Threat model](THREAT_MODEL.md) · [Operator recovery](docs/security/operations.md)

**Phase 6 closure.** The 70 automated application tests and both AC-13 keyboard walkthroughs passed. Live Ollama produced source-grounded answers and draft proposals in both domains. One independently approved work order per domain was recorded and audited. Both browser outage cases preserved ontology navigation. [Frontend architecture](docs/architecture/frontend.md) · [Browser evidence](docs/benchmarks/frontend-validation.md)

**Phase 7 demonstration.** Both fictional environments run from the same native Flask and SQLite stack. Quick, standard and capacity snapshots are reproducible and reset preserves previous databases. The Phase 7 browser evidence includes the model-backed workflows and independently approved work orders. [Demo guide](docs/demo/demonstration-guide.md) · [Phase 7 evidence](docs/benchmarks/demonstration-validation.md)

**Phase 8 product integration is complete.** Scoped search and quick navigation, HTML reports, object and work-order lineage, agent and model inspection, workspace access and notifications are integrated in the native browser application. All 76 Python regression tests passed. The live product journey and the existing two-domain browser and keyboard journeys passed in Edge. AC-06 and AC-14 remain open. Extensive reliability and retrieval-quality optimization and independent engineering audits are deferred. [Product architecture](docs/architecture/product-integration.md) · [Browser evidence](docs/benchmarks/product-validation.md)

**Phase 9 delivery.** A clean Windows venv installed all eight pinned wheels from an offline wheelhouse. Demo launch, readiness, loopback model probing, port exclusion, stop, reset and restart passed. All 77 Python tests passed, and the live Edge validation exercised both synthetic domains and the integrated product. Thirteen screenshots and two verified local WebM walkthroughs document the portfolio. [Windows quick start](QUICKSTART.md) · [Gallery](docs/portfolio/showcase-gallery.md) · [Portfolio limitations](docs/portfolio/known-limitations.md)
