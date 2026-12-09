const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {assertTheme, assertFirstPaint, observeFirstPaint, verifyThemes} = require("./browser_theme.cjs");

const [driver, executablePath, base, screenshots] = process.argv.slice(2);
const {chromium} = require(path.resolve(driver));
const repo = "https://github.com/MadhavendraPandey/SOVEREIGN";
const theme = process.env.SOVEREIGN_TEST_THEME || "light";

async function verify() {
  const browser = await chromium.launch({executablePath, headless: true});
  try {
    const page = await browser.newPage({viewport: {width: 1440, height: 900}, colorScheme: "dark"});
    await observeFirstPaint(page);
    const errors = [];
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
        for (const image of document.images) await image.decode();
      });
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "Overflow on " + route);
    };
    const shot = async filename => {
      if (!screenshots) return;
      fs.mkdirSync(screenshots, {recursive: true});
      await page.screenshot({path: path.join(screenshots, filename + ".png"), animations: "disabled"});
    };
    const button = label => page.getByRole("button", {name: label, exact: true});
    await open("");
    await page.getByRole("link", {name: "Explore the demo"}).waitFor();
    await verifyThemes(page, theme);
    await shot("landing");
    await open("docs.html");
    await assertTheme(page, theme);
    await assertFirstPaint(page, theme);
    await page.getByRole("heading", {name: "Architecture", exact: true}).waitFor();
    assert.equal(await page.getByRole("link", {name: "Download source ZIP"}).getAttribute("href"), repo + "/releases/download/v0.1.0/sovereign-v0.1.0-source.zip");
    assert.match(await page.locator("#installation pre").innerText(), /^\.\\scripts\\setup\.ps1\n\.\\scripts\\sovereign\.ps1 init/m);
    assert.equal(await page.getByRole("link", {name: "Versioned releases"}).getAttribute("href"), repo + "/releases");
    await shot("documentation");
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
      assert.equal(await page.locator("details[open]").count(), 1);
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
      assert.equal(await page.locator(".records li").count(), 4);
      await shot(id + "-audit");
      await button("Reset scenario").press("Enter");
      await page.getByRole("heading", {name: asset, exact: true}).waitFor();
      await button("Execution audit").press("Enter");
      await page.getByText("No actions recorded for this scenario.", {exact: true}).waitFor();
      assert.equal(await page.getByLabel("Organisation").locator("option:checked").textContent(), label);
    }
    await page.setViewportSize({width: 390, height: 844});
    for (const route of ["", "demo.html?case=workshop", "docs.html"]) await open(route);
    await open("demo.html?case=workshop");
    await button("Equipment").waitFor();
    await shot("mobile-demo");
    await open("");
    await shot("mobile-landing");
    assert.deepEqual(errors, []);
    console.log("Pages " + theme + " theme, both simulations, links, and mobile layout passed in Edge " + browser.version());
  } finally {
    await browser.close();
  }
}

verify().catch(error => { console.error(error); process.exitCode = 1; });
