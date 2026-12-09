# GitHub Pages website

The Pages artifact has nine pages. The homepage follows a decision from source to audit, and the capability pages cover Intelligence, Ontology, Workflows, Governance and Infrastructure. SOVEREIGN Showcase indexes nine synthetic scenarios. Documentation has 13 searchable topics with direct links to methods, release artifacts and acceptance evidence. The native Flask and Ollama services run separately on loopback.

The guided simulation covers Cedar Glass and the fictional Harbour Office workshop. It keeps its own proposal, review, work order and audit state in the tab. Refreshing resets the simulation. The ontology includes facilities, equipment and evidence from the approved general fixtures, requirements derived from the reviewed source date, components and counts from general stock records, and an explicitly simulated work order. The work-order inspector links to the guided simulation.

## Build and test locally

The Python builder renders the shared navigation, product content and documentation into standalone HTML and copies the allowlisted styles, scripts, reviewed screenshots, fonts and notices. It projects scenario data from the synthetic general-compartment records. Relative URLs let the artifact work under the GitHub Pages project subpath. [Content renderer](../../scripts/pages_content.py) · [Artifact builder](../../scripts/build-pages.py)

```powershell
python scripts/build-pages.py .runtime/pages-local/SOVEREIGN
python -m http.server 18812 --bind 127.0.0.1 --directory .runtime/pages-local
```

Open the loopback page at `http://127.0.0.1:18812/SOVEREIGN/`. Run the browser test with `SOVEREIGN_TEST_THEME` set to `light` and `dark`. It checks all nine pages on desktop and phone widths, keyboard navigation, reduced motion, documentation search and copying, the showcase filters, diagram interactions, ontology pan and zoom, guided and free demonstrations, requester denial and approver success, reset, internal links and browser errors. An optional fourth argument sets the screenshot directory.

```powershell
node tests/browser_pages.cjs .runtime/phase6/browser/node_modules/playwright-core 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' http://127.0.0.1:18812/SOVEREIGN/
```

[Pages build and deployment workflow](../../.github/workflows/pages.yml) · [Publication source package](../../scripts/package-preview.py) · [Native application architecture](system-overview.md)

## Publication checks

The Pages workflow expects the repository's Pages source to be GitHub Actions. On the first hosted run (`48335140434`), `configure-pages` returned 404 because Pages was disabled. In the paired CI run (`48335140276`), Linux and the container checks passed. Windows raised `Demo database cannot be a file link` in two demo tests because the parent directory was compared before normalization. The fix resolves the parent first and still rejects a linked database file. The reprovision test exercises a noncanonical parent path. [CI workflow](../../.github/workflows/ci.yml) · [Demo regression tests](../../tests/test_demo.py)

The local publication check ran all 79 unit tests and `pip check` with CPython 3.13.14. Gitleaks 8.30.1 reported no findings across all 13 pre-publication commits or the staged publication patch. The artifact-name check found no private database, key, runtime, wheel, model binary or video paths in those commits. All six font and OFL notice SHA-256 digests and all eight Windows runtime wheel SHA-256 digests matched their manifests. The 108 retired screenshot paths were removed from the current tree with a forward commit. [Licensing](../../LICENSING.md) · [Fonts and notices](../../THIRD_PARTY_NOTICES.md)

A byte comparison against the first hosted deployment found that Git had normalized the IBM Plex Mono licence from CRLF to LF. The font notice attributes now preserve original bytes. The Pages build checks each font and notice against `SHA256SUMS` before copying it. [Git attributes](../../.gitattributes) · [Pages builder](../../scripts/build-pages.py)

## Product presentation research

The rendered AIP and Foundry pages informed the full-viewport introduction and the progression from product concept to operational examples. SOVEREIGN uses an original SVG of the P-04 equipment relationships and a scroll-driven sequence tied to the fixture records. [AIP](https://www.palantir.com/platforms/aip/) · [Foundry](https://www.palantir.com/platforms/foundry/)

The rendered AIP Now catalogue informed the scenario filters. SOVEREIGN combines a searchable list with expandable evidence, required roles, approval rules and browser entries for its two invented environments. [AIP Now](https://aip.palantir.com/)

The reference documentation informed persistent category navigation, a separate local section outline, search and stable deep links. SOVEREIGN's documentation opens the underlying project evidence and uses original interactive diagrams for the request path and decision lifecycle. [Platform overview](https://www.palantir.com/docs/foundry/platform-overview/) · [AIP overview](https://www.palantir.com/docs/foundry/aip/overview) · [AIP features](https://www.palantir.com/docs/foundry/aip/aip-features/)

## Redesign verification

1. The desktop visual review checked the homepage, product viewer, ontology, documentation, catalogue and demo. It led to a wider hero headline measure, a more compact entry to the ontology, and visible connectors on the architecture steps.
2. The interaction and mobile review exercised all nine pages in light mode and both guided journeys. It exposed the missing mobile launch arrow. The next pass used a separate icon element, added a text-based object picker and gave each capability diagram a connected SVG trace.
3. The final visual review covered both themes and desktop, tablet and phone layouts. It caught an overflowing demo search form at 320 px. Constraining the form to the toolbar fixed the overflow, and the complete matrix then passed at 1440 and 390 px with smoke checks at 768 and 320 px.

CPython 3.13.14 passed all 79 native tests. Edge 158.0.4370.61 verified the served artifact, including clipboard contents, filter combinations, keyboard and pointer pan, both simulated approval paths, audit and lineage, reduced motion and console errors. All 19 outbound repository, documentation and release URLs returned HTTP 200. The 30-file artifact totalled 2,792,253 bytes, including 157,939 bytes of HTML, CSS, JavaScript and JSON. Local desktop DOMContentLoaded samples were 7–60 ms across the two runs. These samples describe the loopback review environment. [Browser suite](../../tests/browser_pages.cjs) · [Theme checks](../../tests/browser_theme.cjs)
