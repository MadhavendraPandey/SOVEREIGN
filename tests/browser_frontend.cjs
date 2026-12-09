const assert = require("node:assert/strict");
const path = require("node:path");
const [driver, executablePath, base, screenshots, fixtures] = process.argv.slice(2);
const {chromium} = require(driver);
const sizes = [[1920, 1080], [1440, 900], [1366, 768], [768, 1024], [390, 844]];
const live = process.env.SOVEREIGN_BROWSER_LIVE === "1";
const outageOrigin = process.env.SOVEREIGN_BROWSER_OUTAGE_ORIGIN;

async function verifyOutage(browser, domain, prefix, question) {
  if (!outageOrigin) return;
  const page = await browser.newPage();
  try {
    await page.goto(outageOrigin + "/login");
    await page.getByLabel("Account").fill(prefix + "-requester");
    await page.getByLabel("Password").fill(process.env.SOVEREIGN_FIXTURE_PASSWORD);
    await page.getByRole("button", {name: "Sign in"}).click();
    await page.waitForURL(outageOrigin + "/");
    await page.goto(outageOrigin + "/domains/" + domain + "/assistant/" + prefix + "-E1");
    await page.getByLabel("Question").fill(question);
    await page.getByRole("button", {name: "Ask about this object"}).click();
    await page.getByRole("status").filter({hasText: "The selected local model is unavailable."}).waitFor();
    assert.equal(await page.locator("#assistant-citations li").count(), 0);
    await page.getByRole("link", {name: "Inspect " + prefix + "-E1"}).click();
    await page.getByRole("heading", {name: "Knowledge graph"}).waitFor();
  } finally {
    await page.close();
  }
}

async function tabTo(page, target) {
  await target.waitFor();
  for (let index = 0; index < 100; index += 1) {
    if (await target.evaluate(element => element === document.activeElement)) return;
    await page.keyboard.press("Tab");
  }
  throw new Error("Keyboard traversal could not reach " + await target.innerText());
}

async function keyboardJourney(browser, domain, prefix, equipment, question, date, viewport) {
  const page = await browser.newPage({viewport});
  page.setDefaultTimeout(10000);
  const button = name => page.getByRole("button", {name, exact: true});
  const link = name => page.getByRole("link", {name, exact: true});
  const primary = page.getByRole("navigation", {name: "Primary"});
  const press = async (target, key = "Enter") => {
    await tabTo(page, target);
    const destination = key === "Enter" ? await target.getAttribute("href") : null;
    await page.keyboard.press(key);
    if (destination) await page.waitForURL(new URL(destination, base).href);
  };
  const enter = async (target, value) => {
    await tabTo(page, target);
    await page.keyboard.type(value);
  };
  const fit = async () => {
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), page.url());
  };
  const signIn = async name => {
    await enter(page.getByLabel("Account"), name);
    await enter(page.getByLabel("Password"), process.env.SOVEREIGN_FIXTURE_PASSWORD);
    await press(button("Sign in"));
    await page.waitForURL(base + "/");
    await fit();
  };
  try {
    await page.goto(base + "/login");
    await signIn(prefix + "-requester");
    await press(link("Open explorer"));
    await fit();
    await press(link(equipment));
    await press(link("Ask the local assistant"));
    await enter(page.getByLabel("Question"), question);
    await press(button("Ask about this object"));
    const citation = page.locator("#assistant-citations a");
    await citation.waitFor();
    assert((await page.locator("#assistant-citations q").innerText()).includes(date));
    await fit();
    await press(citation);
    await page.getByText(new RegExp(prefix + "-S1 · revision 1")).waitFor();
    await press(link("View linked equipment"));
    await press(link("Run an operational workflow"));
    const definition = page.locator("select[name='definition']");
    await press(definition, "End");
    await page.keyboard.press("ArrowUp");
    assert.equal(await definition.inputValue(), "maintenance-request");
    if (live) await press(page.locator("select[name='draft']"), "End");
    await press(button("Start and advance"));
    await page.getByText(/Proposal pending/).waitFor();
    await press(primary.getByRole("link", {name: "Execution audit"}));
    await press(page.locator("[data-run]").first());
    await page.getByText("Audit chain verified.").waitFor();
    await fit();
    await press(primary.getByRole("link", {name: "Overview"}));
    await press(button("Sign out"));
    await signIn(prefix + "-approver");
    await press(link("Open explorer"));
    await press(primary.getByRole("link", {name: "Approvals"}));
    await press(page.locator("#workflow-queue summary").first());
    await press(button("Approve exact proposal"));
    await page.getByText(/Work order WO-.* created/).waitFor();
    const receipt = page.locator("#decision-history > li > details > summary").filter({hasText: "executed"});
    await press(receipt);
    await page.getByText(new RegExp("Reviewed by " + prefix + "-approver · approve")).waitFor();
    if (live) await receipt.locator("..").getByText(/^Local model draft · requested by/).waitFor();
    await fit();
    await press(primary.getByRole("link", {name: "Overview"}));
    await press(button("Sign out"));
    await signIn(prefix + "-requester");
    await press(link("Open explorer"));
    await press(primary.getByRole("link", {name: "Execution audit"}));
    await press(page.locator("[data-run]").first());
    await page.getByText(new RegExp("proposal executed · " + prefix + "-approver")).waitFor();
    console.log(domain, "continuous keyboard walkthrough passed at", viewport.width + "×" + viewport.height);
  } finally {
    await page.close();
  }
}

