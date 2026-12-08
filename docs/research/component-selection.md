# Component selection

| Capability | Decision | Alternative and decision trigger |
|---|---|---|
| Ingest and integrate | Use Python json, hashlib and sqlite3. Write the small versioned fixture adapter and lineage rules. | Onyx's connector stack becomes attractive if several real source systems enter scope. |
| Object and graph storage | Use SQLite foreign keys, indexed edges, bounded traversal and WAL transactions. | Revisit a server database if measured write contention or multi-host use appears. |
| Search and grounding | Use SQLite FTS5 partitioned by security scope. Preserve revision-specific citations. | Compare pgvector only after paraphrase misses justify embeddings and PostgreSQL overhead. |
| Local generation | Integrate Ollama's existing HTTP API with Python's standard HTTP client. No bundled model. | Benchmark the existing 3B manifest first after licence confirmation and resource admission. |
| Identity and access | Use Werkzeug password hashing and verification, secrets-generated session tokens and SQLite grants. Implement the small policy matrix once. | Keycloak for federation, OpenFGA for richer relationship-based grants, OPA for shared policies across services. |
| Workflow | Implement one finite state machine with transactional approval, deduplication and scope rechecks. | LangGraph if graph branching and durable orchestration grow beyond the baseline. |
| Tool interface | One typed in-process action registered in code. | agentgateway when there are multiple networked tool providers with distinct credentials. |
| Security evaluation | Use unittest plus synthetic evidence and response fixtures. Guard failures must be attributable to policy, retrieval, output validation or model quality. | Evaluate promptfoo as an offline, separately pinned developer tool when the regression matrix grows. PyRIT is research context. |
| Audit and observability | Use SQLite for required events and bounded metrics. Project-scoped views link spans and decisions. | Langfuse if multi-user comparison and trace analysis justify its backing services. |
| Professional UI | Use Flask, Jinja, semantic HTML, local CSS and Waitress. Begin with a keyboard-navigable relationship list. | xyflow if visual traversal provides a measured usability benefit. |

The reuse boundary is the installed runtime or a published library. No upstream source has been transplanted. The custom work is domain-specific mapping, policy composition, citation validation and workflow integrity. [Repository inspections](open-source-analysis.md) · [Decision record](../decisions/baseline.md)
