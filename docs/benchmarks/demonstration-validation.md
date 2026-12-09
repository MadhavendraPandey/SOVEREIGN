# Phase 7 integrated demonstration validation · 9 December 2026

Edge 158.0.4370.61, Playwright Core 1.57.0 and native Waitress ran from the hash-locked offline Python environment on Windows. The standard profile provided 52 objects, 51 links and 42 source revisions per domain before workflow writes. The production inference adapter connected to the existing loopback-only Ollama 0.34.1 listener and pinned Qwen 2.5 3B Q4_K_M. No deterministic model was used in this run.

| Scenario | Observed |
|---|---|
| Operational intelligence | Both station 01 queries produced the authorized 2 April 2032 date from their revision-1 schedule. The supplemental two-source query in each domain returned the date and the corresponding filter SKU. |
| Ontology and inventory | The graph connected the station to its facility and revisioned source cards. The stock tool returned a two-unit shortage for the correct SKU. Maintenance assessment returned `assessment_ready`, a shortage state and revision-1 evidence. |
| Governed action | A separate approver rejected one model draft and approved one in each domain. The harness verified one durable work order per domain and an executed audit event in both keyboard walkthroughs. |
| Information governance | Requester views omitted the restricted document and the specialist reached its revision-1 preview. The auditor reached the security view and received 404 for the catalogue. Captured model requests contained neither existing restricted fixture marker. |
| Security assurance and audit | Domain security signals, Phase 5 assurance evidence and recorded artifact details rendered. The owner inspected the proposal event on the audit chain and the reviewer inspected the exact receipt. |
| Local operation | Browser and Python harnesses constrained network access to loopback. A separate closed-port case returned model-unavailable in both domains and retained browsing. |
| Browser and regression | Both keyboard-only walkthroughs passed at 1280×720 and 390×844. Six core routes were checked at the five standard viewports. The regression suite passed 72 tests. |

The two-source case asked for the inspection date and spare part SKU together. Observed linked revisions were /domains/industrial/sources/IND-S7-01-1/1, /domains/industrial/sources/IND-S7-01-3/1; /domains/workshop/sources/WK-S7-01-1/1, /domains/workshop/sources/WK-S7-01-3/1. This is supplemental evidence alongside the frozen AC-06 evaluation. The administrative workflow audit omits raw prompts. The demo relates the AI citation history to the decision by its equipment and evidence references.

## Standard profile performance

| Domain | Graph page DOM ready | Inventory workflow | Maintenance assessment |
|---|---:|---:|---:|
| industrial | 33.1 ms | 212 ms | 214 ms |
| workshop | 58.2 ms | 205 ms | 214 ms |

Workflow times are browser wall-clock samples from activation until the terminal UI state. The twelve Ollama completions comprised eight assistant replies and four model drafts. Application time to first assistant content was 1,611–2,024 ms and full assistant latency was 1,964–2,553 ms. Available host memory ranged from 3,372–4,949 MiB and GPU memory use from 1,191–3,556 MiB over 112 samples. Python and its measurement harness peaked at 81.1 MiB working set and used 6.031 CPU seconds. GPU and host figures include background work.

```powershell
$edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
$env:SOVEREIGN_MODEL_REGISTRY = 'docs/architecture/models.example.toml'
$env:SOVEREIGN_OLLAMA_ENDPOINT = '127.0.0.1:11436'
.runtime/phase7-offline/venv/Scripts/python -m tests.browser_frontend --demo --live --driver .runtime/phase6/browser/node_modules/playwright-core --browser $edge --screenshots docs/screenshots/phase7 --unavailable-endpoint 127.0.0.1:11437 --metrics .runtime/phase7-offline/demo-final.json
```

[Industrial live answer](../screenshots/phase7/industrial-maintenance.png) · [Workshop live answer](../screenshots/phase7/workshop-maintenance.png) · [Corporate ontology](../screenshots/phase7/corporate-ontology.png) · [Approval](../screenshots/phase7/approval-centre.png) · [All 17 captures](../screenshots/phase7)
