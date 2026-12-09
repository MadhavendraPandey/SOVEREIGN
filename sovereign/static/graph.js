const panel = document.querySelector("[data-graph]");
const search = document.getElementById("graph-search");
const relationship = document.getElementById("graph-relationship");
const status = document.getElementById("graph-status");
const fullscreen = document.getElementById("graph-fullscreen");
const rows = [...panel.querySelectorAll("[data-relationship]")];
const viewport = document.getElementById("graph-viewport");
const scene = document.getElementById("graph-scene");
const inspectorRecord = document.getElementById("graph-inspector-record");
const inspectorRoot = inspectorRecord.cloneNode(true);
const zoomIn = document.getElementById("graph-zoom-in");
const zoomOut = document.getElementById("graph-zoom-out");
const edgeLayer = scene.querySelector(".graph-edges g");
const root = scene.querySelector(".graph-root");
const levels = ["graph-small", "graph-normal", "graph-large", "graph-extra-large"];
let level = 1;
let drag;
let selected = null;

function drawConnections() {
  const area = scene.getBoundingClientRect();
  if (!area.width || !scene.offsetWidth) return;
  const scale = area.width / scene.offsetWidth;
  const position = (element, side) => {
    const box = element.getBoundingClientRect();
    return [(box[side] - area.left) / scale, (box.top + box.height / 2 - area.top) / scale];
  };
  const paths = rows.filter(row => !row.hidden).map(row => {
    const incoming = row.dataset.direction === "incoming";
    const [x1, y1] = position(incoming ? row : root, "right");
    const [x2, y2] = position(incoming ? root : row, "left");
    const bend = (x1 + x2) / 2;
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", "M " + x1 + " " + y1 + " C " + bend + " " + y1 + ", " + bend + " " + y2 + ", " + x2 + " " + y2);
    path.setAttribute("marker-end", "url(#graph-arrow)");
    return path;
  });
  edgeLayer.replaceChildren(...paths);
}

function clearInspector() {
  if (selected) selected.setAttribute("aria-pressed", "false");
  selected = null;
  inspectorRecord.replaceChildren(...inspectorRoot.cloneNode(true).childNodes);
}

function applyFilters() {
  let shown = 0;
  for (const row of rows) {
    row.hidden = !row.textContent.toLowerCase().includes(search.value.trim().toLowerCase()) ||
      (relationship.value !== "" && row.dataset.relationship !== relationship.value);
    if (!row.hidden) shown += 1;
  }
  status.textContent = shown ? shown + " matching relationships" : "No matching relationships.";
  if (selected?.closest("[data-relationship]").hidden) clearInspector();
  drawConnections();
}

search.addEventListener("input", applyFilters);
relationship.addEventListener("change", applyFilters);
const layout = document.getElementById("graph-layout");
layout.setAttribute("aria-pressed", "false");
layout.addEventListener("click", () => {
  layout.setAttribute("aria-pressed", String(panel.classList.toggle("graph-list")));
  drawConnections();
});
function zoom(next) {
  scene.classList.remove(levels[level]);
  level = next;
  scene.classList.add(levels[level]);
  zoomIn.disabled = level === levels.length - 1;
  zoomOut.disabled = level === 0;
  drawConnections();
}
zoomIn.addEventListener("click", () => zoom(level + 1));
zoomOut.addEventListener("click", () => zoom(level - 1));
document.getElementById("graph-reset").addEventListener("click", () => {
  zoom(1);
  search.value = relationship.value = "";
  layout.setAttribute("aria-pressed", "false");
  panel.classList.remove("graph-list");
  clearInspector();
  applyFilters();
  viewport.scrollTo(0, 0);
});
viewport.addEventListener("pointerdown", (event) => {
  if (event.pointerType !== "mouse" || event.button !== 0 || event.target.closest("button, a")) return;
  const bounds = viewport.getBoundingClientRect();
  if (event.clientX > bounds.right - 15 && event.clientY > bounds.bottom - 15) return;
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
    if (selected === button) {
      clearInspector();
      return;
    }
    clearInspector();
    selected = button;
    button.setAttribute("aria-pressed", "true");
    const {name, id, type, classification, version} = button.dataset;
    const heading = document.createElement("h3");
    heading.textContent = name;
    const metadata = document.createElement("p");
    metadata.className = "technical";
    metadata.textContent = [id, type.replace("_", " "), classification, "v" + version].join(" · ");
    const text = document.createElement("div");
    text.append(heading, metadata);
    const record = button.closest(".graph-node").querySelector("a").cloneNode(false);
    record.textContent = "Open object record";
    record.className = "action-link";
    const contents = document.createElement("div");
    contents.className = "graph-inspector-content";
    contents.append(text, record);
    inspectorRecord.replaceChildren(contents);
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
const graphResize = new ResizeObserver(drawConnections);
graphResize.observe(scene);
applyFilters();
