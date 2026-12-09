# System overview

SOVEREIGN connects synthetic maintenance records to an attributable decision on one trusted host. The operator opens a scoped record, retrieves supporting evidence, asks a question or initiates a predefined workflow, and hands an exact proposal to a separate authorized reviewer. The implemented effect is a local administrative work-order record.

| Boundary | Responsibility and implementation |
|---|---|
| Waitress, Flask and browser | Serve Jinja pages and same-origin JavaScript. Flask verifies origin, admission and session credentials, then calls scoped services. See [HTTP entry point](../../sovereign/http.py) and [frontend](frontend.md). |
| Identity, catalogue and ingestion | Validate an active account, grant role capabilities, and intersect domain, compartment and specific document grants. Typed objects, edges, revisions, and ingestion receipts live in SQLite. See [identity](../../sovereign/identity.py), [catalogue](../../sovereign/catalog.py) and [contracts](contracts.md). |
| Retrieval and local inference | Rank permission-filtered current chunks with FTS5 and optional local vector scores. Ollama receives bounded evidence. The server validates answer shape and references before displaying authorized quotations. See [RAG](rag.md). |
| Workflows and review | Persist bounded agent tasks, intersect tool capability with caller scope, publish exact proposals, and write the approved order and audit in one transaction. The read-only MCP surface uses the same policy. See [workflow design](workflows.md). |
| Integrated views | Search, lineage, reports, agent and model inspection and notifications project scoped application records. Model availability is a caller-triggered observation. See [product integration](product-integration.md). |
| Operations | Native Windows is the documented portfolio path. An optional Compose topology has a private SQLite volume and maps the app to host loopback. Model presence for Compose requires its own compatible topology. See [installation](../../INSTALLATION.md) and [deployment](development.md). |

SQLite keeps fixture state, operational writes and local evidence reproducible within one application boundary. An independent audit checkpoint helps detect edits or restore to an older state relative to the saved head. The OS operator and model service sit inside the infrastructure trust boundary. [Diagrams](system-diagrams.md) · [Threat model](../../THREAT_MODEL.md)
