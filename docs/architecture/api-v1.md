# Local HTTP API

The default origin is `http://127.0.0.1:8765`. The server matches the Host header against the configured literal origin. Pass the same Origin on browser mutations. Keep a separate cookie jar for each account.

| Method and path | Authentication | Successful response |
|---|---|---|
| GET `/healthz` | Public | 200 with `{"status":"alive"}` |
| GET `/readyz` | Public | 200 with `{"status":"ready"}` after the configured SQLite database and schema are available |
| GET `/api/v1/auth/csrf` | Public | 200 with a short-lived `csrf` token and its pre-authentication cookie |
| POST `/api/v1/auth/login` | Pre-authentication cookie and token | 200 with `account` and an opaque session cookie. Send JSON `username` and `password`. |
| GET `/api/v1/auth/session` | Session cookie | 200 with `account`, browsable `domains` and a session-scoped `csrf` token |
| POST `/api/v1/auth/logout` | Session cookie and CSRF token | 204 and session invalidation |
| GET `/api/v1/domains/{domain}/assets` | Browse capability | 200 with `items`, `total`, `limit` and `offset`. Optional `id` is an exact match. Default limit 20, maximum 100. |
| GET `/api/v1/domains/{domain}/objects/{id}` | Browse capability and compartment | 200 with `root`, `nodes`, `edges` and current source metadata. Optional `depth` is 0–2, default 2. |
| GET `/api/v1/domains/{domain}/sources/{id}/{revision}` | Browse capability and scope across source, endpoints and edge | 200 with `id`, `revision`, `title`, `text`, `digest`, `document_id` and `asset_id` |
| POST `/api/v1/domains/{domain}/imports` | Importer capability, relevant grants, session and CSRF token | 201 with `digest` and `replayed:false`. Exact replay returns 200 and `replayed:true`. |
| GET `/api/v1/domains/{domain}/security/events` | Auditor role, current domain membership and general grant | 200 with `domain` and daily `items` containing `day`, `category` and `total`. Unauthorized requests receive the generic 404. |

Login accepts exactly the declared fields and an 8 KiB body. Authenticated import, AI mutations, workflow mutations and MCP posts share 240 admissions per account per 60-second window across sessions. Excess requests return 429. Existing login limits apply before password hashing. MCP tool denials and invalid AI stream outcomes also generate security signals when their transport status is 200.

Send the signed token in `X-CSRF-Token` on POST. Login challenges expire in 10 minutes. Session CSRF tokens expire in 30 minutes. Private responses carry `Cache-Control: no-store`. IDs in paths are case-sensitive. Logs and responses share an `X-Request-ID` header for correlation.

### Import

Send a UTF-8 JSON object with `schema_version:1`, `synthetic:true`, `domain` and the required arrays `objects`, `edges` and `sources`. Only the data projection of the [reviewed fixture](../research/fixtures/industrial.json) is valid. The full fixture includes bootstrap-only metadata and will be rejected by this API. An edge uses `from`, `type`, `to` and optionally `compartment`. A source requires an existing or same-batch `describes` edge between its document and equipment. Access requires the visibility of both endpoints. Phase 1 permits maintenance records for the two reviewed domains. Object type and compartment, edge compartment and source association are immutable in this phase.

Each request may contain at most 1,000 records and 2 MiB. An established domain caps at 1,000 objects, 5,000 edges and 10,000 stored source revisions. Receipt hashes represent the canonical batch, including array ordering. Revision hashes represent the canonical source record. Replays validate access against the current scope and produce no new receipt or state change.

### Errors

API error responses contain `{"error":{"code":"...","message":"..."}}`. A missing session returns 401. CSRF or cross-origin denial returns 403. Hidden records, absent IDs, superseded revisions and unsupported domain capabilities share the same 404 response. Expect 400 for invalid parameters or schema, 409 for conflicts, 413 for size limits, 415 for incorrect import media type and 429 for throttled sign-in. A storage failure or an unavailable readiness check returns 503. Readiness reports only the service state.


## Sovereign AI

The following routes share the Phase 1 session and CSRF controls. POST and DELETE requests require the signed session token in the CSRF header. The routes below use the prefix `/api/v1/domains/{domain}/ai` except for the model list.

| Method and path | Input and result |
|---|---|
| GET `/api/v1/ai/models` | Configured model aliases, roles, context sizes and defaults. This describes the registry. Live model identity is checked before calls. |
| POST `/index` | Optional `anchor` ontology ID and `limit` from 1 to 8. Returns `indexed` for the number of current permitted chunks saved in the model's vector namespace. |
| POST `/search` | `query` up to 512 characters, optional ontology `anchor`, and mode `keyword`, `semantic` or `hybrid`. Returns actual mode and up to four authorized items with text, provenance and ranking methods. Semantic requires visible vectors. |
| POST `/sessions` | Optional `anchor` and chat model alias `model`. Returns 201 with session ID, alias, anchor and expiry. |
| GET `/sessions/{sid}` | Owner's session and up to 100 eligible attempts with usage, outcome and verified citations. |
| DELETE `/sessions/{sid}` | Closes the session and clears its saved citation payloads. Returns 204. |
| POST `/sessions/{sid}/ask` | `question` up to 512 characters. Returns `text/event-stream`. |

An ask stream emits `status` for retrieval and generation, then each authorized `citation` and a terminal `done` or `error`. Each citation includes source and document IDs, exact revision, revision digest, chunk ordinal and chunk range, quote and exact quote offsets. The terminal event includes the request ID. `done` reports `answered` or `abstained`. Unknown evidence references, fabricated quotes and malformed output become abstentions. An unavailable model, timeout, authorization change or busy inference slot produces an error after streaming begins. The HTTP status may already be 200 when a stream emits an error. Read and act on the terminal event.

AI sessions are private to their owners and expire after 24 hours. Source links use the existing current-revision authorization rules. See [deployment and authorization](rag.md).


## Operational workflows

Routes use `/api/v1/domains/{domain}/workflows`. State-changing requests require the standard signed session CSRF header.

| Method and route | Contract |
|---|---|
| GET `/definitions` | Authorized definitions, model-independent step IDs, deadlines and approval requirements |
| GET `/runs` | Up to 30 visible runs owned by the operator |
| POST `/runs` | `definition`, `input.asset`; maintenance request also accepts `input.draft` (`template` or `local_ai`) and optional configured chat alias `input.model` for a local-model draft. Returns 201. |
| GET `/runs/{rid}` | Scoped state, attempts, outputs, durations, proposal reference and verified chain |
| POST `/runs/{rid}/advance` | Empty body. Claims and advances one authorized tool attempt. |
| POST `/runs/{rid}/cancel` | Empty body. Cancels an in-progress run or unexecuted proposal. |
| POST `/runs/{rid}/recover` | Empty body. Reopens an eligible interrupted or retryable attempt within its attempt limit. |
| GET `/proposals` and `/proposals/{pid}` | Scoped reviewer queue and exact proposal. An owner can read their proposal. |
| POST `/proposals/{pid}/decision` | A separate approver sends the reviewed `digest` and `choice` (`approve` or `reject`). Returns one durable receipt. |

A stale authorized proposal returns 409 and expires with 410 when a decision reaches its expiry boundary. An unavailable or out-of-scope object returns 404. An incompatible run state returns 409 and tool timeouts return 504. Replaying the committed decision as the same authorized approver returns the same result. The [workflow guide](workflows.md) documents the local MCP endpoint and recovery policy.
