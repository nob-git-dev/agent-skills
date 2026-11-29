#!/usr/bin/env node
// HTMLページ（hairline・anatomy などの動く図）をブラウザで開き、指定秒数だけ録画して MP4 にする。
// 実時間の録画なので、フレーム単位では正確でない。切りそろえは Remotion か FFmpeg で行う。
//
//   node record_page.mjs page.html [--query play=1] [--seconds 8] [--size 1920x1080]
//                        [--out out/page.mp4] [--wait 500]
//
// 必要: Node 18+、playwright または playwright-core、ffmpeg。
// Chrome の場所は CHROME_PATH で指定できる（playwright-core のときは必須）。
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readdirSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

function parse(argv) {
  const opts = { query: "", seconds: 8, size: "1920x1080", out: "", wait: 500 };
  const rest = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--query") opts.query = argv[++i];
    else if (a === "--seconds") opts.seconds = Number(argv[++i]);
    else if (a === "--size") opts.size = argv[++i];
    else if (a === "--out") opts.out = argv[++i];
    else if (a === "--wait") opts.wait = Number(argv[++i]);
    else if (a === "-h" || a === "--help") opts.help = true;
    else rest.push(a);
  }
  opts.page = rest[0];
  return opts;
}

async function loadChromium() {
  // スクリプトの場所ではなく、作業フォルダ → グローバルの順に探す
  const bases = [join(process.cwd(), "noop.js")];
  const g = spawnSync("npm", ["root", "-g"], { encoding: "utf8" });
  if (g.status === 0 && g.stdout.trim()) bases.push(join(g.stdout.trim(), "noop.js"));
  for (const name of ["playwright", "playwright-core"]) {
    for (const base of bases) {
      try {
        return createRequire(base)(name).chromium;
      } catch {}
    }
  }
  throw new Error("playwright / playwright-core が見つかりません。作業フォルダで npm i -D playwright-core を実行してください。");
}

const opts = parse(process.argv.slice(2));
if (opts.help || !opts.page) {
  console.log("usage: node record_page.mjs page.html [--query play=1] [--seconds 8] [--size 1920x1080] [--out out.mp4]");
  process.exit(opts.help ? 0 : 2);
}
const [width, height] = opts.size.split("x").map(Number);
if (!width || !height || !(opts.seconds > 0)) throw new Error("--size は 1920x1080 の形、--seconds は正の数");

const target = /^https?:\/\//.test(opts.page) ? new URL(opts.page) : pathToFileURL(resolve(opts.page));
if (opts.query) target.search = opts.query;
const out = resolve(opts.out || opts.page.replace(/\.html?$/i, "") + ".mp4");
mkdirSync(dirname(out), { recursive: true });

const chromium = await loadChromium();
const launch = { args: ["--no-sandbox"] };
if (process.env.CHROME_PATH) launch.executablePath = process.env.CHROME_PATH;
const videoDir = mkdtempSync(join(tmpdir(), "record-page-"));
const browser = await chromium.launch(launch);
try {
  const context = await browser.newContext({
    viewport: { width, height },
    recordVideo: { dir: videoDir, size: { width, height } },
  });
  const page = await context.newPage();
  const started = Date.now();
  await page.goto(target.href, { waitUntil: "load" });
  await page.waitForTimeout(opts.wait + opts.seconds * 1000);
  await context.close();
  const webm = readdirSync(videoDir).find((f) => f.endsWith(".webm"));
  if (!webm) throw new Error("録画ファイルが作られませんでした");
  // 読み込み待ちの分を頭から切り、30fps の H.264 にする
  const skip = ((Date.now() - started) / 1000 - opts.seconds).toFixed(2);
  const r = spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-ss", String(Math.max(0, skip)),
    "-i", join(videoDir, webm), "-t", String(opts.seconds), "-r", "30",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out], { stdio: "inherit" });
  if (r.status !== 0) throw new Error("ffmpeg の変換に失敗しました");
  if (!existsSync(out)) throw new Error("出力がありません");
  console.log(out);
} finally {
  await browser.close();
  rmSync(videoDir, { recursive: true, force: true });
}
