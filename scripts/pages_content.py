"""Original editorial content and templates for the static SOVEREIGN site."""

from html import escape

REPO = "https://github.com/MadhavendraPandey/SOVEREIGN"
BLOB = REPO + "/blob/main/"

# Slug, label, problem, capabilities, working scenario, diagram steps, documentation.
PLATFORM = (
    ("intelligence", "Intelligence", "Get an answer you can check.",
     "Maintenance decisions often start with a narrow question buried in a service record. SOVEREIGN retrieves visible evidence, asks a configured local model, and validates citations before returning an answer.",
     "Replay the inspection date for printer P-04 and open the exact document revision referenced by the answer.",
     (("Scoped question", "Application services resolve the signed-in account, its organisation and available equipment."),
      ("Evidence retrieval", "Keyword retrieval searches visible current revisions. Optional embeddings use only permitted documents."),
      ("Local inference", "The installed application sends bounded context to its configured loopback model."),
      ("Cited answer", "The application checks source references and text spans. Unsupported answers can abstain.")), "intelligence", "intelligence"),
    ("ontology", "Ontology", "Put evidence in the context of the equipment.",
     "Facilities, equipment, documents and work orders are versioned objects connected by typed relationships. A graph and an inspector make it possible to follow those relationships back to their operational records.",
     "Select a printer or dehumidifier to see the facility, maintenance requirement, stock evidence and source revision connected to it.",
     (("Import", "Reviewed fixture data creates domain-qualified objects, source revisions and typed links."),
      ("Typed objects", "The object and version identify the record within its organisation."),
      ("Relationship scope", "Native queries use the current session and permitted compartments before returning graph data."),
      ("Object inspection", "Inspect a linked source, maintenance requirement or work order from the equipment context.")), "ontology", "equipment"),
    ("workflows", "Workflows", "Turn evidence into a reviewable proposal.",
     "An agent can assemble a typed, evidence-backed proposal for a local maintenance work order. The application controls the allowed tools, workflow state and arguments.",
     "Replay the P-04 recommendation, stage the exact maintenance request, then pass it to a separate reviewer.",
     (("Scoped agent", "The agent definition fixes which tools and actions it can use."),
      ("Proposed effect", "The run records the target, task and evidence in a typed proposal."),
      ("Human decision", "A separate authorised reviewer confirms the exact proposal."),
      ("Work order", "The local transaction records the work order and its matched audit event.")), "workflows", "workflow"),
    ("governance", "Governance", "Make decisions reviewable after the fact.",
     "Operational permissions, accountable approval and traceable effects are enforced by the native application. Scope is evaluated from a server-owned account and authorised organisation.",
     "Try to approve a request as its requester, switch to the simulated approver, then read the resulting audit trail.",
     (("Session", "Server-owned account state identifies the actor and current membership."),
      ("Policy", "Role, organisation, compartment, ownership and tool grants constrain the operation."),
      ("Independent review", "The requester cannot approve the same proposal."),
      ("Trace", "The decision, order and matching audit event are recorded together and exposed through scoped views.")), "security", "approval"),
    ("infrastructure", "Infrastructure", "Run the application on a trusted local host.",
     "Flask and Waitress serve the native workspace, SQLite stores its operational data, and the operator can connect an already configured Ollama listener over loopback.",
     "Install the hash-locked dependencies, initialise a synthetic workspace and launch it locally. The public demo is a separate static artifact.",
     (("Browser", "The native interface uses server-rendered pages and same-origin JavaScript."),
      ("Flask and Waitress", "Application services own policy, retrieval and workflow execution."),
      ("SQLite", "Versioned records, FTS5, approvals and audit are stored on one host."),
      ("Ollama", "An optional operator-managed loopback endpoint handles compatible local models.")), "deployment", "overview"),
)

