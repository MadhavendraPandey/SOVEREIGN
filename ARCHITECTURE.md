# Architecture

**Deployment unit.** One Windows user starts a loopback Waitress process serving Flask routes, Jinja templates and local static assets. Python's sqlite3 module owns a project-local database. Ollama is an independently managed dependency reached on loopback. The native deployment requires no container engine. The optional Compose deployment runs the same application in one Linux container with a persistent SQLite volume. The Phase 2 design adds a bounded inference worker inside the web process. [Development and deployment](docs/architecture/development.md)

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

The diagram includes planned inference and workflow modules. Phase 1 implements import, catalogue, identity and policy, scoped browsing, current source revisions, and foundation telemetry. [Phase 1 evidence](docs/benchmarks/phase-1.md)

| Module | Responsibility and boundary |
|---|---|
| Import | Accept a versioned JSON envelope through an authenticated scoped import route. Validate all records, links, checksums and scope labels before one atomic update. Keep source revision and import receipt. |
| Catalogue and ontology | Map facilities, equipment, documents and work orders to stable typed IDs. Enforce allowed link directions and tenant-qualified foreign keys. Traverse visible incoming and outgoing links with a visited set. Preserve the stored direction in the displayed subgraph. |
| Identity and policy | Map an opaque session to a local account. Load current memberships, independent role capabilities and compartment grants. Apply the same checks to HTML, API, jobs, citations and writes. |
| Retrieval | Split text on paragraph boundaries with stable revision/ordinal IDs. Query FTS5 partitions for allowed domain and compartment pairs. Rank within each authorized partition, merge by reciprocal rank with stable ID ties, then recheck each associated object and revision. |
| Inference | Build a bounded prompt from at most four cited chunks. Use the preselected model, structured response schema, a single local endpoint and a hard deadline. Validate every citation against retrieved IDs. Display insufficient evidence on invalid or missing support. |
| Orchestration | Persist typed job states. A deterministic sequence retrieves evidence, asks for an answer or draft, validates it and optionally saves a proposal. One inference call per attempt. Tool choice and effects are enforced by the application. |
| Actions | Expose one write capability, create maintenance work order. Requester submits a proposal. A separate authorized approver confirms exact arguments and revision. The server checks both actors again and atomically records the effect. |
| Evidence | Store mandatory audit events with domain writes. Store limited trace measurements by correlation ID with distinct retention and access rules. |
| Interface | A domain switcher, asset table, relationship list, source drawer, question form, proposal queue and audit view share a server-rendered shell. Every control is keyboard accessible. Show source revision, lifecycle status, approver and service health in context. |

**Read path.** Resolve the session, domain and scope server-side. Filter both endpoints before enumerating links or counts. Serve answers only after a fresh visibility check at model dispatch and again before presentation. Buffer answers until validation completes. Revocation hides stored answers, citations and job status when their dependencies are no longer visible. Search and browsing remain usable if Ollama is down.

**Write path.** An inference job may suggest structured arguments. The server defines the action type, actor, domain and target. Only a human request creates a pending proposal. Approval and execution are a single local transaction. Local graph changes have no outbound equipment or ticketing-system side effects.

**Storage and concurrency.** Use one SQLite connection per request or worker, foreign keys on each connection, WAL, a bounded busy timeout and short write transactions. Run one application instance per database. Never hold a transaction across model I/O. Index memberships by principal/domain, graph edges by both endpoints, and jobs by state. See the [data contracts](docs/architecture/contracts.md).

**Scale boundary.** Initial envelope is two domains, up to 10,000 chunks total, 1,000 objects per domain, graph depth two and one simultaneous generation. Indexed lexical retrieval gives deterministic, inspectable evidence for maintenance terms and asset identifiers. Benchmark paraphrases before adding embeddings. Deployment to multiple hosts would require revisiting identity, transport, storage, queues and the threat model.
