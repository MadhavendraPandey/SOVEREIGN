const form = document.querySelector("#assistant");
const statusLine = document.querySelector("#assistant-status");
const citations = document.querySelector("#assistant-citations");
const empty = document.getElementById("assistant-empty");
const domain = encodeURIComponent(form.dataset.domain);
const sessions = document.getElementById("assistant-sessions");
const closeButton = document.getElementById("assistant-close");
const askButton = form.querySelector("button");
const api = "/api/v1/domains/" + domain + "/ai";
let active = null;

async function apiRequest(path, method, payload, csrf) {
  const headers = csrf ? { "X-CSRF-Token": csrf } : {};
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
    empty.hidden = true;
  } else if (kind === "done") {
    statusLine.textContent = data.state === "answered" ? "Verified source quotations" : "No supported answer was found.";
  } else if (kind === "error") {
    citations.replaceChildren();
    statusLine.classList.add("state-error");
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
  setBusy(true);
  citations.replaceChildren();
  empty.hidden = true;
  statusLine.classList.remove("state-error");
  statusLine.textContent = "Connecting…";
  try {
    const csrf = await csrfToken();
    const selected = form.elements.model.value;
    if (!active || active.model !== selected) {
      active = null;
      const create = await apiRequest(api + "/sessions", "POST", { model: selected, anchor: form.dataset.anchor }, csrf);
      active = await create.json();
      await loadSessions();
    }
    const response = await apiRequest(api + "/sessions/" + active.id + "/ask", "POST",
      { question: form.elements.question.value }, csrf);
    await consume(response);
    await showHistory(active.id, false);
  } catch (error) {
    if (error.status === 404) active = null;
    citations.replaceChildren();
    statusLine.classList.add("state-error");
    statusLine.textContent = error.message;
  } finally {
    setBusy(false);
  }
});

async function csrfToken() {
  const response = await apiRequest("/api/v1/auth/session", "GET");
  return (await response.json()).csrf;
}

async function loadSessions() {
  const response = await apiRequest(api + "/sessions?anchor=" + encodeURIComponent(form.dataset.anchor), "GET");
  const {items} = await response.json();
  sessions.replaceChildren(new Option("New session", ""));
  for (const item of items) {
    const time = new Date((item.expires - 86400) * 1000).toLocaleString();
    sessions.add(new Option(item.model + " · " + time + " · " + item.id.slice(0, 6), item.id));
  }
  sessions.value = active?.id || "";
}

async function showHistory(id, showLastResult) {
  const list = document.getElementById("assistant-history");
  const response = await apiRequest(api + "/sessions/" + encodeURIComponent(id), "GET");
  const data = await response.json();
  list.replaceChildren();
  for (const run of data.runs) {
    const item = document.createElement("li");
    item.className = "technical";
    item.textContent = run.state + " · " + (run.outcome || "running") +
      (run.elapsed_ms == null ? "" : " · " + run.elapsed_ms + " ms");
    if (run.result?.length) {
      const show = document.createElement("button");
      show.type = "button";
      show.className = "secondary";
      show.textContent = "View quotations";
      show.addEventListener("click", async () => {
        citations.replaceChildren();
        try {
          const current = await apiRequest(api + "/sessions/" + encodeURIComponent(id), "GET");
          const history = await current.json();
          if (active?.id !== id) return;
          const visible = history.runs.find(item => item.id === run.id);
          showQuotations(visible?.result);
          statusLine.textContent = visible?.result ? "Verified source quotations" : "These quotations are unavailable.";
        } catch (error) {
          statusLine.textContent = error.message;
        }
      });
      item.append(show);
    }
    list.append(item);
  }
  if (!data.runs.length) list.textContent = "No visible activity in this session.";
  if (showLastResult) showQuotations(data.runs[0]?.result);
  return data;
}

function showQuotations(result) {
  citations.replaceChildren();
  empty.hidden = Boolean(result?.length);
  for (const quote of result || []) renderEvent("citation", quote);
}

function setBusy(busy) {
  form.setAttribute("aria-busy", String(busy));
  askButton.disabled = sessions.disabled = busy;
  closeButton.disabled = busy || !active;
}

function clearHistory() {
  citations.replaceChildren();
  empty.hidden = false;
  statusLine.classList.remove("state-error");
  const prompt = document.createElement("li");
  prompt.textContent = "Ask a question to begin a session.";
  document.getElementById("assistant-history").replaceChildren(prompt);
}

sessions.addEventListener("change", async () => {
  setBusy(true);
  clearHistory();
  try {
    active = sessions.value ? await showHistory(sessions.value, true) : null;
    if (active) {
      form.elements.model.value = active.model;
      if (!form.elements.model.value) form.elements.model.selectedIndex = 0;
    }
    statusLine.textContent = "";
  } catch (error) {
    active = null;
    statusLine.textContent = error.message;
  } finally {
    setBusy(false);
  }
});

closeButton.addEventListener("click", async () => {
  if (!active) return;
  setBusy(true);
  try {
    await apiRequest(api + "/sessions/" + encodeURIComponent(active.id), "DELETE", undefined, await csrfToken());
    active = null;
    clearHistory();
    statusLine.textContent = "Session closed.";
    await loadSessions();
  } catch (error) {
    statusLine.textContent = error.message;
  } finally {
    setBusy(false);
  }
});

loadSessions().catch(error => { statusLine.textContent = error.message; });
