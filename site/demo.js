"use strict";

const select = document.querySelector("#scenario");
const role = document.querySelector("#role");
const shell = document.querySelector("#demo");
const statusLine = document.querySelector("#load-status");
const context = document.querySelector("#view-context");
const title = document.querySelector("#view-title");
const body = document.querySelector("#view-body");
const activity = document.querySelector("#activity");
const query = document.querySelector("#query");
const guide = document.querySelector("#guide");
const menu = document.querySelector("[data-demo-menu]");
const objectMap = document.querySelector("[data-demo-graph]");
const compact = matchMedia("(max-width: 640px)");
const links = [...document.querySelectorAll("[data-view]")];
const sessions = new Map();
const params = new URLSearchParams(location.search);
const guided = params.get("guided") === "1";
let cases;
let view = "overview";

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function action(label, handler, primary = false) {
  const button = node("button", label, primary ? "button button-action" : "button");
  button.type = "button";
  button.addEventListener("click", handler);
  return button;
}

function panel(heading, ...content) {
  const section = node("article", "", "panel");
  section.append(node("h3", heading), ...content);
  return section;
}

function columns(...panels) {
  const container = node("div", "", "split");
  container.append(...panels);
  return container;
}

function log(state, label) {
  state.events.push({label, identity: role.value});
  activity.textContent = label;
}

function navigate(next, focus = true) {
  view = next;
  const state = sessions.get(select.value);
  if (next === "audit" && state.lineageSeen) state.auditSeen = true;
  render();
  if (focus) title.focus();
}

function evidence(data, state) {
  const detail = node("details");
  detail.dataset.guideAction = "source";
  detail.append(node("summary", "Read source revision"), node("blockquote", data.source.text, "quote"));
  detail.addEventListener("toggle", () => {
    if (detail.open && state.recordSeen) { state.sourceSeen = true; renderGuide(data, state); }
  });
  return panel(data.source.title, node("p", data.source.id + " · revision " + data.source.revision, "technical"), detail);
}

function table(label, headers, rows, className = "") {
  const table = node("table", "", "stock-table " + className);
  const heading = node("tr");
  for (const name of headers) {
    const cell = node("th", name);
    cell.scope = "col";
    heading.append(cell);
  }
  const head = node("thead");
  head.append(heading);
  const body = node("tbody");
  for (const values of rows) {
    const row = node("tr");
    for (const value of values) {
      const cell = node("td");
      cell.append(value);
      row.append(cell);
    }
    body.append(row);
  }
  const caption = node("caption", label, "sr-only");
  table.append(caption, head, body);
  return table;
}

function stockList(data) {
  return table("Synthetic inventory", ["Stock item", "On hand", "Required"], data.stock.map(row => {
    const item = node("div");
    item.append(node("strong", row.label), node("span", row.sku, "technical"));
    return [item, String(row.on_hand), String(row.required)];
  }));
}

function facts(data, state) {
  const overview = node("dl", "", "demo-facts");
  const shortage = data.stock.filter(row => row.on_hand < row.required).length;
  const values = [["Next inspection", data.fact], ["Stock lines below requirement", String(shortage)],
    ["Maintenance request", state.approved ? "Approved" : state.requested ? "Awaiting review" : "No proposal"]];
  for (const [label, value] of values) {
    const item = node("div");
    item.append(node("dt", label), node("dd", value));
    overview.append(item);
  }
  return overview;
}

function equipment(data, state) {
  const term = query.value.trim().toLowerCase();
  const entries = [
    ["Facility", data.facility],
    ["Equipment", data.asset],
    ["Source document", data.source],
  ].filter(([kind, entry]) => (kind + " " + entry.id + " " + (entry.name || entry.title)).toLowerCase().includes(term));
  const list = node("ul", "", "records");
  for (const [kind, entry] of entries) {
    const item = node("li", "", "record");
    const summary = node("div");
    summary.append(node("strong", entry.name || entry.title), node("span", kind + " · " + entry.id, "technical"));
    item.append(summary);
    if (entry === data.asset) {
      const inspect = action("Select equipment", () => {
        state.equipmentSelected = true;
        render();
        title.focus();
      });
      inspect.dataset.guideAction = "equipment";
      item.append(inspect);
    }
    if (entry === data.source) item.append(action("Open evidence", () => {
      const detail = body.querySelector("details");
      detail.open = true;
      detail.querySelector("summary").focus();
    }));
    list.append(item);
  }
  const selection = state.equipmentSelected ? panel("Selected equipment", node("p", data.asset.name),
    node("p", data.asset.id + " · " + data.facility.name, "technical"),
    action("Inspect maintenance record", () => {
      state.recordSeen = true;
      render();
      title.focus();
    })) : null;
  if (selection) {
    selection.querySelector("button").dataset.guideAction = "record";
    if (state.recordSeen) selection.append(node("p", "The maintenance record lists " + data.fact + " as the next inspection date.", "quote"));
  }
  const records = panel("Matching records", entries.length ? list : node("p", "No records match this search."));
  if (selection) records.append(selection);
  const side = node("div");
  side.append(evidence(data, state), panel("Inventory", stockList(data)));
  return columns(records, side);
}

