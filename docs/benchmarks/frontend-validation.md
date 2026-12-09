# Phase 6B frontend validation · 9 December 2026

The browser harness ran the actual Flask application behind Waitress on 127.0.0.1:18768. It used a disposable SQLite database, both repository fixture packs, distinct requester and approver identities, and separate auditor and importer identities. The test browser was Edge 158.0.4370.61 driven by Playwright Core 1.57.0.

| Check | Observed result |
|---|---|
| Responsive layout | Six core routes passed horizontal-overflow checks at 1920×1080, 1440×900, 1366×768, 768×1024 and 390×844. |
| Browser journeys | Both domains exercised sign-in, document preview, restricted visibility, query empty state, quick navigation, relationship filtering and inspection, layout, zoom, workflow execution, independent approval, receipt history, audit filtering, assurance evidence and fixture replay. The harness verified exactly one durable work order in each domain. Earlier proposals in each domain exercised rejection. |
| AI | Both domains received an exact, authorized quotation from their own fixture source. Reopening, failure handling and closing the session passed. The test-only adapter supplied deterministic output and a controlled failure. The configured Ollama listener on 127.0.0.1:11434 refused the read-only metadata connection, so live-model behavior remains pending. |
| Keyboard and errors | Continuous Tab-and-keyboard journeys passed for industrial at 1280×720 and workshop at 390×844. Each traversed sign-in, catalogue, citation, request, audit, independent approval, receipt and executed audit event. The main run recorded no page errors, unexpected console errors or unexpected failed requests. The designated denied routes returned 404. |
| Regression | The complete Python suite passed 70 tests, including denied and allowed frontend routes, a classification-aware catalogue view and owned AI session discovery. |

The first review pass checked navigation, session handling, disclosure controls and responsive behavior. It exposed CSS font blocking in the initial Phase 6 prototype and a JavaScript name collision when the Phase 6B command dialog shared page scope with existing scripts. The application now allows only same-origin fonts and isolates the shell script in a module. The second review inspected screenshots of sign-in, overview, intelligence, graph and workflows. It corrected the overflowing AI session selector and aligned the workflow and approval panels to their content.

The ten browser captures use synthetic records. The intelligence screenshot shows the test-only model alias and an exact fixture quotation. The user and run IDs in captures belong to the scratch environment.

## Reproduction

Install the browser driver in the ignored local test directory and run the harness from the repository root. It launches the already installed Edge binary and verifies the application against a new scratch database.

```powershell
npm.cmd install --prefix .runtime/phase6/browser --ignore-scripts --no-audit --no-fund playwright-core@1.57.0
$edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
.venv/Scripts/python -m tests.browser_frontend --driver .runtime/phase6/browser/node_modules/playwright-core --browser $edge --screenshots docs/screenshots
.venv/Scripts/python -m unittest discover -q
```

Playwright Core is a developer-only Apache-2.0 dependency. The installed package includes its LICENSE, NOTICE and ThirdPartyNotices files. Its npm lock recorded SHA-512 integrity `agTcKlMw/mjBWOnD6kFZttAAGHgi/Nw0CZ2o6JqWSbMlI219lAFLZZCyqByTsvVAJq5XA5H8cA6PrvBRpBWEuQ==`.

[Browser screenshots](../screenshots) · [Frontend architecture and scope](../architecture/frontend.md) · [Accessibility coverage](../design/accessibility.md)
