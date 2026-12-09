# Project state · 9 December 2026

**Current milestone.** Phase 6B frontend implementation has passed local regression and browser fixture validation. Phase 5 cybersecurity, governance and AI security assurance is implemented. The local application passed the fixed policy evaluation and regression suite. [Phase 5 evidence](docs/security/phase-5.md) · [Roadmap](ROADMAP.md)

| Topic | Observed state |
|---|---|
| Application | Five versioned agents operate on synthetic equipment, maintenance documents, stock and administrative work orders across two domains. API, browser, and read-only MCP use server-owned identity and scoped services. |
| Governance | Role, domain, compartment, document allowlist, object ownership and agent tool limits govern reads and actions. Work orders require a separately authorized human decision over the exact current proposal. |
| Security changes | Schema 004 seals administrative audit records, records session changes atomically, and supports domain-scoped security counts. Authenticated mutations share an account budget. Login uses a closed input schema and scoped imports recheck the session in the write transaction. |
| Local verification | 66/66 regression tests and 42/42 Pydantic Evals cases passed. Ten native Waitress workflows produced two independently approved work orders. Eight runtime wheels, 193 installed wheel members, two model manifests and nine model blobs verified. [Observed cases](docs/security/phase-5-results.json) |
| Acceptance | AC-12 passed for the fixed synthetic cases. The configured inference API was unavailable for fresh live generation. Phase 3 AC-06 remains open at 14/20 correct answers and 9/10 correct abstentions. Hosted CI, final interface validation and disconnected capacity gates remain pending. [Acceptance](ACCEPTANCE.md) |

[Workflow and MCP design](docs/architecture/workflows.md) · [Threat model](THREAT_MODEL.md) · [Operator recovery](docs/security/operations.md)

**Phase 6 remains open.** The Flask workspaces and bundled typefaces passed 70 automated application tests and the Edge fixture journeys in both domains. Ten captures are available. Both AC-13 keyboard walkthroughs passed with the synthetic adapter. Live-model browser validation remains pending because the configured loopback listener refused the connection. Phase 7 has not begun. [Frontend architecture](docs/architecture/frontend.md) · [Browser evidence](docs/benchmarks/frontend-validation.md)
