# Windows quick start

Use 64-bit CPython 3.13.14, PowerShell and a browser. Run from the repository root. The default application address is `http://127.0.0.1:8765/`.

```powershell
.\scripts\setup.ps1
.\scripts\sovereign.ps1 init -Name showcase -Environment both -Size standard
.\scripts\sovereign.ps1 start -Name showcase -OpenBrowser
```

Choose a disposable password at initialization. Use `IND-requester` for Cedar Glass or `WK-requester` for Harbour Office. Open the appropriate [corporate](docs/demo/corporate-walkthrough.md), [aerospace](docs/demo/aerospace-walkthrough.md) or [security](docs/demo/security-walkthrough.md) walkthrough. Sign out before changing identities. Each demo account shares this isolated fixture password.

## Add local inference

For live inference, use an already running, appropriate Ollama listener and model registry. The example below matches the previously verified SOVEREIGN-owned listener and pins. Review the [model terms](LICENSING.md) and [registry instructions](docs/architecture/rag.md) before using the example.

```powershell
$env:SOVEREIGN_OLLAMA_ENDPOINT = '127.0.0.1:11436'
$env:SOVEREIGN_MODEL_REGISTRY = 'docs/architecture/models.example.toml'
.\scripts\sovereign.ps1 check-model
.\scripts\sovereign.ps1 stop -Name showcase
.\scripts\sovereign.ps1 start -Name showcase -OpenBrowser
.\scripts\sovereign.ps1 doctor -Name showcase
```

Browse, search, report and use manually drafted workflows without a registry. Use `status` for application readiness and fixture selection independently of Ollama. The launcher reads the existing listener and leaves its lifecycle to its operator.

## Between demonstrations

```powershell
.\scripts\sovereign.ps1 stop -Name showcase
.\scripts\sovereign.ps1 reset -Name showcase
.\scripts\sovereign.ps1 start -Name showcase
.\scripts\sovereign.ps1 open -Name showcase
```

Reset prompts again and activates a fresh synthetic snapshot. Previous snapshots are retained. [Installation and configuration](INSTALLATION.md)