const guideSteps = [
  ["Select equipment", "Equipment record", "equipment", "equipment"],
  ["Inspect the record", "Maintenance record", "equipment", "record"],
  ["Read the source", "Supporting document", "equipment", "source"],
  ["Request assessment", "Scripted AI assessment", "intelligence", "replay"],
  ["Inspect citation", "Source revision", "intelligence", "citation"],
  ["Create proposal", "Simulated maintenance proposal", "workflow", "proposal"],
  ["Switch identity", "Independent reviewer", "approval", "reviewer"],
  ["Approve request", "Separate human approval", "approval", "approve"],
  ["Inspect work order", "Work order and lineage", "lineage", "order"],
  ["Trace audit evidence", "Audit events and actors", "audit", "audit"],
];

function renderGuide(data, state) {
  if (!guided) return;
  guide.hidden = false;
  const complete = [state.equipmentSelected, state.recordSeen, state.sourceSeen, state.replayed, state.citationSeen,
    state.requested, role.value === "approver" || state.approved, state.approved, state.lineageSeen, state.auditSeen];
  const step = complete.findIndex(done => !done);
  const header = node("div", "", "guide-header");
  header.append(node("strong", step < 0 ? "Walkthrough complete." : guideSteps[step][1]),
    node("span", step < 0 ? "10 of 10 steps complete" : `Guided walkthrough · Step ${step + 1} of 10`, "technical"));
  const contents = node("details");
  const list = node("ol");
  guideSteps.forEach(([, name], index) => {
    const item = node("li", name);
    if (index === step) item.setAttribute("aria-current", "step");
    list.append(item);
  });
  contents.append(node("summary", "All walkthrough steps"), list);
  guide.replaceChildren(header);
  if (step === -1) {
    guide.append(node("p", "Inspect the simulated order in Work order lineage or read the event history in Execution audit."));
    return;
  }
  const [label, , destination, target] = guideSteps[step];
  const advance = action(label, () => {
    if (target === "proposal") role.value = "requester";
    if (target === "reviewer") role.value = "approver";
    if (target === "equipment") query.value = "";
    navigate(destination);
    const control = body.querySelector(`[data-guide-action="${target}"]`);
    if (control instanceof HTMLDetailsElement) {
      control.open = true;
      control.querySelector("summary").focus();
      state.sourceSeen = true;
      renderGuide(data, state);
    } else control?.click();
  }, true);
  guide.append(advance, contents);
}

function decisionReceipt(data, state) {
  const prefix = data.asset.id.split("-")[0];
  const source = node("details");
  source.append(node("summary", data.source.title + " · " + data.source.id + ", revision " + data.source.revision),
    node("blockquote", data.source.text, "quote"));
  const graphLink = node("a", data.asset.id + " · " + data.facility.id);
  graphLink.href = objectMap.href;
  const references = state.events.flatMap((event, index) =>
    ["Proposal staged for review", "Proposal approved", "Simulated work order created"].includes(event.label)
      ? [index + 1] : []);
  const audit = references.length
    ? action(`View audit ${references.length === 1 ? "step" : "steps"} ${references.join(", ")}`, () => navigate("audit"))
    : "No proposal events yet.";
  const fields = [
    ["Requester", state.requested ? prefix + "-requester" : "No request submitted"],
    ["Source document", source], ["Ontology objects", graphLink],
    ["AI recommendation", state.assessmentAttached ? "Scripted inspection date · " + data.fact : "No scripted assessment attached"],
    ["Proposed action", state.requested ? data.proposal : "No proposal staged"],
    ["Approval status", state.approved ? "Approved by " + prefix + "-approver" : state.requested ? "Awaiting independent review" : "Not submitted"],
    ["Work order", state.approved ? prefix + "-SIM-WO-01" : "No work order created"],
    ["Audit reference", audit],
  ];
  const receipt = node("dl", "", "annotation-list");
  for (const [label, value] of fields) {
    const row = node("div");
    const detail = node("dd");
    detail.append(value);
    row.append(node("dt", label), detail);
    receipt.append(row);
  }
  return receipt;
}

