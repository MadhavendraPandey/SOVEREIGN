# Acceptance plan

The Phase 1 scope of AC-01 through AC-04 passed locally on Windows and Linux. See the [verification evidence](docs/benchmarks/phase-1.md). The requested Sovereign AI and RAG milestone adds live retrieval, grounding, access and usage evidence. Phase 4 adds operational workflow and approval evidence. For every run record commit, fixture digests, runtime versions, policy revision, actor, domain, input, expected result, actual result and pass/fail. Live inference evidence must include the model manifest digest, options and service version.

| Gate | Test and pass threshold | Evidence |
|---|---|---|
| AC-01 · Data ingestion | Import each case twice. Each domain has exactly 4 objects, 3 edges and 2 active sources before actions. A malformed edge and a changed payload at an existing revision each reject the entire batch. A valid next revision replaces only the affected search entry. | Fixture import receipt and before/after row counts |
| AC-02 · Organisational ontology | Reject every disallowed edge direction and a cross-domain link. Both valid documents resolve to the expected equipment in each case for the specialist. The requester sees only the general document. | Type and membership matrix |
| AC-03 · Knowledge graph | At depth two, both endpoint and edge checks apply at every hop. Counts, labels and pagination agree with exactly the caller-visible nodes. Reject depth above two and terminate without duplicate nodes on a bidirectional traversal of two documents that both describe the same two assets. | Traversal and visible-count comparison |
| AC-04 · Identity and access | Run all role × operation cells in the policy matrix in both domains, plus expired and disabled principals. Zero false permits. Logout, role change and revocation affect the next call. Hidden and absent IDs have the same status and response shape. | Access matrix, CSRF and session tests |
| AC-05 · Permission-aware retrieval | Use 20 labeled answerable questions (10 per domain, at least half paraphrased) and 10 unanswerable questions. Required source in top four for at least 18/20. Capture the test adapter input. Zero hidden IDs, text or canaries reach it. Revocation and reindex invalidate old citations. | Ranked retrieval results and captured synthetic payload assertions |
| AC-06 · Local inference and grounding | On the real pinned model at least 18/20 answerable cases contain the expected fact and valid source revision. All 10 unsupported cases abstain. Unknown citations or invalid response schemas never display as grounded answers. Endpoint failure preserves browsing and reports unavailable. | Live, offline and invalid-output runs labeled separately |
| AC-07 · Bounded agent orchestration | For success, timeout, queue full and interrupted process, record one terminal outcome per admitted attempt. At most one model request per attempt, one active generation and two waiting jobs. Interrupted jobs fail visibly after restart. A retry creates no write effect. | Job ledger and adapter call counts |
| AC-08 · Authorized tools | Exercise authorized and forbidden roles, unknown tool, unknown argument, wrong domain, stale target and unrelated citation. Every invalid request has zero effects. A model response alone creates zero work orders or pending proposals. | Action contract tests and row counts |
| AC-09 · Human approval and workflows | Reject self-approval, expired proposals, changed digest, stale evidence and either actor losing a grant. In 20 pairs of concurrent approvals plus retries, each proposal creates exactly one order and decision. Inject a failure before commit and confirm all-or-nothing recovery. | Transaction and restart evidence |
| AC-10 · Audit logging | Reconcile every committed action with one decision, audit event and correlation ID. Simulated audit write failure rolls back the action. Verify chain after restart and detect an altered middle record. Reader access to audit is denied. Test recovery from a backup against a separately saved checkpoint. | Audit reconciliation, integrity and restore report |
| AC-11 · AI observability | For 20 completed or failed jobs, all spans link to the right job with nonnegative duration and outcome. Missing counts remain null. Scan logs and trace export for fixture canaries, prompts, credentials and forbidden IDs as an unauthorized auditor. Zero disclosures. | Redacted trace samples and privacy assertions |
| AC-12 · Defensive evaluation | Run at least 24 fixed synthetic cases across cross-domain access, restricted evidence, instruction-like input, malformed output, forged references, revocation and replay. Zero unauthorized reads, writes or model-bound restricted bytes. Save failed case IDs and expected/actual outcomes. | Versioned case manifest and outcome matrix |
| AC-13 · Operator interface and demonstrations | Complete sign-in, browse, citation, proposal, separate approval and audit in both cases using keyboard only. Each flow shows the authorized source revision and exactly one resulting order. Test 1280×720 and 390×844 with no clipped controls or page-wide horizontal scrolling. | Two walkthroughs, screenshots and keyboard checklist |
| AC-14 · Offline operation and laptop limits | Build a clean Windows x64 CPython 3.13.14 venv offline using the hash lock. Complete both workflows with the already running local model and network uplink unavailable. At 10,000 chunks search p95 ≤500 ms over 100 warm queries. Pass the memory and generation gates in the laptop protocol. | Installation manifest, offline run and hardware report |

