const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {assertTheme, assertFirstPaint, observeFirstPaint, verifyThemes} = require("./browser_theme.cjs");

const [driver, executablePath, base, screenshots] = process.argv.slice(2);
const {chromium} = require(path.resolve(driver));
const repo = "https://github.com/MadhavendraPandey/SOVEREIGN";
const theme = process.env.SOVEREIGN_TEST_THEME || "light";
const browserName = path.basename(executablePath).toLowerCase() === "chrome.exe" ? "Chrome" : "Edge";
const pages = ["", "docs.html", "demo.html", "showcase.html", "intelligence.html", "ontology.html",
  "workflows.html", "governance.html", "infrastructure.html"];
const referencePages = ["engineering.html", "platform.html", ...["installation", "platform-overview", "architecture", "ontology",
  "intelligence", "retrieval", "workflows", "security", "deployment", "demonstrations", "benchmarks", "limits", "releases"]
  .map(topic => "docs-" + topic + ".html")];

async function verify() {
  const browser = await chromium.launch({executablePath, headless: true});
  try {
    const page = await browser.newPage({viewport: {width: 1440, height: 900}, colorScheme: "dark"});
    page.setDefaultTimeout(10000);
    await observeFirstPaint(page);
    const errors = [];
    const timings = new Map();
    const targets = new Map();
    const links = new Set();
    page.on("pageerror", error => errors.push(error.message));
    page.on("console", message => { if (message.type() === "error") errors.push(message.text()); });
    page.on("response", response => {
      if (response.url().startsWith(base) && response.status() >= 400) errors.push(response.url() + " " + response.status());
    });
    const open = async route => {
      const response = await page.goto(new URL(route, base).href);
      assert.equal(response.status(), 200, route);
      await page.evaluate(async () => {
        await document.fonts.ready;
        for (const image of document.images) {
          if (image.closest("[hidden]")) continue;
          image.loading = "eager";
          await image.decode();
        }
      });
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "Overflow on " + route);
      assert(await page.locator(".technical, figcaption, .annotation-list dt, .graph-type, .breadcrumbs").evaluateAll(
        labels => labels.every(label => getComputedStyle(label).fontFamily.startsWith("Inter"))
      ), "Public labels should use Inter on " + route);
      const result = await page.evaluate(() => ({
        ids: [...document.querySelectorAll("[id]")].map(item => item.id),
        links: [...document.links].map(link => link.href),
        ms: Math.round(performance.getEntriesByType("navigation")[0].domContentLoadedEventEnd),
      }));
      const pathname = new URL(page.url()).pathname;
      targets.set(pathname, new Set(result.ids));
      if (!timings.has(pathname)) timings.set(pathname, result.ms);
      result.links.filter(url => url.startsWith(base)).forEach(url => links.add(url));
    };
    const shot = async filename => {
      if (!screenshots) return;
      fs.mkdirSync(screenshots, {recursive: true});
      await page.screenshot({path: path.join(screenshots, filename + ".png"), animations: "disabled"});
    };
    const button = label => page.getByRole("button", {name: label, exact: true});
    for (const file of ["demo-data.json", "ontology-data.json"]) {
      const fixture = await page.request.get(new URL(file, base).href);
      assert(fixture.ok(), file);
      const projected = await fixture.text();
      assert(projected.includes("IND-E1") && projected.includes("WK-E1"));
      assert(!/IND-(D2|S2)|WK-(D2|S2)|"principals"|"compartment"/.test(projected), file);
    }
    await open("");
    await page.getByRole("heading", {name: "Intelligence for the world you operate in."}).waitFor();
    assert.equal(await page.locator("#main > section").count(), 6);
    assert.equal(await page.locator("#main table, #main [data-graph], #main [data-diagram]").count(), 0);
    assert.doesNotMatch(await page.locator("#main").innerText(), /SQLite|AC-06|IND-E1|Ollama/);
    await page.getByRole("link", {name: "View the platform"}).waitFor();
    await page.locator(".brand-disclosure").getByText(/scripted AI responses/).waitFor();
    await verifyThemes(page, theme);
    assert.equal(await page.locator(".stage-screen-main img").getAttribute("src"), "assets/operations.png");
    await page.locator(".brand-stage[data-entered]").waitFor();
    await shot("landing");
    const movie = page.locator(".walkthrough-player video");
    await movie.scrollIntoViewIfNeeded();
    assert(await movie.evaluate(video => video.paused && !video.autoplay));
    await movie.evaluate(video => video.play());
    await page.waitForFunction(() => document.querySelector("video").currentTime > .3);
    const duration = await movie.evaluate(video => {
      video.pause();
      return video.duration;
    });
    assert(Number.isFinite(duration) && duration > 10 && duration < 20);
    const range = await page.request.get(new URL("assets/walkthrough.webm", base).href, {
      headers: {Range: "bytes=0-0"},
    });
    if (range.status() === 206) {
      await movie.evaluate(video => { video.currentTime = 7; });
      await page.waitForFunction(() => {
        const video = document.querySelector("video");
        return !video.seeking && video.currentTime >= 6.9;
      });
    }
    await page.emulateMedia({reducedMotion: "reduce"});
    assert.equal(await page.locator(".brand-stage").evaluate(stage => stage.getAnimations({subtree: true}).length), 0);
    await page.emulateMedia({reducedMotion: "no-preference"});
    await open("platform.html");
    assert.equal(await page.getByText("Scripted AI response · Cedar Glass", {exact: true}).count(), 0);
    assert.equal(await page.locator(".governance-explanation dt").count(), 0);
    await page.locator(".transcript").getByText("This demo answer is scripted.", {exact: true}).waitFor();
    await page.locator("#ontology").getByLabel("Select object").selectOption("IND-D1");
    await page.locator("#ontology [data-object-evidence]").getByText(/Synthetic maintenance card/).waitFor();
    await page.locator(".transcript").scrollIntoViewIfNeeded();
    await shot("answer");
    await page.locator("#governed-ai").scrollIntoViewIfNeeded();
    await shot("governance-copy");
    const tab = page.getByRole("tab", {name: "Equipment record"});
    await tab.press("ArrowDown");
    assert.equal(await page.getByRole("tab", {name: "Supporting document"}).getAttribute("aria-selected"), "true");
    await page.getByRole("tab", {name: "AI assessment"}).press("Enter");
    await page.getByRole("tabpanel", {name: "AI assessment"}).getByText(/12 February 2031/).waitFor();
    await shot("operational-story");
    await page.getByRole("tab", {name: "AI assessment"}).press("End");
    await page.getByRole("tabpanel", {name: "Audit evidence"}).getByText("Trace the decision").waitFor();
    const platform = page.locator("#platform");
    await platform.getByRole("button", {name: "Human approval"}).press("Enter");
    await platform.locator(".diagram-output").getByText(/separate authorised identity/).waitFor();
    await shot("platform-architecture");
    await page.goto(new URL("#product-view-2", base).href, {waitUntil: "commit"});
    await page.waitForURL("**/platform.html#product-view-2");
    await page.getByRole("tabpanel", {name: "AI assessment"}).waitFor();
    await open("docs.html");
    await assertTheme(page, theme);
    await assertFirstPaint(page, theme);
    await page.getByRole("heading", {name: "Architecture", exact: true}).waitFor();
    assert(await page.locator("#installation code").evaluate(command => getComputedStyle(command).fontFamily.includes("IBM Plex Mono")));
    assert.equal(await page.getByRole("link", {name: "Download source ZIP"}).getAttribute("href"), repo + "/releases/download/v0.1.0/sovereign-v0.1.0-source.zip");
    assert.match(await page.locator("#installation pre").innerText(), /^\.\\scripts\\setup\.ps1\n\.\\scripts\\sovereign\.ps1 init/m);
    assert.equal(await page.getByRole("link", {name: "Versioned releases"}).getAttribute("href"), repo + "/releases");
    await shot("documentation");
    const docsSearch = page.getByRole("searchbox", {name: "Search documentation"});
    await docsSearch.fill("host-uplink-off");
    await page.getByText("1 matching topic").waitFor();
    assert(await page.locator("#limits").isVisible());
    assert(!(await page.locator("#installation").isVisible()));
    await docsSearch.fill("");
    const architecture = page.locator("#architecture").getByRole("figure", {name: "Native request path"});
    await architecture.getByRole("button", {name: /SQLite/}).press("Enter");
    await architecture.getByText("Versioned records, FTS5, approvals and audit are stored on one host.", {exact: true}).last().waitFor();
    await page.context().grantPermissions(["clipboard-read", "clipboard-write"], {origin: new URL(base).origin});
    await button("Copy command").press("Enter");
    await page.getByText("Commands copied.", {exact: true}).waitFor();
    const clipboard = await page.evaluate(() => navigator.clipboard.readText());
    assert(clipboard.includes(".\\scripts\\setup.ps1"));
    await open("docs-architecture.html");
    assert.equal(await page.getByRole("heading", {name: "Architecture", exact: true}).count(), 1);
    await page.getByRole("link", {name: "Next → Ontology", exact: true}).click();
    await page.waitForURL("**/docs-ontology.html");
    await page.getByRole("searchbox", {name: "Search documentation"}).fill("host-uplink-off");
    await page.getByRole("searchbox", {name: "Search documentation"}).press("Enter");
    await page.getByText("1 matching topic", {exact: true}).waitFor();
    await open("engineering.html");
    await page.getByText(/Retrieval quality · AC-06 open/).waitFor();
    await shot("engineering");
    for (const route of referencePages.slice(1)) await open(route);
    await open("showcase.html");
    const scenarioSearch = page.getByRole("searchbox", {name: "Search scenarios"});
    await page.getByRole("combobox", {name: "Environment"}).selectOption("workshop");
    await page.getByRole("combobox", {name: "Capability"}).selectOption("Planning");
    await page.getByText("2 scenarios", {exact: true}).waitFor();
    await scenarioSearch.fill("shortage");
    await page.getByText("1 scenario", {exact: true}).waitFor();
    await page.getByRole("heading", {name: "Inventory shortage analysis"}).click();
    const entry = page.getByRole("link", {name: "Open the simulation"});
    await entry.waitFor();
    assert.match(await entry.getAttribute("href"), /^ontology\.html\?case=workshop/);
    await shot("showcase");
    await open("showcase.html?case=industrial&topic=equipment-assessment#equipment-assessment");
    assert.equal(await page.getByRole("combobox", {name: "Environment"}).inputValue(), "industrial");
    assert(await page.locator("#equipment-assessment details").evaluate(details => details.open));
    for (const route of pages.slice(4)) {
      await open(route);
      await assertTheme(page, theme);
      assert(await page.locator(".page-summary .intro").evaluate(copy => copy.clientWidth >= 400), "Capability reading width: " + route);
      await shot(route.replace(".html", ""));
      const diagram = page.locator("#how-it-works .interactive-diagram");
      await diagram.locator("button").last().press("Enter");
      assert.equal(await diagram.locator("button").last().getAttribute("aria-pressed"), "true");
    }
    await open("ontology.html?case=workshop#object-map");
    await page.getByRole("button", {name: /Equipment: Records-room/}).press("Enter");
    const canvas = page.locator(".graph-canvas");
    const scene = page.locator("[data-graph-scene]");
    const initialView = await scene.getAttribute("transform");
    await button("Zoom in").press("Enter");
    assert.notEqual(await scene.getAttribute("transform"), initialView);
    await canvas.press("ArrowRight");
    assert.match(await scene.getAttribute("transform"), /translate\((-?[\d.]+) /);
    await button("Reset view").press("Enter");
    assert.equal(await scene.getAttribute("transform"), initialView);
    await canvas.scrollIntoViewIfNeeded();
    const box = await canvas.boundingBox();
    await page.mouse.move(box.x + 12, box.y + 12);
    await page.mouse.down();
    await page.mouse.move(box.x + 42, box.y + 38, {steps: 3});
    await page.mouse.up();
    assert.notEqual(await scene.getAttribute("transform"), initialView);
    await button("Reset view").press("Enter");
    const equipmentNode = page.getByRole("button", {name: /Equipment: Records-room/});
    const initialPoint = await equipmentNode.getAttribute("transform");
    await button("Switch to process layout").press("Enter");
    await page.waitForFunction(point => document.querySelector('[aria-label^="Equipment:"]').getAttribute("transform") !== point, initialPoint);
    await page.getByRole("combobox", {name: "Entity type"}).selectOption("Document");
    await page.getByText(/1 visible objects/).waitFor();
    await page.locator(".graph-inspector").getByText(/next filter inspection.*due on 19 March 2031/).waitFor();
    await page.getByRole("combobox", {name: "Entity type"}).selectOption("Work order");
    await page.getByRole("link", {name: "Trace the work order in the guided demo"}).waitFor();
    await page.getByRole("combobox", {name: "Entity type"}).selectOption("");
    await page.getByRole("combobox", {name: "Select object"}).selectOption("WK-E1");
    assert.equal(await equipmentNode.getAttribute("aria-pressed"), "true");
    await shot("ontology-interactive");
    for (const [id, label, asset, date] of [
      ["industrial", "Cedar Glass", "Carton label printer P-04", "12 February 2031"],
      ["workshop", "Harbour Office", "Records-room dehumidifier D-02", "19 March 2031"],
    ]) {
      await open("demo.html?case=" + id);
      await assertTheme(page, theme);
      await assertFirstPaint(page, theme);
      await page.getByRole("heading", {name: asset, exact: true}).waitFor();
      assert.equal(await page.getByLabel("Organisation").inputValue(), id);
      await page.getByRole("searchbox", {name: "Find a record"}).fill(asset);
      await page.getByRole("searchbox", {name: "Find a record"}).press("Enter");
      await page.getByRole("heading", {name: "Equipment and documents"}).waitFor();
      await page.locator(".records").getByText(asset, {exact: true}).waitFor();
      await button("Intelligence").press("Enter");
      await button("Replay response").press("Enter");
      await page.getByText("The source records " + date + ".", {exact: true}).waitFor();
      await page.getByText("Read source revision", {exact: true}).press("Enter");
      assert.equal(await page.locator("#view-body details[open]").count(), 1);
      await shot(id + "-intelligence");
      await button("Workflows").press("Enter");
      await button("Stage proposal").press("Enter");
      await button("Open approval centre").press("Enter");
      assert(await button("Approve simulated proposal").isDisabled(), "Requester approval must be unavailable in demo");
      assert.equal(await button("Approve simulated proposal").evaluate(control => getComputedStyle(control, "::after").animationName), "none");
      await page.getByLabel("Simulated identity").selectOption("approver");
      await button("Approve simulated proposal").press("Enter");
      await button("Inspect audit trail").press("Enter");
      await page.locator(".records").getByText("Simulated work order created", {exact: true}).waitFor();
      assert.equal(await page.locator(".records tbody tr").count(), 4);
      await shot(id + "-audit");
      await button("Reset scenario").press("Enter");
      await page.getByRole("heading", {name: asset, exact: true}).waitFor();
      await button("Execution audit").press("Enter");
      await page.getByText("No actions recorded for this scenario.", {exact: true}).waitFor();
      assert.equal(await page.getByLabel("Organisation").locator("option:checked").textContent(), label);
      await open(`demo.html?case=${id}&guided=1`);
      const guide = page.locator("#guide");
      for (const label of ["Select equipment", "Inspect the record", "Read the source", "Request assessment",
        "Inspect citation", "Create proposal", "Switch identity", "Approve request", "Inspect work order", "Trace audit evidence"]) {
        await guide.getByRole("button", {name: label, exact: true}).press("Enter");
      }
      await guide.getByText("Walkthrough complete.", {exact: false}).waitFor();
      await page.locator(".records").getByText("Simulated work order created", {exact: true}).waitFor();
      await button("Work order lineage").press("Enter");
      await page.locator(".lineage-list li").filter({hasText: date}).waitFor();
      await shot(id + "-guided-lineage");
    }
    await open("demo.html?case=workshop&view=report");
    await page.getByText("1 stock line below requirement · 0 simulated work orders").waitFor();
    await open("demo.html?case=industrial&view=receipt");
    await page.getByText("No work order created", {exact: true}).waitFor();
    await button("Intelligence").press("Enter");
    await button("Replay response").press("Enter");
    await button("Workflows").press("Enter");
    await button("Stage proposal").press("Enter");
    await button("Decision receipt").press("Enter");
    await page.getByText("Awaiting independent review", {exact: true}).waitFor();
    await button("Approvals").press("Enter");
    assert(await button("Approve simulated proposal").isDisabled());
    await page.getByLabel("Simulated identity").selectOption("approver");
    await button("Approve simulated proposal").press("Enter");
    await button("Decision receipt").press("Enter");
    await page.getByText("Approved by IND-approver", {exact: true}).waitFor();
    await page.getByText("IND-SIM-WO-01", {exact: true}).waitFor();
    await shot("decision-receipt");
    await page.getByRole("button", {name: /^View audit steps \d+, \d+, \d+$/}).press("Enter");
    await page.getByText("Proposal approved", {exact: true}).waitFor();
    await page.setViewportSize({width: 390, height: 844});
    for (const route of [...pages, ...referencePages]) await open(route);
    await open("demo.html?case=workshop");
    await page.getByRole("heading", {name: "Operational overview"}).waitFor();
    await shot("mobile-demo");
    await page.getByText("Workspace views", {exact: true}).press("Enter");
    await button("Equipment").waitFor();
    await button("Equipment").press("Enter");
    await page.getByRole("heading", {name: "Equipment and documents"}).waitFor();
    assert(!(await page.locator("[data-demo-menu]").evaluate(menu => menu.open)));
    await open("");
    const menu = button("Menu");
    await menu.press("Enter");
    assert.equal(await menu.getAttribute("aria-expanded"), "true");
    await page.getByText("Platform", {exact: true}).first().press("Enter");
    await page.getByRole("navigation", {name: "Site", exact: true}).getByRole("link", {name: "Intelligence", exact: true}).waitFor();
    await page.keyboard.press("Escape");
    await page.getByText("Solutions", {exact: true}).first().press("Enter");
    await page.getByRole("link", {name: "Aerospace maintenance", exact: true}).waitFor();
    await page.keyboard.press("Escape");
    await page.keyboard.press("Escape");
    assert.equal(await menu.getAttribute("aria-expanded"), "false");
    await shot("mobile-landing");
    for (const width of [320, 768, 920, 1040]) {
      await page.setViewportSize({width, height: 890});
      for (const route of ["", "docs.html", "showcase.html", "demo.html", "ontology.html"]) await open(route);
    }
    for (const href of links) {
      const target = new URL(href);
      if (target.hash && targets.has(target.pathname)) assert(targets.get(target.pathname).has(decodeURIComponent(target.hash.slice(1))), href);
      if (!targets.has(target.pathname)) assert((await page.request.get(href)).ok(), href);
    }
    assert.deepEqual(errors, []);
    console.log("Pages " + theme + " theme, all public pages, architecture, receipt, scenario search, both simulations, links, and mobile layout passed in " + browserName + " " + browser.version());
    console.log("Desktop DOMContentLoaded samples, ms: " + JSON.stringify(Object.fromEntries(timings)));
  } finally {
    await browser.close();
  }
}

verify().catch(error => { console.error(error); process.exitCode = 1; });
