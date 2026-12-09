# Phase 10A visual validation

9 December 2026 · Edge 158.0.4370.61 · Windows · baseline `68c67e5`

## Design review

| Pass | Review and changes |
|---|---|
| Baseline | Captured the unchanged UI on actual Flask routes and reviewed 25 workspace screenshots. Authentication shell clutter, empty operational context and weak graph direction were the highest-priority findings. |
| 1 · Layout, hierarchy and functionality | Reviewed all 25 recaptured views. The standalone sign-in, scoped command board, evidence reading pane and directed graph were in place. The first run exposed a template delimiter error, which was corrected before the successful capture. |
| 2 · Branding, typography and consistency | Reviewed another 25 captures. Unified the brand lockup and hierarchy, then differentiated the audit timeline, approval queue, search, document reader, model status and notification states. The existing two-domain keyboard journeys passed. |
| 3 · Interaction and finish | Reviewed the final matrix and full-size graph and mobile captures. Verified inline sign-in recovery, password reveal, current-record inspection, compact navigation, command keyboard focus and the reduced-motion path. Paired the mobile object actions and captured the dense graph with a selected real record. |

[Visual audit](../design/visual-audit.md) · [UX refinements](../design/ux-refinement.md) · [Accessibility](../design/accessibility.md)

## Observed checks

| Check | Result |
|---|---|
| Python regressions | **78 passed** in 37.528 seconds, including a new overview stock scope regression with requester, specialist and cross-domain paths. |
| Live visual matrix | Passed with Ollama 0.34.1 and pinned `qwen2.5:3b` on the existing loopback endpoint. One real supported answer per synthetic domain was observed. Final matrix exercised the sign-in error, reveal control, graph filter/inspector/reset, mobile navigation and command dialog focus. |
| Existing live browser journey | Both synthetic domains passed source citation and reopening, workflow, independent approval, rejection, import and audit. Both handled a deliberately unavailable inference endpoint while retaining navigation. |
| Product browser journey | Passed search, HTML report download, model health, source-to-lineage navigation, approval notification, persisted read state, approved order, audit event and cross-domain denials with the live local adapter. |
| Responsive and keyboard | Checked 1920 × 1080, 1440 × 900, 1366 × 768, 768 × 1024 and 390 × 844. Continuous keyboard-only review and audit journeys passed at 1280 × 720 and 390 × 844. |
| Brand assets | Windows decoded the 32 px entry in the 16/32/48/64 px ICO and the generated shortcut resolved the bundled icon. |

The recordings and evidence from Phase 9 remain historical. The Phase 10A evidence covers local synthetic data and visual and functional regression. AC-06 and AC-14 remain deferred. Full assistive-technology review remains pending. [Acceptance](../../ACCEPTANCE.md)

## Before and after

The comparison set uses the same 1440 × 900 viewport. The final set has 31 captures including six additional interaction and Workshop views. The images show real application states.

