# Phase 6 frontend architecture

Flask and Jinja render the shell, catalogue, ontology, system and security views. Same-origin JavaScript progressively enhances task execution, approval, AI streaming, graph controls and audit filtering. Navigation and quick navigation are built from server-authorized capabilities. Browser mutations keep the existing session, CSRF, rate and domain policy checks.

| Workspace | Data and authorization |
|---|---|
| Operations and data explorer | Overview summarizes scoped equipment. Search and inventory group visible objects, apply server-side sorting and pagination, and link to document metadata or revision-specific previews. The importer role has a separate file form that posts to the existing synthetic import service. |
| Ontology and graph | The existing bounded traversal supplies every node and edge. The relation canvas shows direct neighbors, selectable detail, search, relationship filtering, zoom, scroll or drag pan, layout switching and optional fullscreen. The adjacent relationship list retains the deeper traversal. |
| Intelligence | The existing SSE endpoint delivers authorized quotations. The owner can reopen or close a retained session for its visible anchor. History preserves outcomes and checked quotations. The application omits raw prompt persistence. Delegation opens the governed workflow console, where the requester selects and starts an allowed workflow. |
| Workflows and approvals | The five existing definitions supply the available tools and timeouts. The review page submits the exact proposal digest and lists the reviewer's own decisions and authorized receipts. A separate authorized actor still makes the decision in the transaction. |
| Audit and security | Execution audit filters the existing owner-scoped workflow events. The auditor view shows domain counters, recorded Phase 5 cases and findings, and the recorded artifact integrity evidence. Global security events and the administrative audit ledger remain operator-only. |
| System | An authenticated workspace displays application readiness and registered model metadata. The production adapter checks actual model availability on request. Configuration files, account editing and deployment controls stay in their existing operator interfaces. |

The header searches the selected domain. Unified search also supports all of the caller's memberships. Security statistics and integrity checks are labeled as recorded evidence where applicable. The Phase 5 evidence file is bundled with the same Docker context that already supplies the synthetic fixtures.

## Shared endpoints

- `GET /api/v1/domains/{domain}/ai/sessions?anchor={object}` lists active sessions for the signed-in owner at a currently visible anchor. Session details recheck access to each referenced source.
- `GET /api/v1/domains/{domain}/workflows/decisions` lists the signed-in reviewer's decisions that remain in the reviewer's current scope. The pending queue and digest-bound decision endpoint retain their existing contracts.
- The file form uses the existing domain import API and receives its normal receipt. It leaves validation, CSRF, admission limits and write permissions to the server.

[Browser evidence](../benchmarks/frontend-validation.md) · [Design system](../design/design-system.md)

Phase 8 adds the integrated product workspaces and evidence links. [Product integration](product-integration.md) · [Phase 8 browser evidence](../benchmarks/product-validation.md)
