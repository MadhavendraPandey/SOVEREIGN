# Contributing locally

Read the [requirements](REQUIREMENTS.md) and [threat model](THREAT_MODEL.md). Set up the locked virtual environment and run the regression suite using [installation](INSTALLATION.md). Use reviewed synthetic data in a disposable database. Keep local inference loopback-only and leave any independently managed service lifecycle to its owner.

For a change that crosses a trust boundary, verify the allowed and denied cases through the normal app route. Record exact versions, inputs and outcomes. Keep secrets, databases, model weights, browser profiles and local logs outside Git. Review added files for attribution and link evidence to the applicable acceptance gate.

Send security findings privately to the repository owner through an existing private channel. Include versions, affected control, a synthetic reproduction and relevant redacted evidence. [Security reporting](SECURITY.md#reporting)

Build the reviewable source preview with `python scripts/package-preview.py .runtime/sovereign-preview.zip` from a committed tree. The package check validates relative Markdown links and excludes historical screenshots and other media outside the reviewed preview set. The ZIP carries no Git history. [Release notes](docs/portfolio/release-v0.1.0.md)
