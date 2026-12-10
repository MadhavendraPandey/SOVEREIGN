"""Original editorial content and templates for the static SOVEREIGN site."""

from html import escape

REPO = "https://github.com/MadhavendraPandey/SOVEREIGN"
BLOB = REPO + "/blob/main/"

# Slug, label, problem, capabilities, working scenario, diagram steps, documentation.
PLATFORM = (
    ("intelligence", "Intelligence", "Verify an answer against its source",
     "Ask a maintenance question against source revisions visible to your account. A configured local model answers from the selected records, and the application validates its citations.",
     "Replay the inspection date for printer P-04 and open the exact document revision referenced by the answer.",
     (("Scoped question", "Application services resolve the signed-in account, its organisation and available equipment."),
      ("Evidence retrieval", "Keyword retrieval searches visible current revisions. Optional embeddings use only permitted documents."),
      ("Local inference", "The installed application sends bounded context to its configured loopback model."),
      ("Cited answer", "The application checks source references and text spans. Unsupported answers can abstain.")), "intelligence", "intelligence"),
    ("ontology", "Ontology", "Connect equipment to its operating records",
     "Inspect facilities, equipment, documents and work orders as versioned records. The object map shows what each record is connected to and opens the underlying source evidence.",
     "Select a printer or dehumidifier to see the facility, maintenance requirement, stock evidence and source revision connected to it.",
     (("Import", "Reviewed fixture data creates domain-qualified objects, source revisions and typed links."),
      ("Typed objects", "The object and version identify the record within its organisation."),
      ("Relationship scope", "Native queries use the current session and permitted compartments before returning graph data."),
      ("Object inspection", "Inspect a linked source, maintenance requirement or work order from the equipment context.")), "ontology", "equipment"),
    ("workflows", "Workflows", "Put a maintenance request up for review",
     "An agent drafts a structured maintenance proposal with a target, a task and source references. The application controls the permitted tools and validates the request before review.",
     "Replay the P-04 recommendation, stage the exact maintenance request, then pass it to a separate reviewer.",
     (("Scoped agent", "The agent definition fixes which tools and actions it can use."),
      ("Proposed effect", "The run records the target, task and evidence in a typed proposal."),
      ("Human decision", "A separate authorised reviewer confirms the exact proposal."),
      ("Work order", "The local transaction records the work order and its matched audit event.")), "workflows", "workflow"),
    ("governance", "Governance", "Trace who approved the work",
     "The native application evaluates permissions for the signed-in account and its organisation. Separate review, typed actions and the audit trail make an approved request traceable.",
     "Try to approve a request as its requester, switch to the simulated approver, then read the resulting audit trail.",
     (("Session", "Server-owned account state identifies the actor and current membership."),
      ("Policy", "Role, organisation, compartment, ownership and tool grants constrain the operation."),
      ("Independent review", "The requester cannot approve the same proposal."),
      ("Trace", "The decision, order and matching audit event are recorded together and exposed through scoped views.")), "security", "approval"),
    ("infrastructure", "Infrastructure", "Operate on one trusted host",
     "Flask and Waitress serve the browser workspace. SQLite holds the records and decisions. Optional model requests use an existing Ollama listener over loopback.",
     "Install the hash-locked dependencies, initialise a synthetic workspace and launch it locally. The public demo is a separate static artifact.",
     (("Browser", "The native interface uses server-rendered pages and same-origin JavaScript."),
      ("Flask and Waitress", "Application services own policy, retrieval and workflow execution."),
      ("SQLite", "Versioned records, FTS5, approvals and audit are stored on one host."),
      ("Ollama", "An optional operator-managed loopback endpoint handles compatible local models.")), "deployment", "overview"),
)

