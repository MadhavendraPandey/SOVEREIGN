# Working on SOVEREIGN

Use [PROJECT_STATE.md](PROJECT_STATE.md) to identify the active phase. Phase 0 covers research, planning, fixture authoring and non-invasive feasibility checks. Begin application work when the owner requests the next phase.

- Work under the project root. Keep runtime state, credentials, virtual environments and model files out of version control. Add ignore rules before generating runtime artifacts. Use a project-local virtual environment and scratch database for tests.
- Treat the existing PersonalAI installation as independently owned. Use only the preconfigured loopback inference API during a live integration test. Never start, stop, upgrade, pull, prune or retune shared services as a side effect of application startup.
- Scope examples to invented facilities, office equipment and maintenance administration. Use fixture IDs in test traces. Do not import real corporate files, personnel data or operational defence records.
- Place authorization in application services and scoped repositories. Treat model output as untrusted. Exercise both an allowed and a denied path when changing a query, workflow or UI.
- Update the relevant requirement, evidence record and state when a design changes. Record exact inputs, versions, failures and the test actually run. Mark targets as pending until observed.
- Check file-level licences, package hashes and notices before introducing code or shipping artifacts. Keep original interface and documentation design. Record significant component changes in [decisions](docs/decisions/baseline.md).
