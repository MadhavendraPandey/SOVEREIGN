# Baseline decisions

| Decision | Adopted because | Reopen when |
|---|---|---|
| ADR-01 · One native web process and one embedded database | SQLite transactions can commit a decision, action and evidence together. Python 3.13, SQLite FTS5 and the GPU are present. The current Docker engine is offline. | A measured concurrent-write bottleneck or second deployment host appears. |
| ADR-02 · Lexical retrieval first | Fixture questions include exact asset terms and source revisions. Partitioned FTS avoids hidden-corpus ranking effects and embedding-model residency. | Authorized retrieval misses the paraphrase evaluation target after vocabulary and chunking review. Compare optional local embeddings on the same held-out cases. |
| ADR-03 · Local accounts and scoped SQL | Two domains and one write tool make the access matrix small enough to exhaustively test. | Federation, delegated administration or multi-hop grants become requirements. Reassess Keycloak and OpenFGA independently. |
| ADR-04 · Explicit state transitions | A bounded machine makes replay, revocation and approval semantics reviewable. | More than one independent action family needs branching, durable resume or scheduling. Review LangGraph using the same acceptance suite. |
| ADR-05 · Local inference through Ollama | The machine has an existing installation and a small model manifest. The platform can remain useful during service outages. | The live licence, memory, grounding or latency gates fail. Re-evaluate a compatible locally available model without replacing shared files. |
| ADR-06 · Local telemetry and server-rendered UI | Structured events, accessible tables and evidence drawers suffice for two workflows. No browser build service or external tracing backend is required. | Operator tests show graph navigation or trace analysis needs richer tooling. |
| ADR-07 · Isolated Pydantic Evals profile | Fixed, exact-match observations score permissions, model dispatch and committed effects. A separate hash-locked developer environment keeps the application deployment small. | New tools, model roles or evidence formats change the observable policy outcomes. |
| ADR-08 · Local security evidence | Schema 004 seals administrative events in the effect transaction. Separately retained heads identify truncation. Domain auditors receive daily general-classification counts. | Independent hosts, shared reporting, external anchoring or automated evidence retention become requirements. |

These decisions describe the planned baseline. The [hardware record](../benchmarks/laptop.md) and [acceptance matrix](../../ACCEPTANCE.md) define the evidence needed to validate them.
## Phase 9 delivery decisions

The Windows demo launcher uses a project-owned control directory, a lifetime file lock and cooperative shutdown. It does not use an arbitrary PID or the listener port as authority to stop a process. Native Windows demo servers use exclusive socket binding after a disposable launch check found that the default Waitress address reuse could allow two servers on the same port. Validation and licensing boundaries are recorded in the [delivery evidence](../benchmarks/delivery-validation.md) and [licensing record](../../LICENSING.md).

## Phase 10A interface refinement

Keep the native Flask and Jinja shell. The operations overview projects existing scoped catalogue, stock, approval and workflow evidence. The graph draws only visible direct edges and keeps the full authorised relationship list. Sign-in recovery reissues the existing login challenge. Shared tokens and original SVG assets standardize the browser interface and the optional Windows shortcut. [Visual evidence](../benchmarks/visual-validation.md)

## Public homepage media and technical content

Keep the marketing homepage as a static editorial experience. Put the interactive architecture, object map and full workflow on the Platform page. Use short CSS and SVG sequences and make application video playback user-controlled. Build Pages with only the media named in the reviewed manifest. [Public site architecture](../architecture/public-site.md#marketing-homepage-reconstruction) · [Media inventory](../../site/media/SHA256SUMS)