function orderRecord(data, state) {
  if (!state.approved) return panel("No simulated work order", node("p", "A separate reviewer must approve the proposal first."),
    action("Open approval centre", () => navigate("approval")));
  const orderId = data.asset.id.split("-")[0] + "-SIM-WO-01";
  const lineage = node("ol", "", "lineage-list");
  for (const reference of [data.asset.id + " · " + data.asset.name, data.source.id + " · revision " + data.source.revision,
    ...(state.assessmentAttached ? ["Scripted assessment · " + data.fact] : []),
    "Proposal · " + data.proposal, "Independent simulated approval", orderId + " · Created"]) {
    lineage.append(node("li", reference));
  }
  const open = action("Inspect resulting work order", () => {
    state.lineageSeen = true;
    render();
    title.focus();
  }, true);
  open.dataset.guideAction = "order";
  return panel("Simulated work order " + orderId, node("p", data.proposal), state.lineageSeen
    ? panel("Decision lineage", lineage, action("Trace audit evidence", () => navigate("audit"), true)) : open);
}

function render() {
  const data = cases[select.value];
  const state = sessions.get(select.value);
  context.textContent = data.name + " · Browser simulation";
  objectMap.href = `ontology.html?case=${select.value}#object-map`;
  for (const link of links) {
    if (link.dataset.view === view) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  body.replaceChildren();
  activity.textContent = "";
  const names = {overview: "Operational overview", equipment: "Equipment and documents", intelligence: "Intelligence",
    workflow: "Operational workflows", approval: "Approval centre", lineage: "Work order lineage",
    audit: "Execution audit", report: "Operations report", receipt: "Decision receipt"};
  title.textContent = names[view];

  if (view === "overview") {
    body.append(facts(data, state), columns(
      panel(data.asset.name, node("p", data.asset.id + " · " + data.facility.name, "technical"),
        action("Inspect equipment", () => navigate("equipment"), true)),
      panel("Inspection source", node("p", data.source.title), node("p", data.source.id + " · revision " + data.source.revision, "technical"),
        action("Open intelligence", () => navigate("intelligence"))),
    ));
  } else if (view === "equipment") {
    body.append(equipment(data, state));
  } else if (view === "intelligence") {
    const question = panel("Maintenance question", node("p", data.question, "quote"));
    if (!state.replayed) question.append(node("p", "Replay a scripted answer from the selected source.", "technical"));
    question.append(action("Replay response", () => {
      if (!state.replayed) {
        state.replayed = true;
        log(state, "Source-grounded response replayed");
      }
      const announcement = activity.textContent;
      render();
      title.focus();
      activity.textContent = announcement;
    }, true));
    question.querySelector("button").dataset.guideAction = "replay";
    if (state.replayed) {
      question.append(node("p", "The source records " + data.fact + ".", "quote"),
        node("p", "This demo answer is scripted.", "technical"));
      const citation = action("Inspect citation", () => {
        state.citationSeen = true;
        const source = body.querySelector("details");
        source.open = true;
        source.querySelector("summary").focus();
        renderGuide(data, state);
      });
      citation.dataset.guideAction = "citation";
      question.append(citation, action("Open workflow", () => navigate("workflow")));
    }
    body.append(columns(question, evidence(data, state)));
  } else if (view === "workflow") {
    const run = panel("Proposed maintenance", node("p", data.proposal),
      node("p", "Target " + data.asset.id + " · source " + data.source.id + " / " + data.source.revision, "technical"));
    if (!state.requested) {
      run.append(node("p", role.value === "requester" ? "Stage a simulated proposal for separate review." : "Select the requester identity to stage a proposal."));
      const stage = action("Stage proposal", () => {
        if (role.value !== "requester" || state.requested) return;
        state.requested = true;
        state.assessmentAttached = state.replayed;
        render();
        title.focus();
        log(state, "Proposal staged for review");
      }, true);
      stage.disabled = role.value !== "requester";
      stage.dataset.guideAction = "proposal";
      run.append(stage);
    } else {
      run.append(node("p", state.approved ? "Simulated approval recorded." : "Awaiting independent approval."),
        action("Open approval centre", () => navigate("approval")));
    }
    body.append(columns(run, evidence(data, state)));
  } else if (view === "approval") {
    const review = panel("Independent review");
    if (!state.requested) {
      review.append(node("p", "There is no proposal to review. Stage a request in Workflows first."),
        action("Open Workflows", () => navigate("workflow")));
    } else if (state.approved) {
      review.append(node("p", "Simulated work order created for " + data.asset.id + "."),
        action("Open simulated work order", () => navigate("lineage")),
        action("Inspect audit trail", () => navigate("audit"), true));
    } else {
      review.append(node("p", data.proposal), node("p", role.value === "approver"
        ? "Check the maintenance task and source revision before approving."
        : "This request needs a different reviewer. Switch the simulated identity to Approver."));
      const approve = action("Approve simulated proposal", () => {
        if (role.value !== "approver" || state.approved) return;
        state.approved = true;
        state.events.push({label: "Proposal approved", identity: role.value});
        render();
        title.focus();
        log(state, "Simulated work order created");
      }, true);
      approve.disabled = role.value !== "approver";
      approve.dataset.guideAction = "approve";
      review.append(approve);
    }
    body.append(columns(review, evidence(data, state)));
  } else if (view === "lineage") {
    body.append(columns(orderRecord(data, state), evidence(data, state)));
    if (state.approved) body.append(action("Open decision receipt", () => navigate("receipt")));
  } else if (view === "receipt") {
    body.append(decisionReceipt(data, state));
  } else if (view === "report") {
    const shortage = data.stock.filter(row => row.on_hand < row.required).length;
    const capture = node("a", "Inspect the reviewed native report screenshot ↗");
    capture.href = "assets/reports.png";
    const orders = state.approved ? "1 simulated work order" : "0 simulated work orders";
    body.append(columns(panel("Synthetic snapshot", node("p", data.asset.name), node("p",
      `${shortage} stock ${shortage === 1 ? "line" : "lines"} below requirement · ${orders}`, "technical"),
      stockList(data), capture), evidence(data, state)));
  } else if (view === "audit") {
    const events = state.events.map((event, index) => [
      String(index + 1), node("strong", event.label), event.identity === "requester" ? "Requester" : "Approver"
    ]);
    body.append(panel("Simulated audit trail", events.length ? table("Audit events", ["Step", "Event", "Identity"], events, "records")
      : node("p", "No actions recorded for this scenario.")));
  }
  renderGuide(data, state);
}

async function start() {
  const response = await fetch("demo-data.json");
  if (!response.ok) throw new Error("Could not load the synthetic records.");
  cases = await response.json();
  for (const [id, record] of Object.entries(cases)) {
    select.add(new Option(record.name, id));
    sessions.set(id, {replayed: false, requested: false, approved: false, events: []});
  }
  const chosen = params.get("case");
  if (sessions.has(chosen)) select.value = chosen;
  const initial = params.get("view");
  if (links.some(link => link.dataset.view === initial)) view = initial;
  const syncMenu = () => { menu.open = !compact.matches; };
  compact.addEventListener("change", syncMenu);
  syncMenu();
  for (const link of links) link.addEventListener("click", () => {
    if (compact.matches) menu.open = false;
    navigate(link.dataset.view);
  });
  select.addEventListener("change", () => {
    query.value = "";
    role.value = "requester";
    navigate("overview", false);
  });
  role.addEventListener("change", render);
  document.querySelector("#find").addEventListener("submit", event => {
    event.preventDefault();
    navigate("equipment");
  });
  document.querySelector("#reset").addEventListener("click", () => {
    sessions.set(select.value, {replayed: false, requested: false, approved: false, events: []});
    query.value = "";
    role.value = "requester";
    navigate("overview");
    activity.textContent = "Scenario reset.";
  });
  render();
  statusLine.hidden = true;
  shell.hidden = false;
}

start().catch(() => {
  statusLine.textContent = "The browser demo could not load. Try again or open the documentation.";
});