# Heading, text, source file, source label. The identifiers also serve as stable URLs.
DOCS = (
    ("installation", "Getting started", "Install CPython 3.13.14 x64 on Windows and run these commands from the extracted repository in PowerShell. Setup installs hash-locked wheels. Initialisation prompts for a synthetic password. Sign in as IND-requester or WK-requester and use the password you set.", "QUICKSTART.md", "Full quick start"),
    ("platform-overview", "Platform overview", "SOVEREIGN is a self-hosted portfolio prototype for text-first synthetic maintenance administration. It links versioned data, local model assistance and independently reviewed work orders.", "README.md", "Repository overview"),
    ("architecture", "Architecture", "A same-origin browser connects to Flask and Waitress. SQLite holds ontology, search, workflow and audit state. Optional model calls reach an operator-managed Ollama listener over loopback.", "docs/architecture/system-diagrams.md", "All system diagrams"),
    ("ontology", "Ontology", "Facilities, equipment, documents and work orders are domain-qualified objects with versions. Typed links and source revisions make object provenance inspectable.", "docs/architecture/system-overview.md", "Object and system architecture"),
    ("intelligence", "Intelligence and local inference", "The native intelligence workspace answers focused questions using visible current evidence. It validates quotations and records run metrics. The public walkthrough replays scripted responses.", "docs/architecture/rag.md", "Intelligence and retrieval design"),
    ("retrieval", "Retrieval", "Permission checks precede context assembly. FTS5 handles lexical search, optional embeddings operate within the scoped corpus, and evidence resolves to an exact source revision.", "docs/benchmarks/retrieval-quality.md", "Retrieval quality evidence"),
    ("workflows", "Agents and workflows", "Fixed agent definitions restrict each tool. A maintenance proposal contains typed arguments and source references. An independently authorised operator reviews the exact proposal before a local work order can be committed.", "docs/architecture/workflows.md", "Workflow state and approval design"),
    ("security", "Security and governance", "Role, domain, compartment, document grants, object ownership and tool policy apply in the native application. Audit verification depends on separately retained checkpoints. At the Phase 5 checkpoint, 42 fixed defensive assurance cases matched their expected outcomes.", "SECURITY.md", "Security architecture"),
    ("deployment", "Installation and deployment", "The verified native path uses a Windows virtual environment and hash-locked wheels. An existing eligible model and registry are optional for this synthetic workspace. Docker packaging has hosted smoke checks. Public Pages runs the static simulation.", "INSTALLATION.md", "Installation and offline operation"),
    ("demonstrations", "Demonstrations", "Cedar Glass covers corporate packaging maintenance. Harbour Office is a fictional aerospace administration workshop. Both public exercises use synthetic records with scripted responses and browser-only actions.", "docs/demo/demonstration-guide.md", "Native demonstration guide"),
    ("benchmarks", "Benchmarks", "The native regression suite contains 79 tests. A 10,000-chunk capacity run measured 145.19 ms p95 for sequential warm search and 26.0 ms for graph reads. The benchmark describes its Windows host, synthetic workload and measurement limits.", "docs/benchmarks/capacity-validation.md", "Capacity benchmark methodology"),
    ("limits", "Known limitations", "AC-06 remains open at 14/20 correct grounded answers and 9/10 correct abstentions. AC-14 still requires host-uplink-off validation and the full resource protocol. Independent engineering and security audits remain deferred.", "ACCEPTANCE.md", "Acceptance and known limitations"),
    ("releases", "Releases", "v0.1.0 is the published portfolio preview. The release ZIP contains the native application, fixtures and dependency locks. Model binaries are distributed separately by their providers.", "docs/portfolio/release-v0.1.0.md", "Release notes"),
)

