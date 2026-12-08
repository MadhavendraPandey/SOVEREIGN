# Phase 1 verification · 8 December 2026

The test application used the two reviewed synthetic fixtures and fresh, isolated databases. The [test suite](../../tests) covers schema migration, rollback, import replay, source revisions, scoped graph and pagination, CSRF, throttling, session rotation and expiry, membership revisions, and allowed and denied HTML and JSON routes.

| Verification | Result |
|---|---|
| Windows x64 | CPython 3.13.14, SQLite 3.50.4 with FTS5 available, Waitress 3.0.2. All eight hashed wheels installed from a local wheelhouse with `--no-index`. `pip check` passed. All 24 unit and integration tests passed. |
| Linux amd64 | Docker Engine 29.5.3 and Compose v5.1.4. The pinned image started as UID 10001 with SQLite 3.40.1 and CPython 3.13.14. All 24 tests passed inside the image with networking disabled, a read-only root and temporary test storage. |
| Real HTTP and persistence | Both native Waitress and Docker Compose answered health and readiness checks. Both fixtures were imported and replayed. Each requester could open its general source revision while restricted and other-domain requests returned 404. A source and an authenticated session remained readable after restarting the service. |
| Per-domain data | Each fixture produced 4 objects, 3 edges, 2 current sources and 1 receipt. A changed same-number revision returned 409. A later valid revision replaced its active pointer. An invalid edge and a simulated audit insert failure rolled back the import. |
| Windows runtime ACL | Verified inheritance on the isolated database directory from explicit grants to the current Windows account, SYSTEM and Administrators. |
| CI | Workflow configured with commit-pinned checkout and setup actions, matrix testing on Windows/Linux and an isolated Docker smoke job. The commands were exercised locally. No hosted CI run was triggered. |

## Browser verification

Edge rendered the real Compose deployment at 1280×720 and 390×844. Both requester personas signed in, opened an asset and activated its source link. The tab sequence exposed the skip link and sign-in controls. Both captured views fit the viewport. [Industrial desktop](industrial-desktop.png) · [Workshop mobile](workshop-mobile.png)

The browser run caught a same-origin login 403 caused by the original referrer policy. The app now sends `Referrer-Policy: same-origin`, which lets browser forms send the validated origin while suppressing referrers to other origins. The Edge check passed after the change.

## Resource samples

| Sample | Native Windows | Docker app container |
|---|---|---|
| 100 warm authenticated fixture graph reads | 3.87 ms median, 26.62 ms p95 | 2.74 ms median, 26.27 ms p95 |
| Resident memory sampled after restart | 40.6 MiB working set, 26.4 MiB private bytes | 29.4 MiB of a 192 MiB limit |
| Extra observations | Readiness in 520 ms cold and 514 ms after restart. SQLite DB 131,072 bytes after server exit. | 0.01% CPU in the idle `docker stats --no-stream` sample. Image size 46,092,511 bytes as reported by Docker. |

The HTTP sample uses 50 requests per fixture with a fresh HTTP connection for each request on the same test client. Numbers are single-run observations on a small fixture corpus. Windows memory covers the Waitress listener only. The Docker memory figure covers the app container. Browser memory, Docker Desktop and WSL overhead, peak sign-in memory, FTS scale and inference remain outside these samples.

## Run evidence

The [smoke harness](../../tests/live_smoke.py) prints timing, readiness and receipt IDs. On Windows provide a fresh subdirectory under the protected runtime path. For Docker use a disposable Compose project. See [development](../architecture/development.md).

| Fixture | Canonical import receipt |
|---|---|
| Industrial | `116a5684ab24807ce970d54bcc587cb272ecfcf82d4a1fa890e6d35edbc6d22a` |
| Workshop | `1b43423265e568c1492bc7ca06e1e37a5365e826169ab057e6d208df3fc847e1` |

Application read and ingest gates are described in [Acceptance](../../ACCEPTANCE.md). Work-order approval, model grounding and full-scale search remain pending in the [roadmap](../../ROADMAP.md).
