const form = document.querySelector("#assistant");
const statusLine = document.querySelector("#assistant-status");
const citations = document.querySelector("#assistant-citations");
const domain = encodeURIComponent(form.dataset.domain);
const api = "/api/v1/domains/" + domain + "/ai";
let active = null;

async function apiRequest(path, method, payload, csrf) {
  const headers = { "X-CSRF-Token": csrf };
  if (payload !== undefined) headers["Content-Type"] = "application/json";
  const options = { method, headers };
  if (payload !== undefined) options.body = JSON.stringify(payload);
  const response = await fetch(path, options);
  if (!response.ok) {
    const details = await response.json();
    const error = new Error(details.error?.message || "Request failed.");
    error.status = response.status;
    throw error;
  }
  return response;
}

function renderEvent(kind, data) {
  if (kind === "status") {
    statusLine.textContent = data.state === "retrieving" ? "Finding authorized sources…" : "Checking local model output…";
  } else if (kind === "citation") {
    const entry = document.createElement("li");
    const excerpt = document.createElement("q");
    const link = document.createElement("a");
    excerpt.textContent = data.quote;
    link.textContent = data.title + " · revision " + data.revision;
    link.href = "/domains/" + domain + "/sources/" + encodeURIComponent(data.source_id)
      + "/" + encodeURIComponent(data.revision);
    entry.append(excerpt, link);
    citations.append(entry);
  } else if (kind === "done") {
    statusLine.textContent = data.state === "answered" ? "Verified source quotations" : "No supported answer was found.";
  } else if (kind === "error") {
    citations.replaceChildren();
    statusLine.textContent = data.message;
  }
}

async function consume(response) {
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let pending = "";
  let terminal = false;
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      pending += value;
      let split = pending.indexOf("\n\n");
      while (split !== -1) {
        const [event, data] = pending.slice(0, split).split("\n");
        const kind = event.slice(7);
        renderEvent(kind, JSON.parse(data.slice(6)));
        terminal = terminal || kind === "done" || kind === "error";
        pending = pending.slice(split + 2);
        split = pending.indexOf("\n\n");
      }
    }
    if (!terminal) throw new Error("The response stream ended early. Try again.");
  } finally {
    reader.releaseLock();
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = form.querySelector("button");
  button.disabled = true;
  citations.replaceChildren();
  statusLine.textContent = "Connecting…";
  try {
    const { csrf } = await (await fetch("/api/v1/auth/session")).json();
    const selected = form.elements.model.value;
    if (!active || active.model !== selected) {
      if (active) await apiRequest(api + "/sessions/" + active.id, "DELETE", undefined, csrf);
      active = null;
      const create = await apiRequest(api + "/sessions", "POST", { model: selected, anchor: form.dataset.anchor }, csrf);
      active = await create.json();
    }
    const response = await apiRequest(api + "/sessions/" + active.id + "/ask", "POST",
      { question: form.elements.question.value }, csrf);
    await consume(response);
  } catch (error) {
    if (error.status === 404) active = null;
    citations.replaceChildren();
    statusLine.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
