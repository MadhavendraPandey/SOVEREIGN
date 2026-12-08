# Phase 1 HTTP API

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

Send the signed token in `X-CSRF-Token` on POST. Login challenges expire in 10 minutes. Session CSRF tokens expire in 30 minutes. Private responses carry `Cache-Control: no-store`. IDs in paths are case-sensitive. Logs and responses share an `X-Request-ID` header for correlation.

### Import

Send a UTF-8 JSON object with `schema_version:1`, `synthetic:true`, `domain` and the required arrays `objects`, `edges` and `sources`. Only the data projection of the [reviewed fixture](../research/fixtures/industrial.json) is valid. The full fixture includes bootstrap-only metadata and will be rejected by this API. An edge uses `from`, `type`, `to` and optionally `compartment`. A source requires an existing or same-batch `describes` edge between its document and equipment. Access requires the visibility of both endpoints. Phase 1 permits maintenance records for the two reviewed domains. Object type and compartment, edge compartment and source association are immutable in this phase.

Each request may contain at most 1,000 records and 2 MiB. An established domain caps at 1,000 objects, 5,000 edges and 10,000 stored source revisions. Receipt hashes represent the canonical batch, including array ordering. Revision hashes represent the canonical source record. Replays validate access against the current scope and produce no new receipt or state change.

### Errors

API error responses contain `{"error":{"code":"...","message":"..."}}`. A missing session returns 401. CSRF or cross-origin denial returns 403. Hidden records, absent IDs, superseded revisions and unsupported domain capabilities share the same 404 response. Expect 400 for invalid parameters or schema, 409 for conflicts, 413 for size limits, 415 for incorrect import media type and 429 for throttled sign-in. A storage failure or an unavailable readiness check returns 503. Readiness reports only the service state.
