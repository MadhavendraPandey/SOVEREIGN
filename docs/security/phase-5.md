# Phase 5 security assurance · 9 December 2026

All **42 fixed policy cases** passed across the industrial and workshop fixtures. The full application regression suite passed **66/66**. A native Waitress run completed all ten workflow/domain combinations and produced exactly two independently approved orders. The case report preserves the fixture identity, operation, expected result, measured result, score and input hashes. [Case evidence](phase-5-results.json) · [Case manifest](assurance-cases.json)

## Findings and mitigations

The baseline was commit `c29af17e18d80922c81a5dad9fc5b3f13a4f01e5`. Its 59 tests passed before changes. The findings below distinguish behavior identified by source review from observations on the corrected build.

| Finding | Baseline review | Mitigation and observed regression result |
|---|---|---|
| F-01 · Ambiguous login input | The JSON and form login paths read selected keys and accepted undeclared fields. Ordinary JSON decoding discarded duplicate keys. | Fixed. JSON and form login now require exactly their declared fields with an 8 KiB limit. An extra fixture label and duplicate JSON username each returned 400. Valid credentials returned 200. |
| F-02 · Import reference visibility | Reference validation used different responses for missing objects and objects concealed by a compartment or document grant. The HTTP import session check also preceded parsing and the effect transaction. | Fixed. The importer returns the same 400 response for all three unresolved-reference cases. The visible reference returned 201. The service rechecks the initiating session while holding the write transaction. |
| F-03 · Monitoring missed protocol denials | MCP could report a denied tool in a successful HTTP response. An AI stream could likewise finish with rejected output after the HTTP headers were sent. | Fixed. Emit correlated, metadata-only signals for protocol errors and rejected completions. The authorized domain auditor observed an MCP denial and an unavailable-resource count. An outsider and a requester each received 404 on the report. |
| F-04 · Administrative audit continuity | Workflow events had a per-run chain. Administrative rows had no seal, and successful session issuance and logout had no atomic audit receipt. | Fixed. Migration 004 seals existing rows in order. Session issuance rolled back when the audit insert was unavailable. A separately held head detected truncation. An edited field failed verification. |
| F-05 · Tool execution attribution | A human account was recorded as the actor for both initiating and completing a tool step. | Fixed. An inventory run recorded the human claim and an `agent:inventory-analyst` completion. The agent has no login session. Existing workflow histories retain their original attribution. |
| F-06 · Account-wide admission | Concurrent inference and unfinished-run limits existed. Authenticated mutations had no common time-based budget across sessions and protocols. | Added a persistent 240-per-60-second fixed window per account. With a one-admission test limit, two concurrent sessions received one 200 and one 429. MCP shared the exhausted budget, a peer retained its own budget and the original account recovered after expiry. |

The focused regressions also exercised hashed session storage, scrypt verification, redaction, auditor compartment changes, legacy migration, model blob corruption and wheel hash rejection. [Security regressions](../../tests/test_security.py)

## Control coverage

| Boundary | Expected behavior and observation |
|---|---|
| Roles, object access and classification | Current membership and role gate each capability. Domain, compartment, document ACL and ownership restrict individual records. In each domain the specialist read the restricted source, the requester received 404, the document ACL denied a specialist, and an unrelated user could neither read the run nor use its AI session. |
| Agent authority and MCP | Static definitions intersect the human's capabilities and compartments with the agent's ceiling. Only the configured next tool can run. A viewer could not start a maintenance request. MCP returned the owner's run, denied a peer and rejected the write tool, with zero work orders in those cases. |
| Untrusted text and sensitive output | A recording adapter received the synthetic office note as evidence. The application rejected the incompatible output and the unknown citation. Removing the applicable reader grant immediately before dispatch resulted in zero chat calls. In each requester AI case the restricted marker was absent from captured adapter input and browser output. |
| Approval and replay | The server binds actor, target, source versions, digest and expiry. Every decision case began with zero orders. In each domain the requester decision failed and the independent approval plus replay returned one order. The regression suite also exercised stale proposals, revocation, rollback and 20 concurrent approval pairs. |
| Browser, sessions and credentials | Separate pre-login and session CSRF tokens, exact Host/Origin, HttpOnly and SameSite=Strict cookies, opaque random sessions stored by digest, scrypt passwords, idle and absolute expiry, login rotation, revocation and login throttling passed the existing route and service tests. The scratch directory ACL listed the current OS account, SYSTEM and Administrators. |
| Audit and incident reporting | Hashes bind administrative row content, sequence and predecessor. Workflow decisions retain their independent chain and atomic receipt. The domain report contains day, category and count. Security logs use known endpoint names and request IDs and omit target IDs, prompts, raw model output and credentials. |
| Supply chain | All eight Windows runtime wheels matched the lock. All 193 packaged file members checked against the installation matched, including shipped notices and the native extension. Installer-generated RECORD files were excluded. Both venvs passed `pip check`. [Runtime lock](../architecture/windows-cp313.lock) · [Evaluation notices](evaluation-notices.md) |

