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
| Sign-in | Before (local capture omitted) | After (local capture omitted) |
| Operations Command Centre | Before (local capture omitted) | After (local capture omitted) |
| Data Explorer | Before (local capture omitted) | After (local capture omitted) |
| Document Explorer | Before (local capture omitted) | After (local capture omitted) |
| Source document | Before (local capture omitted) | After (local capture omitted) |
| Knowledge Graph | Before (local capture omitted) | After (local capture omitted) |
| Ontology Studio | Before (local capture omitted) | After (local capture omitted) |
| Data lineage | Before (local capture omitted) | After (local capture omitted) |
| Intelligence | Before (local capture omitted) | After (local capture omitted) |
| Global and scoped search | Before (local capture omitted) | After (local capture omitted) |
| Agent catalogue | Before (local capture omitted) | After (local capture omitted) |
| Workflow Centre | Before (local capture omitted) | After (local capture omitted) |
| Approval Centre | Before (local capture omitted) | After (local capture omitted) |
| Approval receipt | Before (local capture omitted) | After (local capture omitted) |
| Operational reports | Before (local capture omitted) | After (local capture omitted) |
| Security Assurance | Before (local capture omitted) | After (local capture omitted) |
| Audit Centre | Before (local capture omitted) | After (local capture omitted) |
| Local models | Before (local capture omitted) | After (local capture omitted) |
| Workspace access | Before (local capture omitted) | After (local capture omitted) |
| Notifications | Before (local capture omitted) | After (local capture omitted) |
| System health | Before (local capture omitted) | After (local capture omitted) |
| Synthetic imports | Before (local capture omitted) | After (local capture omitted) |
| Workshop operations | Before (local capture omitted) | After (local capture omitted) |
| Workshop relationship graph | Before (local capture omitted) | After (local capture omitted) |
| Workshop report | Before (local capture omitted) | After (local capture omitted) |

Additional evidence. Dense graph and selected record (local capture omitted) · Operational activity (local capture omitted) · Workshop live intelligence (local capture omitted) · Mobile sign-in (local capture omitted) · Mobile graph (local capture omitted) · Mobile command dialog (local capture omitted)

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

## Dual-theme follow-up

On 10 December 2026, Edge 158.0.4370.61 and project-local CPython 3.13.14 verified the light and dark themes. The Pages browser check exercised both synthetic scenarios and requester/approver decisions in each theme. The native `--visual --demo` matrix covered login, operations, intelligence, graph, explorer, workflows, approvals, reports, security and audit at five viewport sizes. The native `--product` journey and all 79 application tests passed. The browser harness supplied canned model responses for the native browser runs.

The theme checks observed light on first paint with a dark OS setting, saved dark on the first paint after refresh and navigation, keyboard focus for the switch, and at least 4.5:1 contrast across the checked text and surface pairs. The first contrast check exposed low-contrast muted text on the selected light surface. The surface was adjusted and both palettes passed. The premium-light transform changed during normal motion and stopped under reduced motion, while the disabled approval action had no travelling light. [Browser theme checks](../../tests/browser_theme.cjs) · [Pages browser checks](../../tests/browser_pages.cjs) · [Native route matrix](../../tests/browser_visual.cjs)

Set `SOVEREIGN_TEST_THEME` to `light` and `dark` in separate runs. Run the native visual command above without `--live` to use synthetic responses. Use a separate ignored screenshot directory for each run. [Pages preview build and test](../architecture/public-site.md#build-and-test-locally)

### Capsule edge follow-up

Edge 158.0.4370.61 verified both Pages scenarios and both native `--visual --demo` theme runs. Browser checks confirmed a transparent capsule at rest and on hover, a one-pixel inner rim, and an illuminated band within the bottom 10–20% of the control. Hover increased the band’s opacity while the surface and rim stayed fixed. The band travelled horizontally in normal motion and stayed centred in reduced motion. The landing and native sign-in captures showed the bronze and burnt amber treatments in their respective themes. [Browser checks](../../tests/browser_theme.cjs) · [Shared styles](../../sovereign/static/theme.css)
