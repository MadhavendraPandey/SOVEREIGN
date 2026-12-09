# Phase 9 delivery validation

9 December 2026 · Windows · CPython 3.13.14 x64 · Waitress 3.0.2 · Edge 158.0.4370.61

| Check | Observed result |
|---|---|
| Clean Windows installation | The PowerShell setup created a new venv in an isolated project copy and installed all eight wheels from the reviewed hash-locked local wheelhouse with `--no-index`. `pip check` reported no broken requirements. |
| Managed launcher | Initialized a two-domain quick snapshot and a distinct workshop-only snapshot. Started the former on `127.0.0.1:18789`, checked readiness, rendered the sign-in page and verified the pinned model. A second launcher on the occupied port failed while the first remained healthy. Reset while running was denied. Stop, snapshot reset, restart on the same port and final stop succeeded. The old database remained in the fixture directory. |
| Desktop shortcut | Generated and inspected a named-demo shortcut under the ignored runtime directory. Verified the target was standard Windows PowerShell and invoked the launcher status command with that shell. |
| Windows port regression | Initial testing exposed duplicate binding when Waitress used normal Windows address reuse. The demo endpoint now binds an exclusive Windows loopback socket before handing it to Waitress. An automated regression checks that a second socket cannot share that listener. |
| Python suite | **77 passed** in 36.837 seconds on Windows, including the original 76 and the exclusive-bind regression. |
| Live browser runs | Corporate and fictional aerospace journeys passed using existing Ollama 0.34.1 and pinned `qwen2.5:3b` on `127.0.0.1:11436`. The integrated journey passed for search, reporting, lineage, independent approval, work-order audit linkage and denied cross-domain access. The full demo run also passed keyboard flows at 1280 × 720 and 390 × 844 and checked five viewport sizes. |
| Capture and playback | Thirteen actual application screenshots at a 1440 × 900 viewport. Edge played and sought both 1440 × 900 WebM recordings. The short showcase runs 70.32 s and the technical walkthrough runs 221.60 s. Each capture used two genuine model completions and one separately approved order. |
| Architecture diagrams | All eleven diagrams parsed and rendered using Mermaid 11.4.1 in Edge. |
| Repository navigation | Checked relative paths and Markdown anchors across all 72 Markdown files. All 318 references resolved, including the gallery PNGs. |
| Source verification | The Palantir architecture centre, iDEX catalogue and challenge detail, upstream Qwen licence and Google Gemma terms returned HTTP 200. The challenge page contained the referenced programme title. |

The installation exercise uses an application-offline wheelhouse. The browser harness constrains the demo application to loopback. The host-uplink-off condition was outside this delivery exercise and remains pending under AC-14.

## Reproduce

Run the [offline setup](../../INSTALLATION.md#windows-setup) and use a new named synthetic environment for launch checks. Preserve the existing model service.

```powershell
.venv/Scripts/python -m unittest discover -q
$driver = '.runtime/phase6/browser/node_modules/playwright-core'
$edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
$env:SOVEREIGN_MODEL_REGISTRY = 'docs/architecture/models.example.toml'
$env:SOVEREIGN_OLLAMA_ENDPOINT = '127.0.0.1:11436'
.venv/Scripts/python -m tests.browser_frontend --demo --live --driver $driver --browser $edge --screenshots .runtime/phase9/base-shots --port 18780
.venv/Scripts/python -m tests.browser_frontend --product --live --driver $driver --browser $edge --screenshots .runtime/phase9/product-shots --port 18782
```

Media stays available locally. The gallery indexes tracked screenshots, and both WebM files reside in `.runtime/phase9/final-recordings`. The optional Playwright encoder and render tools are developer-side artifacts. [Gallery](../portfolio/showcase-gallery.md) · [Recording steps](../demo/recording-storyboard.md) · [Publication boundary](../../LICENSING.md)
