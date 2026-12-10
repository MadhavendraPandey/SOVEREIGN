const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

function setNavigation() {
  const menu = document.querySelector(".menu-toggle");
  const nav = document.querySelector("#site-navigation");
  const dropdowns = [...nav.querySelectorAll("details")];
  const mobile = matchMedia("(max-width: 1080px)");
  const setOpen = open => {
    menu.setAttribute("aria-expanded", String(open));
    nav.hidden = mobile.matches && !open;
    if (!open) dropdowns.forEach(dropdown => { dropdown.open = false; });
  };
  const sync = () => { menu.hidden = !mobile.matches; setOpen(false); };
  menu.addEventListener("click", () => setOpen(nav.hidden));
  nav.addEventListener("click", event => {
    if (event.target.closest("a")) setOpen(false);
    const active = event.target.closest("details");
    if (active && event.target.closest("summary")) {
      dropdowns.filter(dropdown => dropdown !== active).forEach(dropdown => { dropdown.open = false; });
    }
  });
  document.addEventListener("click", event => {
    dropdowns.filter(dropdown => dropdown.open && !dropdown.contains(event.target))
      .forEach(dropdown => { dropdown.open = false; });
  });
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    const dropdown = dropdowns.find(item => item.open);
    if (dropdown) {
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
    element.animate([{opacity: .78}, {opacity: 1}], {duration: 125, easing: "ease-out"});
  }
}

function followSections(items, select) {
  const observer = new IntersectionObserver(entries => {
    const visible = entries.find(entry => entry.isIntersecting && !entry.target.hidden);
    if (visible) select(items.indexOf(visible.target));
  }, {rootMargin: "-19% 0px -42% 0px"});
  items.forEach(item => observer.observe(item));
}

function wireViewer(viewer) {
  const tablist = viewer.querySelector(".product-controls");
  const tabs = [...tablist.querySelectorAll("button")];
  const panels = [...viewer.querySelectorAll(".product-panel")];
  tablist.setAttribute("role", "tablist");
  tablist.setAttribute("aria-label", "Maintenance workflow stages");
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
      const previous = (i + tabs.length - 1) % tabs.length;
      const next = (i + 1) % tabs.length;
      const targets = {ArrowLeft: previous, ArrowUp: previous, ArrowRight: next, ArrowDown: next,
        Home: 0, End: tabs.length - 1};
      if (Object.hasOwn(targets, event.key)) { event.preventDefault(); show(targets[event.key], true); }
    });
  });
  show(Math.max(0, panels.findIndex(panel => "#" + panel.id === location.hash)));
}

function wireDiagram(diagram) {
  const buttons = [...diagram.querySelectorAll(".diagram-step")];
  const output = diagram.querySelector(".diagram-output");
  const label = diagram.querySelector("[data-diagram-label]");
  const show = button => {
    buttons.forEach(control => control.setAttribute("aria-pressed", String(control === button)));
    label.textContent = button.getAttribute("aria-label");
    output.textContent = button.querySelector(".diagram-description").textContent;
    pulse(output);
  };
  buttons.forEach(button => button.addEventListener("click", () => show(button)));
  const linked = buttons.find(button => button.parentElement.id && "#" + button.parentElement.id === location.hash);
  show(linked || buttons[0]);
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
  const initial = new URLSearchParams(location.search);
  if ([...environment.options].some(option => option.value === initial.get("case"))) environment.value = initial.get("case");
  const topic = entries.find(entry => entry.id === initial.get("topic") || "#" + entry.id === location.hash);
  if (topic) topic.querySelector("details").open = true;
  const filter = () => {
    let visible = 0;
    for (const entry of entries) {
      entry.hidden = Boolean((environment.value && entry.dataset.case !== environment.value) ||
        (category.value && entry.dataset.category !== category.value) ||
        !matches(query.value, entry.textContent));
      if (!entry.hidden) visible += 1;
    }
    count.textContent = visible === 0 ? "No scenarios match these filters." : visible === 1 ? "1 scenario" : `${visible} scenarios`;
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
  if (!docs.hasAttribute("data-doc-topic-page")) {
    const filter = () => {
      let count = 0;
      const visible = new Set();
      for (const section of sections) {
        section.hidden = !matches(query.value, [...section.children].filter(element => element.tagName !== "NAV")
          .map(element => element.textContent).join(" "));
        if (!section.hidden) { visible.add("#" + section.id); count += 1; }
      }
      for (const link of links) link.closest("li").hidden = !visible.has(link.dataset.docTopic || link.hash);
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
      for (const link of links.filter(item => !item.dataset.docTopic)) {
        if (link.hash === "#" + sections[index].id) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      }
    });
    const markSubsection = () => {
      for (const link of links.filter(item => item.dataset.docTopic)) {
        if (link.hash === location.hash) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      }
    };
    window.addEventListener("hashchange", markSubsection);
    markSubsection();
    query.value = new URLSearchParams(location.search).get("q") || "";
    filter();
  }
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
document.querySelectorAll("[data-viewer]").forEach(wireViewer);
document.querySelectorAll("[data-diagram]").forEach(wireDiagram);
document.querySelectorAll("[data-showcase]").forEach(wireShowcase);
document.querySelectorAll("[data-docs]").forEach(wireDocs);
