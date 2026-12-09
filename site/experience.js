const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

function setNavigation() {
  const menu = document.querySelector(".menu-toggle");
  const nav = document.querySelector("#site-navigation");
  const dropdown = nav.querySelector("details");
  const mobile = matchMedia("(max-width: 880px)");
  const setOpen = open => {
    menu.setAttribute("aria-expanded", String(open));
    nav.hidden = mobile.matches && !open;
    if (!open) dropdown.open = false;
  };
  const sync = () => { menu.hidden = !mobile.matches; setOpen(false); };
  menu.addEventListener("click", () => setOpen(nav.hidden));
  nav.addEventListener("click", event => { if (event.target.closest("a")) setOpen(false); });
  document.addEventListener("click", event => {
    if (dropdown.open && !dropdown.contains(event.target)) dropdown.open = false;
  });
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    if (dropdown.open) {
      dropdown.open = false;
      dropdown.querySelector("summary").focus();
    } else if (mobile.matches && !nav.hidden) {
      setOpen(false);
      menu.focus();
    }
  });
  mobile.addEventListener("change", sync);
  sync();
}

function pulse(element) {
  if (!reducedMotion.matches) {
    element.animate([{opacity: .6, transform: "translateY(4px)"}, {opacity: 1, transform: "translateY(0)"}],
      {duration: 230, easing: "ease-out"});
  }
}

function followSections(items, select) {
  const observer = new IntersectionObserver(entries => {
    const visible = entries.find(entry => entry.isIntersecting && !entry.target.hidden);
    if (visible) select(items.indexOf(visible.target));
  }, {rootMargin: "-19% 0px -42% 0px"});
  items.forEach(item => observer.observe(item));
}

function wireSequence(sequence) {
  const items = [...sequence.querySelectorAll("[data-stage]")];
  const links = [...sequence.querySelectorAll(".sequence-rail a")];
  const signals = [...sequence.querySelectorAll(".sequence-line i")];
  const label = sequence.querySelector("[data-stage-kind]");
  const record = sequence.querySelector("[data-stage-record]");
  const caption = sequence.querySelector("[data-stage-caption]");
  let current = -1;
  const select = index => {
    if (index === current) return;
    current = index;
    const stage = items[index];
    links.forEach((link, i) => i === index ? link.setAttribute("aria-current", "step") : link.removeAttribute("aria-current"));
    signals.forEach((signal, i) => signal.classList.toggle("active", i === index));
    label.textContent = stage.querySelector(".overline").textContent;
    record.textContent = stage.querySelector(".stage-record").textContent;
    caption.textContent = stage.querySelector(".stage-caption").textContent;
    pulse(record);
  };
  links.forEach((link, index) => link.addEventListener("click", () => select(index)));
  select(0);
  followSections(items, select);
}

function wireViewer(viewer) {
  const tablist = viewer.querySelector(".product-controls");
  const tabs = [...tablist.querySelectorAll("button")];
  const panels = [...viewer.querySelectorAll(".product-panel")];
  tablist.setAttribute("role", "tablist");
  tablist.setAttribute("aria-label", "Product workspaces");
  const show = (index, focus = false) => {
    tabs.forEach((tab, i) => {
      tab.setAttribute("aria-selected", String(i === index));
      tab.tabIndex = i === index ? 0 : -1;
      panels[i].hidden = i !== index;
    });
    if (focus) tabs[index].focus();
    pulse(panels[index]);
  };
  tabs.forEach((tab, i) => {
    tab.id = "product-tab-" + i;
    tab.setAttribute("role", "tab");
    tab.setAttribute("aria-controls", panels[i].id);
    panels[i].setAttribute("role", "tabpanel");
    panels[i].setAttribute("aria-labelledby", tab.id);
    tab.addEventListener("click", () => show(i));
    tab.addEventListener("keydown", event => {
      const targets = {ArrowLeft: (i + tabs.length - 1) % tabs.length, ArrowRight: (i + 1) % tabs.length,
        Home: 0, End: tabs.length - 1};
      if (Object.hasOwn(targets, event.key)) { event.preventDefault(); show(targets[event.key], true); }
    });
  });
  show(0);
}

