# Requirements baseline

SOVEREIGN is a single-laptop portfolio demonstration for invented industrial and administrative maintenance cases. Its system boundary ends at the local work-order record. Every model call uses an existing, licensed local model. No paid API, additional hardware or external telemetry is required.

| ID | Capability | Required behaviour |
|---|---|---|
| R-01 | Data ingestion | Ingest reviewed synthetic JSON into versioned sources, objects and edges with checksums and atomic receipts. |
| R-02 | Organisational ontology | Enforce typed facilities, equipment, documents and work orders with domain-qualified identifiers and versions. |
| R-03 | Knowledge graph | Expose a security-filtered graph with bounded traversal and a navigable relationship list. |
| R-04 | Identity and access | Provide individual sessions, revocable memberships, compartment and role checks with deny-by-default behavior. |
| R-05 | Permission-aware retrieval | Retrieve at most four relevant current citations. Enforce authorization before text reaches the model and before return. |
| R-06 | Local inference and grounding | Answer from authorized evidence through a fixed local Ollama model or give an explicit abstention or service status. |
| R-07 | Bounded agent orchestration | Execute one retrieve/generate/validate sequence with a persisted status and a deadline. |
| R-08 | Authorized tools | Expose one typed create-work-order action with server-assigned actor and scope. |
| R-09 | Human approval and workflows | Require a second authorized human to confirm immutable proposal arguments before a local work order exists. |
| R-10 | Audit logging | Keep attributable, scoped and integrity-checkable evidence for state changes and access decisions. |
| R-11 | AI observability | Capture retrieval and model timing, model identity, token counts when available, and failure categories without recording raw content. |
| R-12 | Defensive evaluation | Score fixed synthetic cases for retrieval, identity isolation, object and tool access, document instructions, disclosure and independent approval. Retain case-level expected and observed outcomes. Track separate live-model quality evidence. |
| R-13 | Operator interface and demonstrations | Deliver an accessible, independently designed UI for both synthetic workflows with visible evidence and action status. Provide shared light and dark presentation on the public site and native workspace, with keyboard switching, a persisted preference and reduced-motion support. |
| R-14 | Offline operation and laptop limits | Install from a pinned wheelhouse and run without cloud services, Docker or access to personal files. |
| R-15 | Product navigation | Open an authorized workspace directly on sign-in. Switch among authorized organisations and search their permitted catalogue, evidence, workflow and audit records from the header. |
| R-16 | Reporting and lineage | Generate deterministic scoped reports with identity and timestamp, and connect current records to revisions, import receipts, decisions and audit evidence. |
| R-17 | Workspace operations | Inspect agent permissions, local model status and effective access. Retain notification read state while rechecking the underlying event scope. |
| R-18 | Public product experience | Serve an independent, accessible GitHub Pages presentation with an inspectable synthetic ontology, guided governance workflow, scenario discovery, capability pages and searchable technical documentation. Keep live inference, permissions and write effects in the native application. |

Fixtures are the only input during the demonstration. Use schema-versioned data, deterministic IDs and separate visibility compartments. Installation must use the [Windows lock](docs/architecture/windows-cp313.lock). Changes to installed hardware, OS security controls, unrelated personal services and model files are outside project scope.

The [acceptance matrix](ACCEPTANCE.md) supplies the test oracle for each requirement. The [roadmap](ROADMAP.md) orders dependencies so access control and provenance exist before model or action integration.
