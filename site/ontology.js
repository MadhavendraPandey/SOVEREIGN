const graph = document.querySelector("[data-graph]");
const caseSelect = graph.querySelector("[data-graph-case]");
const filter = graph.querySelector("[data-graph-filter]");
const objectSelect = graph.querySelector("[data-graph-object]");
const viewport = graph.querySelector(".graph-canvas");
const svg = viewport.querySelector("svg");
const scene = svg.querySelector("[data-graph-scene]");
const status = graph.querySelector("[data-graph-status]");
const relations = graph.querySelector("[data-object-relationships] ul");
const evidence = graph.querySelector("[data-object-evidence]");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const width = 690;
const height = 470;
const nodeWidth = 142;
const nodeHeight = 48;
const camera = {x: 0, y: 0, scale: 1};
let cases;
let selected;
let layout = "relationships";
let positions = new Map();
let animation = null;
let drag = null;
const items = new Map();
let links = [];

function element(tag, attributes = {}) {
  const item = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attributes)) item.setAttribute(key, value);
  return item;
}

function html(tag, text) {
  const item = document.createElement(tag);
  item.textContent = text;
  return item;
}

function data() { return cases[caseSelect.value]; }

function resetCamera() { Object.assign(camera, {x: 0, y: 0, scale: 1}); cameraPosition(); }

function cameraPosition() {
  scene.setAttribute("transform", `translate(${camera.x + width * (1 - camera.scale) / 2} ${camera.y + height * (1 - camera.scale) / 2}) scale(${camera.scale})`);
}

function place(nodes) {
  const coordinates = new Map();
  if (layout === "relationships") {
    const center = nodes.find(node => node.id === data().focus) || nodes[0];
    if (!center) return coordinates;
    coordinates.set(center.id, {x: width / 2, y: height / 2});
    const outside = nodes.filter(node => node !== center);
    outside.forEach((node, i) => {
      const angle = i / outside.length * 2 * Math.PI - Math.PI / 2;
      coordinates.set(node.id, {x: width / 2 + 255 * Math.cos(angle), y: height / 2 + 177 * Math.sin(angle)});
    });
  } else {
    const columns = [
      ["Organisation", "Facility", "Equipment"],
      ["Document", "Maintenance requirement"],
      ["Component", "Inventory"],
      ["Work order"],
    ];
    const offsets = [87, 258, 430, 602];
    columns.forEach((types, index) => {
      const group = nodes.filter(node => types.includes(node.type));
      group.forEach((node, row) => coordinates.set(node.id, {x: offsets[index], y: height * (row + 1) / (group.length + 1)}));
    });
  }
  return coordinates;
}

function border(origin, destination) {
  const dx = destination.x - origin.x;
  const dy = destination.y - origin.y;
  const ratio = Math.min(nodeWidth / 2 / Math.abs(dx), nodeHeight / 2 / Math.abs(dy));
  return {x: origin.x + dx * ratio, y: origin.y + dy * ratio};
}

function plot(coordinates) {
  for (const [id, point] of coordinates) {
    items.get(id).setAttribute("transform", `translate(${point.x},${point.y})`);
  }
  for (const [path, from, to] of links) {
    const first = coordinates.get(from);
    const second = coordinates.get(to);
    if (Math.hypot(first.x - second.x, first.y - second.y) < 2) continue;
    const start = border(first, second);
    const end = border(second, first);
    const middle = (start.x + end.x) / 2;
    path.setAttribute("d", `M${start.x} ${start.y} C${middle} ${start.y},${middle} ${end.y},${end.x} ${end.y}`);
  }
  positions = coordinates;
}

function move(nodes, animate) {
  const next = place(nodes);
  if (animation) cancelAnimationFrame(animation);
  if (!animate || reducedMotion.matches || !positions.size) { plot(next); return; }
  const previous = positions;
  const start = performance.now();
  const step = time => {
    const t = Math.min(1, (time - start) / 360);
    const eased = 1 - (1 - t) ** 3;
    plot(new Map([...next].map(([id, target]) => {
      const origin = previous.get(id) || target;
      return [id, {x: origin.x + (target.x - origin.x) * eased, y: origin.y + (target.y - origin.y) * eased}];
    })));
    animation = t < 1 ? requestAnimationFrame(step) : null;
  };
  animation = requestAnimationFrame(step);
}

function choose(id) {
  selected = id;
  objectSelect.value = id;
  const object = data().nodes.find(node => node.id === id);
  graph.querySelector("[data-object-name]").textContent = object.name;
  graph.querySelector("[data-object-meta]").textContent = object.type + " · " + object.id;
  graph.querySelector("[data-object-description]").textContent = object.description;
  for (const [key, item] of items) item.setAttribute("aria-pressed", String(key === id));
  for (const [path, from, to] of links) path.classList.toggle("emphasised", from === id || to === id);
  const related = data().edges.filter(([from, , to]) => from === id || to === id);
  relations.replaceChildren(...related.map(([from, label, to]) => {
    const outbound = from === id;
    const target = data().nodes.find(node => node.id === (outbound ? to : from));
    const row = html("li", "");
    const button = html("button", target.name);
    button.type = "button";
    button.className = "button";
    button.addEventListener("click", () => {
      if (filter.value && target.type !== filter.value) { filter.value = ""; render(target.id); }
      else choose(target.id);
      items.get(target.id).focus();
    });
    row.append(html("span", outbound ? `${label} →` : `← ${label}`), button);
    return row;
  }));
  const reference = evidence.querySelector("div");
  reference.replaceChildren();
  evidence.hidden = !object.evidence && !object.guide;
  evidence.open = !evidence.hidden;
  if (object.evidence) reference.append(html("p", object.evidence));
  if (object.guide) {
    const link = html("a", "Trace the work order in the guided demo →");
    link.href = `demo.html?case=${caseSelect.value}&guided=1`;
    reference.append(link);
  }
  status.textContent = `${items.size} visible objects · ${links.length} visible links · Selected ${id}`;
}