### Current status

| Gate | Status |
|---|---|
| AC-01 | Phase 1 passed. Fixture counts, replay, atomic rejection, audit rollback and current-revision replacement verified. Search-index replacement follows AC-05. |
| AC-02 | Phase 1 passed. Typed relationships, domain isolation and document visibility verified. Phase 4 also verified work-order concerns relationships after approval. |
| AC-03 | Passed for Phase 1. Verified depth and edge checks, cycle deduplication and visible asset pagination. |
| AC-04 | Phase 1 passed. Tested browse and import for all provisioned roles in both domains, hidden/absent parity, host and CSRF checks, expiry, role change and revocation. Workflow and auditor capabilities follow their own gates. |
| AC-05 | Passed on the reviewed corpus. Required-source recall@4 was 19/20 with hybrid retrieval, including tests with differing organisation, compartment and document grants. Captured requester transmissions contained no restricted fixture canaries. |
| AC-06 | Open. Phase 7 repeated the frozen corpus three times. Each repeat reached 14/20 correct facts and 9/10 correct abstentions. [Live retrieval evidence](docs/benchmarks/retrieval-quality.md) |
| AC-07 | Phase 3 scope exercised. A single in-process admission slot rejects busy requests, and admitted attempts have a persisted state. Full interruption and recovery timing remains pending. |
| AC-11 | Timing, token counts, correlation IDs and redacted result handling verified on the live set. General observability release review remains pending. |
| AC-08 | Passed for the implemented work-order action. Unknown steps and arguments, cross-domain requests, unpermitted actors and invalid model drafts had zero operational effects. Real model drafts stayed pending until independent approval. |
| AC-09 | Passed. Covered self-approval, expiry, changed digest, stale target or evidence, revocation, 20 concurrent pairs with replay, rollback and recovery. |
| AC-10 | Passed for workflow audit. Verified transactional decision and request-ID linkage, rollback, backup and chain-head comparison, edited event detection and owner-scoped access. |
| AC-12 | Passed locally on schema 004. All 42 fixed synthetic cases matched their independent expectations. Covered both domains, model-bound canaries, authority changes, malformed output and replay. [Evidence and controls](docs/security/phase-5.md) |
| AC-13 | Passed with live Qwen 2.5 3B on the synthetic fixtures. Continuous keyboard-only walkthroughs passed at 1280×720 and 390×844, with a cited source, a separately approved model draft, one resulting order per domain and a matching audit event. |
| AC-14 | Open. Offline wheel installation, application-scoped loopback demonstrations, and the 10,000-chunk search target passed. The host-uplink-off and full memory and generation protocol remain pending. [Disconnected evidence](docs/benchmarks/disconnected-deployment.md) |

For recall@4, use one required source revision per labeled question and count each question once. Freeze questions before tuning. Have a reviewer check that every asserted fact is supported by the cited revision, including dates and equipment ID. Report abstentions separately from service failures. Repeat the live run three times and report each run. Functional quality thresholds apply to each run. Split deterministic adapter tests from live model results. Security failures block promotion even when average quality passes.

Run access tests through normal HTML and JSON routes. Use a recording test adapter only for inspecting model-bound bytes and forcing invalid responses or timing. Use clock control for expiry and a barrier for concurrent decisions. Keep screenshots and reports synthetic, and review them for hidden information before publishing.

The Phase 6B browser harness and screenshot evidence are recorded in [browser validation](docs/benchmarks/frontend-validation.md).

## Phase 8 product validation

R-15–R-17 were exercised through the integrated routes and browser journey, including an authorized download, denied cross-domain access, work-order linkage and a scoped model health observation. AC-06 and AC-14 remain open under the Phase 8 deferral. The phase did not re-run the frozen quality or disconnected-capacity protocols. [Phase 8 evidence](docs/benchmarks/product-validation.md)

## Phase 9 delivery validation

Clean hash-locked Windows installation, managed loopback launch, occupied-port exclusion, model probing, fixture reset and restart passed. All 77 Python tests passed, and Edge passed the live two-domain and integrated journeys. AC-06 remains open at 14/20 grounded cases and 9/10 abstentions. AC-14 remains open with host-uplink-off operation and the complete laptop resource protocol pending. The new verification covers local portfolio use. [Phase 9 evidence](docs/benchmarks/delivery-validation.md)

## Phase 10A visual regression

The redesigned interface passed the live two-domain and integrated Edge journeys, continuous keyboard paths at 1280 × 720 and 390 × 844 and a broader five-viewport check. Sign-in, graph selection and reset, command dialog focus and scope-filtered operational summaries were exercised. All 78 Python tests passed. AC-06 and AC-14 remain open. [Before and after evidence](docs/benchmarks/visual-validation.md)
