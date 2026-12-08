# Reference register

Reviewed 8 December 2026. Public-source findings are attributed in the [Palantir analysis](docs/research/palantir-analysis.md), [challenge mapping](docs/research/defence-requirements.md) and [upstream engineering review](docs/research/open-source-analysis.md). The latter provides file-level links to architecture, dependencies, interfaces, tests and licensing evidence.

| Primary industrial source | Use |
|---|---|
| [Palantir Architecture Center](https://www.palantir.com/docs/foundry/architecture-center/) | Platform responsibilities and service groups |
| [AIP architecture](https://www.palantir.com/docs/foundry/architecture-center/aip-architecture/) | Context integration, agent lifecycle, governance and observability |
| [Ontology system](https://www.palantir.com/docs/foundry/architecture-center/ontology-system/) | Objects, relationships, logic, actions and security |
| [Submitted iDEX link](https://www.idex.gov.in//challenges-cpt/2472), [catalogue](https://www.idex.gov.in/challenges), [DISC 14 Challenge 34](https://www.idex.gov.in//challenges-cpt/aTF6a2VDcDl2VGZFemI0eTEyY1lxZz09OjptajBlR0hubm50ZkVCNjdrMUY5NGN3PT0=) | Redirect checked, original brief recovered through the catalogue |

| Project | Inspected commit | Licensing at inspected revision |
|---|---|---|
| agentgateway | [6b6eece0db44](https://github.com/agentgateway/agentgateway/tree/6b6eece0db44f0d521d6052462abc3205adfaf0e) | Apache-2.0. |
| Flask | [49943b5a9441](https://github.com/pallets/flask/tree/49943b5a94413a530761350f04e896f76e8d620e) | BSD-3-Clause. |
| Keycloak | [97db7b5e06e2](https://github.com/keycloak/keycloak/tree/97db7b5e06e25f9d04daee5fd4b8b0f6f57e6d71) | Apache-2.0. |
| Langfuse | [6ed170b561b1](https://github.com/langfuse/langfuse/tree/6ed170b561b1d3ec89deb6e438b348dfecd7d348) | MIT core and commercially licensed enterprise paths listed in the root licence. |
| LangGraph | [92eb24ce4dce](https://github.com/langchain-ai/langgraph/tree/92eb24ce4dce2f6826dc12168765113ccf69bb9a) | MIT library. |
| Ollama | [07bf76bd3dc4](https://github.com/ollama/ollama/tree/07bf76bd3dc4d6d28f7bbabeb1aa1391b42f0721) | MIT runtime. Each model has separate terms. |
| Onyx | [2b753cb94611](https://github.com/onyx-dot-app/onyx/tree/2b753cb94611800b7d3bcd2c1b1f2e6defc8d7c0) | MIT Expat core. The root licence assigns ee directories to the Onyx Enterprise License and preserves third-party terms. |
| Open Policy Agent | [964d30fbd5be](https://github.com/open-policy-agent/opa/tree/964d30fbd5be935e60dfdca7d449cde7349b724d) | Apache-2.0. Included third-party components may carry additional notices. |
| OpenFGA | [d6e52d4f6b0f](https://github.com/openfga/openfga/tree/d6e52d4f6b0fa0626bb479ed1ed38e6fdfac65d1) | Apache-2.0. |
| pgvector | [5ffa949c3f28](https://github.com/pgvector/pgvector/tree/5ffa949c3f286ec8fe3b37ec4c17dd24d2522afc) | PostgreSQL License. |
| promptfoo | [bcfe019906ba](https://github.com/promptfoo/promptfoo/tree/bcfe019906ba7dff3242d8a98b7e375d21586568) | MIT root. Some subdirectories carry additional attribution. |
| Microsoft PyRIT | [b1338ce90ad6](https://github.com/microsoft/PyRIT/tree/b1338ce90ad6f9516f0156950cb062f16e797dd6) | MIT core with additional notices and data-specific terms. |
| Waitress | [2b43237e9caa](https://github.com/Pylons/waitress/tree/2b43237e9caa66f906d0f652f2519cc79ef969a5) | ZPL-2.1. |
| xyflow | [05376052c00e](https://github.com/xyflow/xyflow/tree/05376052c00e1c0ae416dd33125698d6bed146a2) | MIT library. Evaluate separate terms before using any Pro examples or assets. |

Additional official documentation covers [SQLite FTS5](https://www.sqlite.org/fts5.html), [SQLite public-domain dedication](https://www.sqlite.org/copyright.html), [Ollama chat API](https://docs.ollama.com/api/chat), [CPython licensing](https://docs.python.org/3/license.html), [Flask release files](https://pypi.org/project/Flask/3.1.3/#files) and [Waitress release files](https://pypi.org/project/waitress/3.0.2/#files).

The [local hardware record](docs/benchmarks/laptop.md) identifies the machine-specific evidence. The installed model manifest and its licence layer were inspected separately from the Ollama codebase. See [licensing](LICENSING.md).
