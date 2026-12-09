const el = (id) => document.getElementById(id);
const domain = encodeURIComponent(el("workflow-console").dataset.domain);
const base = "/api/v1/domains/" + domain + "/workflows";
const form = el("workflow-form");
const statusLine = el("workflow-status");
let selected = null;
const parameters = new URLSearchParams(location.search);

function workspaceLink(label, path) {
  const link = element("a", label);
  link.href = "/domains/" + domain + path;
  return link;
}

function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

async function request(path, options = {}) {
  const headers = {};
  if (options.method === "POST") {
    const auth = await fetch("/api/v1/auth/session");
    if (!auth.ok) throw new Error("Sign in again to continue.");
    headers["X-CSRF-Token"] = (await auth.json()).csrf;
  }
  if (options.body !== undefined) headers["Content-Type"] = "application/json";
  const response = await fetch(base + path, { ...options, headers });
  const body = await response.json();
  if (!response.ok) {
    const error = new Error(body.error?.message || "Workflow state: " + (body.state || response.status));
    error.status = response.status;
    throw error;
  }
  return body;
}

function post(path, body) {
  return request(path, {method: "POST", body: body === undefined ? undefined : JSON.stringify(body)});
}

function button(label, handler) {
  const node = element("button", label);
  node.type = "button";
  node.addEventListener("click", () => act(handler));
  return node;
}

function proposalDetails(item) {
  const details = document.createElement("details");
  details.append(element("summary", item.asset + " · " + item.category.replaceAll("_", " ") + " · " + item.state));
  const origin = item.draft_origin === "local_ai" ? "Local model draft" : "Template draft";
  details.append(element("p", origin + " · requested by " + item.requester + " · asset version " + item.target_version));
  if (item.decision) {
    details.append(element("p", "Reviewed by " + item.decision.reviewer + " · " + item.decision.choice +
      " · " + new Date(item.decision.made_at * 1000).toLocaleString()));
  }
  if (item.work_order) {
    const link = element("a", item.work_order);
    link.href = "/domains/" + domain + "/objects/" + encodeURIComponent(item.work_order);
    details.append(link);
  }
  details.append(element("p", ""));
  details.lastChild.append(workspaceLink("Approval and audit record", "/approval-records/" + encodeURIComponent(item.proposal_id)));
  const evidence = element("ul", "");
  for (const dependency of item.dependencies.filter(row => row[0] === "source")) {
    const [, id, rev] = dependency;
    const entry = element("li", "");
    const link = element("a", id + " · revision " + rev);
    link.href = "/domains/" + domain + "/sources/" + encodeURIComponent(id) + "/" + encodeURIComponent(rev);
    entry.append(link);
    evidence.append(entry);
  }
  const payload = document.createElement("details");
  payload.append(element("summary", "Exact proposal and provenance"), element("pre", JSON.stringify(item, null, 2)));
  details.append(evidence, payload);
  return details;
}

async function act(handler) {
  try {
    statusLine.textContent = "";
    await handler();
  } catch (error) {
    statusLine.textContent = error.message;
  }
}

async function showRun(runId) {
  const item = await request("/runs/" + encodeURIComponent(runId));
  selected = item.id;
  const area = el("workflow-current");
  area.replaceChildren(element("p", item.asset + " · " + item.state));
  const links = element("p", "");
  links.className = "product-links";
  links.append(workspaceLink("Equipment", "/objects/" + encodeURIComponent(item.asset)),
    workspaceLink("Equipment report", "/reports?asset=" + encodeURIComponent(item.asset)),
    workspaceLink("Execution audit", "/audit?run=" + encodeURIComponent(item.id)));
  area.append(links);
  for (const task of item.tasks) {
    const details = document.createElement("details");
    details.append(element("summary", task.tool.replaceAll("_", " ") + " · " + task.state));
    if (task.output) details.append(element("pre", JSON.stringify(task.output, null, 2)));
    const sources = task.tool === "document_evidence" ? task.output?.sources || [] : [];
    for (const source of sources) {
      const id = source.id || source.source_id;
      if (id && source.revision) {
        const row = element("p", "");
        row.append(workspaceLink(id + " · revision " + source.revision,
          "/sources/" + encodeURIComponent(id) + "/" + encodeURIComponent(source.revision)));
        details.append(row);
      }
    }
    if (task.outcome !== null) details.append(element("p", task.outcome + (task.elapsed_ms === null ? "" : " · " + task.elapsed_ms + " ms")));
    area.append(details);
  }
  if (item.proposal) {
    const proposal = element("p", "Proposal " + item.proposal.state + " · " + item.proposal.id + " ");
    proposal.append(workspaceLink("View approval record", "/approval-records/" + encodeURIComponent(item.proposal.id)));
    area.append(proposal);
  }
  area.append(element("p", "Trace chain " + (item.audit.valid ? "verified" : "verification failed")));
  el("workflow-controls").hidden = false;
  el("workflow-advance").disabled = item.state !== "ready";
  el("workflow-recover").disabled = !["running", "failed"].includes(item.state);
  el("workflow-cancel").disabled = !["ready", "running", "failed", "awaiting_approval"].includes(item.state);
}

