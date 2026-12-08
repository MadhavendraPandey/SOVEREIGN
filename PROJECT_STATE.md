# Project state · 8 December 2026

**Current milestone.** Phase 3 as requested by the owner, Sovereign AI and RAG. The trusted data foundation remains the preceding checkpoint. Governed work orders remain a separate milestone. [Roadmap](ROADMAP.md)

| Topic | State |
|---|---|
| Implemented | Digest-pinned Ollama registry and chat selection, atomic text/Markdown chunking, FTS5 and persisted local embeddings, semantic and hybrid ranking, provenance, document allowlists and classification-aware ontology queries, validated SSE, private AI sessions, and per-run timing and token metrics. |
| Authorization | The app checks domain membership, compartments, allowlists, graph relationships and active revisions before dispatch. The bounded send is serialized with policy writes. The stream and history recheck access before releasing evidence. [Design](docs/architecture/rag.md) · [API](docs/architecture/api-v1.md) |
| Verification | Native Windows test suite, live local Ollama through Waitress, migration from schema 1, model payload capture with different grants, retrieval and generation timings, and fixture-quality evaluation. [Acceptance status](ACCEPTANCE.md) · [Results](docs/benchmarks/rag.md) |
| Model deployment | The existing shared Ollama port refused connections during inspection. Validation used an isolated local process and hash-verified copies of the existing Qwen 2.5 3B and EmbeddingGemma artifacts. Local model activation is explicit in application configuration. |
| Known limits | The lightweight chat model leaves AC-06 open at 14/20 correct answers and 9/10 correct abstentions. A verbatim authorized quotation can still fail to answer the question. The corpus uses plain text and Markdown carried by synthetic JSON. Exact vectors are for the bounded single-host deployment. Hosted CI and the final full-scale and disconnected acceptance gates remain pending. |
| Next work | Improve grounded answer relevance on a separate held-out corpus, then rerun the full quality gate. Governed work orders and the final release evaluation can proceed as separately approved work. |

The hash-pinned Windows and Linux Python environments gained no runtime dependencies. Use the [development setup](docs/architecture/development.md) and [model registry guide](docs/architecture/rag.md) to run the application.