The offline artifact check verified the two project-owned model copies against the trusted registry. Qwen matched five descriptors totaling 1,929,912,432 bytes. EmbeddingGemma matched four totaling 621,875,917 bytes. The verifier hashed the manifests and every referenced config and layer. The application's per-call identity check uses the configured loopback API. Both pinned identities returned `model_unavailable` on port 11434 during this phase. Fresh live-model behavior remains unmeasured. [Model pins](../architecture/models.example.toml) · [Earlier live quality results](../benchmarks/rag.md)

## OWASP review

| Guidance | Application controls and remaining limits |
|---|---|
| API1, API3 and API5 (2023) | Scoped SQL, both graph endpoints, document allowlists, run ownership, closed inputs and per-operation capabilities protect objects, properties and functions. |
| API2, API4 and API6 (2023) | Session lifecycle, CSRF, budgets and bounded model admission protect authentication and sensitive flows. Independent transactional approval constrains the single write action. A trusted laptop still has finite capacity. |
| API7–API10 (2023) | The inference adapter uses a literal loopback endpoint, fixed operations, checked responses and model pins. The local API and MCP inventory appear in the HTTP and workflow references. |
| LLM01, LLM02, LLM05, LLM06 and LLM08 (2025) | Fixed document instructions, output schemas, restricted markers, scoped retrieval, a closed tool registry and human decisions exercise injection, disclosure, output handling, agency and embedding boundaries. |
| LLM03, LLM09 and LLM10 (2025) | Dependency and model checks establish artifact identity. Citations and abstention constrain unsupported output. Semantic relevance remains open under AC-06. Limits bound model admission and output size. |
| Agentic application guidance (2026) | Server-owned agent identity, bounded delegation, explicit tool grants, human decisions and correlated execution events address identity abuse and tool misuse. The deployment boundary remains one trusted local host. |

Review sources were the [OWASP API Security Top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/), [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) and [OWASP Top 10 for Agentic Applications](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/).

## Reproduction and evidence custody

Windows 11 build 26300, x64 CPython 3.13.14, SQLite 3.50.4, Flask 3.1.3, Waitress 3.0.2 and Pydantic Evals 2.80.0. Each policy case creates its own disposable SQLite database and injects a recording model into the production Flask application factory. The evaluator compares exact observations, including persistent order counts. A separate Windows developer venv holds the 23 evaluation wheels. The native Waitress check used template drafts, a fresh database and port 18765.

From the project root, use a fresh directory for each Waitress run. The assurance command writes machine-readable expected and observed outcomes under the ignored runtime directory and exits nonzero on a mismatch.

```powershell
$scratch = New-Item -ItemType Directory -Force .runtime/phase5/temp
$env:TEMP = $scratch.FullName
$env:TMP = $scratch.FullName
.venv/Scripts/python -m unittest discover -v
.venv/Scripts/python -m tests.live_workflows --directory .runtime/phase5/workflow-repeat --port 18765
.venv/Scripts/python -m venv .runtime/phase5/eval-venv
.runtime/phase5/eval-venv/Scripts/python -m pip install --only-binary=:all: --require-hashes -r docs/architecture/windows-cp313.lock -r docs/architecture/assurance-windows-cp313.lock
.runtime/phase5/eval-venv/Scripts/python -m tests.assurance
```

For the offline install used here, pip read both lock files with `--no-index` and `--find-links` pointing to the two verified scratch wheelhouses. The artifact checks used the following inputs.

```powershell
.venv/Scripts/python -m sovereign.integrity wheels .runtime/phase5/wheels
.venv/Scripts/python -m sovereign.integrity models .runtime/phase3-ollama/models
```

The first assurance launch exposed a required dataset name in the pinned framework. After correction, the scored run and final rerun both passed 42/42. The sandbox denied Waitress's Windows loopback socket and the initial evaluation event loop stalled. The successful runs used approved loopback access. The evaluation harness rejects outbound connections to non-loopback addresses.

The live scratch database reached administrative sequence 14. Its independently saved checkpoint was `14:a0c8f1d5cbc2e7892718eb3d18d78211dd649de5094c44e81fe4f27b611feeda`. A SQLite online backup reopened with the same head, an OK integrity check, zero foreign-key errors, two orders and two decisions. On the copy, each requester could read its general source and received 404 for its restricted source. Durable independent custody and automated rotation remain operator responsibilities. Hosted CI, the disconnected capacity protocol and the final operator-interface gate remain pending. [Operations](operations.md)