TOPIC_NOTES = {
    "installation": ("Verify the local launch", "Open the loopback URL printed by the launcher and sign in with the synthetic account you initialised. Use the published Windows setup guide for the complete procedure."),
    "platform-overview": ("Follow a decision", "Start with the equipment and its inspection record, retrieve the relevant revision, and stage a proposal. A separate approver decides whether the work order can be committed."),
    "architecture": ("Public and native runtimes", "GitHub Pages serves reviewed fixture projections and a browser simulation. The native application evaluates user permissions and owns writes. Its optional model service is an operator-managed dependency."),
    "ontology": ("Follow an object relationship", "Start at a facility, follow its containment relationship to equipment, then open a document that describes the equipment. The source ID and revision identify the text used in the decision."),
    "intelligence": ("Check the citation", "Compare the quoted text and referenced source revision before acting on an answer. The public example uses a scripted answer from its synthetic inspection card."),
    "retrieval": ("Read the evaluation correctly", "Warm keyword search latency measures one retrieval route. The AC-06 evaluation separately checks grounded answers and abstentions."),
    "workflows": ("Check the proposal before approval", "Review the requested action, target and source revision. The approval is tied to the exact proposal, and the resulting operational record links back to the approval."),
    "security": ("Verify an audit checkpoint", "Use the operator-held checkpoint when validating the audit chain. Read the security architecture for the trusted-host assumptions and control scope."),
    "deployment": ("Configure the existing model service", "Select eligible local model artifacts and use the reviewed registry. Follow the offline installation documentation for the dependency lock and wheelhouse."),
    "demonstrations": ("Choose a case", "Cedar Glass follows a carton printer registration check. Harbour Office follows a dehumidifier inspection and its inventory shortage."),
    "benchmarks": ("Compare workloads", "The warm search sample uses 10,000 synthetic chunks. The live inference measurement uses a smaller maintenance fixture and one laptop, so use each result with its own workload."),
    "limits": ("Track outstanding acceptance", "Read AC-06 and AC-14 in the acceptance record for the targets, observed results and remaining work. A successful demonstration does not close either gate."),
    "releases": ("Choose the versioned source", "Use the published release link to reproduce the tagged portfolio preview and follow its installation instructions."),
}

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

def shell(title, description, body, current="", scripts=()):
    """Render a standalone relative-path page with shared navigation."""
    sections = (("Demo", "demo.html"), ("Documentation", "docs.html"))
    links = "".join(f'<a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{name}</a>'
                    for name, href in sections)
    labels = {"workflows": "Agents and Workflows", "governance": "Security and Governance"}
    product_links = "".join(f'<a href="{slug}.html"{" aria-current=\"page\"" if current == slug + ".html" else ""}>{labels.get(slug, name)}</a>'
                            for slug, name, *_ in PLATFORM)
    case_links = (
        ("All use cases", "showcase.html"), ("Industrial operations", "showcase.html?case=industrial"),
        ("Aerospace maintenance", "showcase.html?case=workshop"),
        ("Secure knowledge management", "showcase.html#secure-knowledge"),
    )
    case_menu = "".join(f'<a href="{href}">{name}</a>' for name, href in case_links)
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
      <details class="platform-nav"><summary>Solutions</summary><div>{case_menu}</div></details>
      <details class="platform-nav"><summary>Engineering</summary><div><a href="engineering.html#architecture">Architecture</a><a href="engineering.html#benchmarks">Benchmarks</a><a href="engineering.html#security-controls">Security controls</a></div></details>
      {links}<a href="{REPO}">GitHub ↗</a>
    </nav>
    <button class="button menu-toggle" aria-controls="site-navigation" aria-expanded="false" type="button" hidden>Menu</button>
    <a class="button button-premium header-demo" href="docs.html#installation" aria-label="Run locally"><span class="header-demo-label">Run locally</span><span aria-hidden="true">↗</span></a>
    <div data-theme-control></div>
  </div></header>
  <main id="main">{body}</main>
  <footer class="frame footer"><span>SOVEREIGN · Self-hosted prototype</span><nav aria-label="Project resources">
    <a href="docs.html#installation">Installation</a><a href="docs.html#limits">Known limitations</a>
    <a href="{REPO}">Repository</a><a href="{REPO}/releases">Releases</a>
  </nav></footer>
