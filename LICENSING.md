# Licensing and provenance

Phase 5 adds a Windows-only developer profile for Pydantic Evals 2.80.0. The 23 evaluation wheels have a separate SHA-256 lock. The application and container use the existing eight runtime wheels. The evaluation uses original synthetic cases and the framework's exact-match evaluator. Package-level terms and file-level notice paths accompany the evidence. [Developer lock](docs/architecture/assurance-windows-cp313.lock) · [Notice inventory](docs/security/evaluation-notices.md)

**Distribution boundary.** The repository contains original code, documentation, invented records and interface artwork. The owner approved Apache 2.0 for eligible original SOVEREIGN materials. Bundled fonts and separately installed dependencies retain their own terms.

| Selected item | Finding | Handling |
|---|---|---|
| CPython 3.13.14 and sqlite3 | CPython uses the PSF licence and includes third-party notices. SQLite core is dedicated to the public domain. | Use the installed interpreter. Preserve the distribution's licence material if it is ever bundled. [Python](https://docs.python.org/3/license.html) · [SQLite](https://www.sqlite.org/copyright.html) |
| Flask, Werkzeug, Jinja2, MarkupSafe, Click and ItsDangerous | The selected wheels include BSD three-clause terms. Werkzeug also includes a separate icon notice. | Preserve all bundled notices and disclaimers with any redistributed wheels. See [Windows lock](docs/architecture/windows-cp313.lock). |
| Blinker | The 1.9.0 wheel contains an MIT permission notice. | Retain copyright and permission notice with redistribution. |
| Waitress | Version 3.0.2 ships the Zope Public License 2.1. | Preserve copyright and licence text. Mark modified files as required if modifying the distribution. Use stock wheels. |
| Ollama | The inspected service source has an MIT licence. | Access the existing installation through its HTTP API. The runtime licence does not grant rights to weights. [Code and licence evidence](docs/research/open-source-analysis.md) |
| Local qwen2.5:3b candidate | The installed manifest identifies a Qwen Research License Agreement dated 19 September 2024. It limits the grant to non-commercial research or evaluation and calls for a separate licence for commercial use. | Use only for eligible local evaluation after reviewing the complete terms. Exclude the weights and model-derived artifacts from release packaging pending rights review. Independently license any replacement model. [Upstream model licence](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/main/LICENSE) |

The EmbeddingGemma candidate is also separately licensed. The local manifest includes the Gemma Terms of Use dated March 24, 2025. The isolated verification used the owner’s local artifact with a synthetic corpus and checked every referenced blob. Weights remain outside the repository and release packaging. [Gemma Terms](https://ai.google.dev/gemma/terms)\n\nThe local model licence layer hash was verified against the manifest: `b5c0e5cf74cf51af1ecbc4af597cfcd13fd9925611838884a681070838a14a50`. The manifest digest and weight size are in the [hardware record](docs/benchmarks/laptop.md). Treat a changed digest as a new candidate requiring review.

Onyx and Langfuse both have per-directory enterprise restrictions. PyRIT includes third-party material. Promptfoo includes separately attributed code. xyflow's library licence applies to the library. Do not assume a root licence covers every example, dataset, asset or hosted offering. Apache-licensed candidates may require preservation of NOTICE material and change notices. Inspect each proposed file and release before reuse. [Pinned repository reviews](docs/research/open-source-analysis.md)

**Release evidence.** For each shipped file or package record name, version, digest, origin, applicable licence, copyright and included notices. Keep the dependency manifest and model register separate. Produce a package inventory, run the dependency advisory check for those exact versions, and archive notices alongside a distributable wheelhouse. The current lock identifies selected artifacts and has not been assessed as a security advisory report. Palantir and iDEX materials are cited for comparison. No affiliation or rights transfer is claimed.

The frontend bundles Cormorant Garamond, Inter and IBM Plex Mono from the Google Fonts OFL directories. Original OFL notices accompany each font in [static fonts](sovereign/static/fonts). The Phase 6 font SHA-256 inventory records the exact files reviewed.

Phase 9 records the current rights status in [LICENSE](LICENSE) and consolidates component references in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Phase 9 screenshots are local portfolio evidence. Model-backed screenshots and the local WebM files require a rights review before external distribution. The videos stay in the ignored runtime directory.

## v0.1.0 licensing

Apache 2.0 applies to eligible original project code, documentation, fixture data and artwork. Stock dependencies are installed separately and keep their upstream terms. The bundled font files retain their original OFL notices. The published tree and source preview include only four hand-reviewed captures showing original UI and synthetic records before model prompts. The browser demo's scripted answer is assembled from approved general fixture evidence. Qwen and Gemma terms remain separate. The owner confirmed on 9 December 2026 that the older screenshots already in public Git history may remain there. The current tree, release and site exclude those captures. The local recordings stay outside Git.

[Apache 2.0 text](https://www.apache.org/licenses/LICENSE-2.0) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Release notes](docs/portfolio/release-v0.1.0.md)

## Homepage media

The homepage media consists of a reviewed native capture with synthetic maintenance records, generated illustrations of fictional locations, and original motion graphics. The native recording uses a deterministic maintenance draft and shows no model outputs. The project includes these original materials under its existing distribution terms to the extent applicable. The separate Phase 9 model-backed recordings remain local. [Media provenance and prompts](site/media/PROVENANCE.md) · [Media checksums](site/media/SHA256SUMS)