function render(preferred = selected) {
  const {nodes, edges, focus} = data();
  const visible = nodes.filter(node => !filter.value || node.type === filter.value);
  const ids = new Set(visible.map(node => node.id));
  objectSelect.replaceChildren(...visible.map(node => new Option(node.name, node.id)));
  items.clear();
  scene.replaceChildren();
  links = edges.filter(([from, , to]) => ids.has(from) && ids.has(to)).map(([from, label, to]) => {
    const path = element("path", {class: "graph-link"});
    const title = element("title");
    title.textContent = label;
    path.append(title);
    scene.append(path);
    return [path, from, to];
  });
  for (const object of visible) {
    const item = element("g", {class: "graph-node", tabindex: "0", role: "button", "aria-label": `${object.type}: ${object.name}`});
    const frame = element("rect", {x: -nodeWidth / 2, y: -nodeHeight / 2, width: nodeWidth, height: nodeHeight, rx: 3});
    const type = element("text", {x: -nodeWidth / 2 + 9, y: -6, class: "graph-type"});
    type.textContent = object.type;
    const name = element("text", {x: -nodeWidth / 2 + 9, y: 12});
    name.textContent = object.name.length > 19 ? object.name.slice(0, 17).trimEnd() + "…" : object.name;
    item.append(frame, type, name);
    item.addEventListener("click", () => choose(object.id));
    item.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") { event.preventDefault(); choose(object.id); }
    });
    items.set(object.id, item);
    scene.append(item);
  }
  move(visible, false);
  choose(ids.has(preferred) ? preferred : ids.has(focus) ? focus : visible[0].id);
}

function setCase() {
  filter.replaceChildren(new Option("All types", ""));
  const types = [...new Set(data().nodes.map(node => node.type))];
  for (const type of types) filter.add(new Option(type, type));
  resetCamera();
  render(data().focus);
}

function pan(dx, dy) {
  camera.x = Math.max(-width, Math.min(width, camera.x + dx));
  camera.y = Math.max(-height, Math.min(height, camera.y + dy));
  cameraPosition();
}

function controls() {
  caseSelect.addEventListener("change", setCase);
  filter.addEventListener("change", () => { resetCamera(); render(); });
  objectSelect.addEventListener("change", () => choose(objectSelect.value));
  const layoutButton = graph.querySelector("[data-graph-layout]");
  layoutButton.textContent = "Switch to process layout";
  layoutButton.addEventListener("click", () => {
    layout = layout === "relationships" ? "process" : "relationships";
    layoutButton.textContent = layout === "relationships" ? "Switch to process layout" : "Switch to relationship layout";
    move(data().nodes.filter(node => items.has(node.id)), true);
  });
  for (const zoom of graph.querySelectorAll("[data-graph-zoom]")) {
    zoom.addEventListener("click", () => {
      camera.scale = Math.min(2.25, Math.max(.65, camera.scale + Number(zoom.dataset.graphZoom) * .2));
      cameraPosition();
    });
  }
  graph.querySelector("[data-graph-reset]").addEventListener("click", resetCamera);
  viewport.addEventListener("pointerdown", event => {
    if (event.button !== 0 || event.target.closest(".graph-node")) return;
    drag = {x: event.clientX, y: event.clientY};
    viewport.setPointerCapture(event.pointerId);
  });
  viewport.addEventListener("pointermove", event => {
    if (!drag) return;
    const matrix = svg.getScreenCTM();
    pan((event.clientX - drag.x) / matrix.a, (event.clientY - drag.y) / matrix.d);
    drag = {x: event.clientX, y: event.clientY};
  });
  for (const event of ["pointerup", "pointercancel", "lostpointercapture"]) {
    viewport.addEventListener(event, () => { drag = null; });
  }
  viewport.addEventListener("keydown", event => {
    const moves = {ArrowLeft: [-28, 0], ArrowRight: [28, 0], ArrowUp: [0, -28], ArrowDown: [0, 28]};
    if (event.target === viewport && Object.hasOwn(moves, event.key)) { event.preventDefault(); pan(...moves[event.key]); }
  });
}

async function start() {
  const response = await fetch("ontology-data.json");
  if (!response.ok) throw new Error("Fixture request failed");
  cases = await response.json();
  const scenario = new URLSearchParams(location.search).get("case");
  if (Object.hasOwn(cases, scenario)) caseSelect.value = scenario;
  controls();
  setCase();
}

start().catch(() => { status.textContent = "Could not load the reviewed synthetic records."; });