# Heading, text, source file, source label. The identifiers also serve as stable URLs.
DOCS = (
    ("installation", "Getting Started", "Install CPython 3.13.14 x64 on Windows and run these commands from the extracted repository in PowerShell. Setup installs hash-locked wheels. Initialisation prompts for a synthetic password. Sign in as IND-requester or WK-requester and use the password you set.", "QUICKSTART.md", "Full quick start"),
    ("platform-overview", "Platform Overview", "SOVEREIGN is a self-hosted portfolio prototype for text-first synthetic maintenance administration. It links versioned data, local model assistance and independently reviewed work orders.", "README.md", "Repository overview"),
    ("architecture", "System Architecture", "A same-origin browser connects to Flask and Waitress. SQLite holds ontology, search, workflow and audit state. Optional model calls reach an operator-managed Ollama listener over loopback.", "docs/architecture/system-diagrams.md", "All system diagrams"),
    ("ontology", "Ontology", "Facilities, equipment, documents and work orders are domain-qualified objects with versions. Typed links and source revisions make object provenance inspectable.", "docs/architecture/system-overview.md", "Object and system architecture"),
    ("intelligence", "AI Intelligence", "The native intelligence workspace answers focused questions using visible current evidence. It validates quotations and records run metrics. The public walkthrough replays scripted responses.", "docs/architecture/rag.md", "Intelligence and retrieval design"),
    ("retrieval", "Retrieval", "Permission checks precede context assembly. FTS5 handles lexical search, optional embeddings operate within the scoped corpus, and evidence resolves to an exact source revision.", "docs/benchmarks/retrieval-quality.md", "Retrieval quality evidence"),
    ("workflows", "Agents and Workflows", "Fixed agent definitions restrict each tool. A maintenance proposal contains typed arguments and source references. An independently authorised operator reviews the exact proposal before a local work order can be committed.", "docs/architecture/workflows.md", "Workflow state and approval design"),
    ("security", "Security and Governance", "Role, domain, compartment, document grants, object ownership and tool policy apply in the native application. Audit verification depends on separately retained checkpoints. At the Phase 5 checkpoint, 42 fixed defensive assurance cases matched their expected outcomes.", "SECURITY.md", "Security architecture"),
    ("deployment", "Deployment", "The verified native path uses a Windows virtual environment and hash-locked wheels. An existing eligible model and registry are optional for this synthetic workspace. Docker packaging has hosted smoke checks. Public Pages runs the static simulation.", "INSTALLATION.md", "Installation and offline operation"),
    ("demonstrations", "Demonstrations", "Cedar Glass covers corporate packaging maintenance. Harbour Office is a fictional aerospace administration workshop. Both public exercises use synthetic records with scripted responses and browser-only actions.", "docs/demo/demonstration-guide.md", "Native demonstration guide"),
    ("benchmarks", "Benchmarks", "The native regression suite contains 79 tests. A 10,000-chunk capacity run measured 145.19 ms p95 for sequential warm search and 26.0 ms for graph reads. The benchmark describes its Windows host, synthetic workload and measurement limits.", "docs/benchmarks/capacity-validation.md", "Capacity benchmark methodology"),
    ("limits", "Known Limitations", "AC-06 remains open at 14/20 correct grounded answers and 9/10 correct abstentions. AC-14 still requires host-uplink-off validation and the full resource protocol. Independent engineering and security audits remain deferred.", "ACCEPTANCE.md", "Acceptance and known limitations"),
    ("releases", "Releases", "v0.1.0 is the published portfolio preview. The release ZIP contains the native application, fixtures and dependency locks. Model binaries are distributed separately by their providers.", "docs/portfolio/release-v0.1.0.md", "Release notes"),
)