async function run() {
  const browser = await chromium.launch({executablePath, headless: true});
  try {
    const page = await browser.newPage({viewport: {width: 1440, height: 900}});
    page.setDefaultTimeout(10000);
    const errors = [];
    const denied = new Set();
    page.on("pageerror", error => errors.push(error.message));
    page.on("console", message => {
      if (message.type() !== "error") return;
      const source = message.location().url;
      if (!message.text().includes("404") || !denied.has(source)) errors.push(message.text() + " " + source);
    });
    page.on("response", response => {
      if (response.status() >= 400 && !denied.has(response.url())) errors.push("HTTP " + response.status() + " " + response.url());
    });
    page.on("requestfailed", request => {
      if (request.failure().errorText !== "net::ERR_ABORTED") errors.push(request.url());
    });
    const open = async (route, status = 200) => {
      if (status === 404) denied.add(base + route);
      assert.equal((await page.goto(base + route)).status(), status, route);
      await page.evaluate(() => document.fonts.ready.then(() => true));
    };
    const shot = name => {
      if (live) return;
      return page.screenshot({path: path.join(screenshots, name + ".png"), fullPage: true});
    };
    const heading = name => page.getByRole("heading", {name, exact: true});
    const button = name => page.getByRole("button", {name, exact: true});
    const link = name => page.getByRole("link", {name, exact: true});
    const keyboard = async control => {
      await control.focus();
      await page.keyboard.press("Enter");
    };
    async function login(name) {
      await open("/login");
      await page.getByLabel("Account").fill(name);
      await page.getByLabel("Password").fill(process.env.SOVEREIGN_FIXTURE_PASSWORD);
      await keyboard(button("Sign in"));
      await page.waitForURL(base + "/");
    }

    await open("/login");
    await page.keyboard.press("Tab");
    assert.equal(await page.locator(":focus").innerText(), "Skip to content");
    await page.keyboard.press("Enter");
    assert.equal(await page.locator(":focus").getAttribute("id"), "main");
    await open("/login");
    await shot("login");

    for (const [domain, prefix, question, date] of [
      ["industrial", "IND", "When is the registration check due?", "12 February 2031"],
      ["workshop", "WK", "When is the filter inspection due?", "19 March 2031"],
    ]) {
      const root = "/domains/" + domain;
      const asset = prefix + "-E1";
      const capture = domain === "industrial";
      await login(prefix + "-requester");
      if (capture) {
        for (const [width, height] of sizes) {
          await page.setViewportSize({width, height});
          for (const route of ["/", root + "/explore", root + "/objects/" + asset,
                              root + "/assistant/" + asset, root + "/workflows", root + "/system"]) {
            await open(route);
            assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), route + " at " + width);
          }
        }
        await page.setViewportSize({width: 1440, height: 900});
        await open("/");
        await shot("operations-overview");
      }
      await open(root + "/explore?type=document&order=name");
      assert.equal(await page.getByText(prefix + "-D2", {exact: true}).count(), 0);
      await keyboard(link(prefix + "-S1 · r1"));
      await page.getByText(new RegExp(prefix + "-S1 · revision 1")).waitFor();
      await open(root + "/explore");
      if (capture) await shot("data-explorer");
      await page.keyboard.press("Control+k");
      await page.getByRole("dialog", {name: "Quick navigation"}).waitFor();
      await page.getByLabel("Filter destinations").fill("approval");
      await page.getByText("No matching destinations.").waitFor();
      await keyboard(button("Close"));
      await page.getByRole("dialog", {name: "Quick navigation"}).waitFor({state: "hidden"});
      await page.getByRole("searchbox", {name: "Search this workspace"}).fill("no-such-object");
      await page.getByRole("searchbox", {name: "Search this workspace"}).press("Enter");
      await page.getByText("No visible objects match these filters.").waitFor();

      await open(root + "/objects/" + asset);
      await page.getByRole("combobox", {name: /^Relationship/}).selectOption("describes");
      await page.getByText("1 matching relationships").waitFor();
      await keyboard(page.locator(".graph-inspect:visible").first());
      await page.getByRole("region", {name: "Selected object"}).waitFor();
      await keyboard(button("Zoom in"));
      assert(await page.locator(".graph-large").count());
      await keyboard(button("Reset view"));
      await keyboard(button("Switch layout"));
      assert(await page.locator(".graph-list").count());
      await keyboard(button("Switch layout"));
      if (await button("Fullscreen").isVisible()) {
        await keyboard(button("Fullscreen"));
        await keyboard(button("Exit fullscreen"));
      }
      await page.getByRole("combobox", {name: /^Relationship/}).selectOption("");
      if (capture) await shot("knowledge-graph");
      await keyboard(link("Inspect in Ontology Studio"));
      await heading("Ontology studio").waitFor();
      if (capture) await shot("ontology-studio");

      await open(root + "/assistant/" + asset);
      await page.getByLabel("Question").fill(question);
      await keyboard(button("Ask about this object"));
      await page.getByText("Verified source quotations").waitFor();
      await page.locator("#assistant-citations a").waitFor();
      assert((await page.locator("#assistant-citations q").innerText()).includes(date));
      if (capture) await shot("intelligence-workspace");
      if (live) {
        assert.equal(await page.locator("#assistant select[name=model]").inputValue(), "qwen25-3b");
        await page.screenshot({path: path.join(screenshots, "live-ai-" + domain + ".png"), fullPage: true});
      }
      await open(root + "/assistant/" + asset);
      await page.locator("#assistant-sessions option").nth(1).waitFor({state: "attached"});
      await page.locator("#assistant-sessions").selectOption({index: 1});
      await page.locator("#assistant-citations a").waitFor();
      if (!live) {
        await page.getByLabel("Question").fill(question + " fixture offline");
        await keyboard(button("Ask about this object"));
        await page.getByText("Local runtime unavailable.", {exact: true}).waitFor();
      }
      await keyboard(page.locator("#assistant-close:not(:disabled)"));
      await page.getByText("Session closed.", {exact: true}).waitFor();
      await open(root + "/system");
      await page.getByText("Application and database schema ready.").waitFor();

      await open(root + "/workflows?asset=" + asset);
      await page.locator('select[name="definition"]').selectOption("maintenance-request");
      if (live) await page.locator('select[name="draft"]').selectOption("local_ai");
      await keyboard(button("Start and advance"));
      await page.getByText(/Proposal pending/).waitFor();
      if (capture) await shot("workflow-centre");
      await open(root + "/audit");
      await keyboard(page.locator("[data-run]").first());
      await page.getByText("Audit chain verified.").waitFor();
      await page.getByLabel("Filter events").fill("proposal staged");
      assert.equal(await page.locator("#audit-events > li:visible").count(), 1);
      if (capture) await shot("audit-centre");
      await open(root + "/approvals", 404);

      await login(prefix + "-approver");
      await open(root + "/approvals");
      await keyboard(page.locator("#workflow-queue summary").first());
      if (capture) await shot("approval-centre");
      if (live) await page.getByText(/^Local model draft · requested by/).waitFor();
      await keyboard(button("Reject"));
      await page.getByText("Proposal rejected.", {exact: true}).waitFor();
      await page.locator("#decision-history summary").first().waitFor();
      await keyboard(page.locator("#decision-history summary").first());
      await page.getByText(new RegExp("Reviewed by " + prefix + "-approver")).waitFor();

      await login(prefix + "-auditor");
      await open(root + "/security");
      await heading("Recorded artifact verification").waitFor();
      if (capture) await shot("security-centre");
      await open(root + "/explore", 404);

      await login(domain + "-importer");
      await open(root + "/imports");
      await page.getByLabel("Fixture JSON").setInputFiles(path.join(fixtures, domain + ".json"));
      await keyboard(button("Validate and import"));
      await page.getByText(/Existing import receipt/).waitFor();
      if (live) await verifyOutage(browser, domain, prefix, question);
      console.log(domain, "workflow, rejection, audit, catalogue, import and", live ? "live Ollama" : "AI adapter", "verified");
    }
    await keyboardJourney(browser, "industrial", "IND", "Carton label printer P-04",
      "When is the registration check due?", "12 February 2031", {width: 1280, height: 720});
    await keyboardJourney(browser, "workshop", "WK", "Records-room dehumidifier D-02",
      "When is the filter inspection due?", "19 March 2031", {width: 390, height: 844});
    assert.deepEqual(errors, []);
    console.log("Edge", browser.version(), "passed at", sizes.map(size => size.join("×")).join(", "));
  } finally {
    await browser.close();
  }
}

run().catch(error => { console.error(error); process.exitCode = 1; });
