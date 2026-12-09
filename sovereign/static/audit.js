const workspace = document.querySelector("[data-audit]");
const events = document.getElementById("audit-events");
const status = document.getElementById("audit-status");
const filter = document.getElementById("audit-filter");
let selection = 0;

filter.addEventListener("input", () => {
  for (const item of events.children) {
    item.hidden = !item.textContent.toLowerCase().includes(filter.value.trim().toLowerCase());
  }
});

async function showAudit(run, eventSequence) {
  const current = ++selection;
  for (const candidate of workspace.querySelectorAll("[data-run]")) {
    candidate.setAttribute("aria-pressed", String(candidate.dataset.run === run));
  }
  events.replaceChildren();
  status.className = "state-message state-information";
  status.textContent = "Loading execution events…";
  try {
    const path = "/api/v1/domains/" + encodeURIComponent(workspace.dataset.audit) +
      "/workflows/runs/" + encodeURIComponent(run);
    const response = await fetch(path);
    if (!response.ok) throw new Error("Execution evidence is unavailable.");
    const {audit} = await response.json();
    if (current !== selection) return;
    for (const record of audit.events) {
      const item = document.createElement("li");
      const detail = document.createElement("details");
      const label = document.createElement("summary");
      label.textContent = record.action.replaceAll("_", " ") + " · " + record.actor;
      const sequence = document.createElement("span");
      sequence.className = "technical sequence";
      sequence.textContent = "#" + record.sequence;
      const metadata = document.createElement("pre");
      metadata.textContent = JSON.stringify(record, null, 2);
      detail.append(label, metadata);
      if (String(record.sequence) === eventSequence) detail.open = true;
      item.append(sequence, detail);
      events.append(item);
    }
    filter.dispatchEvent(new Event("input"));
    status.className = "state-message " + (audit.valid ? "state-success" : "state-error");
    status.textContent = audit.valid ? "Audit chain verified." : "Audit chain verification failed.";
  } catch (error) {
    if (current === selection) {
      status.className = "state-message state-error";
      status.textContent = error.message;
    }
  }
}

workspace.addEventListener("click", (event) => {
  const button = event.target.closest("[data-run]");
  if (button) showAudit(button.dataset.run);
});

const target = new URLSearchParams(location.search);
if (target.get("run")) showAudit(target.get("run"), target.get("event"));
