const navigation = document.getElementById("workspace-navigation");
const compact = matchMedia("(max-width: 900px)");
function adaptNavigation() {
  navigation.open = !compact.matches;
}
adaptNavigation();
compact.addEventListener("change", adaptNavigation);

const dialog = document.getElementById("quick-navigation");
if (dialog && typeof dialog.showModal === "function") {
  const openButton = document.getElementById("quick-open");
  const filter = document.getElementById("quick-filter");
  const results = document.getElementById("quick-results");
  const status = document.getElementById("quick-status");
  const destinations = document.querySelectorAll("nav[aria-label='Primary'] a, main a[data-command]");
  let trigger;
  const items = [...destinations].map(link => {
    const item = document.createElement("li");
    item.append(link.cloneNode(true));
    results.append(item);
    return item;
  });
  function update() {
    const term = filter.value.trim().toLowerCase();
    for (const item of items) item.hidden = !item.textContent.toLowerCase().includes(term);
    status.textContent = items.every(item => item.hidden) ? "No matching destinations." : "";
  }
  function open() {
    if (dialog.open) return;
    trigger = document.activeElement;
    filter.value = "";
    update();
    dialog.showModal();
    filter.focus();
  }
  openButton.hidden = false;
  openButton.addEventListener("click", open);
  filter.addEventListener("input", update);
  dialog.addEventListener("close", () => trigger?.focus());
  dialog.addEventListener("keydown", event => {
    const matches = items.filter(item => !item.hidden).map(item => item.firstElementChild);
    const position = matches.indexOf(document.activeElement);
    if (event.key === "ArrowDown") {
      event.preventDefault();
      matches[(position + 1) % matches.length]?.focus();
    } else if (event.key === "ArrowUp" && position !== -1) {
      event.preventDefault();
      (matches[position - 1] || filter).focus();
    } else if (event.key === "Enter" && document.activeElement === filter) {
      event.preventDefault();
      matches[0]?.click();
    }
  });
  document.addEventListener("keydown", event => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      open();
    }
  });
}