</body></html>
"""


def diagram(title, steps, legacy_ids=False):
    controls = "".join(
        (f'<li id="stage-{index}">' if legacy_ids else '<li>')
        + f'<button class="diagram-step" type="button" aria-label="{escape(label)}">{escape(label)}'
          f'<span class="sr-only diagram-description">{escape(description)}</span></button></li>'
        for index, (label, description) in enumerate(steps))
    return f"""<figure class="interactive-diagram" data-diagram>
  <figcaption>{escape(title)}</figcaption>
  <ol class="diagram-controls" aria-label="{escape(title)}">{controls}</ol>
  <div class="diagram-reading"><strong data-diagram-label>{escape(steps[0][0])}</strong><p class="diagram-output" aria-live="polite">{escape(steps[0][1])}</p></div>
</figure>"""


PLATFORM_PATH = (
    ("Data sources", "Import synthetic equipment, inventory and document revisions. Preserve the identifiers needed to trace a recommendation."),
    ("Organisational ontology", "Connect facilities, equipment, service records and stock through typed relationships within each organisation."),
    ("Local AI", "Retrieve permitted source revisions, send the selected context to a local model and validate its citations."),
    ("Governed workflows", "Limit agents to their allowed tools and stage a typed maintenance proposal."),
    ("Human approval", "Require a separate authorised identity to review the target, task and evidence."),
    ("Audit and reporting", "Commit the approved work order with its audit event. Use lineage and reports to inspect the outcome."),
)


def transcript(case):
    source = case["source"]
    return f"""<div class="transcript row-evidence">
      <p class="transcript-question">{escape(case['question'])}</p>
      <blockquote>The inspection card records the next registration check on <strong>{escape(case['fact'])}</strong>.</blockquote>
      <p class="technical">This demo answer is scripted.</p>
      <details><summary>Read {escape(source['id'])}, revision {source['revision']}</summary>
        <p>{escape(source['text'])}</p></details>
    </div>"""


def operational_story(case):
    asset = case["asset"]
    source = case["source"]
    phases = (
        ("Equipment record", asset["name"], asset["id"], f"Located at {case['facility']['name']}.", "equipment"),
        ("Supporting document", source["title"], f"{source['id']} · revision {source['revision']}", source["text"], "equipment"),
        ("AI assessment", case["question"], "", f"The scripted answer gives {case['fact']} and cites {source['id']}, revision {source['revision']}.", "intelligence"),
        ("Maintenance proposal", case["proposal"], "Simulated request", f"The requester stages a proposal for {asset['id']} and attaches {source['id']} revision {source['revision']}.", "workflow"),
        ("Independent approval", "Review the exact proposal", "Simulated approver", "A separate reviewer checks the task, equipment and cited revision before approving the request.", "guided"),
        ("Work order", "Order created after approval", "IND-SIM-WO-01 · illustrative outcome", "The browser records the simulated work order and links it to the proposal, decision and source revision.", "guided"),
        ("Audit evidence", "Trace the decision", "Simulated audit trail", "The trail identifies the requester who staged the proposal and the approver who accepted it, then records the resulting work order.", "guided"),
    )
    tabs = "".join(f'<button type="button" data-product="{i}">{escape(phase[0])}</button>'
                   for i, phase in enumerate(phases))
    panels = []
    for i, (label, title, record, explanation, view) in enumerate(phases):
        href = 'demo.html?case=industrial&amp;' + ('guided=1' if view == 'guided' else f'view={view}')
        metadata = f'<p class="technical">{escape(record)}</p>' if record else ""
        panels.append(f"""<article class="product-panel" id="product-view-{i}">
          <h3>{escape(title)}</h3><p>{escape(explanation)}</p>{metadata}
          <a href="{href}">View this step in the demo →</a></article>""")
    return f'<div class="product-viewer grid-12" data-viewer><div class="product-controls">{tabs}</div><div class="product-stages">{"".join(panels)}</div></div>'


def data_rows(rows):
    return '<dl class="annotation-list row-evidence">' + "".join(
        f'<div><dt>{escape(label)}</dt><dd>{escape(detail)}</dd></div>' for label, detail in rows
    ) + "</dl>"


def homepage(template, case):
    replacements = {
        "repo": REPO,
        "operational story": operational_story(case),
        "interactive ontology": graph("ontology"),
        "platform architecture": diagram("Installed SOVEREIGN application", PLATFORM_PATH, legacy_ids=True),
        "intelligence example": transcript(case),
        "workflow example": data_rows((
            ("Target", case["asset"]["name"] + " · " + case["asset"]["id"]),
            ("Requested task", case["proposal"]),
            ("Evidence", case["source"]["id"] + " · revision " + str(case["source"]["revision"])),
            ("Effect", "Create a maintenance work order after independent approval."),
        )),
        "governance example": """<div class="row-evidence governance-explanation">
          <p>The application checks which records the signed-in user can access before retrieving them. Each agent can call only its assigned tools.</p>
          <p>A separate reviewer confirms the exact maintenance request. The audit trail links the resulting order to the reviewer’s decision and the source revision.</p>
        </div>""",
        "infrastructure example": diagram("Local deployment components", PLATFORM[-1][5]),
    }
    for name, markup in replacements.items():
        template = template.replace(f"<!-- {name} -->", markup)
    return template


def engineering():
    results = (
        ("Application regression", "79 tests passed in the recorded Windows run.", "The hosted workflow also covers Linux and container smoke tests.", REPO + "/actions/workflows/ci.yml", "Hosted CI"),
        ("Retrieval quality · AC-06 open", "14/20 grounded answers and 9/10 correct abstentions.", "Three repeats of the frozen fixture in Phase 7. The gate remains open.", BLOB + "docs/benchmarks/retrieval-quality.md", "Retrieval evidence"),
        ("Warm keyword search", "145.19 ms p95 over 10,000 synthetic chunks.", "Authenticated sequential keyword queries. Graph reads measured 26.0 ms p95.", BLOB + "docs/benchmarks/capacity-validation.md", "Capacity protocol"),
        ("Local inference", "2.300–2.367 s end to end for four assistant answers.", "Windows 11, GeForce RTX 5050 Laptop GPU, pinned local model and fixture corpus. First model content took 1.894–1.930 s in this sample.", BLOB + "docs/benchmarks/frontend-validation.md", "Inference measurements"),
        ("Disconnected operation · AC-14 open", "The warm search target passed.", "The host-uplink-off check and full resource protocol remain open.", BLOB + "ACCEPTANCE.md", "Acceptance record"),
    )
    rows = "".join(f'<div><dt>{title}</dt><dd><strong>{result}</strong><p>{scope}</p><a href="{href}">{label} ↗</a></dd></div>'
                   for title, result, scope, href, label in results)
    return f"""<header class="frame page-head"><div class="grid-12 page-summary"><h1>Engineering evidence</h1><p class="intro">Measurements from the native application, with the workload and acceptance limits behind each result.</p></div>
    <nav class="actions" aria-label="Engineering topics"><a href="#architecture">Architecture</a><a href="#benchmarks">Benchmarks</a><a href="#security-controls">Security controls</a></nav></header>
    <section id="architecture" class="frame chapter"><h2>Architecture</h2>{diagram("Native request path", PLATFORM[-1][5])}
      <p><a href="docs-architecture.html">Read the architecture reference →</a></p></section>
    <section id="benchmarks" class="frame chapter"><h2>Benchmarks and acceptance</h2><dl class="annotation-list engineering-results">{rows}</dl></section>
    <section id="security-controls" class="frame chapter"><h2>Security controls</h2><p>At the Phase 5 checkpoint, all 42 defensive assurance cases matched expected outcomes. The native application checks permissions before retrieval and requires separate approval for a work order. Audit verification depends on separately retained checkpoints.</p><p><a href="docs-security.html">Read the security reference →</a></p></section>"""


def graph(section_id="object-map"):
    return f"""<section class="frame chapter" id="{section_id}" data-graph>
  <div class="section-lead"><h2>Equipment and its records</h2>
  <p class="intro">Select an equipment, source or work-order record and follow its relationships. The example work order shows the outcome of simulated approval.</p></div>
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
      <p class="technical">Selected object</p><h3 data-object-name>Choose a record</h3><p class="technical" data-object-meta></p>
      <p data-object-description></p><details open data-object-relationships><summary>Relationships</summary><ul></ul></details>
      <details data-object-evidence hidden><summary>Source or operational reference</summary><div></div></details>
    </aside>
  </div>
  <p class="technical" data-graph-status role="status">Loading reviewed synthetic records…</p>
