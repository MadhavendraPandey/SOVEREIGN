# Requirement traceability

Each row links a user requirement to its architectural owner, delivery phase and evidence. Gates are defined in [Acceptance](../../ACCEPTANCE.md). [Requirements](../../REQUIREMENTS.md) defines their scope.

| Requirement | Architectural responsibility | Gate | First phase with full gate evidence |
|---|---|---|---|
| R-01 · Data ingestion | Fixture importer and revision store | AC-01 | 1 |
| R-02 · Organisational ontology | Catalogue and type registry | AC-02 | 1 |
| R-03 · Knowledge graph | Scoped graph repository | AC-03 | 1 |
| R-04 · Identity and access | Session service and shared policy | AC-04 | 1 |
| R-05 · Permission-aware retrieval | Partitioned index and citation resolver | AC-05 | 2 |
| R-06 · Local inference and grounding | Ollama adapter and response validator | AC-06 | 2 |
| R-07 · Bounded agent orchestration | Durable jobs and bounded worker | AC-07 | 2 |
| R-08 · Authorized tools | Action registry and argument validator | AC-08 | 3 |
| R-09 · Human approval and workflows | Transaction coordinator and approval queue | AC-09 | 3 |
| R-10 · Audit logging | Transactional audit and checkpoint verifier | AC-10 | 3 |
| R-11 · AI observability | Local traces and scoped audit views | AC-11 | 2 |
| R-12 · Defensive evaluation | [Fixed Pydantic Evals cases and application regressions](../security/phase-5.md) | AC-12 | 5 |
| R-13 · Operator interface and demonstrations | Flask routes, Jinja templates and accessible controls | AC-13 | 4 |
| R-14 · Offline operation and laptop limits | Offline packaging and measured capacity | AC-14 | 4 |

Both fixture domains exercise every applicable gate. For the Navy challenge, only administrative analogues are in scope. Model training, restricted operational data and deployment accreditation have no portfolio acceptance claim. [Challenge mapping](defence-requirements.md)
