const assert = require("node:assert/strict");
const path = require("node:path");

const [driver, executablePath, base, screenshots] = process.argv.slice(2);
const {chromium} = require(driver);

async function capture() {
  const browser = await chromium.launch({executablePath, headless: true});
  const page = await browser.newPage({viewport: {width: 1440, height: 900}});
  await page.route("**/*", route => new URL(route.request().url()).origin === base ? route.continue() : route.abort());
  const errorMessages = [];
  page.on("pageerror", error => errorMessages.push(error.message));
  const open = async route => {
    assert.equal((await page.goto(base + route)).status(), 200, route);
    await page.evaluate(() => document.fonts.ready);
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), route + " overflows");
  };
  const shot = async name => page.screenshot({path: path.join(screenshots, name + ".png"), animations: "disabled"});
  const byButton = name => page.getByRole("button", {name, exact: true});
  const login = async account => {
    await page.context().clearCookies();
    await open("/login");
    await page.getByLabel("Account").fill(account);
    await page.getByLabel("Password").fill(process.env.SOVEREIGN_FIXTURE_PASSWORD);
    await byButton("Sign in").press("Enter");
    await page.waitForURL(base + "/");
  };
  async function matrix(root, routes) {
    for (const [name, route] of routes) {
      await open(root + route);
      await shot(name);
    }
  }
  try {
    const industrial = "/domains/industrial";
    await open("/login");
    await shot("sign-in");
    assert.equal(await page.getByRole("navigation", {name: "Primary"}).count(), 0);
    await page.getByLabel("Account").fill("IND-requester");
    await page.getByLabel("Password").fill("invalid synthetic password");
    await byButton("Show password").press("Enter");
    assert.equal(await page.getByLabel("Password").getAttribute("type"), "text");
    await byButton("Hide password").press("Enter");
    assert.equal(await page.getByLabel("Password").getAttribute("type"), "password");
    await byButton("Sign in").press("Enter");
    await page.getByRole("alert").waitFor();
    assert.equal(await page.getByRole("alert").innerText(), "Sign-in failed.");
    await login("IND-requester");
    await shot("operations");
    await matrix(industrial, [
      ["data-explorer", "/explore"], ["document-explorer", "/explore?type=document"],
      ["document", "/sources/IND-S1/1"], ["knowledge-graph", "/objects/IND-E1"],
      ["ontology-studio", "/ontology/IND-E1"], ["lineage", "/objects/IND-E1/lineage"],
      ["agents", "/agents"], ["reports", "/reports?asset=IND-E1"], ["access", "/access"],
      ["system-health", "/system"], ["search", "/search?q=IND-E1"],
    ]);
    await open(industrial + "/assistant/IND-E1");
    await page.getByLabel("Question").fill("When is the registration check due?");
    await byButton("Ask about this object").press("Enter");
    await page.locator("#assistant-citations a").first().waitFor();
    await shot("intelligence");
    await open(industrial + "/models");
    if (process.env.SOVEREIGN_BROWSER_LIVE === "1") {
      await byButton("Check local endpoint").press("Enter");
      await page.getByText("Endpoint reachable. Configured models checked below.").waitFor();
    }
    await shot("models");
    await open(industrial + "/workflows?asset=IND-E1&definition=maintenance-request");
    await byButton("Start and advance").press("Enter");
    await page.getByText(/Proposal pending/).waitFor();
    await shot("workflows");
    const receipt = await page.getByRole("link", {name: "View approval record"}).getAttribute("href");
    await open("/");
    await page.getByText("Maintenance request pending", {exact: true}).waitFor();
    await shot("operations-activity");
    await open(industrial + "/audit");
    await page.locator("[data-run]").first().press("Enter");
    await page.getByText("Audit chain verified.").waitFor();
    await shot("audit");
    await login("IND-approver");
    await matrix(industrial, [["notifications", "/notifications"]]);
    await open(industrial + "/approvals");
    await page.locator("#workflow-queue summary").first().press("Enter");
    await shot("approvals");
    await open(receipt);
    await shot("proposal-receipt");
    await login("IND-auditor");
    await matrix(industrial, [["security", "/security"]]);
    await login("industrial-importer");
    await matrix(industrial, [["imports", "/imports"]]);
    await login("WK-requester");
    await shot("workshop-operations");
    const workshop = "/domains/workshop";
    await matrix(workshop, [["workshop-graph", "/objects/WK-E1"], ["workshop-report", "/reports?asset=WK-E1"]]);
    await open(workshop + "/assistant/WK-E1");
    await page.getByLabel("Question").fill("When is the filter inspection due?");
    await byButton("Ask about this object").press("Enter");
    await page.locator("#assistant-citations a").first().waitFor();
    await shot("workshop-intelligence");

    for (const [width, height] of [[1920,1080], [1440,900], [1366,768], [768,1024], [390,844]]) {
      await page.setViewportSize({width, height});
      await open("/");
      await open(workshop + "/objects/WK-E7-01");
      await open(workshop + "/assistant/WK-E1");
      await open(workshop + "/reports?asset=WK-E1");
    }
    await open(workshop + "/objects/WK-E7-01");
    await page.locator("#graph-viewport").scrollIntoViewIfNeeded();
    await shot("mobile-graph");
    const graphFilter = page.getByRole("combobox", {name: "Relationship", exact: true});
    await graphFilter.selectOption("describes");
    const node = page.locator(".graph-inspect:visible").first();
    const nodeId = await node.getAttribute("data-id");
    await node.press("Enter");
    const selected = page.getByRole("region", {name: "Selected object"});
    assert((await selected.innerText()).includes(nodeId));
    await selected.getByRole("link", {name: "Open object record"}).waitFor();
    await byButton("Reset view").press("Enter");
    assert((await selected.innerText()).includes("WK-E7-01"));
    const nav = page.locator("#workspace-navigation");
    assert(!(await nav.evaluate(node => node.open)));
    await nav.locator("summary").press("Enter");
    await page.getByRole("navigation", {name: "Primary"}).getByRole("link", {name: "Documents", exact: true}).waitFor();
    await nav.locator("summary").press("Enter");
    await page.emulateMedia({reducedMotion: "reduce"});
    await byButton("Quick navigation").press("Enter");
    await page.getByLabel("Filter destinations").fill("Operations report");
    await page.getByLabel("Filter destinations").press("ArrowDown");
    assert.equal(await page.locator(":focus").innerText(), "Operations report");
    await shot("mobile-command");
    await page.keyboard.press("Escape");
    await page.getByRole("dialog", {name: "Quick navigation"}).waitFor({state: "hidden"});
    assert.equal(await page.locator(":focus").getAttribute("id"), "quick-open");
    await page.setViewportSize({width: 1440, height: 900});
    await open(workshop + "/objects/WK-E7-01");
    assert(await page.locator(".graph-edges g path").count() > 2);
    await byButton("Zoom out").press("Enter");
    await page.locator(".graph-inspect:visible").first().press("Enter");
    await shot("dense-graph");
    await page.context().clearCookies();
    await page.setViewportSize({width: 390, height: 844});
    await open("/login");
    await shot("mobile-sign-in");
    assert.deepEqual(errorMessages, []);
    console.log("Visual matrix passed on Edge " + browser.version());
  } finally {
    await browser.close();
  }
}

capture().catch(error => { console.error(error); process.exitCode = 1; });
