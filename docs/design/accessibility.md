# Accessibility

The shell provides landmarks, a skip link and visible focus. Quick navigation uses a native modal dialog. Form controls have visible labels or accessible names, and status regions announce workflow, graph, import and AI outcomes. The data table scrolls within a named region under narrow widths. Graph relationships also have text links and a separate list.

Edge testing covered the skip link and keyboard activation of sign-in, search, graph inspection, source links, workflows, approvals and audit controls. The viewports were 1920×1080, 1440×900, 1366×768, 768×1024 and 390×844. Continuous keyboard-only approval and audit walkthroughs also passed at 1280×720 and 390×844. Full assistive-technology testing remains pending.

## Phase 10A

- A standalone sign-in view has explicit account and password labels, a keyboard-operable reveal toggle and a labelled error that keeps sign-in available.
- The compact shell has a native disclosure, one named search per context and visible focus. The command dialog moves through filtered results with arrow keys, closes with Escape and restores focus.
- Graph direction, entity types, selection and relationships are available in text. The inspector announces the selected record. Keyboard controls provide filtering, zoom, reset and a list view. VoiceOver, NVDA and JAWS testing remains pending.
- Tables use headers and contain overflow within labelled regions. Classification, unread, warning and approval states have text labels. The dialog respects reduced-motion preferences.

Calculated palette contrasts include 13.99:1 for primary text on the main surface, 5.53:1 for secondary text on the elevated surface, 9.04:1 for links on the elevated surface, 6.79:1 for primary-button text against amber and 11.34:1 for the focus color on the main surface. These are selected color pairs. [Browser evidence](../benchmarks/visual-validation.md)
