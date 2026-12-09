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

## Phase 6C live Ollama

The prior failure was TCP connection refusal at the configured Windows endpoint, `127.0.0.1:11434`. The PersonalAI configuration specified the same address and its historical log recorded a successful Ollama 0.34.1 bind there. At inspection there was no Ollama process and no listener on that port. The installed `qwen2.5:3b` manifest in PersonalAI and its already provisioned project-local copy both matched the registry pin. The reason the owner's service had stopped remains unknown.

Phase 6C used the installed Ollama 0.34.1 executable and the previously verified project model store. A separately launched, cloud-disabled listener bound only to `127.0.0.1:11436`. The native Waitress harness selected that endpoint and the reviewed registry through process environment variables. Startup performed no service management. No model downloads or shared service configuration changes were needed. The tags API reported Qwen 2.5 3B with `Q4_K_M` quantization and the expected manifest SHA-256. The chat registry used a 2,048-token context and a 224-token output limit. [Launch configuration](../architecture/rag.md#verified-project-local-listener)

Edge 158.0.4370.61 ran the normal production inference client with diagnostic instrumentation. The browser performed two grounded queries per domain. It retrieved the correct dates from `IND-S1` revision 1 and `WK-S1` revision 1, reopened persisted sessions and followed the cited document links. The requesters could not view the restricted records, and their model-bound payloads contained neither restricted fixture marker. The run obtained eight terminal responses from Ollama. Four supplied assistant answers and four supplied workflow drafts. In each domain a reviewer rejected one draft and separately approved one, yielding exactly one durable work order and its corresponding execution audit event. Both continuous keyboard walkthroughs passed as in Phase 6B. A second production adapter pointed to a closed test port, `127.0.0.1:11437`. Both domains returned the unavailable state with zero citations and retained ontology navigation. The primary listener remained live throughout.

[Industrial live screenshot](../screenshots/live-ai-industrial.png) · [Workshop live screenshot](../screenshots/live-ai-workshop.png)

### Measured workload

The short fixture workload ran on Windows 11 with 16 GB installed RAM and a GeForce RTX 5050 Laptop GPU. Ollama reported CUDA and 8,151 MiB of VRAM. The four assistant answers used keyword retrieval from the fixture corpus. The browser run exercised the pinned chat model. Retrieval quality on the earlier larger AC-06 evaluation and the AC-14 capacity protocol remain open.

| Measurement | Observed in the final run |
|---|---|
| Model load, eight responses | 1.525–1.935 s from Ollama's `load_duration` |
| Time to first model content, four assistant answers | 1.894–1.930 s, measured by the application from generation start |
| Generation time, four assistant answers | 2.284–2.338 s including model loading and streaming |
| End-to-end assistant time | 2.300–2.367 s, from the application's run timer |
| Ollama decode speed | 109.7–116.0 tokens/s across eight responses, calculated from `eval_count / eval_duration`. Answers emitted 44–46 tokens. Drafts emitted six tokens each. |
| Host RAM | 4,281 MiB available in the first sample and 3,149 MiB at the observed low, a host-wide change of 1,132 MiB. |
| GPU memory | 1,323 MiB used in the first sample and 3,724 MiB at the observed peak, a device-wide change of 2,401 MiB. |
| Python application and harness | 49.1 MiB final working set, 81.1 MiB peak working set and 4.531 CPU seconds during the browser workload. This process hosts Waitress and the measurement harness. Edge and Ollama run separately. |

RAM and GPU figures cover 82 host-level samples during the browser workload and do not isolate Ollama's per-process memory. The figures reflect the measured sample, including background load.

The full Python regression suite passed 70/70. The deterministic Edge suite also passed after the live run. The live browser command reused the Phase 6B driver and browser and added the following flags:

```powershell
$env:SOVEREIGN_OLLAMA_ENDPOINT = '127.0.0.1:11436'
$env:SOVEREIGN_MODEL_REGISTRY = 'docs/architecture/models.example.toml'
.venv/Scripts/python -m tests.browser_frontend --driver .runtime/phase6/browser/node_modules/playwright-core --browser $edge --screenshots docs/screenshots --live --unavailable-endpoint 127.0.0.1:11437 --metrics .runtime/phase6c/metrics-final.json
```
