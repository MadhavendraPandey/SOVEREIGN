# Architecture

**Deployment unit.** One Windows user starts a loopback Waitress process serving Flask routes, Jinja templates and local static assets. Python's sqlite3 module owns a project-local database. Ollama is an independently managed dependency reached on loopback. The native deployment requires no container engine. The optional Compose deployment runs the same application in one Linux container with a persistent SQLite volume. The requested Phase 3 adds one bounded local inference slot. The web process streams validated evidence and persists scoped run metadata. [Development and deployment](docs/architecture/development.md)

```mermaid
flowchart LR
    B[Local browser] --> W[Waitress and Flask]
    W --> S[Session and policy]
    S --> I[Fixture import]
    S --> G[Graph and search]
    S --> A[Proposal and approval]
    I --> D[(SQLite and FTS5)]
    G --> D
    A --> D
    G --> Q[Bounded inference worker]
    Q --> O[Local Ollama]
    Q --> S
```

Phase 4 adds durable workflow runs, typed tools, independent approvals and work orders. [Workflow design](docs/architecture/workflows.md) The requested Phase 3 implements local model selection, classification-aware retrieval, SSE and usage tracking. [RAG design](docs/architecture/rag.md) [Phase 1 evidence](docs/benchmarks/phase-1.md)

| Module | Responsibility and boundary |
|---|---|
| Import | Accept a versioned JSON envelope through an authenticated scoped import route. Validate all records, links, checksums and scope labels before one atomic update. Keep source revision and import receipt. |
| Catalogue and ontology | Map facilities, equipment, documents and work orders to stable typed IDs. Enforce allowed link directions and tenant-qualified foreign keys. Traverse visible incoming and outgoing links with a visited set. Preserve the stored direction in the displayed subgraph. |
| Identity and policy | Map an opaque session to a local account. Load current memberships, independent role capabilities and compartment grants. Apply the same checks to HTML, API, jobs, citations and writes. |
| Retrieval | Split text on paragraph boundaries with stable revision/ordinal IDs. Join FTS5 hits and persisted vectors to SQL-authorized document revisions and relationships. Rank within the visible corpus and merge lexical and cosine results by reciprocal rank. Recheck evidence at model dispatch and on release. |
| Inference | Build a bounded prompt from at most four cited chunks. Use the preselected model, structured response schema, a single local endpoint and a hard deadline. Validate every citation against retrieved IDs. Display insufficient evidence on invalid or missing support. |
| Orchestration | Persist typed job states. A bounded sequence retrieves evidence, makes up to one chat call, validates returned quotations and streams structured citations. The operational runner executes fixed, versioned plans and may pause for approval. |
| Actions | Expose one write capability, create maintenance work order. Requester submits a proposal. A separate authorized approver confirms exact arguments and revision. The server checks both actors again and atomically records the effect. |
| Evidence | Store mandatory audit events with domain writes. Store limited trace measurements by correlation ID with distinct retention and access rules. |
| Interface | A domain switcher, asset table, relationship list, source drawer, question form, proposal queue and audit view share a server-rendered shell. Every control is keyboard accessible. Show source revision, lifecycle status, approver and service health in context. |

**Read path.** Resolve the session, domain and scope server-side. Filter both endpoints before enumerating links or counts. Serve answers only after a fresh visibility check at model dispatch and again before presentation. Buffer answers until validation completes. Revocation hides stored answers, citations and job status when their dependencies are no longer visible. Search and browsing remain usable if Ollama is down.

**Write path.** An inference job may suggest structured arguments. The server defines the action type, actor, domain and target. A human starts the maintenance-request workflow. The workflow may stage a proposal that incorporates a validated model suggestion. Approval and execution are a single local transaction. Local graph changes have no outbound equipment or ticketing-system side effects.

**Storage and concurrency.** Use one SQLite connection per request or worker, foreign keys on each connection, WAL, a bounded busy timeout and short write transactions. Run one application instance per database. A short authorization transaction serializes the bounded loopback send with policy updates. The app releases it before waiting for model I/O. Index memberships by principal/domain, graph edges by both endpoints, and jobs by state. See the [data contracts](docs/architecture/contracts.md).

**Scale boundary.** Initial envelope is two domains, up to 10,000 chunks total, 1,000 objects per domain, graph depth two and one simultaneous generation. Indexed lexical retrieval and exact cosine scans support two small domains. Use the held-out paraphrase results to assess model and retrieval quality. Deployment to multiple hosts would require revisiting identity, transport, storage, queues and the threat model.

## Demonstration provisioning

`python -m sovereign.demo` provisions reproducible, isolated SQLite snapshots outside version control. It uses the normal typed importer, role and compartment grants, and workflow services. The generator extends both current domains with equipment stations and scoped revisioned records. Components, suppliers and departmental context are documented facts connected through these records. Reset publishes a new database pointer under the named demo directory while preserving earlier snapshots. The demonstration runner can constrain browser requests and its Python process to the loopback listener. [Synthetic data design](docs/demo/synthetic-data-design.md) · [Reproduction](docs/demo/demonstration-guide.md)

## Integrated product workspaces

Schema 005 adds version snapshots, import lineage, model availability observations and per-account notification receipts. Product views recheck existing record visibility before projecting search, reporting, provenance and notifications. The original Flask deployment and workflow write authority are preserved. [Product integration](docs/architecture/product-integration.md) · [Reports](docs/architecture/reporting.md) · [Administration](docs/architecture/administration.md)
