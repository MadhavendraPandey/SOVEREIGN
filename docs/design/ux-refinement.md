# UX refinement

| Workspace | Interaction and presentation |
|---|---|
| Authentication | Dedicated local sign-in, inline generic failure, password visibility toggle, submit state and development demo help. The existing CSRF, authentication and admission controls still handle the request. |
| Workspace shell | Permission-filtered link groups, active state, breadcrumbs, authorised workspace picker, profile and sign-out. Compact widths collapse the navigation. The command dialog accepts arrow keys, Enter and Escape and returns focus to the opener. |
| Operations | Evidence coverage, inventory gaps, owned pending requests or reviewer work queue, recent scoped workflow events and equipment readiness evidence. Current source coverage and stock are separate from machine health. |
| Intelligence | Sessions and run history, a primary question and quotation workspace and a subject context panel. Only the established validated, evidence-backed output is rendered. Retained history is rechecked by the server. |
| Graph and ontology | Directed relations, shape-independent entity labels, typed accents, visible scope counts, selected-record inspector, search, relation filters, list mode, bounded zoom and full-screen. The canvas presents direct relations. The existing relationship list carries the wider authorised traversal. |
| Catalogue, sources and lineage | Dedicated document index, labelled classification, scope-aware tables, readable source text and explicit revision and workflow links. |
| Governance | Workflow steps remain inspectable under the run, the review queue foregrounds pending proposals, and audit uses a selected-run timeline with chain status and expandable payloads. |
| Administration | Security findings and verified artifacts are separate from runtime health. Model, access and notification views expose direct actions and descriptive states appropriate to the current role. |

The desktop graph viewport can be resized vertically. On small screens it uses a stacked layout with native scrolling, with list mode and readable text relationships still available. Session history retains verified quotations and run metadata. It does not store a transcript of raw model responses or add a Markdown output format. [Architecture and validation](../benchmarks/visual-validation.md)
