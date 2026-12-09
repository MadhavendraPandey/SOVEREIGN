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

workspace.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-run]");
  if (!button) return;
  const current = ++selection;
  events.replaceChildren();
  status.textContent = "Loading execution events…";
  try {
    const path = "/api/v1/domains/" + encodeURIComponent(workspace.dataset.audit) +
      "/workflows/runs/" + encodeURIComponent(button.dataset.run);
    const response = await fetch(path);
    if (!response.ok) throw new Error("Execution evidence is unavailable.");
    const {audit} = await response.json();
    if (current !== selection) return;
    for (const record of audit.events) {
      const item = document.createElement("li");
      const detail = document.createElement("details");
      const label = document.createElement("summary");
      label.textContent = record.action.replaceAll("_", " ") + " · " + record.actor;
      const metadata = document.createElement("pre");
      metadata.textContent = JSON.stringify(record, null, 2);
      detail.append(label, metadata);
      item.append(detail);
      events.append(item);
    }
    filter.dispatchEvent(new Event("input"));
    status.textContent = audit.valid ? "Audit chain verified." : "Audit chain verification failed.";
  } catch (error) {
    if (current === selection) status.textContent = error.message;
  }
});