# Category, title, problem, role, evidence, assistance, governance, outcome, case, entry.
CASES = (
    ("Maintenance", "Equipment maintenance assessment", "Find the next registration check for printer P-04.", "Maintenance requester", "IND-E1 and inspection card IND-S1 revision 1.", "Replay the cited inspection-date assessment.", "Use the current visible revision.", "An inspection date tied to a source.", "industrial", "intelligence"),
    ("Planning", "Inventory shortage analysis", "Identify whether the workshop can cover its pre-filter requirement.", "Workshop operator", "PREFILTER-D02 shows two on hand against three required.", "Inspect the stock evidence in the object map. The native shortage calculation is deterministic.", "Scope inventory to the organisation and visible asset.", "A visible shortage of one pre-filter.", "workshop", "ontology"),
    ("Evidence", "Document compliance review", "Check the recorded instructions before preparing a service request.", "Evidence reviewer", "Workshop facilities card WK-S1 revision 1.", "Replay the inspection guidance and open its cited revision for manual review.", "The reviewer interprets the document and confirms the service requirement.", "A reviewed source revision and a traceable requirement.", "workshop", "intelligence"),
    ("Maintenance", "Maintenance request creation", "Turn the printer inspection requirement into a reviewable action.", "Maintenance requester", "P-04, the inspection card and the proposed task.", "Stage the sample request using the cited assessment.", "The exact proposed arguments need independent approval.", "A proposal ready for separate review.", "industrial", "workflow"),
    ("Planning", "Administrative reporting", "Summarise visible equipment, stock and workflow activity.", "Workspace operator", "Synthetic asset catalogue and inventory from the workshop.", "Inspect the scoped records and the reviewed native report. Report generation is deterministic.", "The native report uses authorised records and records who requested it.", "A reproducible scoped snapshot.", "workshop", "reports"),
    ("Evidence", "Permission-aware knowledge retrieval", "Trace which evidence supports a maintenance answer.", "Equipment viewer", "The current general-compartment inspection card.", "Open the scripted reply and expand its evidence.", "The installed app enforces access before retrieval. The public simulation contains reviewed general evidence.", "An answer with an inspectable citation.", "industrial", "intelligence"),
    ("Governance", "Approval governance", "Keep the request and approval with separate identities.", "Independent approver", "The exact simulated maintenance proposal.", "Review the sample task and its quoted evidence.", "The requester cannot approve their own proposal in the scenario.", "A simulated independently approved work order.", "industrial", "approval"),
    ("Governance", "Decision lineage", "Trace an order back to the record that justified it.", "Audit reviewer", "Evidence revision, proposal, decision and order.", "Follow the original scripted assessment through approval.", "Keep decision and audit evidence associated with the exact proposal.", "An inspectable order and causal lineage.", "workshop", "guided"),
    ("Governance", "Security assurance evidence", "Inspect the record of the decision and its permissions.", "Audit reviewer", "Simulated identities and an ordered event trail.", "Walk through a replay, then check the role on each recorded event.", "Real assurance comes from the native controls and published tests.", "An audit sequence for the synthetic request.", "industrial", "guided"),
)

STAGES = (
    ("Data", "Recorded input", "IND-S1 · rev 1", "Inspection card for printer P-04", "Start with versioned inspection evidence and stock counts imported into the synthetic workspace.", "docs.html#installation"),
    ("Ontology", "Typed relationship", "IND-D1 → IND-E1", "The document describes the equipment", "Follow typed links between the facility, equipment and source document. A revision stays attached to its record.", "ontology.html#object-map"),
    ("AI intelligence", "Scripted assessment", "12 February 2031", "Next registration check recorded in IND-S1", "The native assistant retrieves permitted revisions before calling the local model. In the browser exercise you can replay the cited answer.", "intelligence.html"),
    ("Governed actions", "Simulated proposal", "P-04 registration check", "Typed target, task and supporting evidence", "The workflow produces a scoped proposal instead of performing a write on the model’s authority.", "workflows.html"),
    ("Human approval", "Separate identity", "Requester → Approver", "A distinct reviewer examines the exact proposal", "A separately authorised person reviews the arguments and evidence before the application can commit the work order.", "governance.html"),
    ("Audit evidence", "Operational outcome", "Decision → Work order", "The decision and its effect share an audit trail", "Use lineage and scoped events to trace completed work back to the approved proposal and its source revision.", "demo.html?guided=1"),
)