function wireDiagram(diagram) {
  const buttons = [...diagram.querySelectorAll(".diagram-step")];
  const points = [...diagram.querySelectorAll(".trace-nodes circle")];
  const output = diagram.querySelector(".diagram-output");
  const show = button => {
    buttons.forEach(control => control.setAttribute("aria-pressed", String(control === button)));
    points.forEach((point, index) => point.classList.toggle("active", buttons[index] === button));
    output.textContent = button.querySelector(".diagram-description").textContent;
    pulse(output);
  };
  buttons.forEach(button => button.addEventListener("click", () => show(button)));
  show(buttons[0]);
}

function matches(search, content) {
  return search.trim().toLowerCase().split(/\s+/).every(word => content.toLowerCase().includes(word));
}

function wireShowcase(catalogue) {
  const query = catalogue.querySelector("[data-case-query]");
  const environment = catalogue.querySelector("[data-case-environment]");
  const category = catalogue.querySelector("[data-case-category]");
  const count = catalogue.querySelector("[data-case-count]");
  const entries = [...catalogue.querySelectorAll("[data-case]")];
  const filter = () => {
    let visible = 0;
    for (const entry of entries) {
      entry.hidden = Boolean((environment.value && entry.dataset.case !== environment.value) ||
        (category.value && entry.dataset.category !== category.value) ||
        !matches(query.value, entry.textContent));
      if (!entry.hidden) visible += 1;
    }
    count.textContent = visible === 1 ? "1 scenario" : `${visible} scenarios`;
  };
  query.addEventListener("input", filter);
  environment.addEventListener("change", filter);
  category.addEventListener("change", filter);
  filter();
}

function wireDocs(docs) {
  const query = docs.querySelector("#docs-query");
  const sections = [...docs.querySelectorAll("[data-doc]")];
  const links = [...docs.querySelectorAll(".docs-sidebar nav a, .docs-toc a")];
  const status = docs.querySelector("[data-doc-status]");
  const mobile = matchMedia("(max-width: 640px)");
  const details = docs.querySelector("[data-doc-menu]");
  const layout = () => { details.open = !mobile.matches; };
  mobile.addEventListener("change", layout);
  layout();
  const filter = () => {
    let count = 0;
    const visible = new Set();
    for (const section of sections) {
      section.hidden = !matches(query.value, [...section.children].filter(element => element.tagName !== "NAV")
        .map(element => element.textContent).join(" "));
      if (!section.hidden) { visible.add("#" + section.id); count += 1; }
    }
    for (const link of links) link.closest("li").hidden = !visible.has(link.hash);
    for (const header of details.querySelectorAll("h3")) {
      header.hidden = !header.nextElementSibling.querySelector("li:not([hidden])");
    }
    status.textContent = query.value ? `${count} matching ${count === 1 ? "topic" : "topics"}` : "";
  };
  query.addEventListener("input", filter);
  docs.addEventListener("click", event => {
    const next = event.target.closest(".docs-neighbors a");
    if (!next || !query.value) return;
    query.value = "";
    filter();
  });
  followSections(sections, index => {
    for (const link of links) {
      if (link.hash === "#" + sections[index].id) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  });
  for (const button of docs.querySelectorAll("[data-copy]")) {
    button.addEventListener("click", async () => {
      const command = button.parentElement.querySelector("code");
      const feedback = button.parentElement.querySelector("[role=status]");
      try {
        await navigator.clipboard.writeText(command.textContent);
        feedback.textContent = "Commands copied.";
      } catch {
        const selection = window.getSelection();
        const range = document.createRange();
        range.selectNodeContents(command);
        selection.removeAllRanges();
        selection.addRange(range);
        feedback.textContent = "Commands selected. Use your keyboard to copy.";
      }
    });
  }
}

setNavigation();
document.querySelectorAll("[data-sequence]").forEach(wireSequence);
document.querySelectorAll("[data-viewer]").forEach(wireViewer);
document.querySelectorAll("[data-diagram]").forEach(wireDiagram);
document.querySelectorAll("[data-showcase]").forEach(wireShowcase);
document.querySelectorAll("[data-docs]").forEach(wireDocs);
