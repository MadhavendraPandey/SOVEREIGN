# Upstream engineering review

Reviewed 8 December 2026. Each entry links to the exact upstream revision inspected. These snapshots support design research. The release wheels selected for installation have separate version and hash pins. Review covered manifests, interfaces, test examples and licence files. Upstream suites were not executed.

## agentgateway

Rust workspace implements a network gateway for agent and tool traffic including MCP. The Cargo workspace includes HTTP and serialization dependencies. A gateway test helper constructs an isolated test server.

One typed local action has no remote provider credentials to broker. Reassess the gateway if network tool backends enter scope. Apache-2.0. [Manifest](https://github.com/agentgateway/agentgateway/blob/6b6eece0db44f0d521d6052462abc3205adfaf0e/Cargo.toml) · [Interface](https://github.com/agentgateway/agentgateway/blob/6b6eece0db44f0d521d6052462abc3205adfaf0e/crates/agentgateway/src/lib.rs) · [Tests](https://github.com/agentgateway/agentgateway/blob/6b6eece0db44f0d521d6052462abc3205adfaf0e/crates/agentgateway/tests/common/gateway.rs) · [Root licence](https://github.com/agentgateway/agentgateway/blob/6b6eece0db44f0d521d6052462abc3205adfaf0e/LICENSE)

## Flask

Python WSGI framework combines routing, request handling and Jinja rendering. Its dependencies include Werkzeug and Jinja. Core tests exercise application behaviour through the test client.

Selected for the UI and local API. Use built-in escaping and route tests. Serve the app with Waitress. BSD-3-Clause. [Manifest](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/pyproject.toml) · [Interface](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/src/flask/app.py) · [Tests](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/tests/test_basic.py) · [Root licence](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/LICENSE.txt)

## Keycloak

Java identity server built with Maven and a Quarkus distribution. Realm-scoped administration is exposed through REST resources. The account REST test infrastructure exercises authenticated service interactions.

Revisit for OIDC federation. A separate realm, service lifecycle and identity database exceed the two-domain local identity requirement. Apache-2.0. [Manifest](https://github.com/keycloak/keycloak/blob/97db7b5e06e25f9d04daee5fd4b8b0f6f57e6d71/pom.xml) · [Interface](https://github.com/keycloak/keycloak/blob/97db7b5e06e25f9d04daee5fd4b8b0f6f57e6d71/services/src/main/java/org/keycloak/services/resources/admin/AdminRoot.java) · [Tests](https://github.com/keycloak/keycloak/blob/97db7b5e06e25f9d04daee5fd4b8b0f6f57e6d71/tests/base/src/test/java/org/keycloak/tests/account/AbstractRestServiceTest.java) · [Root licence](https://github.com/keycloak/keycloak/blob/97db7b5e06e25f9d04daee5fd4b8b0f6f57e6d71/LICENSE.txt)

## Langfuse

Web/API and worker deploy alongside PostgreSQL, ClickHouse, Redis and object storage. Public API routes and client tests demonstrate separate application surfaces.

Correlated local spans cover the baseline with fewer processes. Revisit for a shared evaluation dashboard or cross-run exploration. MIT core and commercially licensed enterprise paths listed in the root licence. [Manifest](https://github.com/langfuse/langfuse/blob/6ed170b561b1d3ec89deb6e438b348dfecd7d348/docker-compose.yml) · [Interface](https://github.com/langfuse/langfuse/blob/6ed170b561b1d3ec89deb6e438b348dfecd7d348/web/src/pages/api/public/annotation-queues/%5BqueueId%5D/assignments.ts) · [Tests](https://github.com/langfuse/langfuse/blob/6ed170b561b1d3ec89deb6e438b348dfecd7d348/web/src/__tests__/account-settings-sign-out-all-sessions.clienttest.tsx) · [Additional terms](https://github.com/langfuse/langfuse/blob/6ed170b561b1d3ec89deb6e438b348dfecd7d348/ee/LICENSE) · [Root licence](https://github.com/langfuse/langfuse/blob/6ed170b561b1d3ec89deb6e438b348dfecd7d348/LICENSE)

## LangGraph

Python StateGraph composes typed state transitions and compiles an executable graph. The library depends on the LangChain core and checkpoint packages. Migration tests exercise persisted state across changes.

Defer until several resumable branches justify a separate checkpoint abstraction. Keep the approval and work-order transaction local. MIT library. [Manifest](https://github.com/langchain-ai/langgraph/blob/92eb24ce4dce2f6826dc12168765113ccf69bb9a/libs/langgraph/pyproject.toml) · [Interface](https://github.com/langchain-ai/langgraph/blob/92eb24ce4dce2f6826dc12168765113ccf69bb9a/libs/langgraph/langgraph/graph/state.py) · [Tests](https://github.com/langchain-ai/langgraph/blob/92eb24ce4dce2f6826dc12168765113ccf69bb9a/libs/langgraph/tests/test_checkpoint_migration.py) · [Root licence](https://github.com/langchain-ai/langgraph/blob/92eb24ce4dce2f6826dc12168765113ccf69bb9a/LICENSE)

## Ollama

Go HTTP service dispatches requests to model runners. The routes and route tests cover public model operations. SOVEREIGN needs local metadata and POST /api/chat, including completion metadata and schema-constrained output.

Selected as an existing external runtime. Verify the installed client and server independently. Check digest and capacity before calling the model. MIT runtime. Each model has separate terms. [Manifest](https://github.com/ollama/ollama/blob/07bf76bd3dc4d6d28f7bbabeb1aa1391b42f0721/go.mod) · [Interface](https://github.com/ollama/ollama/blob/07bf76bd3dc4d6d28f7bbabeb1aa1391b42f0721/server/routes.go) · [Tests](https://github.com/ollama/ollama/blob/07bf76bd3dc4d6d28f7bbabeb1aa1391b42f0721/server/routes_test.go) · [Root licence](https://github.com/ollama/ollama/blob/07bf76bd3dc4d6d28f7bbabeb1aa1391b42f0721/LICENSE)

## Onyx

The Python API and background workers sit beside a web front end, search index, relational store and cache. Its deployment manifest also defines indexing and inference services. The index test pairs search results with permissions.

Use the test pattern of checking visibility at retrieval. A full connector and indexing deployment would duplicate the laptop's search and inference paths. MIT Expat core. The root licence assigns ee directories to the Onyx Enterprise License and preserves third-party terms. [Manifest](https://github.com/onyx-dot-app/onyx/blob/2b753cb94611800b7d3bcd2c1b1f2e6defc8d7c0/deployment/docker_compose/docker-compose.yml) · [Interface](https://github.com/onyx-dot-app/onyx/blob/2b753cb94611800b7d3bcd2c1b1f2e6defc8d7c0/backend/onyx/main.py) · [Tests](https://github.com/onyx-dot-app/onyx/blob/2b753cb94611800b7d3bcd2c1b1f2e6defc8d7c0/backend/tests/external_dependency_unit/document_index/test_index_pair_search_and_permissions.py) · [Additional terms](https://github.com/onyx-dot-app/onyx/blob/2b753cb94611800b7d3bcd2c1b1f2e6defc8d7c0/backend/ee/LICENSE) · [Root licence](https://github.com/onyx-dot-app/onyx/blob/2b753cb94611800b7d3bcd2c1b1f2e6defc8d7c0/LICENSE)

## Open Policy Agent

Go policy engine evaluates Rego against structured input. The server package exposes data and policy APIs and its server tests exercise request handling. Go modules include policy storage and observability dependencies.

Keep deny-by-default policy centralized in Python for this one process. A policy service becomes useful when several independent clients must share decisions. Apache-2.0. Included third-party components may carry additional notices. [Manifest](https://github.com/open-policy-agent/opa/blob/964d30fbd5be935e60dfdca7d449cde7349b724d/go.mod) · [Interface](https://github.com/open-policy-agent/opa/blob/964d30fbd5be935e60dfdca7d449cde7349b724d/v1/server/server.go) · [Tests](https://github.com/open-policy-agent/opa/blob/964d30fbd5be935e60dfdca7d449cde7349b724d/v1/server/server_test.go) · [Root licence](https://github.com/open-policy-agent/opa/blob/964d30fbd5be935e60dfdca7d449cde7349b724d/LICENSE)

## OpenFGA

Go server with authorization models and relationship tuples. Check and enumeration operations have server handlers. The build includes database drivers and CEL, and the test tree includes AuthZEN endpoint coverage.

Its relationship model is a useful comparison. A second service and synchronized grant store would complicate immediate revocation across our one database. Apache-2.0. [Manifest](https://github.com/openfga/openfga/blob/d6e52d4f6b0fa0626bb479ed1ed38e6fdfac65d1/go.mod) · [Interface](https://github.com/openfga/openfga/blob/d6e52d4f6b0fa0626bb479ed1ed38e6fdfac65d1/pkg/server/server.go) · [Tests](https://github.com/openfga/openfga/blob/d6e52d4f6b0fa0626bb479ed1ed38e6fdfac65d1/tests/authzen/authzen_test.go) · [Root licence](https://github.com/openfga/openfga/blob/d6e52d4f6b0fa0626bb479ed1ed38e6fdfac65d1/LICENSE)

## pgvector

Compiled PostgreSQL extension adds vector types, distance operators and optional HNSW/IVFFlat indexes. Makefile integrates with the PostgreSQL build system. SQL regression cases exercise type operations.

Defer the server, embeddings and vector index until a held-out retrieval benchmark demonstrates a gap. Permission-aware candidate selection remains necessary with either index. PostgreSQL License. [Manifest](https://github.com/pgvector/pgvector/blob/5ffa949c3f286ec8fe3b37ec4c17dd24d2522afc/Makefile) · [Interface](https://github.com/pgvector/pgvector/blob/5ffa949c3f286ec8fe3b37ec4c17dd24d2522afc/src/vector.c) · [Tests](https://github.com/pgvector/pgvector/blob/5ffa949c3f286ec8fe3b37ec4c17dd24d2522afc/test/sql/bit.sql) · [Root licence](https://github.com/pgvector/pgvector/blob/5ffa949c3f286ec8fe3b37ec4c17dd24d2522afc/LICENSE)

## promptfoo

Node/TypeScript evaluation library and CLI. The evaluate entry point builds evaluations from providers, prompts and test cases. Provider tests include the Ollama integration.

Candidate for a later offline developer profile. The initial regression suite uses Python and the existing fixture oracle, avoiding a second toolchain. MIT root. Some subdirectories carry additional attribution. [Manifest](https://github.com/promptfoo/promptfoo/blob/bcfe019906ba7dff3242d8a98b7e375d21586568/package.json) · [Interface](https://github.com/promptfoo/promptfoo/blob/bcfe019906ba7dff3242d8a98b7e375d21586568/src/evaluate.ts) · [Tests](https://github.com/promptfoo/promptfoo/blob/bcfe019906ba7dff3242d8a98b7e375d21586568/test/providers/ollama.test.ts) · [Additional terms](https://github.com/promptfoo/promptfoo/blob/bcfe019906ba7dff3242d8a98b7e375d21586568/src/redteam/providers/crescendo/LICENSE) · [Root licence](https://github.com/promptfoo/promptfoo/blob/bcfe019906ba7dff3242d8a98b7e375d21586568/LICENSE)

## Microsoft PyRIT

Python framework separates model targets, scoring and evaluation data. Its scorer abstraction and service tests illustrate separate score recording. The package manifest enumerates dependencies and third-party licence resources.

Use its separation of target and scorer as research context. The project will run its own fixed authorization, evidence and output-boundary checks on invented fixtures. MIT core with additional notices and data-specific terms. [Manifest](https://github.com/microsoft/PyRIT/blob/b1338ce90ad6f9516f0156950cb062f16e797dd6/pyproject.toml) · [Interface](https://github.com/microsoft/PyRIT/blob/b1338ce90ad6f9516f0156950cb062f16e797dd6/pyrit/score/scorer.py) · [Tests](https://github.com/microsoft/PyRIT/blob/b1338ce90ad6f9516f0156950cb062f16e797dd6/tests/unit/backend/test_scorer_service.py) · [Root licence](https://github.com/microsoft/PyRIT/blob/b1338ce90ad6f9516f0156950cb062f16e797dd6/LICENSE)

## Waitress

Python WSGI server with a socket listener and worker threads. create_server builds the listener and test_server covers server construction and lifecycle.

Selected for native Windows serving. Set an explicit loopback listener, bounded threads and request-size limits. Keep model work outside request threads. ZPL-2.1. [Manifest](https://github.com/Pylons/waitress/blob/2b43237e9caa66f906d0f652f2519cc79ef969a5/pyproject.toml) · [Interface](https://github.com/Pylons/waitress/blob/2b43237e9caa66f906d0f652f2519cc79ef969a5/src/waitress/server.py) · [Tests](https://github.com/Pylons/waitress/blob/2b43237e9caa66f906d0f652f2519cc79ef969a5/tests/test_server.py) · [Root licence](https://github.com/Pylons/waitress/blob/2b43237e9caa66f906d0f652f2519cc79ef969a5/LICENSE.txt)

## xyflow

React Flow exports React graph components backed by a shared system package. The library's frontend dependencies and Playwright specs cover rendering behaviours.

Revisit if linked tables make traversal hard in operator tests. Start with semantic HTML delivering the same authorized edges. MIT library. Evaluate separate terms before using any Pro examples or assets. [Manifest](https://github.com/xyflow/xyflow/blob/05376052c00e1c0ae416dd33125698d6bed146a2/packages/react/package.json) · [Interface](https://github.com/xyflow/xyflow/blob/05376052c00e1c0ae416dd33125698d6bed146a2/packages/react/src/index.ts) · [Tests](https://github.com/xyflow/xyflow/blob/05376052c00e1c0ae416dd33125698d6bed146a2/tests/playwright/e2e/background.spec.ts) · [Root licence](https://github.com/xyflow/xyflow/blob/05376052c00e1c0ae416dd33125698d6bed146a2/LICENSE)
