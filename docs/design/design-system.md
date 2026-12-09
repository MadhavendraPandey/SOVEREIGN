# Design system

The shared stylesheet defines the surface, text, spacing, focus and interaction tokens. Use Cormorant Garamond for page titles and the brand lockup, Inter for body text and controls, and IBM Plex Mono for IDs, classified metadata and event sequences. All three fonts are bundled locally with their OFL notices.

| Role | Tokens |
|---|---|
| Background and navigation | Canvas `#090907`, rail `#100F0D` |
| Reading and elevation | Surface `#16130F`, elevated surface `#201A14` |
| Lines and selection | Bronze `#30271E`, earth brown `#6C5535`, selection `#33271D` |
| Text and action | Primary `#E7DFD0`, secondary `#999184`, amber `#B39073`, link and hover `#D4B798` |
| Semantic states | Success `#A4B99B`, warning `#D9B474`, danger `#E7A09B`, information `#A3BCC1` |
| Focus | Two-pixel ring `#E1C79D` with a three-pixel offset |

Base spacing uses a 4, 8, 12, 16, 24 and 32 px scale at the standard browser font size. Controls use the shared small-radius treatment and quiet borders. Default interaction transitions take 160 ms. Reduced-motion preferences disable the travel animation and cap transition duration.

| Pattern | Use |
|---|---|
| Page lead and command board | Editorial title, concise scope, actions with direct record destinations, then prioritized structured data. |
| Buttons and links | Amber primary buttons for the page action. Secondary controls and visibly underlined links take the user to contextual details. |
| Forms and states | Visible labels, native required and length constraints, generic server errors and targeted status feedback. Disabled controls retain their label. |
| Data tables and timelines | Tabular counts, accessible column headers and a labelled horizontal scroll region. Audit uses ordered sequences and selected-run state. |
| Dialogs and compact navigation | Native dialogs and disclosures with keyboard focus. The command dialog supports arrow movement and restores focus on close. |
| Graph and provenance | Shared local SVG iconography, typed and labelled nodes, direction markers, a bordered inspector and a list fallback for the same scoped relations. |
| Notifications and evidence | Text accompanies semantic colour. Supporting quotations and technical metadata have distinct layout and reading widths. |

Use the component closest to the actual task. Models and settings need key/value inspection. Reports use report sections and tables. Workflow and audit workspaces benefit from sequence and selection. [Brand guidelines](brand-guidelines.md) · [Accessibility](accessibility.md)
