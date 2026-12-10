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

## Editorial refinement

The audit captured all nine public pages at 1440 px and 390 px. It prioritised showing the product earlier, combining duplicate explanations of the maintenance decision, reducing the mobile demo's vertical setup, and giving the documentation outline a purpose distinct from the topic sidebar.

All nine requested Palantir and Onyx pages responded in Edge at both widths. Palantir's product pages informed the connected decision path and the grouping of platform topics. The rendered AIP Now catalogue reinforced access by environment and task. Onyx's agent page paired a specific question and interactions with evidence, and its documentation used short setup text, product views and mobile breadcrumbs. Those patterns informed the native dashboard opening, the P-04 source and response and the technical layout. [AIP](https://www.palantir.com/platforms/aip/) · [Foundry](https://www.palantir.com/platforms/foundry/) · [AIP Now](https://aip.palantir.com/) · [Palantir platform docs](https://www.palantir.com/docs/foundry/platform-overview/) · [Palantir AIP docs](https://www.palantir.com/docs/foundry/aip/overview) · [Onyx](https://onyx.app/) · [Onyx security](https://onyx.app/solutions/secure-ai) · [Onyx agents](https://onyx.app/agents-actions) · [Onyx documentation](https://docs.onyx.app/)

1. **Information architecture.** Consolidated the homepage scroll narrative, product viewer and governance story into one seven-step fixture walkthrough. Kept the existing pages and fragment entry points. Grouped capability and scenario links under Platform and Use cases.
2. **Visual design.** Replaced the animated hero graphic with the actual dashboard. Added a shared editorial grid and capped heading scales, set aside the capsule for prominent entry actions, and replaced repeated framed modules with flat rules and data tables.
3. **Editorial review.** Tied headings and explanations to equipment, source revisions and actors. Corrected acronym casing, made the simulation boundary explicit, and made documentation contents link to commands, diagrams and evidence rather than repeating the topic categories.
4. **Anti-template review.** Removed repeated capability introductions and arbitrary trace illustrations. Gave each demonstration a task-specific heading and moved the mobile view chooser into a compact disclosure. The overview puts the next inspection, stock shortage and request state first. The final screenshot comparison exposed a capability introduction squeezed into one grid column. The layout now assigns the introduction six columns, and the browser test checks its desktop reading width.

Edge 158.0.4370.61 and Chrome 158.0.8127.108 passed all nine pages in both themes. The suite exercised desktop and phone layouts, with width checks at 320, 768 and 920 px. It verified the story tabs, architecture paths, scenario filters, synthetic role checks, audit events, search, clipboard contents, theme persistence, reduced motion, capsule illumination, text contrast and console errors. All 20 outbound GitHub and release links returned HTTP 200. The 79 native Python regression tests passed. [Browser regression](../../tests/browser_pages.cjs)

The public build retains the approved application captures, reviewed synthetic fixtures, and the native application and theme assets. AC-06 and AC-14 remain open. [Formatting system](../design/design-system.md#public-site-formatting) · [Published documentation](https://madhavendrapandey.github.io/SOVEREIGN/docs.html)

## Comparative product review

The review rendered the baseline site and nine Palantir and Onyx pages in Edge at 1440 and 390 px. It exercised the SOVEREIGN story, graph, demonstrations and technical navigation. Palantir's AIP and Ontology System pages informed the progression from a concrete operational problem to connected records and controlled actions. AIP Now informed discovery by operational task. Onyx's agent examples informed the presentation of a question, cited response and next action. The documentation references informed persistent categories, local outlines and independent topic URLs. [AIP](https://www.palantir.com/platforms/aip/) · [Ontology System](https://www.palantir.com/docs/foundry/architecture-center/ontology-system) · [AIP Now](https://aip.palantir.com/) · [Onyx agents](https://onyx.app/agents-actions) · [Onyx documentation](https://docs.onyx.app/)

| Baseline page | Observed defect | Revised experience |
| --- | --- | --- |
| Home | The snapshot introduced the product, but the object relationships could only be explored on a separate page. | The four capabilities lead into the same inspection decision. The homepage embeds the interactive object map between architecture and intelligence. |
| Intelligence, Ontology | Evidence and the graph had separate entry points. | The workflow links from its receipt to the exact source revision and the relevant fixture graph. |
| Workflows, Governance, Demo | Approval, work order and audit were visible in separate views. Users had to assemble the decision themselves. | The receipt lists source and objects, the attached scripted answer, requester, proposal, independent reviewer, work-order reference and audit steps. |
| Infrastructure | Search, inference and security results had to be assembled from separate records. | Engineering puts the measurements, methodology and open acceptance criteria together and links to the original results. |
| Showcase | Implemented browser scenarios and deployment prospects lacked a clear navigation distinction. | Solutions links to the two synthetic operating environments and identifies secure knowledge management as prospective, with a link to the existing retrieval exercise. |
| Documentation | Search and section navigation crowded one long page. | The index keeps existing fragment links and adds 13 addressable topics with breadcrumbs, local outlines and previous and next navigation. |

The second visual pass removed the duplicated receipt heading, showed the audit step numbers and moved the expanded navigation to a disclosure at widths through 1080 px. The approved dashboard capture, seven-step evidence sequence and selectable graph provide the product visuals. The static replay uses synthetic records and scripted responses. AC-06 retrieval quality and AC-14 full capacity and isolation verification remain open.

## Marketing homepage reconstruction

The homepage now has six sections. The introduction uses a full-width product scene. A paper-stack animation shows how scattered records come together. The operations section plays a short native capture on demand. Human oversight, solution examples and the closing links have distinct compositions. Platform now contains the architecture, object map, seven-step workflow and detailed examples. Engineering retains the benchmarks and acceptance results. The existing demo and documentation routes remain available.

The browser reference review compared desktop and phone layouts. Palantir's AIP introduction places a real interface within a large cinematic scene. Onyx pairs its core value statement with a single visual example. Anthropic gives its display typography a generous opening rhythm and lets large media divide the page. The homepage uses original SOVEREIGN screen captures, illustrations and SVG. [Palantir AIP](https://www.palantir.com/platforms/aip/) · [Onyx](https://onyx.app/) · [Anthropic](https://www.anthropic.com/) · [Media provenance](../../site/media/PROVENANCE.md)

The first rendered pass found that desktop typography pushed most of the product scene below the opening viewport. The review widened the headline measure and reduced its surrounding space. The second pass reviewed the native clip, solution crops and mobile reading order. The motion effects play once when visible. Reduced motion shows the settled compositions and the native clip requires an explicit play action.