| Workspace | Baseline | Phase 10A |
|---|---|---|
| Sign-in | [Before](../screenshots/phase10a/before/sign-in.png) | [After](../screenshots/phase10a/after/sign-in.png) |
| Operations Command Centre | [Before](../screenshots/phase10a/before/operations.png) | [After](../screenshots/phase10a/after/operations.png) |
| Data Explorer | [Before](../screenshots/phase10a/before/data-explorer.png) | [After](../screenshots/phase10a/after/data-explorer.png) |
| Document Explorer | [Before](../screenshots/phase10a/before/document-explorer.png) | [After](../screenshots/phase10a/after/document-explorer.png) |
| Source document | [Before](../screenshots/phase10a/before/document.png) | [After](../screenshots/phase10a/after/document.png) |
| Knowledge Graph | [Before](../screenshots/phase10a/before/knowledge-graph.png) | [After](../screenshots/phase10a/after/knowledge-graph.png) |
| Ontology Studio | [Before](../screenshots/phase10a/before/ontology-studio.png) | [After](../screenshots/phase10a/after/ontology-studio.png) |
| Data lineage | [Before](../screenshots/phase10a/before/lineage.png) | [After](../screenshots/phase10a/after/lineage.png) |
| Intelligence | [Before](../screenshots/phase10a/before/intelligence.png) | [After](../screenshots/phase10a/after/intelligence.png) |
| Global and scoped search | [Before](../screenshots/phase10a/before/search.png) | [After](../screenshots/phase10a/after/search.png) |
| Agent catalogue | [Before](../screenshots/phase10a/before/agents.png) | [After](../screenshots/phase10a/after/agents.png) |
| Workflow Centre | [Before](../screenshots/phase10a/before/workflows.png) | [After](../screenshots/phase10a/after/workflows.png) |
| Approval Centre | [Before](../screenshots/phase10a/before/approvals.png) | [After](../screenshots/phase10a/after/approvals.png) |
| Approval receipt | [Before](../screenshots/phase10a/before/proposal-receipt.png) | [After](../screenshots/phase10a/after/proposal-receipt.png) |
| Operational reports | [Before](../screenshots/phase10a/before/reports.png) | [After](../screenshots/phase10a/after/reports.png) |
| Security Assurance | [Before](../screenshots/phase10a/before/security.png) | [After](../screenshots/phase10a/after/security.png) |
| Audit Centre | [Before](../screenshots/phase10a/before/audit.png) | [After](../screenshots/phase10a/after/audit.png) |
| Local models | [Before](../screenshots/phase10a/before/models.png) | [After](../screenshots/phase10a/after/models.png) |
| Workspace access | [Before](../screenshots/phase10a/before/access.png) | [After](../screenshots/phase10a/after/access.png) |
| Notifications | [Before](../screenshots/phase10a/before/notifications.png) | [After](../screenshots/phase10a/after/notifications.png) |
| System health | [Before](../screenshots/phase10a/before/system-health.png) | [After](../screenshots/phase10a/after/system-health.png) |
| Synthetic imports | [Before](../screenshots/phase10a/before/imports.png) | [After](../screenshots/phase10a/after/imports.png) |
| Workshop operations | [Before](../screenshots/phase10a/before/workshop-operations.png) | [After](../screenshots/phase10a/after/workshop-operations.png) |
| Workshop relationship graph | [Before](../screenshots/phase10a/before/workshop-graph.png) | [After](../screenshots/phase10a/after/workshop-graph.png) |
| Workshop report | [Before](../screenshots/phase10a/before/workshop-report.png) | [After](../screenshots/phase10a/after/workshop-report.png) |

Additional evidence. [Dense graph and selected record](../screenshots/phase10a/after/dense-graph.png) · [Operational activity](../screenshots/phase10a/after/operations-activity.png) · [Workshop live intelligence](../screenshots/phase10a/after/workshop-intelligence.png) · [Mobile sign-in](../screenshots/phase10a/after/mobile-sign-in.png) · [Mobile graph](../screenshots/phase10a/after/mobile-graph.png) · [Mobile command dialog](../screenshots/phase10a/after/mobile-command.png)

## Reproduce

Use the project virtual environment, Edge, Playwright Core and the previously configured local model.

```powershell
$edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
$driver = '.runtime/phase6/browser/node_modules/playwright-core'
$env:SOVEREIGN_MODEL_REGISTRY = 'docs/architecture/models.example.toml'
$env:SOVEREIGN_OLLAMA_ENDPOINT = '127.0.0.1:11436'
.venv/Scripts/python -m tests.browser_frontend --visual --demo --live --driver $driver --browser $edge --screenshots .runtime/phase10a/recheck --port 18801
.venv/Scripts/python -m tests.browser_frontend --demo --live --unavailable-endpoint '127.0.0.1:18799' --driver $driver --browser $edge --screenshots .runtime/phase10a/live-browser --port 18797
.venv/Scripts/python -m tests.browser_frontend --product --live --driver $driver --browser $edge --screenshots .runtime/phase10a/product-browser --port 18800
.venv/Scripts/python -m unittest discover -q
```

## Workspace entry follow-up

Edge 158.0.4370.61 on Windows verified the direct dashboard for single-organisation browsing roles, direct Security Assurance and Imports for specialist roles, organisation switching for a dual-membership fixture, and the selected role and sign-out in Profile. Global header search returned permitted records from another authorised organisation while retaining the current workspace navigation. The live two-domain and integrated journeys, five viewport checks and keyboard review flows also passed. The Python suite passed 79 tests. It verified denied dashboard access and that an unauthorised workspace hint could not expose results. The Phase 10A images above document the earlier interface.
