# Role-specific CV wording

Use these as project descriptions. Add a personal action verb only for a contribution you can substantiate. Describe relevant AI-assisted work accurately, including where you verified generated code, tests or documentation. Every scenario uses synthetic data.

## AI Security Intern

**SOVEREIGN · Local AI security and governed retrieval**

A synthetic operations platform with scoped local retrieval, validated outputs and accountable actions.

- Permission filtering intersects organisation, capability, compartment and document grants before model dispatch.
- Closed output validation verifies citation membership and current evidence visibility.
- Forty-two fixed defensive assurance cases matched expected outcomes on the documented test scope.

**Keywords** · Ollama, RAG, Pydantic Evals, authorization, evaluation

**Evidence** · [RAG](../architecture/rag.md) · [Assurance](../security/phase-5.md)

## AI Red Teaming Intern

**SOVEREIGN · Defensive AI assurance in a synthetic lab**

A case-based evaluation environment for testing application-enforced AI and agent controls.

- Versioned fixtures capture expected and observed outcomes for access isolation, untrusted document instructions and malformed model output.
- A test adapter checks selected model-bound payloads for restricted fixture canaries.
- Approval and fixed tool policy cases verify handling of unauthorized operations in the controlled app.

**Keywords** · AI assurance, synthetic evaluation, model-boundary checks, agent permissions

**Evidence** · [Case manifest](../security/assurance-cases.json) · [Observed results](../security/phase-5-results.json)

## Cybersecurity Engineering Intern

**SOVEREIGN · Scoped access and integrity-checkable audit**

A local Flask application with server-owned identity, protected state changes and review evidence.

- Revocable sessions combine role permissions with domain, object and compartment enforcement.
- Audit chaining links canonical events and enables comparison against an independent checkpoint.
- Atomic approval tests exercise self-approval denial, stale evidence, retries and rollback.

**Keywords** · RBAC, ABAC, CSRF, SQLite, hash chaining, audit

**Evidence** · [Controls](../../SECURITY.md) · [Workflow tests](../../tests/test_workflows.py)

## AI Engineering Intern

**SOVEREIGN · Local retrieval-augmented maintenance assistant**

Source-grounded query and draft generation using a pinned Ollama model.

- Current authorized chunks are ranked with FTS5 and optional local embeddings.
- Model response validation and retained-session checks preserve reference and document policy.
- Live browser journeys demonstrate a verified quotation and governed proposal. A frozen corpus separately exposes answer-quality limits.

**Keywords** · RAG, Ollama, SQLite FTS5, embeddings, structured output, Playwright

**Evidence** · [Retrieval code](../../sovereign/retrieval.py) · [Frozen evaluation](../benchmarks/retrieval-quality.md)

## Backend Engineering Intern

**SOVEREIGN · Transactional maintenance operations backend**

A Flask and SQLite platform with typed entities, policy-filtered APIs and local operational workflows.

- Versioned ingestion tracks source revisions and per-object import receipts in atomic transactions.
- The approval transaction joins an exact proposal, separate decision, work order and audit event.
- Hash-locked Windows installation and 77 Python regression tests support reproducible local delivery.

**Keywords** · Python, Flask, SQLite, schema migrations, Waitress, transactional integrity

**Evidence** · [Data contracts](../architecture/contracts.md) · [Delivery results](../benchmarks/delivery-validation.md)

## Defence Software Engineering Intern

**SOVEREIGN · Fictional aerospace maintenance administration**

A portfolio prototype for traceable maintenance decisions using invented, non-operational records.

- Scoped equipment, source and classification links support evidence review in a fictional ground workshop.
- Independent review binds work-order creation to an exact proposal, current revisions and an auditable human decision.
- Offline wheel installation and loopback demonstrations are recorded with remaining qualification gates.

**Keywords** · disconnected deployment, provenance, ontology, human approval, software assurance

**Evidence** · [Aerospace walkthrough](../demo/aerospace-walkthrough.md) · [Disconnected evidence](../benchmarks/disconnected-deployment.md)
