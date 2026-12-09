# Sovereign AI and retrieval

The requested Phase 3 adds a local, read-only assistant to the trusted data foundation. Work-order actions remain on the separate delivery track in the [roadmap](../../ROADMAP.md).

## Enable local models

Run the native service alongside Ollama on a trusted Windows account. Review the registry and each model's terms before enabling it. Provision weights outside the app. The application uses only the configured Ollama listener and performs no service or model management.

```powershell
$env:SOVEREIGN_MODEL_REGISTRY = 'docs/architecture/models.example.toml'
$env:SOVEREIGN_OLLAMA_ENDPOINT = '127.0.0.1:11434'
.\.venv\Scripts\python.exe -m sovereign migrate
.\.venv\Scripts\python.exe -m sovereign serve
```

The registry defines reviewed aliases, exact tags and SHA-256 manifest digests. Chat aliases can be selected per AI session. One embedding model applies to an instance. A replacement digest uses a separate vector namespace and requires reindexing. The client checks live tags and residency before each call. A mismatched digest, remote model metadata or a different resident model denies dispatch. The app requests immediate release of its own cold loads. When the selected model is already resident, the app uses the service's configured residency. Concurrent independent Ollama callers can still race on load decisions. Set `OLLAMA_NO_CLOUD=1` on the model service under its owner's control for a local-only deployment. [Registry](models.example.toml) · [Ollama chat API](https://docs.ollama.com/api/chat) · [Embedding API](https://docs.ollama.com/api/embed)

Use native Windows to connect to the Windows loopback listener. In Docker, literal loopback is inside the container. The native Phase 3 inference adapter deliberately has no external or cross-container endpoint option. Compose can still perform keyword retrieval and run the Phase 1 features with the registry disabled.

### Verified project-local listener

Phase 6C used the installed Ollama 0.34.1 executable, the verified local Qwen 2.5 3B artifact and a separately launched project listener on `127.0.0.1:11436`. This is an explicit operator launch. SOVEREIGN startup still performs no service management. Use the reviewed project-local model store from the Phase 3 verification, or provision an equivalent store and run the model integrity check documented there before launch. [Phase 3 evidence](../benchmarks/rag.md)

In a dedicated PowerShell terminal, start the listener using the already provisioned workspace-local model store:

```powershell
$env:OLLAMA_HOST = '127.0.0.1:11436'
$env:OLLAMA_MODELS = (Resolve-Path .runtime/phase3-ollama/models).Path
$env:OLLAMA_NO_CLOUD = '1'
$env:OLLAMA_NUM_PARALLEL = '1'
& "$env:LOCALAPPDATA/Programs/Ollama/ollama.exe" serve
```

In the application terminal, use the same registry and native launch described above, with `SOVEREIGN_OLLAMA_ENDPOINT='127.0.0.1:11436'`. The separate endpoint keeps port 11434 available for the owner's PersonalAI service. [Phase 6C verification](../benchmarks/frontend-validation.md#phase-6c-live-ollama)

## Import, index and ask

Imports carry reviewed plain text or Markdown text in the existing synthetic JSON source envelope. The parser preserves paragraph boundaries and splits long paragraphs at sentence, whitespace or character boundaries. Each chunk has the source ID, immutable revision, ordinal, Unicode character range and revision hash. Phase 1 databases get a backfill on migration. Source replacement, FTS entries and deletion of old vectors commit together.

- An authenticated viewer can search in keyword mode immediately. Use `POST /api/v1/domains/{domain}/ai/index` in batches of up to eight to index visible current chunks. Call until `indexed` is zero. New or revised text is keyword-searchable immediately. Its vectors enter search after an authorized indexing call.
- Open an asset, facility or document and choose **Ask the local assistant**. Select a supported local chat model and ask an evidence-based question. The models never receive ontology nodes solely because they exist. A verified anchor scopes retrieval to the document, equipment, or equipment linked to the facility through visible relationships.
- A local administrator can require an explicit per-document allowlist with `python -m sovereign document-access industrial IND-D1 --readers IND-requester`. An empty `--readers` list denies all application readers. Use `--inherit` to restore compartment-based access. Being on an allowlist also requires domain membership and every relevant compartment. Imports that reference an allowlisted document require that allowlist too.

## Retrieval and output

SQLite FTS5 locates matching postings. Ranking uses term overlap on the caller's permitted records, so hidden documents do not change ranking through corpus-wide statistics. SQLite stores normalized float32 vectors by chunk and embedding digest. Exact cosine retrieval scans only authorized vectors for that digest. Reciprocal rank fusion combines both lists and limits the result to four. Hybrid falls back to keyword if a model is unavailable or there are no visible vectors. Semantic mode requires a working embedding model and indexed evidence.

Authorization applies in SQL across the domain, document allowlist, source and endpoint compartments, relationship and current revision. Immediately before the bounded loopback send, a short database transaction checks those dependencies again and serializes the send with policy writes. It releases before waiting for inference. Server-side checks control which bytes are sent. The model instructions guide evidence selection.

The model streams NDJSON into a bounded server-side buffer and returns structured evidence references and proposed quotations. The application accepts an excerpt only when it occurs verbatim in the referenced chunk and can be mapped to exact source offsets. It streams progress followed by checked citations and a terminal state over SSE. It rechecks permissions before releasing citations and serving history. Previous turns aren't fed back into the model. This avoids reusing evidence after permissions or revisions change. Permission revocation can prevent display and future sends after a request has gone out. Text already delivered to the trusted local model process cannot be recovered.

## Operational envelope

One embedding or generation request runs at a time per instance. Busy clients receive an explicit retry signal. The chat context defaults to 2,048 tokens with at most 224 generated tokens and a 60-second request budget. Each AI session is scoped to its creator, domain, selected model digest and optional ontology anchor. It expires after 24 hours. The most recent 100 accessible runs expose retrieval time, time to first upstream token, generation time, elapsed time, token counts and outcome. Questions and raw model responses are kept out of persisted run data. Admitted runs carry the response's request ID.

The assistant returns verified quotations. It cannot establish that a quotation fully answers every question. The live evaluation records both false abstention and unsupported answers. Supported source formats are text and Markdown within the JSON envelope. Binary documents, OCR, remote connectors and automated work-order actions remain outside this feature. The total corpus cap is 10,000 active chunks. Exact vector scans are intended for this small single-host deployment. [API](api-v1.md) · [Measurements](../benchmarks/rag.md)
