const assert = require("node:assert/strict");

const backgrounds = ["--background", "--sidebar", "--surface", "--surface-elevated", "--selection"];
const foregrounds = ["--text-primary", "--text-secondary", "--accent-hover", "--success", "--warning", "--danger", "--information"];

function luminance(hex) {
  const values = hex.slice(1).match(/../g).map(pair => parseInt(pair, 16) / 255);
  const linear = values.map(value => value <= .04045 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4);
  return .2126 * linear[0] + .7152 * linear[1] + .0722 * linear[2];
}

function contrast(a, b) {
  const [light, dark] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (light + .05) / (dark + .05);
}

async function assertTheme(page, theme) {
  const expectedScheme = theme === "dark" ? "dark" : "light";
  const root = page.locator("html");
  const toggle = page.getByRole("switch", {name: "Dark theme"});
  assert.equal(await root.getAttribute("data-theme"), theme);
  assert.equal(await root.evaluate(element => getComputedStyle(element).colorScheme), expectedScheme);
  assert.equal(await toggle.getAttribute("aria-checked"), String(theme === "dark"));
  const style = await toggle.evaluate(button => getComputedStyle(button, "::before").transform);
  if (theme === "light") await page.waitForFunction(() => getComputedStyle(document.querySelector(".theme-switch"), "::before").transform === "none");
  else if (style === "none") await page.waitForFunction(() => getComputedStyle(document.querySelector(".theme-switch"), "::before").transform !== "none");
}

async function observeFirstPaint(page) {
  await page.addInitScript(() => {
    const observer = new PerformanceObserver(list => {
      if (!list.getEntries().some(entry => entry.name === "first-paint")) return;
      const root = document.documentElement;
      window.firstPaintTheme = [root.dataset.theme, getComputedStyle(root).colorScheme];
      observer.disconnect();
    });
    observer.observe({type: "paint", buffered: true});
  });
}

async function assertFirstPaint(page, theme) {
  await page.waitForFunction(() => window.firstPaintTheme);
  assert.deepEqual(await page.evaluate(() => window.firstPaintTheme), [theme, theme]);
}

async function verifyThemes(page, theme) {
  const toggle = page.getByRole("switch", {name: "Dark theme"});
  const action = page.locator(".button-premium").first();
  await assertTheme(page, "light");
  await assertFirstPaint(page, "light");
  await toggle.press("Space");
  assert(await toggle.evaluate(button => button.matches(":focus-visible") &&
    getComputedStyle(button).outlineStyle === "solid"), "Keyboard focus is visible");
  await assertTheme(page, "dark");
  await page.reload();
  await assertTheme(page, "dark");
  await assertFirstPaint(page, "dark");
  if (theme === "light") {
    await toggle.press("Enter");
    await assertTheme(page, "light");
    await page.reload();
    await assertFirstPaint(page, "light");
  }

  const pairs = foregrounds.flatMap(fg => backgrounds.map(bg => [fg, bg]));
  pairs.push(["--switch-active", "--switch-mark"], ["--focus", "--sidebar"]);
  const values = await page.evaluate(names => {
    const css = getComputedStyle(document.documentElement);
    return Object.fromEntries(names.map(name => [name, css.getPropertyValue(name).trim()]));
  }, [...new Set(pairs.flat())]);
  for (const [fg, bg] of pairs) {
    assert(contrast(values[fg], values[bg]) >= 4.5, `${theme} ${fg} vs ${bg}`);
  }

  const illumination = () => action.evaluate(button => {
    const css = getComputedStyle(button, "::after");
    return {
      animation: css.animationName,
      duration: css.animationDuration,
      transform: css.transform,
      height: parseFloat(css.height) / button.offsetHeight,
      bottom: css.bottom
    };
  });
  const surface = () => action.evaluate(button => {
    const css = getComputedStyle(button);
    const rim = getComputedStyle(button, "::before");
    return [css.backgroundColor, css.backgroundImage, css.boxShadow, css.borderColor,
      css.borderRadius, rim.borderTopWidth, css.overflow, css.color];
  });
  const {animation, duration, transform, height, bottom} = await illumination();
  assert.deepEqual([animation, duration], ["button-light", "5s"]);
  assert(height >= .1 && height <= .2, "Illumination is confined to the bottom 10–20%");
  assert.equal(bottom, "1px");
  const resting = await surface();
  assert.deepEqual(resting.slice(0, 3), ["rgba(0, 0, 0, 0)", "none", "none"]);
  assert.deepEqual(resting.slice(4, 7), ["999px", "1px", "hidden"]);
  await page.waitForFunction(previous => getComputedStyle(document.querySelector(".button-premium"), "::after").transform !== previous, transform);
  await action.hover();
  await page.waitForFunction(() => getComputedStyle(document.querySelector(".button-premium"), "::after").opacity === "0.94");
  assert.deepEqual(await surface(), resting, "Hover changes only the lower illumination");
  await page.mouse.down();
  await page.waitForFunction(() => getComputedStyle(document.querySelector(".button-premium")).scale === "0.985");
  await page.mouse.move(1, 1);
  await page.mouse.up();
  await page.emulateMedia({reducedMotion: "reduce"});
  assert.equal((await illumination()).animation, "none");
  assert(await toggle.evaluate(button => parseFloat(getComputedStyle(button, "::before").transitionDuration) <= .001));
  assert.equal(await action.evaluate(button => getComputedStyle(button).scale), "none");
  await page.mouse.move(1, 1);
  await page.emulateMedia({reducedMotion: "no-preference"});
}

module.exports = {assertTheme, assertFirstPaint, observeFirstPaint, verifyThemes};
