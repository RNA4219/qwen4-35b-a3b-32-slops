const assert = require("node:assert/strict");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require(path.join(os.tmpdir(), "qwen4-showcase", "tools", "node_modules", "playwright"));

const start = new Date("2026-12-04T07:00:00Z");

async function test(browser, slug, exercise) {
  const page = await browser.newPage({ viewport: { width: 960, height: 540 } });
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  await page.route(/^https?:/, request => request.abort());
  await page.clock.install({ time: start });
  await page.clock.pauseAt(new Date(start.getTime() + 1000));
  await page.goto(pathToFileURL(path.resolve(__dirname, "..", slug, "index.html")).href);
  const read = () => page.evaluate(() => window.__showcaseState());
  const hold = async (keys, ms) => {
    for (const key of keys) await page.keyboard.down(key);
    await page.clock.runFor(ms);
    for (const key of keys) await page.keyboard.up(key);
    await page.clock.runFor(24);
  };
  try {
    await page.locator("#start").click();
    await page.clock.runFor(120);
    assert.equal((await read()).phase, "playing");
    await exercise(page, read, hold);
    assert.deepEqual(errors, []);
    console.log(`${slug} passed`, await read());
  } finally {
    await page.close();
  }
}

async function main() {
  const browser = await chromium.launch({
    executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe",
    args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
  });
  const selected = process.argv[2];
  try {
    if (!selected || selected === "05") await test(browser, "05-conveyor-sushi-mayor", async (page, read, hold) => {
      const dock = await read();
      await hold(["w"], 580);
      const road = await read();
      assert.ok(road.z < dock.z - 1, JSON.stringify({ dock, road }));
      await hold(["a"], 490);
      await hold(["w"], 990);
      await hold(["e"], 120);
      const booth = await read();
      assert.ok(booth.stamps.find(stamp => stamp.landmark === "booth")?.found, JSON.stringify(booth));
      const hud = await page.locator("#hud").innerText();
      assert.match(hud, /1\s*\/\s*3/);
    });
    if (!selected || selected === "07") await test(browser, "07-teacup-tug", async (page, read, hold) => {
      const start = await read();
      await hold(["w", "e"], 1100);
      const dived = await read();
      assert.ok(+dived.z < +start.z - 1, JSON.stringify(dived));
      assert.ok(+dived.y < +start.y - 1, JSON.stringify(dived));
      const depth = await page.locator("#hDepth").innerText();
      assert.match(depth, /深度:\s*[\d.]+ m/);
      await hold(["q"], 1100);
      const ascent = await read();
      assert.ok(+ascent.y > +dived.y, JSON.stringify({ dived, ascent }));
      await hold(["d"], 410);
      await hold(["w"], 1050);
      const turn = await read();
      assert.ok(+turn.x < +ascent.x - 1, JSON.stringify({ ascent, turn }));
      await hold(["Space"], 500);
      await page.screenshot({ path: path.join(os.tmpdir(), "qwen4-showcase", "07-exploration-sonar.jpg") });
    });
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
