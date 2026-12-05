const assert = require("node:assert/strict");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require(path.join(os.tmpdir(), "qwen4-showcase", "tools", "node_modules", "playwright"));

async function main() {
  const browser = await chromium.launch({
    executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe",
    args: ["--disable-background-timer-throttling"],
  });
  try {
    const page = await browser.newPage({ viewport: { width: 1040, height: 760 }, timezoneId: "Asia/Tokyo" });
    const errors = [];
    const external = [];
    page.on("pageerror", error => errors.push(error.message));
    await page.route(/^https?:/, request => {
      external.push(request.request().url());
      return request.abort();
    });
    await page.clock.install({ time: new Date("2026-12-04T03:34:56.000Z") });
    const filename = path.resolve(__dirname, "../32-desk-clock/index.html");
    await page.goto(pathToFileURL(filename).href);
    const state = () => page.evaluate(() => window.__showcaseState());
    const current = await state();
    assert.equal(current.view, "clock");
    const body = await page.locator("body").innerText();
    assert.match(body, /12\s*[:：]\s*34/);
    assert.match(body, /2026/);
    assert.match(body, /12\s*月\s*4\s*日|12\s*[/.\-]\s*0?4/);
    const dial = () => page.evaluate(() => ["hour", "minute", "second"].map(name => {
      const hand = document.getElementById(`hand-${name}`);
      const origin = new DOMPoint(140, 140).matrixTransform(hand.getCTM());
      const center = new DOMPoint(140, 140).matrixTransform(hand.ownerSVGElement.getCTM());
      return { offset: Math.hypot(origin.x - center.x, origin.y - center.y), angle: hand.getAttribute("transform") };
    }));
    const hands = await dial();
    assert.ok(hands.every(hand => hand.offset < 0.5), JSON.stringify(hands));
    await page.clock.runFor(250);
    assert.notEqual((await dial())[2].angle, hands[2].angle);

    await page.locator("#timer-tab").click();
    const minutes = page.locator("#timer-minutes");
    const seconds = page.locator("#timer-seconds");
    const timerToggle = page.locator("#timer-toggle");
    await minutes.fill("0");
    await seconds.fill("2");
    await timerToggle.click();
    await page.clock.runFor(650);
    const active = (await state()).timer;
    assert.equal(active.running, true);
    assert.ok(active.remainingMs > 500 && active.remainingMs < 1600, JSON.stringify(active));
    await timerToggle.click();
    const pausedTimer = (await state()).timer;
    assert.equal(pausedTimer.running, false);
    await page.clock.fastForward(2100);
    assert.equal((await state()).timer.remainingMs, pausedTimer.remainingMs);
    await timerToggle.click();
    await page.clock.fastForward(4000);
    assert.deepEqual((await state()).timer, { running: false, remainingMs: 0 });
    await page.locator("#timer-reset").click();
    assert.equal((await state()).timer.running, false);

    await page.locator("#stopwatch-tab").click();
    const stopwatchToggle = page.locator("#stopwatch-toggle");
    await stopwatchToggle.click();
    await page.clock.runFor(1100);
    await page.locator("#stopwatch-lap").click();
    assert.equal(await page.locator("#laps-list li").count(), 1);
    await stopwatchToggle.click();
    const pausedStopwatch = (await state()).stopwatch;
    assert.equal(pausedStopwatch.running, false);
    assert.ok(pausedStopwatch.elapsedMs >= 1000, JSON.stringify(pausedStopwatch));
    await page.clock.fastForward(3400);
    assert.equal((await state()).stopwatch.elapsedMs, pausedStopwatch.elapsedMs);
    await stopwatchToggle.click();
    await page.clock.runFor(550);
    await stopwatchToggle.click();
    assert.ok((await state()).stopwatch.elapsedMs >= pausedStopwatch.elapsedMs + 500);
    await page.locator("#stopwatch-reset").click();
    assert.deepEqual((await state()).stopwatch, { running: false, elapsedMs: 0 });
    assert.equal(await page.locator("#laps-list li").count(), 0);
    await page.locator("#clock-tab").click();
    assert.equal((await state()).view, "clock");

    await page.setViewportSize({ width: 390, height: 844 });
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    await page.locator("#timer-tab").focus();
    await page.keyboard.press("Enter");
    assert.equal((await state()).view, "timer");
    assert.deepEqual(errors, []);
    assert.deepEqual(external, []);
    console.log("Clock displays Japanese local time and date. Timer expiration, pause/resume, reset, stopwatch pause/resume/reset, mobile width, keyboard, and offline operation passed.");
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
