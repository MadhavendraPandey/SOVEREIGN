# Disconnected deployment · 9 December 2026

A new Windows x64 CPython 3.13.14 virtual environment installed all eight runtime wheels from the pre-existing local cache. The install used the existing SHA-256 lock, binary wheels only and `--no-index`. `pip check` reported no broken requirements. The local application and capacity suite ran from that environment.

The browser demonstration fixture applies a Playwright request policy that allows only `127.0.0.1`. The Python application harness rejects outbound socket connections to non-loopback destinations. Ollama was already running with cloud disabled on its project endpoint. Bundled fonts, scripts, database storage, retrieval, inference and approval use local resources. The frozen quality harness separately exercised the pinned local EmbeddingGemma registry and hybrid retrieval. These controls verify application-specific isolation for the demonstration. The Windows host uplink remained available and unrelated workloads retained their normal networking.

| AC-14 requirement | Result |
|---|---|
| Clean hash-locked offline installation | Passed for the runtime wheel set. |
| Both workflows with an already running model | Passed with the browser and Python harness restricted to loopback. |
| Host uplink unavailable | Pending. Application isolation does not establish this host condition. |
| 10,000 chunks and 100 warm searches | Passed at 145.19 ms p95 on the authenticated keyword path. |
| Full memory and generation protocol | Pending. Resource and generation samples cover the scoped runs documented here. A three-run full disconnected protocol remains outstanding. |

```powershell
.venv/Scripts/python -m venv .runtime/phase7-offline/venv
.runtime/phase7-offline/venv/Scripts/python -m pip install --disable-pip-version-check --no-index --find-links .runtime/phase5/wheels --only-binary=:all: --require-hashes -r docs/architecture/windows-cp313.lock
.runtime/phase7-offline/venv/Scripts/python -m pip check
```

[Capacity measurements](capacity-validation.md) · [Live demonstration](demonstration-validation.md)
