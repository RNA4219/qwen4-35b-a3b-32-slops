/* Mechanical packaging, smoke tests and capture of Qwen4's own source. */
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const { pathToFileURL } = require("node:url");
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const { setTimeout: delay } = require("node:timers/promises");

const root = path.resolve(__dirname, "..");
const toolRoot = path.join(os.tmpdir(), "qwen4-showcase", "tools", "node_modules");
const { chromium } = require(path.join(toolRoot, "playwright"));
const { buildSync } = require(path.join(toolRoot, "esbuild"));
const slots = JSON.parse(fs.readFileSync(path.join(__dirname, "slots.json"), "utf8"));
const jobs = Object.entries(slots).flatMap(([kind, rows]) => rows.map(row => [kind, ...row]));
const hd = process.argv.includes("--hd");
const width = hd ? 1280 : 960;
const height = hd ? 720 : 540;
const fps = 24;
const durations = { motion: 12, space: 14, demo: 12 };
const chrome = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const edge = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
const ffmpeg = process.env.SHOWCASE_FFMPEG || "ffmpeg";
const follow = process.argv.includes("--follow");
const force = process.argv.includes("--force");
const christmas = process.argv.includes("--christmas");
const only = process.argv.slice(2).filter(arg => /^\d{2}$/.test(arg));
const isolatedPolicy = [
  "default-src 'none'",
  "script-src 'unsafe-inline'",
  "style-src 'unsafe-inline'",
  "img-src 'self' blob: data: file:",
  "font-src 'self' data:",
  "media-src 'self' blob: data: file:",
  "connect-src 'none'",
  "base-uri 'none'",
  "form-action 'none'",
].join("; ");

function isCurrentReceipt(filename) {
  if (!fs.existsSync(filename)) return false;
  if (!christmas) return true;
  return JSON.parse(fs.readFileSync(filename, "utf8")).edition === "christmas";
}

function seasonalSourceReady(id) {
  return !christmas || ["-christmas-result.json", "-christmas-repair-result.json"].some(suffix =>
    fs.existsSync(path.join(__dirname, id + suffix)));
}

