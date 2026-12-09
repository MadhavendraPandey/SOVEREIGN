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
const links = [...document.querySelectorAll("[data-view]")];
const sessions = new Map();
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
  render();
  if (focus) title.focus();
}

function evidence(data) {
  const detail = node("details");
  detail.append(node("summary", "Read source revision"), node("blockquote", data.source.text, "quote"));
  return panel(data.source.title, node("p", data.source.id + " · revision " + data.source.revision, "technical"), detail);
}

function equipment(data) {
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
    if (entry === data.source) item.append(action("Open evidence", () => {
      const detail = body.querySelector("details");
      detail.open = true;
      detail.querySelector("summary").focus();
    }));
    list.append(item);
  }
  return columns(panel("Visible sample records", entries.length ? list : node("p", "No matching sample records.")), evidence(data));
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
    workflow: "Operational workflows", approval: "Approval centre", audit: "Execution audit"};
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
    body.append(equipment(data));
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
    if (state.replayed) {
      question.append(node("p", "Scripted AI response", "panel-heading"),
        node("p", "The source records " + data.fact + ".", "quote"),
        action("Open workflow", () => navigate("workflow")));
    }
    body.append(columns(question, evidence(data)));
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
      run.append(stage);
    } else {
      run.append(node("p", state.approved ? "Simulated approval recorded." : "Awaiting independent approval."),
        action("Open approval centre", () => navigate("approval")));
    }
    body.append(columns(run, evidence(data)));
  } else if (view === "approval") {
    const review = panel("Human review");
    if (!state.requested) {
      review.append(node("p", "Stage a proposal in Workflows before opening a review."),
        action("Open Workflows", () => navigate("workflow")));
    } else if (state.approved) {
      review.append(node("p", "Simulated work order created for " + data.asset.id + "."),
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
      review.append(approve);
    }
    body.append(columns(review, evidence(data)));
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
}

async function start() {
  const response = await fetch("demo-data.json");
  if (!response.ok) throw new Error("Could not load the synthetic records.");
  cases = await response.json();
  for (const [id, record] of Object.entries(cases)) {
    select.add(new Option(record.name, id));
    sessions.set(id, {replayed: false, requested: false, approved: false, events: []});
  }
  const chosen = new URLSearchParams(location.search).get("case");
  if (sessions.has(chosen)) select.value = chosen;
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