</section>"""


def capability(item, fixture):
    slug, label, problem, body, case, steps, doc, view = item
    situation = {
        "intelligence": "An operator needs an inspection date and the exact revision that supports it.",
        "ontology": "An equipment name alone does not tell a reviewer which facility owns it, which documents describe it or which supplies are available.",
        "workflows": "A maintenance recommendation must identify the equipment, requested work and evidence before it can enter an approval queue.",
        "governance": "An auditor needs to establish who proposed and approved a task and what the approval changed.",
        "infrastructure": "An operator needs a local installation that can be reproduced with known dependencies and a clearly bounded inference endpoint.",
    }[slug]
    policy, topic, related = {
        "intelligence": ("The server applies document and equipment scope before it assembles model context. It rejects unsupported citations or returns an abstention. AC-06 remains open.", "equipment-assessment", "Equipment maintenance assessment"),
        "ontology": ("The native graph checks organisation and compartment scope before returning any object, source or relationship. The public graph contains reviewed general-compartment fixture data.", "inventory-analysis", "Inventory shortage analysis"),
        "workflows": ("Only the configured maintenance action can create a work order. The requester cannot approve it. Native review checks the exact proposal and keeps the work order and audit record together.", "equipment-assessment", "Equipment maintenance assessment"),
        "governance": ("Application services own authorisation. The browser identity switch illustrates the independent-review rule; it does not authenticate users or enforce native access to records.", "document-compliance", "Document compliance review"),
        "infrastructure": ("Use an already configured, eligible Ollama model. The prototype trusts the local host and uses plaintext HTTP on loopback. Full disconnected validation remains open under AC-14.", "inventory-analysis", "Inventory shortage analysis"),
    }[slug]
    examples = {
        "intelligence": transcript(fixture),
        "workflows": data_rows((("Proposal", fixture["proposal"]), ("Target", fixture["asset"]["id"]),
                                 ("Review", "A separate approver must accept the proposed task."))),
        "governance": data_rows((("Requester", "Can stage the maintenance proposal."),
                                  ("Approver", "Can review the exact task and source revision."),
                                  ("Audit", "The simulated events show each identity and outcome."))),
        "infrastructure": data_rows((("Verified local setup", "Windows x64 with CPython 3.13.14."),
                                       ("Configuration", "Use the hash-locked wheel dependencies and an optional existing Ollama endpoint."))),
    }
    demo = "docs.html#installation" if slug == "infrastructure" else (
        "demo.html?case=industrial&amp;guided=1" if slug == "governance" else f"demo.html?case=industrial&amp;view={view}"
    )
    demo_heading = {"intelligence": "Read the P-04 citation", "workflows": "Put the printer request in the queue",
                    "governance": "Review as a separate approver", "infrastructure": "Start a local workspace"}
    demonstration = graph() if slug == "ontology" else f"""<section class="frame chapter grid-12 capability-row">
      <div class="row-copy"><h2>{demo_heading[slug]}</h2>
      <p>{case}</p><a href="{demo}">{'Open the installation guide' if slug == 'infrastructure' else 'Open the browser demo'} →</a></div>{examples.get(slug, '')}</section>"""
    return f"""<header class="frame page-head">
      <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="./#platform">Platform</a><span>{label}</span></nav>
      <div class="grid-12 page-summary"><h1>{label}</h1><div><p class="intro">{body}</p>
      <details class="problem-disclosure"><summary>{problem.rstrip('.')}</summary><p>{situation}</p></details></div></div>
    </header>
    {demonstration}
    <section class="frame chapter" id="how-it-works"><div class="grid-12 section-intro"><h2>How it works</h2>
      <p>Inspect each step to see what the installed application reads, checks or records.</p></div>
      {diagram(f"{label} architecture", steps)}</section>
    <section class="frame chapter grid-12 section-intro capability-policy"><h2>Security and governance</h2><div>
      <p>{policy}</p><p><a href="docs.html#{doc}">Technical documentation →</a></p>
      <p><a href="showcase.html?topic={topic}#{topic}">Related use case · {related} →</a></p></div></section>"""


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
        topic = {0: "equipment-assessment", 1: "inventory-analysis", 2: "document-compliance"}.get(index, f"case-{index + 1}")
        rows.append(f"""<article class="showcase-case" id="{topic}" data-case="{case}" data-category="{category}">
          <details><summary><span class="technical">{environment} · {category}</span><h2>{title}</h2><span class="case-problem">{problem}</span></summary>
          <dl><div><dt>Role</dt><dd>{role}</dd></div><div><dt>Available evidence</dt><dd>{evidence}</dd></div>
          <div><dt>Operational analysis</dt><dd>{workflow}</dd></div><div><dt>Governed action</dt><dd>{policy}</dd></div>
          <div><dt>Expected outcome</dt><dd>{outcome}</dd></div></dl>
          <a href="{href}">Open the simulation →</a>
          </details></article>""")
    return f"""<div class="frame page-head"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="./">Platform</a><span>Use cases</span></nav>
      <div class="grid-12 page-summary"><h1>SOVEREIGN Showcase</h1><p class="intro">Find a synthetic case by task or environment. Each case shows the records available to the operator, the action they can take and the outcome to expect.</p></div></div>
      <section class="frame chapter grid-12 section-intro" id="secure-knowledge"><h2>Secure knowledge management</h2><p>Prospective application. The prototype demonstrates permission-aware retrieval on synthetic maintenance records. A broader knowledge-management deployment remains untested. <a href="#case-6">See the retrieval example ↓</a></p></section>
      <section class="frame showcase" data-showcase aria-label="Operational scenarios">
        <div class="showcase-filters"><label>Search scenarios <input type="search" data-case-query placeholder="Equipment, evidence, roles…"></label>
        <label>Environment <select data-case-environment><option value="">All environments</option><option value="industrial">Cedar Glass</option><option value="workshop">Harbour Office</option></select></label>
        <label>Capability <select data-case-category><option value="">All capabilities</option>{category_options}</select></label></div>
        <p class="technical" data-case-count role="status">{len(CASES)} scenarios</p>
        <div class="showcase-results">{''.join(rows)}</div>
      </section>"""


def docs(topic=None):
    architecture = diagram("Native request path", PLATFORM[-1][5])
    subsections = (
        ("installation", "setup-commands", "Setup commands"),
        ("installation", "release-download", "Download the source"),
        ("architecture", "native-request-path", "Native request path"),
        ("architecture", "decision-lifecycle", "Decision lifecycle"),
        ("benchmarks", "benchmark-method", "Capacity benchmark"),
        ("limits", "acceptance-gates", "Open acceptance gates"),
        ("releases", "published-release", "Published release"),
    )
    outline = "".join(f'<li><a data-doc-topic="#{parent}" href="#{slug}">{label}</a></li>'
                      for parent, slug, label in subsections if topic is None or parent == topic)
    sections = []
    for index, (slug, title, content, path, label) in enumerate(DOCS):
        extra = {
            "installation": r"""<div id="setup-commands" class="command"><button class="button" type="button" data-copy>Copy command</button>
