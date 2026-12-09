const assert = require("node:assert/strict");
const path = require("node:path");

const [driver, executablePath, base, screenshots] = process.argv.slice(2);
const {chromium} = require(driver);
const domain = "/domains/industrial";
const live = process.env.SOVEREIGN_BROWSER_LIVE === "1";

async function main() {
  const browser = await chromium.launch({executablePath, headless: true});
  try {
    const page = await browser.newPage({viewport: {width: 1440, height: 900}, acceptDownloads: true});
    const errors = [];
    const expectedDenials = new Set();
    page.setDefaultTimeout(15000);
    page.on("pageerror", error => errors.push(error.message));
    page.on("requestfailed", request => {
      if (request.failure().errorText !== "net::ERR_ABORTED") errors.push(request.url());
    });
    page.on("response", response => {
      if (response.status() >= 400 && !expectedDenials.has(response.url())) errors.push(response.url());
    });

    const open = async (route, code = 200) => {
      if (code !== 200) expectedDenials.add(base + route);
      assert.equal((await page.goto(base + route)).status(), code, route);
    };
    const shot = async (name) => {
      await page.evaluate(() => document.fonts.ready.then(() => true));
      await page.screenshot({path: path.join(screenshots, name + ".png"), fullPage: true});
    };
    const btn = name => page.getByRole("button", {name, exact: true});
    const link = name => page.getByRole("link", {name, exact: true});
    const login = async user => {
      await open("/login");
      await page.getByLabel("Account").fill(user);
      await page.getByLabel("Password").fill(process.env.SOVEREIGN_FIXTURE_PASSWORD);
      await btn("Sign in").press("Enter");
      await page.waitForURL(url => url.pathname.startsWith("/domains/"));
    };

    await login("IND-requester");
    await page.getByRole("searchbox", {name: "Search all organisations"}).fill("IND-E1");
    await page.getByRole("searchbox", {name: "Search all organisations"}).press("Enter");
    await link("Carton label printer P-04").waitFor();
    await shot("global-search");
    await link("Carton label printer P-04").press("Enter");
    await btn("Quick navigation").waitFor();
    await page.keyboard.press("Control+k");
    await page.getByLabel("Filter destinations").fill("equipment report");
    await page.getByRole("dialog").getByRole("link", {name: "Open equipment report", exact: true}).press("Enter");
    await page.getByRole("heading", {name: "Executive summary"}).waitFor();
    await page.getByText("ROLLER-P04", {exact: true}).waitFor();
    assert.equal(await page.getByText("SHOP-RESERVE").count(), 0);
    await shot("operations-report");
    const downloading = page.waitForEvent("download");
    await link("Download HTML").press("Enter");
    assert.equal((await downloading).suggestedFilename(), "sovereign-operations-report.html");
    await open(domain + "/agents");
    await page.getByRole("heading", {name: "Maintenance request creation"}).waitFor();
    await shot("agent-catalogue");
    await open(domain + "/models");
    if (live) {
      await btn("Check local endpoint").press("Enter");
      await page.getByText("Endpoint reachable. Configured models checked below.").waitFor();
      assert(await page.getByText("Pinned artifact available").count());
    }
    await shot("model-workspace");
    await open(domain + "/access");
    await page.getByText("Assigned role").waitFor();
    await shot("workspace-access");
    await open(domain + "/assistant/IND-E1");
    await page.getByLabel("Question").fill("When is the registration check due?");
    await btn("Ask about this object").press("Enter");
    await page.getByText("Verified source quotations").waitFor();
    await page.locator("#assistant-citations a").first().press("Enter");
    await link("Inspect document lineage").press("Enter");
    await page.getByRole("heading", {name: "Source provenance"}).waitFor();
    await shot("object-lineage");
    await page.getByRole("navigation", {name: "Lineage stages"})
      .getByRole("link", {name: /Source revisions/}).press("Enter");
    await page.waitForURL(/#lineage-sources$/);
    if (live) {
      await open(domain + "/models");
      assert.match(await page.locator("#model-history").innerText(), /mean elapsed/);
      await btn("Check local endpoint").press("Enter");
      await page.getByText("Endpoint reachable. Configured models checked below.").waitFor();
      await shot("model-workspace");
    }

    await open(domain + "/workflows?asset=IND-E1&definition=maintenance-request");
    assert.equal(await page.locator("select[name=definition]").inputValue(), "maintenance-request");
    if (live) await page.locator("select[name=draft]").selectOption("local_ai");
    await btn("Start and advance").press("Enter");
    await page.getByText(/Proposal pending/).waitFor();
    await link("View approval record").press("Enter");
    await page.getByText("No human decision recorded.").waitFor();
    const proposalUrl = page.url();
    await login("IND-approver");
    await open(domain + "/notifications");
    await link("Approval requested").waitFor();
    await shot("notification-centre");
    await page.locator("li").filter({has: link("Approval requested")}).getByRole("button", {name: "Mark read"}).press("Enter");
    await page.getByText("0 unread in Industrial").waitFor();
    await page.goto(proposalUrl);
    await link("Review exact proposal").press("Enter");
    await btn("Approve exact proposal").press("Enter");
    await page.getByText(/Work order WO-.* created/).waitFor();
    await page.goto(proposalUrl);
    await page.getByText(/Recorded event .* chain verified/).waitFor();
    await shot("approval-record");
    await page.getByRole("link", {name: /^Open work order WO-/}).press("Enter");
    await link("Inspect object lineage").press("Enter");
    await link("Work-order approval and audit receipt").waitFor();
    await login("IND-requester");
    await open("/search?q=proposal+executed");
    await link("proposal executed").press("Enter");
    await page.getByText("Audit chain verified.").waitFor();
    assert(await page.locator("#audit-events details[open]").count());
    await shot("audit-deep-link");
    await page.setViewportSize({width: 390, height: 844});
    for (const route of ["/search?q=IND-E1", domain + "/reports?asset=IND-E1", domain + "/agents",
                         domain + "/models", domain + "/access", domain + "/notifications"]) {
      await open(route);
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), route);
    }
    await login("WK-requester");
    await open(domain + "/reports", 404);
    await open(new URL(proposalUrl).pathname, 404);
    await open("/search?q=IND-E1");
    await page.getByText("No visible objects match these filters.").waitFor();
    assert.deepEqual(errors, []);
    console.log("Phase 8 workspace journey passed on Edge", browser.version());
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
