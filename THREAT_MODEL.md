# Threat model

Assets include source text and revisions, object relationships, membership and clearance, model-bound context, decisions, credentials, audit continuity and availability. Entry points are local browser requests, reviewed fixture import, model replies, dependency installation, backups and the operator CLI. Trust boundaries are browser → app, untrusted content → retrieval/model, app → shared Ollama, and process → local files. The policy service mediates all business operations. Local OS administrators and the model service are trusted infrastructure.

Severity below is the impact if the control fails in this prototype. Gates refer to [acceptance tests](ACCEPTANCE.md).

| Scenario and actor | Impact | Control and detection | Verification and residual exposure |
|---|---|---|---|
| Another local browser origin submits a decision using a signed-in session | High · unauthorized write | Exact Host and Origin, CSRF token, strict cookie, POST-only effects, separate approver | AC-04/09. Malware with account access remains privileged. |
| A user guesses an object, citation, trace or job in another domain | High · disclosure | Scoped composite keys and joins for lists, direct reads, counts and both link endpoints. Generic missing response. Log denial category. | AC-02/03/04/11. Fine timing differences still require measurement. |
| Restricted text affects search results or a prompt | High · indirect disclosure | Index by domain and compartment, authorize before ranking and before dispatch. Inspect boundary payload with synthetic canaries. | AC-05/12. Previously seen information cannot be recalled. |
| Access changes during generation or while a draft awaits approval | High · stale authority | Recheck at dispatch, display and decision. Bind versions and both principals. Invalidate cached dependencies. | AC-05/09. Bytes already delivered to trusted Ollama remain in that process until released. |
| Imported text steers the model toward an unauthorized action | High · integrity | Data-only importer, closed response schema, fixed tool registry and human initiation. Reject unknown fields. | AC-08/12. The model can still produce misleading prose. |
| A model invents an answer or cites unrelated evidence | Medium · decision error | Require current retrieved IDs, show excerpts, permit abstention, review expected facts and relevance. | AC-06. Citation membership alone cannot establish entailment. |
| A reviewer confirms altered arguments, or a concurrent retry creates two orders | High · integrity | Immutable digest, version check, expiry, separate identity, unique proposal key and one audited transaction. | AC-08/09/10. Two colluding authorized users can approve a poor decision. |
| Malformed fixture, large query or expensive inference exhausts memory | Medium · availability | File, token, result, traversal, concurrency and time limits. Bound retries and disk use. Surface refusal reason. | AC-01/03/07/14. Other applications compete for the same resources. |
| Revoked, guessed or stolen credentials are reused | High · impersonation | Salted password hashes, throttling, random revocable sessions, login rotation and account disable. | AC-04. Local malware can read process memory. |
| Browser executes imported text or stale responses appear after logout | High · disclosure | Escape output, restrictive CSP, private no-store, per-request checks, session invalidation. | AC-04/12/13. Screen captures are outside app control. |
| Model tag drifts, service redirects, or external dependency changes | High · supply chain or egress | Verify local model digest, literal endpoint, no redirects/proxies, package hash lock and licence inventory. | AC-06/14. Host and upstream binary provenance remain trust assumptions. |
| Audit modification, missing event, clock change or restored old backup conceals a write | High · repudiation | Atomic audit, monotonic sequence, hash chain, checkpoint outside active DB, integrity and restore drill. | AC-09/10. An OS administrator controlling all copies can forge history. |
| Private material escapes via logs, backups or error pages | High · disclosure | Field allowlist, retention, ACL checks, no debug output, scoped auditor view, checkpointed exports. | AC-10/11/12. Backups inherit host-level risk. |
| Process crash, full disk or shared service outage interrupts a workflow | Medium · availability | Atomic writes, offline browse, interrupted-job terminal state, bounded timeouts and verified restore. | AC-06/07/09/10. A lone laptop remains a single failure domain. |

Reassess threats when adding a connector, new action, remote user, new model endpoint, semantic index or operating-system identity boundary. Record affected assets, control owner, new regression case and residual risk before enabling the change.

## Phase 5 review · 9 December 2026

The review included browser templates and scripts, cookie and CSRF issuance, HTTP routes, MCP, CLI administration and imports, scoped catalogue and retrieval SQL, model dispatch and output validation, workflow definitions and tool execution, approval and recovery transactions, migrations, audit and packaging. Two additional boundaries are the domain auditor receiving general-classification signal counts and the isolated evaluation environment receiving only synthetic records.

| Threat or failure | Enforced control | Residual exposure |
|---|---|---|
| Browser session spawns repeated expensive operations across interfaces | Shared persistent account budget across AI, workflow, MCP and import mutations, plus existing concurrency and object limits | Multiple accounts and ordinary HTTP reads still consume host capacity. |
| Hidden import reference is distinguishable by its failure response | Scoped references to absent, disallowed compartment and document-ACL objects return the same invalid-reference response | Timing and namespace collisions when creating new IDs remain outside this comparison. |
| A tool failure appears successful to transport monitoring | Record server-defined MCP denials and AI stream failures at the protocol boundary. Effective tool authority is the intersection of operator and static agent policy. | Aggregates show policy signals. Human investigation still needs the operator log. |
| A service identity or model claims reviewer authority | Client inputs cannot assign tool authority. Tool outcomes carry an agent identity. Decisions require an active, independently authorized human session. | An approved but semantically poor action remains possible. |
| An older backup removes administrative events | Verify each hash and compare the chain against a separately saved sequence and digest. Workflow audit also binds staged proposal digests. | Legacy records acquire their first integrity baseline at migration. The holder of the DB and every checkpoint can rewrite them. |
| Developer tools or model copies change | Hash-lock separate wheel sets, inspect notices, compare installed runtime files and hash model manifests and blobs offline. | These checks depend on trusted locks, registry, interpreter and host. Integrity alone cannot establish model quality. |

The application regression suite and case-by-case outcomes are recorded in the [Phase 5 findings](docs/security/phase-5.md).
