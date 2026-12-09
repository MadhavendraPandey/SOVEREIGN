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
  const button = node("button", label, primary ? "button button-premium" : "button");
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

function stockList(data) {
  const stock = node("ul", "", "records");
  for (const row of data.stock) {
    const item = node("li", "", "record");
    item.append(node("strong", row.label), node("span", `${row.sku} · ${row.on_hand} on hand / ${row.required} required`, "technical"));
    stock.append(item);
  }
  return stock;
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
    if (state.recordSeen) selection.append(node("p", "Next recorded inspection: " + data.fact + ".", "quote"));
  }
  const records = panel("Visible sample records", entries.length ? list : node("p", "No matching sample records."));
  if (selection) records.append(selection);
  return columns(records, panel("Supporting records", evidence(data, state), panel("Fixture inventory", stockList(data))));
}

const guideSteps = [
  ["Select equipment", "Choose the equipment object in this scenario.", "equipment", "equipment"],
  ["Inspect the record", "Open its maintenance requirement.", "equipment", "record"],
  ["Read the source", "Expand the exact evidence revision.", "equipment", "source"],
  ["Request assessment", "Request a replay of the scripted assessment.", "intelligence", "replay"],
  ["Inspect citation", "Confirm the supporting revision for the scripted response.", "intelligence", "citation"],
  ["Create proposal", "Stage the simulated maintenance proposal.", "workflow", "proposal"],
  ["Switch identity", "Continue as an independent simulated reviewer.", "approval", "reviewer"],
  ["Approve request", "Confirm the exact simulated maintenance proposal.", "approval", "approve"],
  ["Inspect work order", "Open the resulting order and its lineage.", "lineage", "order"],
  ["Trace audit evidence", "Read the ordered events and the identity behind each decision.", "audit", "audit"],
];

function renderGuide(data, state) {
  if (!guided) return;
  guide.hidden = false;
  const complete = [state.equipmentSelected, state.recordSeen, state.sourceSeen, state.replayed, state.citationSeen,
    state.requested, role.value === "approver" || state.approved, state.approved, state.lineageSeen, state.auditSeen];
  const step = complete.findIndex(done => !done);
  const list = node("ol");
  guideSteps.forEach(([label], index) => {
    const item = node("li", label);
    if (index === step) item.setAttribute("aria-current", "step");
    list.append(item);
  });
  guide.replaceChildren(node("strong", "Guided maintenance walkthrough"), list);
  if (step === -1) {
    guide.append(node("p", "Walkthrough complete. The simulated work order and audit evidence remain in this tab."));
    return;
  }
  const [label, description, destination, target] = guideSteps[step];
  guide.append(node("p", description));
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
  guide.append(advance);
}

function orderRecord(data, state) {
  if (!state.approved) return panel("No simulated work order", node("p", "A separate reviewer must approve the proposal first."),
    action("Open approval centre", () => navigate("approval")));
  const orderId = data.asset.id.split("-")[0] + "-SIM-WO-01";
  const lineage = node("ol", "", "lineage-list");
  for (const reference of [data.asset.id + " · " + data.asset.name, data.source.id + " · revision " + data.source.revision,
    ...(state.replayed ? ["Scripted assessment · " + data.fact] : []),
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
  context.textContent = data.name + " / " + role.value;
  for (const link of links) {
    if (link.dataset.view === view) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  body.replaceChildren();
  activity.textContent = "";
  const names = {overview: "Dashboard", equipment: "Equipment and documents", intelligence: "Intelligence",
    workflow: "Operational workflows", approval: "Approval centre", lineage: "Work order lineage",
    audit: "Execution audit", report: "Operations report"};
  title.textContent = names[view];

  if (view === "overview") {
    body.append(columns(
      panel(data.asset.name, node("p", data.asset.id + " · " + data.facility.name, "technical"),
        node("p", "Follow the maintenance question from its source revision through a simulated approval."),
        action("Inspect equipment", () => navigate("equipment"), true)),
      panel("Maintenance evidence", node("p", data.source.title), node("p", data.source.id + " · revision " + data.source.revision, "technical"),
        action("Open Intelligence", () => navigate("intelligence"))),
    ));
  } else if (view === "equipment") {
    body.append(equipment(data, state));
  } else if (view === "intelligence") {
    const question = panel("Sample question", node("p", data.question, "quote"),
      node("p", "Scripted replay from the synthetic evidence. No model call."));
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
      question.append(node("p", "Scripted AI response", "panel-heading"),
        node("p", "The source records " + data.fact + ".", "quote"));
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
    const run = panel("Maintenance request", node("p", data.proposal),
      node("p", "Target " + data.asset.id + " · source " + data.source.id + " / " + data.source.revision, "technical"));
    if (!state.requested) {
      run.append(node("p", role.value === "requester" ? "Stage a simulated proposal for separate review." : "Select the requester identity to stage a proposal."));
      const stage = action("Stage proposal", () => {
        if (role.value !== "requester" || state.requested) return;
        state.requested = true;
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
    const review = panel("Human review");
    if (!state.requested) {
      review.append(node("p", "Stage a proposal in Workflows before opening a review."),
        action("Open Workflows", () => navigate("workflow")));
    } else if (state.approved) {
      review.append(node("p", "Simulated work order created for " + data.asset.id + "."),
        action("Open simulated work order", () => navigate("lineage")),
        action("Inspect audit trail", () => navigate("audit"), true));
    } else {
      review.append(node("p", data.proposal), node("p", role.value === "approver"
        ? "Review the exact sample request and simulate the approval."
        : "The simulated requester cannot approve this proposal. Select Approver in the identity control."));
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
  } else if (view === "report") {
    const shortage = data.stock.filter(row => row.on_hand < row.required).length;
    const capture = node("a", "Inspect the reviewed native report screenshot ↗");
    capture.href = "assets/reports.png";
    const orders = state.approved ? "1 simulated work order" : "0 simulated work orders";
    body.append(columns(panel("Synthetic snapshot", node("p", data.asset.name), node("p",
      `${shortage} stock ${shortage === 1 ? "line" : "lines"} below requirement · ${orders}`, "technical"),
      stockList(data), capture), evidence(data, state)));
  } else if (view === "audit") {
    const list = node("ol", "", "records");
    for (const [index, event] of state.events.entries()) {
      const item = node("li", "", "record");
      item.append(node("strong", event.label), node("span", "#" + (index + 1) + " · " + event.identity, "technical"));
      list.append(item);
    }
    body.append(panel("Simulated audit trail", node("p", "This event trail is held in the current tab and clears when refreshed."),
      state.events.length ? list : node("p", "No actions recorded for this scenario.")));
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
  for (const link of links) link.addEventListener("click", () => navigate(link.dataset.view));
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