VIEWS = (
    ("Operations", "See maintenance evidence, stock and activity in the operations dashboard.", "operations.png", "demo.html?view=overview", "Actual application capture"),
    ("Intelligence", "Replay the inspection answer and inspect its citation.", None, "demo.html?view=intelligence", "Interactive browser simulation"),
    ("Ontology", "Follow typed equipment relationships and open a source record.", "knowledge-graph.png", "ontology.html#object-map", "Actual application capture"),
    ("Workflows", "Stage a typed maintenance proposal for separate review.", None, "demo.html?view=workflow", "Interactive browser simulation"),
    ("Approvals", "Review the same proposal from the approver’s identity.", None, "demo.html?guided=1", "Interactive browser simulation"),
    ("Security", "Inspect the role attached to each simulated decision event.", None, "demo.html?guided=1", "Interactive browser simulation"),
)


def shell(title, description, body, current="", scripts=()):
    """Render a standalone relative-path page with shared navigation."""
    sections = (("Solutions", "./#solutions"), ("Showcase", "showcase.html"), ("Documentation", "docs.html"))
    links = "".join(f'<a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{name}</a>'
                    for name, href in sections)
    product_links = "".join(f'<a href="{slug}.html">SOVEREIGN {name}</a>' for slug, name, *_ in PLATFORM)
    extensions = "".join(f'<script src="{name}" type="module"></script>' for name in scripts)
    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description, quote=True)}">
  <title>{escape(title)} · SOVEREIGN</title>
  <link rel="icon" href="assets/sovereign.svg">
  <script src="assets/theme.js"></script>
  <link rel="stylesheet" href="site.css"><link rel="stylesheet" href="experience.css"><link rel="stylesheet" href="assets/theme.css">
  <script src="experience.js" type="module"></script>{extensions}
</head>
<body>
  <a href="#main" class="skip">Skip to content</a>
  <header class="masthead"><div class="frame masthead-content">
    <a class="brand" href="./"><img src="assets/sovereign-mark.svg" alt="" width="32" height="32">SOVEREIGN</a>
    <nav aria-label="Site" id="site-navigation">
      <details class="platform-nav"><summary>Platform</summary><div><a href="./#platform">Platform overview</a>{product_links}</div></details>
      {links}<a href="{REPO}">GitHub ↗</a>
    </nav>
    <button class="button menu-toggle" aria-controls="site-navigation" aria-expanded="false" type="button" hidden>Menu</button>
    <a class="button button-premium header-demo" href="demo.html" aria-label="Launch demo"><span class="header-demo-label">Launch demo</span><span aria-hidden="true">↗</span></a>
    <div data-theme-control></div>
  </div></header>
  <main id="main">{body}</main>
  <footer class="frame footer"><span>SOVEREIGN · Portfolio prototype</span><nav aria-label="Project resources">
    <a href="docs.html#installation">Installation</a><a href="docs.html#limits">Known limitations</a>
    <a href="{REPO}">Repository</a><a href="{REPO}/releases">Releases</a>
  </nav></footer>
</body></html>
"""


def diagram(title, steps, illustration=False):
    controls = "".join(f'<button class="diagram-step" type="button"><span>{escape(label)}</span>'
                       f'<span class="sr-only diagram-description">{escape(description)}</span></button>'
                       for label, description in steps)
    drawing = """<svg class="architecture-trace" viewBox="0 0 360 110" aria-hidden="true">
      <path class="trace-grid" d="M0 18h360M0 55h360M0 92h360M38 0v110M130 0v110M222 0v110M322 0v110"/>
      <path class="trace-route" d="M38 55h50V28h42 48v54h44 48V55h52"/>
      <path class="trace-branches" d="M38 55 16 34v-12m114 6 23-18h48m21 72 21 18h34m45-45 24 20v12"/>
      <g class="trace-nodes"><circle cx="38" cy="55" r="8"/><circle cx="130" cy="28" r="8"/>
        <circle cx="222" cy="82" r="8"/><circle cx="322" cy="55" r="8"/></g>
    </svg>""" if illustration else ""
    return f"""<figure class="interactive-diagram" data-diagram>
  <figcaption>{escape(title)}</figcaption>
  {drawing}
  <div class="diagram-controls" aria-label="{escape(title)}">{controls}</div>
  <p class="diagram-output" aria-live="polite">{escape(steps[0][1])}</p>
