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
