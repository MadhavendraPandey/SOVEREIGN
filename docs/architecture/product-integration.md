# Product integration

Phase 8 connects existing records through Flask routes and Jinja workspaces. Authority comes from the same session, membership, compartment, document policy, workflow ownership and reviewer checks used by the API.

| Workspace | Entry and links |
|---|---|
| Unified search | `/search` spans the caller's memberships. Domain search narrows results to one workspace. Results group equipment, facilities, documents, current sources, work orders, permitted definitions, owned runs and owned execution audit events. Keyword evidence uses the existing policy-filtered retrieval query. |
| Command palette | Ctrl+K or Cmd+K opens available navigation and contextual actions. Starting a workflow, opening a report and linking lineage reuse the regular routes. Mutations remain on their existing authenticated forms and APIs. |
| Object lineage | An object links to its recorded versions, applicable import receipts, authorized source revision metadata and owned workflow runs. A work order links to its approval receipt when visible under current proposal policy. |
| Workflow and approval | Workflow result links open source revisions, reports, execution audit and proposal records. The approval record joins the persisted proposal, decision, work order and matching workflow event by their stored identifiers. Full run audit remains owner-scoped. |
| Notifications | The visible inbox projects pending approvals, maintenance request states, completed and failed runs, recorded shortages and explicit local endpoint observations. Run and proposal events come from their durable source tables. Read receipts are keyed by account, domain and event. Access is checked again before changing a receipt. |

Schema 005 captures each new object version and the object-to-import association on new imports. Its migration preserves current object versions as a baseline. Earlier name changes and import associations cannot be reconstructed from previous imports. Historical source digests are available as metadata while the current document remains visible. The existing current-revision preview rule remains in effect. Departments and supplier context remain documented facts within related sources.

Operational links point to authorized records by stable ID. Durable evidence remains local. [Reports](reporting.md) · [Administration](administration.md)