</figure>"""


def homepage(template):
    steps = "".join(f'<a href="#stage-{index}">{escape(stage[0])}</a>' for index, stage in enumerate(STAGES))
    articles = "".join(
        f'<article id="stage-{index}" data-stage><p class="overline">{escape(kind)}</p><h3>{escape(title)}</h3>'
        f'<p>{escape(content)}</p><span class="technical stage-record">{escape(record)}</span>'
        f'<span class="sr-only stage-caption">{escape(caption)}</span><a href="{href}">Inspect {title.lower()} →</a></article>'
        for index, (title, kind, record, caption, content, href) in enumerate(STAGES))
    controls = "".join(f'<button type="button" data-product="{index}">{name}</button>'
                       for index, (name, *_rest) in enumerate(VIEWS))
    panels = "".join(
        f'<article class="product-panel" id="product-view-{index}"{" hidden" if index else ""}>'
        + (f'<img src="assets/{image}" alt="SOVEREIGN {name.lower()} workspace" width="1440" height="900" loading="lazy">'
           if image else diagram(name + " sequence", (
               ("Record", "Open the equipment or proposal in the sample workspace."),
               (name, summary), ("Evidence", "Follow the source or event trail after the sample action."))))
        + f'<div class="product-caption"><div><span class="technical">{kind}</span><p>{summary}</p></div>'
          f'<a href="{href}">Open {name.lower()} →</a></div></article>'
        for index, (name, summary, image, href, kind) in enumerate(VIEWS))
    story = diagram("P-04 simulated decision", (
        ("Equipment", "IND-E1 is the carton label printer at the fictional Cedar Glass plant."),
        ("Source", "IND-S1 revision 1 records a registration check on 12 February 2031."),
        ("Assessment", "Scripted AI response cites the inspection card and returns the recorded date."),
        ("Proposal", "A simulated proposal schedules the P-04 registration check."),
        ("Review", "A separate simulated approver reviews the same target, task and citation."),
        ("Outcome", "The simulated work order is linked to its approval decision and ordered audit events."),
    ))
    capabilities = (
        ("Organisational ontology", "ontology", "Connect typed records and their references."),
        ("Local AI inference", "intelligence", "Answer over bounded, visible context."),
        ("Permission-aware retrieval", "intelligence", "Apply native document and object scope before retrieval."),
        ("Governed agents", "workflows", "Limit each agent to its allowed tools."),
        ("Operational workflows", "workflows", "Stage reviewable maintenance proposals."),
        ("Human approval", "governance", "Require an independently authorised reviewer."),
        ("Data lineage", "ontology", "Trace versions, receipts and decisions."),
        ("Security assurance", "governance", "Inspect scoped decisions and assurance evidence."),
    )
    matrix = '<div class="capability-map"><a class="cap-hub" href="ontology.html">Operational ontology</a><ul>' + "".join(
        f'<li><a href="{href}.html"><strong>{label}</strong><span>{summary}</span></a></li>'
        for label, href, summary in capabilities) + '</ul></div>'
    return template.replace("<!-- repo -->", REPO).replace("<!-- stages navigation -->", steps).replace(
        "<!-- stages articles -->", articles).replace("<!-- product viewer -->",
        f'<div class="product-viewer" data-viewer><div class="product-controls">{controls}</div>{panels}</div>'
    ).replace("<!-- governed story -->", story).replace("<!-- capabilities matrix -->", matrix)


def graph():
    return """<section class="frame editorial" id="object-map" data-graph>
  <div class="section-lead"><p class="overline">Interactive public ontology</p><h2>Inspect the object map.</h2>
  <p class="intro">Browse reviewed synthetic records and their relationships. The example work order illustrates a simulated approved outcome.</p></div>
  <div class="graph-toolbar">
    <label>Organisation <select data-graph-case><option value="industrial">Cedar Glass</option><option value="workshop">Harbour Office</option></select></label>
    <label>Entity type <select data-graph-filter><option value="">All types</option></select></label>
    <label class="graph-pick">Select object <select data-graph-object></select></label>
    <div class="graph-controls" aria-label="Graph tools"><button class="button" type="button" data-graph-layout>Change layout</button>
      <button class="button" type="button" data-graph-zoom="-1" aria-label="Zoom out">−</button><button class="button" type="button" data-graph-zoom="1" aria-label="Zoom in">+</button>
      <button class="button" type="button" data-graph-reset>Reset view</button></div>
  </div>
  <div class="graph-workspace">
    <div class="graph-canvas" tabindex="0" aria-label="Ontology graph. Drag open space or use arrow keys to pan.">
      <svg viewBox="0 0 690 470" role="group" aria-label="Selectable ontology objects"><defs>
        <marker id="object-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 10 5 0 10Z"/></marker>
      </defs><g data-graph-scene></g></svg>
    </div>
    <aside class="graph-inspector" aria-label="Selected object">
      <p class="overline">Object inspector</p><h3 data-object-name>Choose a record</h3><p class="technical" data-object-meta></p>
      <p data-object-description></p><details open data-object-relationships><summary>Relationships</summary><ul></ul></details>
      <details data-object-evidence hidden><summary>Source or operational reference</summary><div></div></details>
    </aside>
  </div>
  <p class="technical" data-graph-status role="status">Loading reviewed synthetic records…</p>
