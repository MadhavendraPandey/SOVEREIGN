const scenes = [
  ["Records arrive separately", 0, ["Facility · IND-F1", "Equipment · IND-E1", "Inspection card · IND-S1"], [[142,75],[600,106],[345,232]], []],
  ["Equipment connects the records", 1, ["Facility · IND-F1", "Equipment · IND-E1", "Inspection card · IND-S1"], [[135,146],[375,146],[615,146]], [[0,1],[2,1]]],
  ["Retrieve the inspection revision", 2, ["Registration check?", "IND-S1 · revision 1", "12 February 2031"], [[135,146],[375,146],[615,146]], [[0,1],[1,2]]],
  ["Read the operating picture", 2, [], [], []],
  ["Stage a maintenance proposal", 3, ["Equipment · IND-E1", "Registration check", "Pending review"], [[135,146],[375,146],[615,146]], [[0,1],[1,2]]],
  ["A separate reviewer decides", 4, ["Requester", "Exact proposal", "Independent approver"], [[135,146],[375,146],[615,146]], [[0,1],[1,2]]],
  ["The outcome retains its evidence", 6, ["IND-S1 · revision 1", "Approval recorded", "IND-SIM-WO-01"], [[135,90],[375,190],[615,90]], [[0,1],[1,2]]],
];

export function wireMotion(viewer, show) {
  const figure = viewer.querySelector("[data-motion]");
  const stage = figure.querySelector(".motion-stage");
  const play = figure.querySelector("[data-play]");
  const back = figure.querySelector("[data-back]");
  const next = figure.querySelector("[data-next]");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let index = 0;
  let timer;
  function stop() {
    clearInterval(timer);
    timer = undefined;
    play.textContent = "Play sequence";
  }
  function draw(sync = true) {
    const [title, tab, names, points, edges] = scenes[index];
    figure.querySelector("[data-shot-title]").textContent = title;
    figure.querySelector("[data-shot-count]").textContent = `${index + 1} / ${scenes.length}`;
    back.disabled = index === 0;
    next.disabled = index === scenes.length - 1;
    // Scene geometry and labels are authored above from the reviewed public fixture.
    stage.innerHTML = names.length ? `<svg viewBox="0 0 750 290" aria-hidden="true"><g class="motion-camera">
      ${edges.map(([a,b]) => {
        const [x,y] = points[a], [tx,ty] = points[b];
        return `<path class="motion-route" pathLength="1" d="M${x} ${y} Q${(x+tx)/2} ${y} ${tx} ${ty}"/>`;
      }).join("")}
      ${names.map((name,i) => `<g class="motion-node" transform="translate(${points[i].join(" ")})"><rect x="-103" y="-28" width="206" height="56" rx="4"/><text text-anchor="middle" dy=".34em">${name}</text></g>`).join("")}
    </g></svg>` : '<img src="assets/operations.png" alt="Native SOVEREIGN operations dashboard with synthetic records" width="1440" height="900">';
    if (!reduced.matches) stage.firstElementChild.animate(
      [{opacity: .3, transform: "scale(1.055) translateX(1%)"}, {opacity: 1, transform: "scale(1) translateX(0)"}],
      {duration: 650, easing: "cubic-bezier(.2,.75,.28,1)"});
    if (sync) show(tab);
  }
  back.addEventListener("click", () => { stop(); index--; draw(); });
  next.addEventListener("click", () => { stop(); index++; draw(); });
  play.addEventListener("click", () => {
    if (timer) { stop(); return; }
    if (index === scenes.length - 1) { index = 0; draw(); }
    play.textContent = "Pause sequence";
    timer = setInterval(() => {
      if (index === scenes.length - 1) { stop(); return; }
      index++;
      draw();
    }, 3800);
  });
  viewer.querySelectorAll("[data-product]").forEach((button, tab) => {
    const select = () => { stop(); index = scenes.findIndex(scene => scene[1] >= tab); draw(false); };
    button.addEventListener("click", select);
    button.addEventListener("focus", () => {
      if (button.getAttribute("aria-selected") === "true" && scenes[index][1] !== tab) select();
    });
  });
  document.addEventListener("visibilitychange", () => { if (document.hidden) stop(); });
  new IntersectionObserver(([entry]) => { if (!entry.isIntersecting) stop(); }).observe(figure);
  reduced.addEventListener("change", stop);
  index = Math.max(0, scenes.findIndex(scene => scene[1] >= [...viewer.querySelectorAll("[data-product]")].findIndex(button => button.getAttribute("aria-selected") === "true")));
  figure.hidden = false;
  draw(false);
}