async function refresh() {
  const history = el("workflow-history");
  if (history) {
    const runs = (await request("/runs")).items;
    history.replaceChildren();
    for (const item of runs) {
      const li = document.createElement("li");
      li.append(button(item.asset + " · " + item.definition + " · " + item.state, () => showRun(item.id)));
      history.append(li);
    }
  }
  const queue = el("workflow-queue");
  if (!queue) return;
  let items;
  try {
    items = (await request("/proposals")).items;
  } catch (error) {
    if (error.status === 404) return;
    throw error;
  }
  el("workflow-review").hidden = false;
  queue.replaceChildren();
  if (!items.length) queue.append(element("li", "No pending proposals in your scope."));
  for (const item of items) {
    const li = document.createElement("li");
    const summary = proposalDetails(item);
    if (parameters.get("proposal") === item.proposal_id) summary.open = true;
    const decide = (choice) => async () => {
      const receipt = await post("/proposals/" + encodeURIComponent(item.proposal_id) + "/decision",
        {digest: item.digest, choice});
      await refresh();
      statusLine.textContent = receipt.work_order ? "Work order " + receipt.work_order + " created." : "Proposal " + receipt.state + ".";
    };
    const actions = element("div", "");
    actions.className = "approval-actions";
    const reject = button("Reject", decide("reject"));
    reject.className = "secondary";
    const approve = button("Approve exact proposal", decide("approve"));
    approve.className = "button-premium";
    actions.append(approve, reject);
    summary.append(actions);
    li.append(summary);
    queue.append(li);
  }
  const decisions = el("decision-history");
  if (decisions) {
    const rows = (await request("/decisions")).items;
    decisions.replaceChildren();
    for (const item of rows) {
      const row = element("li", "");
      row.append(proposalDetails(item));
      decisions.append(row);
    }
    if (!rows.length) decisions.append(element("li", "No previous decisions are visible."));
  }
}

if (form) {
  const definition = parameters.get("definition");
  if ([...form.elements.definition.options].some(option => option.value === definition)) {
    form.elements.definition.value = definition;
  }
  function updateDraft() {
    const request = form.elements.definition.value === "maintenance-request";
    el("draft-row").hidden = !request;
    if (el("draft-model-row")) el("draft-model-row").hidden = !request || form.elements.draft.value !== "local_ai";
  }
  form.elements.definition.addEventListener("change", updateDraft);
  form.elements.draft.addEventListener("change", updateDraft);
  updateDraft();
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const startButton = form.querySelector("button");
    const startLabel = startButton.textContent;
    startButton.disabled = true;
    startButton.setAttribute("aria-busy", "true");
    startButton.textContent = "Starting…";
    act(async () => {
      try {
        const definition = form.elements.definition.value;
        const input = {asset: form.elements.asset.value.trim()};
        if (definition === "maintenance-request") input.draft = form.elements.draft.value;
      if (input.draft === "local_ai" && form.elements.model) input.model = form.elements.model.value;
        const run = await post("/runs", {definition, input});
        selected = run.id;
        await showRun(run.id);
        for (let index = 0; index < 8; index += 1) {
          const outcome = await post("/runs/" + run.id + "/advance");
          if (outcome.state !== "ready" || selected !== run.id) break;
        }
        await showRun(run.id);
        await refresh();
      } finally {
        startButton.disabled = false;
        startButton.removeAttribute("aria-busy");
        startButton.textContent = startLabel;
      }
    });
  });

  for (const action of ["advance", "recover", "cancel"]) {
    el("workflow-" + action).addEventListener("click", () => act(async () => {
      if (!selected) return;
      const run = selected;
      await post("/runs/" + encodeURIComponent(run) + "/" + action);
      await showRun(run);
      await refresh();
    }));
  }
}

act(async () => {
  await refresh();
  if (form && parameters.get("run")) await showRun(parameters.get("run"));
});