</section>"""


def capability(item):
    slug, label, title, body, case, steps, doc, view = item
    illustration = diagram(f"{label} architecture", steps, illustration=True)
    return f"""<div class="frame capability-lead"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="./#platform">Platform</a><span>{label}</span></nav>
  <div class="cap-hero"><div><p class="overline">SOVEREIGN {label}</p><h1>{title}</h1><p class="intro">{body}</p>
  <div class="actions"><a class="button button-premium" href="demo.html?case=industrial&amp;view={view}">Explore the demo ↗</a>
  <a href="docs.html#{doc}">Read the technical documentation →</a></div></div>{illustration}</div>
</div>
{"<!-- graph -->" if slug == "ontology" else ""}
<section class="frame editorial"><div class="cap-scenario"><div><p class="overline">Representative scenario</p><h2>{'Run a local workspace.' if slug == 'infrastructure' else 'Try it with synthetic records.'}</h2></div>
<div><p>{case}</p><a href="{'docs.html#installation' if slug == 'infrastructure' else 'demo.html?guided=1'}">{"Open installation guide" if slug == "infrastructure" else "Open the guided walkthrough"} →</a></div></div></section>""".replace("<!-- graph -->", graph())


def showcase():
    category_options = "".join(f"<option>{category}</option>" for category in dict.fromkeys(case[0] for case in CASES))
    rows = []
    for index, (category, title, problem, role, evidence, workflow, policy, outcome, case, view) in enumerate(CASES):
        if view == "ontology":
            href = f"ontology.html?case={case}#object-map"
        elif view == "reports":
            href = f"demo.html?case={case}&amp;view=report"
        elif view == "guided":
            href = f"demo.html?case={case}&amp;guided=1"
        else:
            href = f"demo.html?case={case}&amp;view={view}"
        environment = "Cedar Glass" if case == "industrial" else "Harbour Office"
        rows.append(f"""<article class="showcase-case" data-case="{case}" data-category="{category}">
          <details><summary><span class="technical">{environment} · {category}</span><h2>{title}</h2><span class="case-problem">{problem}</span></summary>
          <dl><div><dt>Role</dt><dd>{role}</dd></div><div><dt>Supporting data</dt><dd>{evidence}</dd></div>
          <div><dt>Assisted workflow</dt><dd>{workflow}</dd></div><div><dt>Governance</dt><dd>{policy}</dd></div>
          <div><dt>Expected outcome</dt><dd>{outcome}</dd></div></dl>
          <a class="button button-premium" href="{href}">Open the scenario →</a>
          </details></article>""")
    return f"""<div class="frame sub-hero"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="./">Platform</a><span>Showcase</span></nav>
      <p class="overline">Synthetic scenario catalogue</p><h1>SOVEREIGN Showcase</h1><p class="intro">Explore how the same equipment, evidence and governance model supports different operational tasks.</p></div>
      <section class="frame showcase" data-showcase aria-label="Operational scenarios">
        <div class="showcase-filters"><label>Search scenarios <input type="search" data-case-query placeholder="Equipment, evidence, roles…"></label>
        <label>Environment <select data-case-environment><option value="">All environments</option><option value="industrial">Cedar Glass</option><option value="workshop">Harbour Office</option></select></label>
        <label>Capability <select data-case-category><option value="">All capabilities</option>{category_options}</select></label></div>
        <p class="technical" data-case-count role="status">{len(CASES)} scenarios</p>
        <div class="showcase-results">{''.join(rows)}</div>
      </section>"""


def docs():
    architecture = diagram("Native request path", PLATFORM[-1][5])
    outline = "".join(f'<li><a href="#{slug}">{title}</a></li>' for slug, title, *_ in DOCS)
    sections = []
    for index, (slug, title, content, path, label) in enumerate(DOCS):
        extra = {
            "installation": r"""<div class="command"><button class="button" type="button" data-copy>Copy command</button>
