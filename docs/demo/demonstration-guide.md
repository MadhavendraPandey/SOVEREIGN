# Reproduce the demonstration

Run from the repository root using the project virtual environment. Use an already verified loopback Ollama listener and the pinned registry. [Listener setup](../architecture/rag.md#verified-project-local-listener)

```powershell
$env:SOVEREIGN_MODEL_REGISTRY = 'docs/architecture/models.example.toml'
$env:SOVEREIGN_OLLAMA_ENDPOINT = '127.0.0.1:11436'
.venv/Scripts/python -m sovereign.demo check-model
.venv/Scripts/python -m sovereign.demo init --name showcase --size standard --environment both
.venv/Scripts/python -m sovereign.demo status --name showcase
.venv/Scripts/python -m sovereign.demo serve --name showcase
```

The app binds to IPv4 loopback. Sign in with an identity from the appropriate domain using the fixture password entered at initialization. Pick `industrial`, `workshop` or `both` at initialization. The server uses the currently activated snapshot when started. To refresh the fixture state, run `python -m sovereign.demo reset --name showcase` and restart the demonstration server. Reset publishes a fresh snapshot after provisioning and retains the old database and its audit history. [Fixture roles](demo-identities.md)

Use the benchmark and browser commands in [Demonstration validation](../benchmarks/demonstration-validation.md). Review the [guided script](demo-script.md) for a short presentation.
