# Design system

The shared stylesheet defines the surface, text, spacing, focus and interaction tokens. Use Cormorant Garamond for page titles and the brand lockup, Inter for body text and controls, and IBM Plex Mono for IDs, classified metadata and event sequences. All three fonts are bundled locally with their OFL notices.

| Role | Light | Dark |
|---|---|---|
| Background and sidebar | `#F5F1E8` / `#EAE4D9` | `#090907` / `#100F0D` |
| Surface and elevated surface | `#FFFCF6` / `#EDE6DA` | `#16130F` / `#201A14` |
| Primary and secondary text | `#252019` / `#6D6559` | `#E7DFD0` / `#999184` |
| Accent and illumination | `#6C5535` / `#D6BB91` | `#B39073` / `#B39073` |
| Border and focus | `#D4C9B8` / `#775021` | `#30271E` / `#E1C79D` |

Base spacing uses a 4, 8, 12, 16, 24 and 32 px scale at the standard browser font size. Forms have quiet borders and small corner radii. The theme switch has a two-pixel focus ring and a 250 ms sliding thumb. Light is the first-visit default. A same-origin script reads the browser preference before the first paint. The public site and local workspace each have their own storage origin. [Shared palette and controls](../../sovereign/static/theme.css) · [Theme preference](../../sovereign/static/theme.js)

| Pattern | Use |
|---|---|
| Page lead and command board | Editorial title, concise scope, actions with direct record destinations, then prioritized structured data. |
| Buttons and links | Prominent capsules have a transparent surface and a thin double rim. Bronze in light mode and burnt amber in dark mode stay within the lowest 18% of the button. The light sweeps for five seconds and brightens on hover. Reduced motion holds it at the bottom centre and disables press compression. |
| Forms and states | Visible labels, native required and length constraints, generic server errors and targeted status feedback. Disabled controls retain their label. |
| Data tables and timelines | Tabular counts, accessible column headers and a labelled horizontal scroll region. Audit uses ordered sequences and selected-run state. |
| Dialogs and compact navigation | Native dialogs and disclosures with keyboard focus. The command dialog supports arrow movement and restores focus on close. |
| Graph and provenance | Shared local SVG iconography, typed and labelled nodes, direction markers, a bordered inspector and a list fallback for the same scoped relations. |
| Notifications and evidence | Text accompanies semantic colour. Supporting quotations and technical metadata have distinct layout and reading widths. |

Use the component closest to the actual task. Models and settings need key/value inspection. Reports use report sections and tables. Workflow and audit workspaces benefit from sequence and selection. [Brand guidelines](brand-guidelines.md) · [Accessibility](accessibility.md)

## Public site formatting

The public pages use a 12-column grid with a 1,376 px maximum content width, responsive margins, and spacing based on 4 and 8 px increments. Cormorant Garamond is reserved for the opening and editorial headings. Inter sets interface labels and document sections. IBM Plex Mono identifies source references, commands and record metadata. Desktop heading scales use up to 88 px for the homepage, 56 px for page titles and 40 px for sections, with a 16 px body. [Public layout tokens](../../site/site.css)

Use the capsule for a primary entry action. Use square controls for workspace commands, inline links for related reading, flat rules for lists and tables, and surface colour for the selected record or procedure. A capture shows the native dashboard or graph. A diagram describes a named process or data relationship. [Shared theme and button rules](../../sovereign/static/theme.css)