<pre><code><span class="command-name">.&#92;scripts&#92;setup.ps1</span>
<span class="command-name">.&#92;scripts&#92;sovereign.ps1</span> init <span class="command-flag">-Name</span> showcase <span class="command-flag">-Environment</span> both
<span class="command-name">.&#92;scripts&#92;sovereign.ps1</span> start <span class="command-flag">-Name</span> showcase <span class="command-flag">-OpenBrowser</span></code></pre><p class="technical" role="status"></p></div>""",
            "architecture": architecture + diagram("Decision lifecycle", PLATFORM[2][5]),
            "deployment": f'<a href="{BLOB}docs/benchmarks/disconnected-deployment.md">Disconnected deployment evidence ↗</a>',
            "demonstrations": '<a href="demo.html?guided=1">Launch guided demo →</a>',
            "benchmarks": f'<a href="{REPO}/actions/workflows/ci.yml">Hosted Windows, Linux and container checks ↗</a>',
        }.get(slug, "")
        if slug in {"installation", "releases"}:
            extra += f'<div class="actions"><a class="button button-premium" href="{REPO}/releases/download/v0.1.0/sovereign-v0.1.0-source.zip">Download source ZIP ↓</a><a href="{REPO}/releases">Versioned releases ↗</a></div>' if slug == "installation" else f'<p><a href="{REPO}/releases/tag/v0.1.0">View v0.1.0 ↗</a></p>'
        neighbors = "".join(
            f'<a href="#{DOCS[other][0]}">{direction} {DOCS[other][1]}</a>'
            for other, direction in ((index - 1, "← Previous"), (index + 1, "Next →")) if 0 <= other < len(DOCS)
        )
        heading = "Architecture" if slug == "architecture" else title
        sections.append(f'<section id="{slug}" data-doc><h2>{heading}</h2><p>{content}</p>{extra}'
                        f'<p><a href="{BLOB+path}">{label} ↗</a></p><nav class="docs-neighbors" aria-label="{title} adjacent topics">{neighbors}</nav></section>')
    groups = "".join(f'<h3>{group}</h3><ul>' + "".join(f'<li><a href="#{slug}">{title}</a></li>'
                     for slug, title, *_ in DOCS[start:end]) + '</ul>'
                     for group, start, end in (("Start", 0, 3), ("Build and govern", 3, 8), ("Operate and verify", 8, len(DOCS))))
    return f"""<div class="frame docs-layout" data-docs>
    <aside class="docs-sidebar">
      <label for="docs-query">Search documentation</label><input id="docs-query" type="search" placeholder="Search titles and content">
      <p class="technical" data-doc-status role="status"></p>
      <details open data-doc-menu><summary>Documentation categories</summary><nav aria-label="Documentation categories">{groups}</nav></details>
    </aside>
    <article class="docs-page"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="./">Platform</a><span>Documentation</span></nav>
      <p class="overline">Technical documentation</p><h1>Run and inspect SOVEREIGN.</h1>
      <p class="intro">Install the prototype, inspect its architecture and verify the claims against repository evidence.</p>
      <div data-doc-sections>{''.join(sections)}</div>
    </article>
    <aside class="docs-toc"><p class="overline">On this page</p><nav aria-label="On this page"><ol>{outline}</ol></nav></aside>
</div>"""