function packageHTML(folder) {
  const target = path.join(folder, "index.html");
  const source = path.join(folder, "source.html");
  if (!fs.existsSync(source)) return target;
  let html = fs.readFileSync(source, "utf8");
  if (/<script\b[^>]*\bsrc\s*=|<iframe\b|<object\b|<embed\b|<base\b/i.test(html)) {
    throw new Error("External scripts and embedded documents are outside the offline artifact contract");
  }
  html = html.replace(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi, (match, attrs, body) => {
    if (!/\btype\s*=\s*["']?module\b/i.test(attrs)) return match;
    const report = buildSync({
      stdin: { contents: body, sourcefile: "scene.mjs", resolveDir: folder, loader: "js" },
      bundle: true,
      write: false,
      nodePaths: [toolRoot],
      format: "iife",
      platform: "browser",
      target: "chrome122",
      minify: true,
      logLevel: "silent",
    });
    const code = report.outputFiles[0].text.replace(/<\/script/gi, "<\\/script");
    return "<script>" + code + "</script>";
  });
  const policy = '<meta http-equiv="Content-Security-Policy" content="' + isolatedPolicy + '">';
  html = html.replace(/<head(?:\s[^>]*)?>/i, mark => mark + policy);
  fs.writeFileSync(target, html, "utf8");
  return target;
}

async function captureVideo(page, folder, duration) {
  const score = await page.evaluate(() => window.__showcaseScore || []);
  const wav = path.join(folder, "score.wav");
  writeScore(wav, score, duration);
  const args = [
    "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", String(fps),
    "-vcodec", "png", "-i", "pipe:0", "-i", wav, "-c:v", "libx264", "-preset",
    "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-threads", "2", "-c:a", "aac",
    "-b:a", "128k", "-movflags", "+faststart", "-shortest", path.join(folder, "film.mp4"),
  ];
  const encoder = spawn(ffmpeg, args, { windowsHide: true, stdio: ["pipe", "ignore", "pipe"] });
  const result = once(encoder, "close");
  let encoderError = "";
  encoder.stderr.on("data", chunk => { encoderError += chunk; });
  let writeError;
  encoder.stdin.on("error", error => { writeError = error; });
  try {
    for (let frame = 0; frame < duration * fps; frame++) {
      if (writeError) throw writeError;
      await page.evaluate(time => window.__showcaseDraw(time), frame / fps);
      const png = await page.screenshot({ type: "png", scale: "css", timeout: 20000 });
      if (!encoder.stdin.write(png)) await once(encoder.stdin, "drain");
    }
  } catch (error) {
    encoder.kill();
    await result;
    throw error;
  }
  encoder.stdin.end();
  const [exitCode] = await result;
  if (exitCode) throw new Error("FFmpeg failed: " + encoderError.trim().slice(-800));
}

function writeScore(destination, cues, duration) {
  const rate = 44100;
  const count = Math.round(rate * duration);
  const signal = new Float32Array(count);
  if (Array.isArray(cues)) {
    for (const cue of cues.slice(0, 250)) {
      if (!cue || !["at", "dur", "freq", "amp"].every(field => Number.isFinite(cue[field]))) continue;
      if (cue.at < 0 || cue.at >= duration || cue.dur <= 0 || cue.freq < 20 || cue.freq > 3000) continue;
      const start = Math.round(cue.at * rate);
      const length = Math.min(count - start, Math.round(cue.dur * rate), rate * 4);
      const strength = Math.max(0, Math.min(cue.amp, .3));
      for (let i = 0; i < length; i++) {
        const phase = (2 * Math.PI * cue.freq * i) / rate;
        const oscillator = cue.type === "triangle" ? (2 / Math.PI) * Math.asin(Math.sin(phase)) : Math.sin(phase);
        const attack = Math.min(1, i / 480);
        const release = Math.min(1, (length - i) / 1800);
        signal[start + i] += oscillator * attack * release * strength;
      }
    }
  }
  const wave = Buffer.alloc(44 + 2 * count);
  wave.write("RIFF", 0); wave.writeUInt32LE(wave.length - 8, 4);
  wave.write("WAVEfmt ", 8); wave.writeUInt32LE(16, 16); wave.writeUInt16LE(1, 20);
  wave.writeUInt16LE(1, 22); wave.writeUInt32LE(rate, 24); wave.writeUInt32LE(rate * 2, 28);
  wave.writeUInt16LE(2, 32); wave.writeUInt16LE(16, 34); wave.write("data", 36);
  wave.writeUInt32LE(count * 2, 40);
  for (let i = 0; i < count; i++) {
    wave.writeInt16LE(Math.round(Math.max(-1, Math.min(1, signal[i])) * 32767), 44 + 2 * i);
  }
  fs.writeFileSync(destination, wave);
}

async function verifyAndRender(browser, job) {
  const [kind, id, slug, title] = job;
  const folder = path.join(root, id + "-" + slug);
  const working = fs.existsSync(path.join(folder, "source.html")) || fs.existsSync(path.join(folder, "index.html"));
  if (!working || !seasonalSourceReady(id)) return false;
  const readyFile = path.join(__dirname, id + "-verified.json");
  if (!force && isCurrentReceipt(readyFile)) return true;
  const target = packageHTML(folder);
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1 });
  await context.route(/^https?:\/\//, route => route.abort());
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const sourceURL = pathToFileURL(target).href;
  const duration = durations[kind];
  try {
    await page.goto(sourceURL + (duration ? "?capture=1" : ""), { waitUntil: "load", timeout: 15000 });
    await page.waitForTimeout(250);
    if (errors.length) throw new Error(errors.join("; "));
    const visual = ["motion", "demo", "app"].includes(kind) ? page.locator("body") : page.locator("canvas").first();
    await visual.waitFor({ state: "visible", timeout: 12000 });
    await page.waitForTimeout(350);
    if (errors.length) throw new Error(errors.join("; "));
    if (duration) {
      await page.waitForFunction(() => typeof window.__showcaseDraw === "function", { timeout: 5000 });
      await page.evaluate(time => window.__showcaseDraw(time), 1.5);
      const start = await page.screenshot({ type: "jpeg", quality: 86 });
      await page.evaluate(time => window.__showcaseDraw(time), Math.min(duration - 1, 7.5));
      const later = await page.screenshot({ type: "jpeg", quality: 86 });
      if (start.equals(later)) throw new Error("Film frames at different times are identical");
      fs.writeFileSync(path.join(folder, "preview.jpg"), later);
      await captureVideo(page, folder, duration);
    } else if (kind === "game") {
      const requested = page.locator("#start, #startBtn").first();
      const ctl = await requested.count() ? requested : page.getByRole("button", {
        name: /はじめる|始める|開始|スタート|発進|出発|遊ぶ|START/i,
      }).first();
      await ctl.waitFor({ state: "visible", timeout: 4000 });
      const before = await page.evaluate(() => window.__showcaseState());
      await ctl.click();
      await page.keyboard.down("ArrowRight");
      await page.waitForTimeout(1200);
      await page.keyboard.up("ArrowRight");
      const after = await page.evaluate(() => window.__showcaseState());
      if (!before || !after || before.phase === after.phase) {
        throw new Error("Clicking Start did not advance the game: " + JSON.stringify({ before, after }));
      }
      await page.screenshot({ path: path.join(folder, "preview.jpg"), quality: 86 });
    } else if (kind === "model") {
      await page.waitForFunction(() => typeof window.__showcaseGLB === "function", { timeout: 5000 });
      const base64 = await page.evaluate(async () => {
        const data = new Uint8Array(await window.__showcaseGLB());
        let binary = "";
        for (let i = 0; i < data.length; i += 16384) {
          binary += String.fromCharCode(...data.subarray(i, i + 16384));
        }
        return btoa(binary);
      });
      const binary = Buffer.from(base64, "base64");
      if (binary.length < 1000 || binary.subarray(0, 4).toString() !== "glTF") {
        throw new Error("GLB export is missing or invalid");
      }
      const jsonLen = binary.readUInt32LE(12);
      const document = JSON.parse(binary.subarray(20, 20 + jsonLen).toString("utf8"));
      if (!document.meshes?.length || !document.materials?.length) throw new Error("GLB has no meshes or materials");
      fs.writeFileSync(path.join(folder, "model.glb"), binary);
      await page.screenshot({ path: path.join(folder, "preview.jpg"), quality: 86 });
    } else if (kind === "app") {
      const state = await page.evaluate(() => window.__showcaseState());
      if (!state || state.view !== "clock" || !state.timer || !state.stopwatch) {
        throw new Error("The clock must open on the active clock view and expose its actual tools");
      }
      await page.screenshot({ path: path.join(folder, "preview.jpg"), quality: 86 });
    } else {
      await page.mouse.move(width * .43, height * .45);
      await page.mouse.down();
      await page.mouse.move(width * .58, height * .55, { steps: 10 });
      await page.mouse.up();
      await page.screenshot({ path: path.join(folder, "preview.jpg"), quality: 86 });
    }
    if (errors.length) throw new Error(errors.join("; "));
    fs.writeFileSync(readyFile, JSON.stringify({ id, title, kind, folder: path.basename(folder),
      edition: christmas ? "christmas" : undefined,
      files: ["index.html", "preview.jpg", ...(duration ? ["film.mp4"] : []),
        ...(kind === "model" ? ["model.glb"] : [])] }), "utf8");
    console.log("Verified", id, kind);
    return true;
  } finally {
    await context.close();
  }
}

async function main() {
  const browser = await chromium.launch({
    executablePath: fs.existsSync(chrome) ? chrome : edge,
    headless: true,
    args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--disable-dev-shm-usage", "--mute-audio"],
  });
  const failed = new Map();
  try {
    let idle = 0;
    do {
      let pending = 0;
      let changed = false;
      for (const job of jobs) {
        const [kind, id, slug] = job;
        if (kind === "art" && id !== "26" || only.length && !only.includes(id)) continue;
        const folder = path.join(root, id + "-" + slug);
        const file = ["source.html", "index.html"].map(name => path.join(folder, name)).find(name => fs.existsSync(name));
        const version = file && fs.statSync(file).mtimeMs;
        if (version && failed.get(id) === version) continue;
        if (!force && isCurrentReceipt(path.join(__dirname, id + "-verified.json"))) continue;
        try {
          if (await verifyAndRender(browser, job)) changed = true;
          else pending++;
        } catch (error) {
          const issue = String(error.message).slice(0, 1200);
          fs.writeFileSync(path.join(__dirname, id + "-issue.txt"), issue, "utf8");
          failed.set(id, version);
          console.log("Needs Qwen repair", id, issue);
        }
      }
      if (!follow || !pending) break;
      idle = changed ? 0 : idle + 1;
      if (idle > 30) break;
      await delay(20000);
    } while (true);
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
