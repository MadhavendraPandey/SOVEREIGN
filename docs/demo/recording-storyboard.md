# Product recording

The 70.32-second showcase and 221.60-second technical demonstration use the real application with a fresh industrial database for each capture and live, pinned Ollama inference. The camera is the Edge viewport at 1440 × 900. The videos are silent and hold on actual application screens for reading.

| Scene | Screen and evidence | Technical emphasis |
|---|---|---|
| 1 · Data | Sign-in, Operations Overview, industrial explorer and `IND-E1` | Separate, synthetic requester identity and scoped catalogue |
| 2 · Ontology | Equipment graph and links. The technical recording opens object lineage. | Typed edges, revision and source provenance |
| 3 · Intelligence | Ask “When is the registration check due?” and open `IND-S1` revision 1. | Live verified quotation and exact current revision |
| 4 · Workflow | Choose Maintenance request creation and Configured local model. Open the pending receipt. | Server-selected tool sequence and immutability of the pending proposal |
| 5 · Human review | Return through Overview, sign in as `IND-approver`, select the matching notification, open the exact proposal and approve. | Separate human identity and explicit decision |
| 6 · Result and audit | Open the work order and lineage, return as requester, find `proposal executed` and inspect the matched chain event. | One local operational record and attributable evidence |

## Capture locally

Use the reviewed registry and running loopback listener from [quick start](../../QUICKSTART.md). Use Playwright Core 1.57.0 with the matching optional FFmpeg encoder. Point `PLAYWRIGHT_BROWSERS_PATH` to the local encoder cache if it is project-specific. The two recording runs use distinct synthetic databases.

```powershell
$driver = '.runtime/phase6/browser/node_modules/playwright-core'
$edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
.venv/Scripts/python -m tests.browser_frontend --live --record showcase --driver $driver --browser $edge --screenshots .runtime/phase9/final-recordings --port 18785
.venv/Scripts/python -m tests.browser_frontend --live --record technical --driver $driver --browser $edge --screenshots .runtime/phase9/final-recordings --port 18786
```

The recordings are local files named `showcase.webm` and `technical.webm` in the ignored output directory. The clips show model-backed content. Review publication rights before sharing. [Third-party terms](../../THIRD_PARTY_NOTICES.md) · [Delivery validation](../benchmarks/delivery-validation.md)
