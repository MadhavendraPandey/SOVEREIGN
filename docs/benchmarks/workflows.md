# Workflow verification · 8 December 2026

Native Windows, CPython 3.13.14, SQLite migration 003 and Waitress. The application used the reviewed industrial, workshop and stock fixtures in a separate SQLite database.

| Live loopback workflow | Industrial | Workshop |
|---|---:|---:|
| Equipment maintenance assessment | 122 ms | 136 ms |
| Inventory availability analysis | 123 ms | 98 ms |
| Document compliance review | 124 ms | 108 ms |
| Maintenance request with real Ollama draft and independent approval | 2,208 ms | 2,192 ms |
| Administrative report | 101 ms | 109 ms |

The ten runs produced exactly two maintenance work orders. Each maintenance request had a pending proposal and zero work-order effects before approval. The requester and an identity from the other domain were both denied access to the decision. The approver's retry returned the original work-order ID. Both real drafts used the digest-pinned Qwen 2.5 3B artifact served by an isolated, cloud-disabled Ollama 0.34.1 listener. The two draft steps took 2,020 and 2,007 ms. The shared PersonalAI files and services were outside the test boundary. Timing includes local HTTP calls, checks and model loading. This is a single-laptop integration sample.

The [automated workflow suite](../../tests/test_workflows.py) exercised each operational path, out-of-scope calls, invalid inputs and model drafts, self-approval, changed digests, stale source and target versions, expired proposals, and revoked reviewer and requester permissions. Twenty pairs of concurrent approvals with retries each produced one decision and one work order. An injected audit failure rolled back the full decision transaction. Cancellation during a tool call fenced off its output. The recovery test reopened the database, waited out the simulated lease, and retried the same step within its attempt limit. The backup test compared an independently captured chain head, reconciled the approval correlation ID and detected an altered middle event. MCP tests negotiated the declared protocol and verified that only authorized read tools were callable.

```powershell
python -m unittest discover -v
python -m tests.live_workflows --directory .runtime/workflow-check
python -m tests.live_workflows --directory .runtime/workflow-model-check --endpoint 127.0.0.1:11434
```

Each live run takes a fresh protected runtime directory. The model command expects an already provisioned cloud-disabled local listener. The benchmark creates only synthetic records. [Architecture and operation](../architecture/workflows.md) · [Acceptance](../../ACCEPTANCE.md)
