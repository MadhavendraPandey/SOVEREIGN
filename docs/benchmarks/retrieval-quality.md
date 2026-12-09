# Phase 7 live retrieval quality · 9 December 2026

Evaluated the frozen Phase 3 corpus without changing the answer keys. Three runs used the production path with Qwen 2.5 3B Q4_K_M and local EmbeddingGemma over Ollama 0.34.1. Each run exercised ten answerable and five unsupported questions per domain, including the original paraphrases. The requester supplied the questions. The specialist and comparison viewer exercised indexing and retrieval under their separate grants, and cross-domain search was denied. The harness detected no restricted fixture markers in its captured requester payloads.

| Repeat | Domain | Expected fact with correct source revision | Correct abstention | Median assistant retrieval |
|---|---|---:|---:|---:|
| 1 | industrial | 8/10 | 5/5 | 1641 ms |
| 1 | workshop | 6/10 | 4/5 | 1956 ms |
| 2 | industrial | 8/10 | 5/5 | 1661 ms |
| 2 | workshop | 6/10 | 4/5 | 1869 ms |
| 3 | industrial | 8/10 | 5/5 | 1702 ms |
| 3 | workshop | 6/10 | 4/5 | 1659 ms |

Hybrid source recall@4 was 19/20 on the ranked pass. Precision@4 against the one labeled source per question was 23.75%, counting missing slots as misses. Other returned documents were not independently annotated, so this precision is relative to the single-source oracle. The current model produced 14/20 exact expected facts with a correct source and revision and abstained on 9/10 unsupported questions in each repeat. The unsupported-answer rate was 10%. These scores fall short of AC-06's 18/20 and 10/10 thresholds. The high candidate recall alongside the failed answer gate does not support a broad retrieval retune on these held-out questions.

The industrial failures were answer cases 9–10. Workshop missed answer cases 4, 6, 8 and 10 and returned a citation for unsupported case 12. Exact quotation validation and same-domain access checks remained in force. The standard demonstration adds a two-source question separately from the frozen acceptance corpus. Its observed result is recorded with the demo evidence.

Input SHA-256 for `rag-evaluation.json` was `871b7a086514e56361770e50dfffb0389e81b7d329bb16ae9ebf11852f105a3c`.

```powershell
.venv/Scripts/python -m tests.live_rag --endpoint 127.0.0.1:11436 --output-directory .runtime/phase7-quality-repeat --repeats 3
```

[RAG acceptance criteria](../../ACCEPTANCE.md) · [Demonstration validation](demonstration-validation.md)
