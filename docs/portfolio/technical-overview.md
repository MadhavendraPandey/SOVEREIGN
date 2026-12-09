# Technical overview

## Problem and reference systems

Maintenance decisions often cross asset registers, versioned service records, inventory and approvals. A useful system preserves permission and provenance across that handoff. Palantir Foundry and AIP are commercial references for connecting organisational objects, data and operational action. SOVEREIGN adopts the typed ontology and traceable-action concepts in a custom local design. [Palantir architecture centre](https://www.palantir.com/docs/foundry/architecture-center/) · [Reference analysis](../research/palantir-analysis.md)

The Indian Navy's public iDEX DISC 14 challenge describes a sovereign multimodal foundation-model programme. Its public themes include controlled deployment, curated data, relevant knowledge retrieval, evaluation, security and governance. SOVEREIGN demonstrates small administrative analogues such as permission-scoped service records and local inference. Its synthetic labels carry no government classification. Training, multimodal operation, deployment accreditation and tender acceptance are outside the project boundary. The challenge detail and commercial reference were reachable during Phase 9 source verification. [iDEX challenge detail](https://www.idex.gov.in//challenges-cpt/aTF6a2VDcDl2VGZFemI0eTEyY1lxZz09OjptajBlR0hubm50ZkVCNjdrMUY5NGN3PT0=) · [Requirement mapping](../research/defence-requirements.md)

## Engineering choices

| Layer | Shipped integration and trade-off |
|---|---|
| Data and ontology | SQLite provides a lightweight, transactional store for domain-qualified objects, typed links, source versions, receipts and stock. Bounded SQL graph traversal works at the measured scope. One host and a single local database remain practical limits. |
| AI integration | An Ollama adapter pins the model manifest digest, constrains destination and deadlines, and validates returned JSON. FTS5 plus optional local embeddings ranks current authorized chunks. The user can inspect quoted evidence. Citation membership and verified quotations still leave semantic answer-quality risk. |
| Operational workflows | Five explicit definitions execute typed tools under caller and agent policy. Only the maintenance request produces an operational record, after independent review of the exact revisions and proposal digest. The application never drives equipment. |
| Security and audit | Session and business authorization are server-owned. Compartment grants, domain and document allowlists determine evidence visibility. A transaction joins the decision, work order and integrity-checkable audit. Independent checkpoint custody remains an operator task. |
| Deployment and verification | Flask, Waitress and a native Jinja/JavaScript frontend run on a trusted Windows host. Hash-locked wheels support offline install. Browser and application tests exercise both fixtures. Pydantic Evals scores fixed defensive cases in a separate developer environment. |

## Provenance

SOVEREIGN's custom implementation covers the fixture loader, ontology, retrieval policy, Ollama adapter, fixed agent execution, approval transaction, audit chains and product views. Third-party packages supply the web framework, HTTP hosting, storage engine, model runtime, evaluation framework and browser tooling. External reference documents supplied design context. AI assistance contributed to implementation, documentation and test development. In an interview, distinguish the project's capabilities from implementation work you personally authored, reviewed or reproduced. [Decision record](../decisions/baseline.md) · [Asset and dependency notices](../../THIRD_PARTY_NOTICES.md)

[Source architecture](../../ARCHITECTURE.md) · [System diagrams](../architecture/system-diagrams.md) · [Limitations](known-limitations.md)
