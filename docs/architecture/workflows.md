# Governed operational workflows

Phase 4 adds deterministic, multi-step agents to the synthetic industrial and workshop domains. The same Waitress application serves the operator console, API and a read-only MCP endpoint. SQLite migration 003 adds plans, attempts, proposals, decisions, work orders, audit events and synthetic stock records. There are no added Python dependencies.

## Run a synthetic workspace

Use the project virtual environment and [protected runtime](development.md). Stop the application before upgrading a database.

```powershell
python -m sovereign migrate
python -m sovereign seed industrial --accounts
python -m sovereign seed workshop --accounts
python -m sovereign serve
```

Seeding a workspace also loads the reviewed stock fixture. Provisioning accounts prompts for passwords. A requester runs the maintenance request. A separate approver signs in with their own credentials and reviews the pending proposal. Open **Operational workflows** in the asset catalogue or start from an equipment page. Record IDs are available in [industrial](../research/fixtures/industrial.json) and [workshop](../research/fixtures/workshop.json). [Synthetic stock](../research/fixtures/operations.json)

| Workflow | Authorized steps | Output |
|---|---|---|
| Equipment maintenance assessment | Equipment and facility context, current document excerpts, stock snapshot, assessment | Evidence references, equipment and stock readiness |
| Inventory availability analysis | Equipment and facility context, stock snapshot, count comparison | Available quantities and shortages against synthetic requirements. Unavailable authorized records are reported as no visible stock. |
| Document compliance review | Equipment and facility context, current document excerpts, synthetic checklist comparison | Evidence matches or gaps. An evidence gap carries no claim of a compliance violation. |
| Maintenance request creation | Equipment and facility context, current document excerpts, stock snapshot, plan, proposal | Immutable proposal awaiting approval. The independent approval transaction creates the only operational effect, a local work order. |
| Administrative report generation | Equipment and facility context, stock snapshot, current document excerpts, report | Structured report for the selected equipment, including stock and checklist findings |

The default request uses a maintenance template. If a permitted local model is configured, choose **Configured local model** or set `draft` to `local_ai` in the start request. The model receives up to two re-authorized excerpts and may suggest either `inspection` or `service_review`. The decoder accepts only that field and those values. A failed or unavailable draft leaves a failed attempt and produces no proposal. The operator can recover eligible timeouts or start a separate template run. [Local model setup](rag.md)

## Authority and persistence

Agents have versioned definitions, fixed step sequences, tool allowlists, required operator capabilities and classification ceilings. Only the maintenance-request agent can stage proposals. The inventory, administrative report and maintenance-request agents are limited to general information even when the operator has additional grants. Every step intersects the agent ceiling with the current user's domain and compartment grants. Document allowlists, current revisions and visible ontology relationships apply before excerpts leave retrieval and again before a model send. Read tools have no mutation capability. The result is rechecked before the service can persist it.

Viewers, requesters and approvers can run read workflows. Requesters can stage a maintenance proposal. Approvers can review proposals for which they have access to the target and its referenced data. The owner can inspect and cancel a run. The model has no access to the approval route, credentials, shell, file system or arbitrary outbound services.

Starting a run sets it to `ready`. Each advance claims one tool attempt with a lease and then releases the writer lock. The tool reads a snapshot and returns a result. The service checks the lease, permissions and input versions before committing the attempt. A cancellation fences off the worker's result even when a model response has already started. Local tools have a two-second deadline checked by SQLite's progress handler and before persistence. The planning tool has a 20-second budget for optional Ollama generation. Built-in Python tool functions are bounded and trusted. Recovery may retry an interrupted or transiently failed attempt up to three attempts at the same step. The API uses deliberate client-driven advancement, so restarting the application never performs an unattended effect.

An exact proposal digest binds the requester, domain, target, target version, evidence revisions, draft origin, pinned model digest when used and a 15-minute expiry. A separate approver submits that digest and an explicit decision. One SQLite writer transaction verifies both identities, configuration, active revisions, visibility, versions, expiry and the audit binding. It records the decision, creates one work-order object and one ontology link, updates the equipment version and appends audit evidence. A retry of the same authorized decision returns its existing receipt. A revoked actor or an out-of-scope reviewer cannot force invalidation or execution.

Workflow histories recheck current access before disclosing stored evidence. Task records contain elapsed time, attempt and outcome. Audit events link the run, actor, action and request ID in a per-run SHA-256 chain. The staged event also binds the proposal digest. An independently recorded head allows an operator to verify a backup. Administrators with full access to the active database can still replace the chain and any unprotected checkpoint.

## Local MCP

The same loopback server implements a stateless JSON Streamable HTTP endpoint at `/mcp/{domain}` for MCP version `2025-06-18`. An authenticated adapter uses the same cookie, CSRF token and origin policy as the HTTP API. It sends `Accept: application/json, text/event-stream` and the negotiated `MCP-Protocol-Version` header. The endpoint supports initialization, initialized notifications, ping, tool discovery and tool invocation. It exposes two read-only tools, `list_workflows` and `get_workflow_run` for a run the operator owns. Network access and persistent state changes are outside the MCP tool surface. [MCP transport](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports) · [MCP tool contract](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)

[HTTP interface](api-v1.md) · [Verification](../benchmarks/workflows.md)