<pre><code><span class="command-name">.&#92;scripts&#92;setup.ps1</span>
<span class="command-name">.&#92;scripts&#92;sovereign.ps1</span> init <span class="command-flag">-Name</span> showcase <span class="command-flag">-Environment</span> both
<span class="command-name">.&#92;scripts&#92;sovereign.ps1</span> start <span class="command-flag">-Name</span> showcase <span class="command-flag">-OpenBrowser</span></code></pre><p class="technical" role="status"></p></div>""",
            "architecture": f'<div id="native-request-path">{architecture}</div><div id="decision-lifecycle">'
                            + diagram("Decision lifecycle", PLATFORM[2][5]) + "</div>",
            "deployment": f'<a href="{BLOB}docs/benchmarks/disconnected-deployment.md">Disconnected deployment evidence ↗</a>',
            "demonstrations": '<a href="demo.html?guided=1">Launch guided demo →</a>',
            "benchmarks": f'<p id="benchmark-method"><a href="{REPO}/actions/workflows/ci.yml">Hosted Windows, Linux and container checks ↗</a></p>',
            "limits": f'<p id="acceptance-gates"><a href="{BLOB}docs/portfolio/known-limitations.md">Full list of unresolved checks ↗</a></p>',
        }.get(slug, "")
        if slug in {"installation", "releases"}:
            extra += f'<div id="release-download" class="actions"><a class="button" href="{REPO}/releases/download/v0.1.0/sovereign-v0.1.0-source.zip">Download source ZIP ↓</a><a href="{REPO}/releases">Versioned releases ↗</a></div>' if slug == "installation" else f'<p id="published-release"><a href="{REPO}/releases/tag/v0.1.0">View v0.1.0 ↗</a></p>'
        neighbors = "".join(
            f'<a href="{f"docs-{DOCS[other][0]}.html" if topic else f"#{DOCS[other][0]}"}">{direction} {DOCS[other][1]}</a>'
            for other, direction in ((index - 1, "← Previous"), (index + 1, "Next →")) if 0 <= other < len(DOCS)
        )
        heading = "Architecture" if slug == "architecture" else title
        if topic == slug:
            note_title, note = TOPIC_NOTES[slug]
            extra += f'<section id="topic-notes"><h2>{note_title}</h2><p>{note}</p></section>'
        section_heading = f"<h2>{heading}</h2>" if topic is None else ""
        sections.append(f'<section id="{slug}" data-doc>{section_heading}<p>{content}</p>{extra}'
                        f'<p><a href="{BLOB+path}">{label} ↗</a></p>'
                        + (f'<p><a href="docs-{slug}.html">Open topic page →</a></p>' if not topic else "")
                        + f'<nav class="docs-neighbors" aria-label="{title} adjacent topics">{neighbors}</nav></section>')
    groups = "".join(f'<h3>{group}</h3><ul>' + "".join(f'<li><a href="{f"docs-{slug}.html" if topic else f"#{slug}"}"'
                     f'{" aria-current=\"page\"" if topic == slug else ""}>{title}</a></li>'
                     for slug, title, *_ in DOCS[start:end]) + '</ul>'
                     for group, start, end in (("Start", 0, 3), ("Build and govern", 3, 8), ("Operate and verify", 8, len(DOCS))))
    if topic:
        index = next(i for i, item in enumerate(DOCS) if item[0] == topic)
        title = DOCS[index][1]
        sections = [sections[index]]
        outline = f'<li><a href="#{topic}">{title}</a></li>{outline}<li><a href="#topic-notes">{TOPIC_NOTES[topic][0]}</a></li>'
    else:
        title = "SOVEREIGN documentation"
    return f"""<div class="frame docs-layout" data-docs{' data-doc-topic-page' if topic else ''}>
    <aside class="docs-sidebar">
      <form action="docs.html"><label for="docs-query">Search documentation</label><input id="docs-query" name="q" type="search" placeholder="Search titles and content"></form>
      <p class="technical" data-doc-status role="status"></p>
      <details open data-doc-menu><summary>Documentation categories</summary><nav aria-label="Documentation categories">{groups}</nav></details>
    </aside>
    <article class="docs-page"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="./">Platform</a>{'<a href="docs.html">Documentation</a>' if topic else '<span>Documentation</span>'}</nav>
      <h1>{title}</h1>
      {'' if topic else '<p class="intro">Set up the application, inspect the runtime and follow the evidence behind its validation results.</p>'}
      <div data-doc-sections>{''.join(sections)}</div>
    </article>
    <aside class="docs-toc"><h2>On this page</h2><nav aria-label="On this page"><ol>{outline}</ol></nav></aside>
</div>"""
