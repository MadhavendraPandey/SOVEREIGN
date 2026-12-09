# Interview preparation

Describe the project as AI-assisted engineering and name the files or demonstrations you can personally explain. Before interviewing, reproduce the flow and verify an allowed and a denied case.

| Question | Project-specific answer and follow-up |
|---|---|
| What problem does it solve? | It connects the asset, authorized service evidence, an AI suggestion and a separately approved decision. Show the resulting work-order receipt and name the operational boundary. |
| How is it different from a chatbot? | The assistant is one part of a system with persisted ontology, bounded workflow states, effective tool permissions and transactional actions. The model supplies proposals and citations. Authority comes from the application and people. |
| Why model a graph? | Stable typed links connect equipment, facilities, describing documents and work orders. Policy-filtered traversal and repository joins make those relationships navigable without a separate graph database. |
| How does RAG work here? | Rank only current eligible chunks with lexical retrieval and optional embeddings. Bound the prompt, dispatch through pinned Ollama and validate the output shape and cited references. Recheck the retained evidence at display time. Explain that an in-set citation can still support a misleading answer. |
| How are document permissions enforced? | Resolve the active human session, check domain and role, then intersect the object, source and edge compartments and document allowlist. Use the same scope rules for search and direct requests. Revocation can also hide stored evidence. |
| What limits an agent? | It receives a server-selected definition and typed tools. Effective authority intersects the agent allowlist with the user's policy. Documents and outputs are untrusted data. MCP exposes the restricted read-only surface. |
| What makes approval independent? | A separate human with decision authority reviews the exact digest. The service rechecks both identities, expiry, target and evidence versions before committing. A stale or self-approved proposal is denied. |
| What happens if a write fails? | The decision, order, link and audit append share a SQLite transaction. Constraints and transactional rechecks handle retries and competing decisions. Point to rollback and replay tests. |
| What can audit prove? | Scoped chains bind canonical records through previous hashes. A saved independent head helps detect edited or truncated history. A host administrator who controls both copies remains trusted. |
| Why Flask and SQLite? | They provide a small single-host deployment, transparent request/service ownership and ACID writes with FTS5. Multi-host durability, centralized identity and operational failover need a different deployment review. |
| How does offline operation work? | Install from an eight-wheel hash-locked Windows wheelhouse. Use already provisioned models through literal loopback. The host-uplink-off and full resource protocol remain outstanding. |
| What did assurance verify? | Forty-two fixed synthetic cases matched expected outcomes. They cover access and agent boundaries, malformed model results and approval integrity. Distinguish this from the open answer-quality and resource gates. |

Likely follow-ups include how to tune retrieval without compromising access control, how to run a restore drill against an independent audit checkpoint, and how a remote deployment would change trust assumptions. Possible future changes include independent evaluations, a full host-disconnected qualification and service separation if measured demand warrants it. [Architecture](../architecture/system-diagrams.md) · [Evidence](capability-evidence.md) · [Limitations](known-limitations.md)
