# Project state · 8 December 2026

**Current milestone.** Phase 4 agent orchestration and operational workflows is implemented and verified. [Roadmap](ROADMAP.md)

| Topic | State |
|---|---|
| Implemented | Five versioned agents covering maintenance assessment, stock availability, document compliance, maintenance requests and administrative reporting. The workflow console, API and local read-only MCP endpoint share server-side authorization. |
| Governance | Each run intersects the agent's permissions and classification ceiling with the operator's current scope. The server binds proposals to exact content, including evidence versions, target version, requester, expiry and the model digest when used. Only a separate authorized reviewer can trigger the transactional work-order write. |
| Durability | SQLite schema 003 persists workflow steps, leases, recovery attempts, proposals, decisions and one hash-chained audit trail per run. Cancellation fences off in-flight results. Approvals and retry receipts survive reopen. |
| Verification | All 59 tests passed on Windows. The live Waitress run completed all five workflows in both domains. It used a real local model for both drafts and created exactly two independently approved work orders. Twenty pairs of concurrent approvals produced twenty single effects in the automated test. [Evidence](docs/benchmarks/workflows.md) |
| Acceptance | AC-08 through AC-10 passed for the workflow milestone. Phase 3 answer-quality gate AC-06 remains open at 14/20 correct answers and 9/10 correct abstentions. Hosted CI and the final capacity and disconnected deployment protocol remain pending. [Acceptance](ACCEPTANCE.md) |
| Scope | Synthetic equipment, documents and stock only. Model drafts may choose a bounded maintenance category. Work orders are local administrative records. Reports are structured records in the console and API. |

[Workflow operation and MCP](docs/architecture/workflows.md) · [HTTP reference](docs/architecture/api-v1.md) · [Phase 3 verification](docs/benchmarks/rag.md)
