# GitHub Pages website

The Pages deliverable is a static landing page, guided demonstration and technical reference. The browser exercise covers Cedar Glass and the fictional Harbour Office workshop. Source excerpts and fixed scripted replies come from the approved general synthetic fixtures. The browser stores its own demonstration state for the session. The native Flask and Ollama services run separately on loopback.

## Build and test locally

The builder copies the explicitly reviewed site files, screenshots, fonts and notices into a new artifact directory. It projects only the fixture facility, equipment, current general source and example question and action. The site uses relative URLs internally, so it runs at GitHub Pages' project subpath.

```powershell
python scripts/build-pages.py .runtime/pages-local/SOVEREIGN
python -m http.server 18812 --bind 127.0.0.1 --directory .runtime/pages-local
```

Open the loopback page at `http://127.0.0.1:18812/SOVEREIGN/`. The browser test accepts the Playwright Core module directory, Edge executable and base URL. It checks both simulations, the approval identity switch, reset, documentation, assets, mobile layout and browser errors.

```powershell
node tests/browser_pages.cjs .runtime/phase6/browser/node_modules/playwright-core 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' http://127.0.0.1:18812/SOVEREIGN/
```

[Pages build and deployment workflow](../../.github/workflows/pages.yml) · [Publication source package](../../scripts/package-preview.py) · [Native application architecture](system-overview.md)

## Publication checks

The Pages workflow expects the repository's Pages source to be GitHub Actions. On the first hosted run (`48335140434`), `configure-pages` returned 404 because Pages was disabled. In the paired CI run (`48335140276`), Linux and the container checks passed. Windows raised `Demo database cannot be a file link` in two demo tests because the parent directory was compared before normalization. The fix resolves the parent first and still rejects a linked database file. The reprovision test exercises a noncanonical parent path. [CI workflow](../../.github/workflows/ci.yml) · [Demo regression tests](../../tests/test_demo.py)

The local publication check ran all 79 unit tests and `pip check` with CPython 3.13.14. Gitleaks 8.30.1 reported no findings across all 13 pre-publication commits or the staged publication patch. The artifact-name check found no private database, key, runtime, wheel, model binary or video paths in those commits. All six font and OFL notice SHA-256 digests and all eight Windows runtime wheel SHA-256 digests matched their manifests. The 108 retired screenshot paths were removed from the current tree with a forward commit. [Licensing](../../LICENSING.md) · [Fonts and notices](../../THIRD_PARTY_NOTICES.md)

A byte comparison against the first hosted deployment found that Git had normalized the IBM Plex Mono licence from CRLF to LF. The font notice attributes now preserve original bytes. The Pages build checks each font and notice against `SHA256SUMS` before copying it. [Git attributes](../../.gitattributes) · [Pages builder](../../scripts/build-pages.py)
