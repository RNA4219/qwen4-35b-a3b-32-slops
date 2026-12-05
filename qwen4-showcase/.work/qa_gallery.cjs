const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { gunzipSync } = require("node:zlib");
const { chromium } = require(path.join(os.tmpdir(), "qwen4-showcase", "tools", "node_modules", "playwright"));

const root = path.resolve(__dirname, "..");
const output = path.join(root, "index.html");
const count = Number(process.argv[2] || 33);

function verifyPayload() {
  const html = fs.readFileSync(output, "utf8");
  const tag = html.match(/<script\b(?=[^>]*\bid=["']asset-data["'])[^>]*>/i);
  assert.ok(tag, "埋め込みデータ要素が見つかりません");
  const start = tag.index + tag[0].length;
  const end = html.indexOf("</script>", start);
  assert.ok(end > start);
  const types = new Map();
  for (const [relative, asset] of Object.entries(JSON.parse(html.slice(start, end)))) {
    const filename = path.resolve(root, relative);
    assert.ok(filename.startsWith(root + path.sep));
    assert.ok(["raw", "gzip"].includes(asset.encoding), relative);
    const stored = Buffer.from(asset.data, "base64");
    const decoded = asset.encoding === "gzip" ? gunzipSync(stored) : stored;
    assert.ok(decoded.equals(fs.readFileSync(filename)), relative);
    const extension = path.extname(filename);
    types.set(extension, (types.get(extension) || 0) + 1);
  }
  assert.deepEqual(Object.fromEntries(types), { ".jpg": 29, ".html": 28, ".mp4": 14, ".glb": 6, ".png": 4 });
  console.log(`81点の埋め込みデータが元ファイルと一致しました。HTMLは ${Math.round(Buffer.byteLength(html) / 1e6)} MB です。`);
}

async function verifyViewer() {
  const testDirectory = fs.mkdtempSync(path.join(os.tmpdir(), "showcase-single-file-"));
  const testFile = path.join(testDirectory, "単体版.html");
  fs.copyFileSync(output, testFile);
  let browser;
  try {
    browser = await chromium.launch({
      executablePath: "C:/Program Files/Google/Chrome/Application/chrome.exe",
      args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
    });
    const page = await browser.newPage({ viewport: { width: 1200, height: 800 }, acceptDownloads: true });
    const network = [];
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    await page.route(/^https?:/, route => {
      network.push(route.request().url());
      return route.abort();
    });
    await page.goto(pathToFileURL(testFile).href, { waitUntil: "domcontentloaded" });
    assert.deepEqual(fs.readdirSync(testDirectory), ["単体版.html"]);
    assert.equal(await page.locator("#grid .card").count(), count);
    await page.waitForFunction(() => {
      const image = document.querySelector("#grid .card img");
      return image?.complete && image.naturalWidth > 0;
    });

    const card = id => page.locator(`#grid [data-work-id="${id}"]`);
    const dialog = page.locator("#work-viewer");
    const frame = () => dialog.frameLocator("iframe");
    const close = async () => {
      await page.locator("#viewer-close").click();
      await dialog.waitFor({ state: "hidden" });
      assert.equal(await dialog.locator("iframe,video").count(), 0);
    };

    await page.getByRole("button", { name: /実用アプリ/ }).click();
    assert.equal(await page.locator("#grid .card").count(), 1);
    await card("32").getByText("開く", { exact: true }).click();
    await frame().locator("#clock-tab").waitFor();
    await frame().locator("#stopwatch-tab").click();
    assert.equal(await frame().locator("#stopwatch-toggle").isVisible(), true);
    await close();
    assert.equal(await card("32").getByText("開く", { exact: true }).evaluate(item => item === document.activeElement), true);

    await page.getByRole("button", { name: /すべて/ }).click();
    await page.locator("#search").fill("潮止まりの回転寿司街");
    await card("05").getByText("開く", { exact: true }).click();
    await frame().locator("#start").click();
    await frame().getByText(/印.*0.*3/).first().waitFor({ state: "visible" });
    await close();

    await page.locator("#search").fill("");
    await card("15").getByText("MP4", { exact: true }).click();
    const video = dialog.locator("video");
    await video.waitFor();
    await page.waitForFunction(() => document.querySelector("#viewer-body video")?.readyState >= 2);
    assert.deepEqual(await video.evaluate(element => [element.videoWidth, element.videoHeight, Math.round(element.duration)]), [1280, 720, 14]);
    await video.evaluate(element => element.play());
    await page.waitForFunction(() => document.querySelector("#viewer-body video")?.currentTime > 0.2);
    await close();

    await card("33").getByText("MP4", { exact: true }).click();
    const animeVideo = dialog.locator("video");
    await animeVideo.waitFor();
    await page.waitForFunction(() => document.querySelector("#viewer-body video")?.readyState >= 2);
    assert.deepEqual(await animeVideo.evaluate(element => [element.videoWidth, element.videoHeight, Math.round(element.duration)]), [768, 432, 184]);
    await animeVideo.evaluate(element => element.play());
    await page.waitForFunction(() => document.querySelector("#viewer-body video")?.currentTime > 0.2);
    await close();

    await card("23").getByText("PNG", { exact: true }).click();
    const art = dialog.locator("#viewer-body img");
    await art.waitFor();
    await page.waitForFunction(() => document.querySelector("#viewer-body img")?.naturalWidth > 0);
    assert.deepEqual(await art.evaluate(element => [element.naturalWidth, element.naturalHeight]), [1024, 768]);
    await close();

    await page.locator("#search").fill("チェイテピラミッド姫路城");
    await card("31").getByText("GLB", { exact: true }).click();
    await frame().locator("canvas").waitFor({ state: "visible" });
    const download = page.waitForEvent("download");
    await page.locator("#viewer-save").click();
    const file = await download;
    assert.match(file.suggestedFilename(), /\.glb$/i);
    assert.ok(fs.readFileSync(await file.path()).equals(fs.readFileSync(path.join(root, "31-cachtice-pyramid-himeji", "model.glb"))));
    await close();

    await page.locator("#search").fill("");
    await page.evaluate(() => {
      const modal = document.getElementById("work-viewer");
      document.querySelector('[data-work-id="31"] .links button:last-child').click();
      modal.close();
    });
    await page.waitForFunction(() => {
      const viewer = document.getElementById("work-viewer");
      return !viewer.open && document.getElementById("viewer-body").childElementCount === 0;
    });
    await card("32").locator(".thumb-wrap").press("Enter");
    await frame().locator("#clock-tab").waitFor();
    await close();
    assert.equal(page.context().pages().length, 1);
    assert.deepEqual(errors, []);
    assert.deepEqual(network, []);
    console.log("別フォルダへ移したHTMLだけで、一覧、検索、時計、ゲーム、動画再生、画像表示、GLB保存を確認しました。");
  } finally {
    if (browser) await browser.close();
    fs.unlinkSync(testFile);
    fs.rmdirSync(testDirectory);
  }
}

verifyPayload();
verifyViewer().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
