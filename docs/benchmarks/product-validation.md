# Phase 8 product validation

9 December 2026 · Windows · Microsoft Edge 158.0.4370.61 · local synthetic fixture data

| Check | Observed result |
|---|---|
| Python regressions | 76 passed in 33.947 seconds. The new cases exercise scoped search and report downloads, object revisions and import receipts, approval and work-order lineage, notification ownership and read state, model metadata and source revocation. |
| Live product journey | Passed on Edge. The industrial account used the keyboard command palette and search, downloaded an equipment report, checked the model registry, obtained a cited answer and navigated to lineage. Ollama produced a separate workflow draft. An independent reviewer opened the notification, recorded a decision and followed the receipt to the resulting work order. The audit link resolved to the recorded event. |
| Browser access boundaries | Passed. Global search omitted cross-domain records, and direct requests for a cross-domain report and approval receipt were denied. The workflow showed a pending proposal before approval and linked to the resulting work order after approval. |
| Existing frontend journey | Passed on Edge with the deterministic fixture adapter in both domains. Both keyboard-only walkthroughs passed at 1280 × 720 and 390 × 844. Five viewport overflow checks passed. The product journey also checked six new views at 390 px. |

The live product run used the pinned `qwen2.5:3b` chat model via Ollama 0.34.1 at `127.0.0.1:11436`. The browser observed two live completions and the disposable database recorded one independently approved work order for the run. The model workspace shows measurements already recorded with visible runs.

## Reproduce

Use the project virtual environment, an existing Playwright Core installation and Microsoft Edge. The browser harness creates a fresh synthetic demo database. Run the live check against the already configured project loopback listener.

```powershell
.venv/Scripts/python -m unittest discover -q
$edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
$driver = '.runtime/phase6/browser/node_modules/playwright-core'
$env:SOVEREIGN_MODEL_REGISTRY = 'docs/architecture/models.example.toml'
$env:SOVEREIGN_OLLAMA_ENDPOINT = '127.0.0.1:11436'
.venv/Scripts/python -m tests.browser_frontend --product --live --driver $driver --browser $edge --screenshots docs/screenshots/phase8 --port 18775
.venv/Scripts/python -m tests.browser_frontend --driver $driver --browser $edge --screenshots .runtime/phase8/fixture-regression --port 18776
```

## Screenshot evidence

- Search and reporting. [Global search](../screenshots/phase8/global-search.png) · [Operations report](../screenshots/phase8/operations-report.png)
- Provenance and governance. [Object lineage](../screenshots/phase8/object-lineage.png) · [Approval record](../screenshots/phase8/approval-record.png) · [Audit deep link](../screenshots/phase8/audit-deep-link.png)
- Workspace management. [Agent catalogue](../screenshots/phase8/agent-catalogue.png) · [Local models](../screenshots/phase8/model-workspace.png) · [Workspace access](../screenshots/phase8/workspace-access.png) · [Notification centre](../screenshots/phase8/notification-centre.png)

AC-06 and AC-14 remain open. The Phase 7 evidence still governs the frozen retrieval corpus and disconnected laptop protocol. [Acceptance](../../ACCEPTANCE.md)
