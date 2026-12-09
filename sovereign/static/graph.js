const panel = document.querySelector("[data-graph]");
const search = document.getElementById("graph-search");
const relationship = document.getElementById("graph-relationship");
const status = document.getElementById("graph-status");
const fullscreen = document.getElementById("graph-fullscreen");
const rows = [...panel.querySelectorAll("[data-relationship]")];
const viewport = document.getElementById("graph-viewport");
const scene = document.getElementById("graph-scene");
const inspector = document.getElementById("graph-inspector");
const zoomIn = document.getElementById("graph-zoom-in");
const zoomOut = document.getElementById("graph-zoom-out");
const levels = ["graph-small", "graph-normal", "graph-large", "graph-extra-large"];
let level = 1;
let drag;

function applyFilters() {
  let shown = 0;
  for (const row of rows) {
    row.hidden = !row.textContent.toLowerCase().includes(search.value.trim().toLowerCase()) ||
      (relationship.value !== "" && row.dataset.relationship !== relationship.value);
    if (!row.hidden) shown += 1;
  }
  status.textContent = shown ? shown + " matching relationships" : "No matching relationships.";
}

search.addEventListener("input", applyFilters);
relationship.addEventListener("change", applyFilters);
const layout = document.getElementById("graph-layout");
layout.setAttribute("aria-pressed", "false");
layout.addEventListener("click", () => layout.setAttribute("aria-pressed", String(panel.classList.toggle("graph-list"))));
function zoom(next) {
  scene.classList.remove(levels[level]);
  level = next;
  scene.classList.add(levels[level]);
  zoomIn.disabled = level === levels.length - 1;
  zoomOut.disabled = level === 0;
}
zoomIn.addEventListener("click", () => zoom(level + 1));
zoomOut.addEventListener("click", () => zoom(level - 1));
document.getElementById("graph-reset").addEventListener("click", () => {
  zoom(1);
  viewport.scrollTo(0, 0);
});
viewport.addEventListener("pointerdown", (event) => {
  if (event.pointerType !== "mouse" || event.button !== 0 || event.target.closest("button, a")) return;
  drag = {x: event.clientX + viewport.scrollLeft, y: event.clientY + viewport.scrollTop};
  viewport.setPointerCapture(event.pointerId);
});
viewport.addEventListener("pointermove", (event) => {
  if (drag) viewport.scrollTo(drag.x - event.clientX, drag.y - event.clientY);
});
viewport.addEventListener("lostpointercapture", () => { drag = null; });
for (const button of panel.querySelectorAll(".graph-inspect")) {
  button.hidden = false;
  button.addEventListener("click", () => {
    for (const selected of panel.querySelectorAll(".graph-inspect[aria-pressed='true']")) {
      selected.setAttribute("aria-pressed", "false");
    }
    button.setAttribute("aria-pressed", "true");
    const {name, id, type, classification, version} = button.dataset;
    const heading = document.createElement("h3");
    heading.textContent = name;
    const metadata = document.createElement("p");
    metadata.className = "technical";
    metadata.textContent = [id, type, classification, "v" + version].join(" · ");
    inspector.replaceChildren(heading, metadata);
    inspector.hidden = false;
  });
}
fullscreen.hidden = !document.fullscreenEnabled;
fullscreen.addEventListener("click", async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await panel.requestFullscreen();
  } catch {
    status.textContent = "Fullscreen is unavailable.";
  }
});
panel.addEventListener("fullscreenchange", () => {
  fullscreen.textContent = document.fullscreenElement ? "Exit fullscreen" : "Fullscreen";
});
document.getElementById("graph-tools").hidden = false;
