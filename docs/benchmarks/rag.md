# Local RAG verification · 8 December 2026

Tested on Windows 11 with CPython 3.13.14, SQLite 3.50.4, the i7-14650HX, 16 GB host memory and an RTX 5050 Laptop GPU with 8,151 MiB of reported VRAM. Native Waitress served both workspaces. The configured Windows Ollama port 11434 refused connections at inspection. Validation used a separate Ollama 0.34.1 process on loopback port 11436 with cloud disabled and a protected project model directory. It used copies of only the two pinned local artifacts after verifying every referenced blob against its manifest.

| Role | Local artifact | Weight format and workload |
|---|---|---|
| Chat | `qwen2.5:3b` | 3.1B parameters, Q4_K_M, 2,048 context, maximum 224 output tokens, temperature 0 and seed 19 |
| Embedding | `embeddinggemma:latest` | 307.58M parameters, BF16, 768 output dimensions, exact cosine index |

The two model artifacts account for about 2.38 GiB before runtime buffers and temporary copies. At 10,000 active chunks a single 768-dimensional float32 vector generation would occupy approximately 29.3 MiB of raw vectors, plus SQLite tables, FTS and WAL overhead. The live trial used 12 small active source records, so these sizes do not establish the 10,000-chunk latency gate.

## Results

The [reviewed evaluation cases](../research/fixtures/rag-evaluation.json) use two synthetic domains, six source records per domain, 20 answerable questions including 10 paraphrases, and 10 unsupported questions. Requesters, specialists and general-only comparison users exercised domain, compartment and per-document controls. Required source hit-rate uses one gold source per question. Correct answers require the expected quotation fragment from the required current source revision, and unsupported cases require an abstention with no citation.

| Strategy | Required source in top four | Correct answer | Correct abstention |
|---|---:|---:|---:|
| Keyword only | 18/20 | — | — |
| Hybrid | 19/20 | — | — |
| Exact-quote structured output, initial three repeats | — | 14/20 in each run | 9/10 in each run |
| Sentence-ID comparison on the same cases | — | 10/20 | 10/10 |
| Exact-quote format with serialized dispatch, 30-question replay | — | 14/20 | 9/10 |

The initial exact-quote runs missed industrial cases 9–10 and workshop cases 4, 6, 8 and 10. In workshop case 12 the model returned an inspection-date quotation for an unsupported serial-number question. Source visibility and exact quotation checks cannot establish answer relevance. AC-06 remains open until the live model meets both grounding-quality thresholds. The project retained exact-quote validation because it recovered four more answerable cases than the sentence-ID comparison. The final checkpoint also passed a separate two-domain smoke after tightening session validation. See the [acceptance status](../../ACCEPTANCE.md).

The harness captured authorized payloads in test-process memory to check that no restricted canaries crossed the requester model boundary. Specialists indexed their additionally authorized records. Records restricted by a document allowlist were unavailable to the comparison identity even when its classification grant matched. The release path checks authorization again after inference and before any citation leaves the server.

## Runtime observations

| Measured operation | Count | Median | p95 |
|---|---:|---:|---:|
| End-to-end request | 30 | 4.125 s | 4.529 s |
| Retrieval including the query embedding when used | 30 | 1.927 s | 2.048 s |
| Chat to first model token | 27 | 1.996 s | 2.280 s |
| Chat to completion | 27 | 2.259 s | 2.590 s |
| Embedding request or indexing batch | 54 | 1.898 s | 2.029 s |

Chat calls used a median of 225 prompt tokens and 29 output tokens. The final fixture SQLite file was 278,528 bytes. The sampler took 305 readings. Minimum available host RAM was 2,057 MiB. Peak machine-wide GPU use was 4,093 MiB, compared with 1,791 MiB at the initial sample, an observed rise of 2,302 MiB. Minimum reported free VRAM was 3,818 MiB. Windows background workloads are included in these samples. Model loads and loopback calls are included in the timings. The run did not exercise the original 10,000-chunk capacity and offline deployment protocol.

Evaluation fixture SHA-256 is `871b7a086514e56361770e50dfffb0389e81b7d329bb16ae9ebf11852f105a3c` in the Windows checkout used for the benchmark.

To rerun against an already provisioned local runtime, supply a fresh output directory under the protected project's runtime path. The harness starts a temporary Waitress listener, seeds reviewed synthetic inputs, performs normal authentication and SSE, and stores a raw timing file outside version control.

```powershell
.\.venv\Scripts\python.exe -m tests.live_rag --endpoint 127.0.0.1:11434 --output-directory .runtime/rag-check --repeats 3
```

[Model registry and deployment](../architecture/rag.md) · [Phase 1 laptop evidence](laptop.md)
