const dialog = document.getElementById("quick-navigation");
const openButton = document.getElementById("quick-open");
const filter = document.getElementById("quick-filter");
const results = document.getElementById("quick-results");
const statusLine = document.getElementById("quick-status");
const destinations = [...document.querySelectorAll("nav[aria-label='Primary'] a, main a[data-command]")];

for (const link of destinations) {
  if (link.pathname === location.pathname) link.setAttribute("aria-current", "page");
}

if (typeof dialog.showModal === "function") {
  const items = destinations.map(link => {
    const item = document.createElement("li");
    item.append(link.cloneNode(true));
    results.append(item);
    return item;
  });
  function update() {
    const term = filter.value.trim().toLowerCase();
    for (const item of items) item.hidden = !item.textContent.toLowerCase().includes(term);
    statusLine.textContent = items.every(item => item.hidden) ? "No matching destinations." : "";
  }
  function open() {
    if (dialog.open) return;
    filter.value = "";
    update();
    dialog.showModal();
  }
  openButton.hidden = false;
  openButton.addEventListener("click", open);
  filter.addEventListener("input", update);
  document.addEventListener("keydown", event => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      open();
    }
  });
}
