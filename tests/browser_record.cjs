const assert = require("node:assert/strict");
const path = require("node:path");

const [driver, executablePath, base, directory] = process.argv.slice(2);
const {chromium} = require(driver);
const name = process.env.SOVEREIGN_RECORDING;
const technical = name === "technical";
const domain = "/domains/industrial";

async function record() {
  const browser = await chromium.launch({executablePath, headless: true});
  const viewport = {width: 1440, height: 900};
  const context = await browser.newContext({viewport, recordVideo: {dir: directory, size: viewport}});
  try {
    await context.route("**/*", route => {
      if (new URL(route.request().url()).origin === base) return route.continue();
      return route.abort();
    });
    const page = await context.newPage();
    const video = page.video();
    page.setDefaultTimeout(20000);
    const open = async route => {
      assert.equal((await page.goto(base + route)).status(), 200, route);
      await page.evaluate(() => document.fonts.ready.then(() => true));
    };
    const link = title => page.getByRole("link", {name: title, exact: true});
    const button = title => page.getByRole("button", {name: title, exact: true});
    // The viewing pauses are part of the presentation. All predicates are real UI states.
    const hold = (short, long = short) => page.waitForTimeout((technical ? long : short) * 1000);
    const review = async (heading, short, long) => {
      await page.getByRole("heading", {name: heading, exact: true}).waitFor();
      await hold(short, long);
    };
    const signIn = async account => {
      await page.getByLabel("Account").fill(account);
      await page.getByLabel("Password").fill(process.env.SOVEREIGN_FIXTURE_PASSWORD);
      await button("Sign in").click();
      await page.waitForURL(base + domain + "/dashboard");
    };

    await open("/login");
    await hold(2, 7);
    await signIn("IND-requester");
    await hold(4, 15);
    await page.getByRole("navigation", {name: "Primary"}).getByRole("link", {name: "Data explorer", exact: true}).click();
    await link("Carton label printer P-04").waitFor();
    await hold(3, 13);
    await link("Carton label printer P-04").click();
    await review("Knowledge graph", 7, 18);
    if (technical) {
      await link("Inspect object lineage").click();
      await review("Source provenance", 0, 14);
      await page.goBack();
    }
    await link("Ask the local assistant").click();
    await page.getByLabel("Question").fill("When is the registration check due?");
    await hold(2, 8);
    await button("Ask about this object").click();
    await page.getByText("Verified source quotations").waitFor();
    await page.locator("#assistant-citations").scrollIntoViewIfNeeded();
    await hold(8, 21);
    await page.locator("#assistant-citations a").first().click();
    await page.getByText(/IND-S1 · revision 1/).waitFor();
    await hold(3, 14);
    await link("View linked equipment").click();
    await link("Run an operational workflow").click();
    await page.locator("select[name=definition]").selectOption("maintenance-request");
    await page.locator("select[name=draft]").selectOption("local_ai");
    await hold(3, 13);
    await button("Start and advance").click();
    const approval = link("View approval record");
    await approval.waitFor();
    await approval.scrollIntoViewIfNeeded();
    await hold(5, 14);
    await approval.click();
    const proposal = new URL(page.url()).pathname;
    await page.getByText("No human decision recorded.").waitFor();
    await hold(3, 11);

    await open("/");
    await page.locator(".profile-menu > summary").click();
    await button("Sign out").click();
    await page.waitForURL(base + "/login");
    await signIn("IND-approver");
    await open(domain + "/notifications");
    await link("Approval requested").waitFor();
    assert.equal(new URL(await link("Approval requested").getAttribute("href"), base).pathname, proposal);
    await hold(3, 13);
    await link("Approval requested").click();
    await link("Review exact proposal").click();
    const decide = button("Approve exact proposal");
    await decide.waitFor();
    await decide.scrollIntoViewIfNeeded();
    await hold(4, 12);
    await decide.click();
    await page.getByText(/Work order WO-.* created/).waitFor();
    await open(proposal);
    await page.getByText(/Recorded event .* chain verified/).waitFor();
    await hold(5, 12);
    await page.getByRole("link", {name: /^Open work order WO-/}).click();
    await link("Inspect object lineage").click();
    await link("Work-order approval and audit receipt").waitFor();
    await hold(3, 11);

    await open("/");
    await page.locator(".profile-menu > summary").click();
    await button("Sign out").click();
    await page.waitForURL(base + "/login");
    await signIn("IND-requester");
    await open("/search?q=proposal+executed");
    await link("proposal executed").click();
    await page.getByText("Audit chain verified.").waitFor();
    await page.locator("#audit-events details[open]").scrollIntoViewIfNeeded();
    await hold(7, 18);
    await context.close();
    await video.saveAs(path.join(directory, name + ".webm"));
    await video.delete();
    console.log("Recorded " + name + " using Edge " + browser.version() + ".");
  } finally {
    await browser.close();
  }
}

record().catch(error => { console.error(error); process.exitCode = 1; });
