# UX refinement

| Workspace | Interaction and presentation |
|---|---|
| Authentication | Dedicated local sign-in, inline generic failure, password visibility toggle, submit state and development demo help. The existing CSRF, authentication and admission controls still handle the request. |
| Workspace shell | Sign-in opens the first authorised dashboard, Security Assurance for auditor-only accounts or Fixture Imports for importer-only accounts. The header shows a selector when more than one organisation is available and keeps the current role in the Profile menu. Global search respects every organisation's scope and preserves the selected workspace navigation on its results page. Compact widths retain collapsible navigation. |
| Operations | The single-organisation dashboard shows source excerpts for condition and maintenance, stock availability and shortages, owned active workflows, approval work for authorised reviewers and recent scoped activity. Detailed equipment rows are in Equipment and Data Explorer. |
| Intelligence | Sessions and run history, a primary question and quotation workspace and a subject context panel. Only the established validated, evidence-backed output is rendered. Retained history is rechecked by the server. |
| Graph and ontology | Directed relations, shape-independent entity labels, typed accents, visible scope counts, selected-record inspector, search, relation filters, list mode, bounded zoom and full-screen. The canvas presents direct relations. The existing relationship list carries the wider authorised traversal. |
| Catalogue, sources and lineage | Dedicated document index, labelled classification, scope-aware tables, readable source text and explicit revision and workflow links. |
| Governance | Workflow steps remain inspectable under the run, the review queue foregrounds pending proposals, and audit uses a selected-run timeline with chain status and expandable payloads. |
| Administration | Security findings and verified artifacts are separate from runtime health. Model, access and notification views expose direct actions and descriptive states appropriate to the current role. |

The desktop graph viewport can be resized vertically. On small screens it uses a stacked layout with native scrolling, with list mode and readable text relationships still available. Session history retains verified quotations and run metadata. It does not store a transcript of raw model responses or add a Markdown output format. [Architecture and validation](../benchmarks/visual-validation.md)
