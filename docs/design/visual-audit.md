# Phase 10A visual audit

Baseline `68c67e5` · Edge 158.0.4370.61 · 1440 × 900 · synthetic Industrial and Workshop fixtures

The baseline was captured from the unchanged application before editing the interface. The review used a 25-view baseline contact sheet and native-size inspection of representative workspaces through the design passes. Product controls and data were exercised through actual browser routes. [Before captures](../screenshots/phase10a/before) · [Comparison index](../benchmarks/visual-validation.md)

| Priority | Observed baseline defect | Refinement |
|---|---|---|
| P1 | Sign-in displayed the workspace rail and breadcrumb. The password field offered no visibility control. A failed sign-in left the form. | Standalone authentication layout, a keyboard-operated reveal control, progress feedback and an inline error with a fresh sign-in challenge. |
| P1 | The overview was mainly a short asset list. Evidence coverage, stock shortages, review state and supporting records required separate visits. | Add a scoped evidence meter, numeric shortfall and approval summaries, linked maintenance priorities, recent activity and an equipment evidence list. |
| P1 | The graph looked like a flat series of related cards. Connector marks did not communicate edge direction and selected details appeared below the canvas. | Route permitted incoming and outgoing relationships with directional lines. Use typed, labelled nodes and an adjacent inspector that changes on selection. |
| P1 | On compact screens the navigation consumed the first screen and the brand, search and session actions competed for space. | Collapse the rail at compact widths, preserve its keyboard toggle, give search its own row and keep profile actions attached to the header. |
| P2 | AI analysis used most of the centre pane for controls while quotations appeared in a narrow side panel. | Separate sessions from the question composer and move verified quotations to the primary reading pane. Place classification and linked records in the context pane. |
| P2 | Workflows, approval queues and audit records used nearly equal column widths. Events were hard to scan without expanding individual payloads. | Use a run configuration and detail workbench, a review-prioritised queue and a sequence-labelled audit timeline with selected-run and chain states. |
| P2 | Catalogue filters, notifications, document reading and model checks had inconsistent focus, spacing and state styling. | Shared controls, labelled classification and read states, distinct row geometry, compact action groups and readable document typography. |
| P3 | Colour and type rules were layered over the earlier cold-colour theme. The wordmark, favicon and sign-in geometry used unrelated forms. | Consolidate the palette and interaction tokens. Use one original angular mark in the favicon, full lockup and compact shell. |

## Visual references

The public reference review focused on object-to-detail navigation in Foundry, Linear's sidebar and hierarchy changes, and Carbon's type scale and data-visualization accessibility. Bloomberg Terminal keyboard conventions informed the command palette and consistent placement of operational actions. SOVEREIGN uses its own templates, typography, SVG geometry and fixture data. [Foundry Object Explorer](https://www.palantir.com/docs/foundry/object-explorer/overview/) · [Linear interface redesign](https://linear.app/now/how-we-redesigned-the-linear-ui) · [Bloomberg Terminal keyboard reference](https://en.wikipedia.org/wiki/Bloomberg_Terminal#Keyboard) · [Carbon data visualization](https://carbondesignsystem.com/data-visualization/overview/) · [Carbon typography](https://carbondesignsystem.com/elements/typography/overview/)
