// Renderiza promo/video/index.html a mp4, 30 fps: 1920x1080 o, con --vertical, 1080x1920.
// Uso: node promo/video/render.mjs [salida.mp4] [--vertical] [--stills t1,t2,...]
// Necesita playwright (con Chromium) y ffmpeg en el PATH.
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
// require() también encuentra un playwright instalado de forma global.
const { chromium } = createRequire(import.meta.url)("playwright");
const args = process.argv.slice(2);
const stillsIdx = args.indexOf("--stills");
const stills = stillsIdx >= 0 ? args.splice(stillsIdx, 2)[1].split(",").map(Number) : null;
const vIdx = args.indexOf("--vertical");
const vertical = vIdx >= 0;
if (vertical) args.splice(vIdx, 1);
const out = path.resolve(args[0] || path.join(here, vertical ? "pomy-temas-vertical.mp4" : "pomy-temas.mp4"));
const size = vertical ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 };

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: size, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(path.join(here, "index.html")).href + (vertical ? "?capture&vertical" : "?capture"));
await page.evaluate(() => window.POMY.ready);
const { FPS, DURATION } = await page.evaluate(() => ({ FPS: window.POMY.FPS, DURATION: window.POMY.DURATION }));

const shot = async (t) => {
  await page.evaluate((t) => window.POMY.render(t), t);
  return page.screenshot({ type: "png" });
};

if (stills) {
  const fs = await import("node:fs/promises");
  for (const t of stills) {
    const file = out.replace(/\.mp4$/, "") + `-${t.toFixed(2)}.png`;
    await fs.writeFile(file, await shot(t));
    console.log(file);
  }
} else {
  const ff = spawn("ffmpeg", [
    "-y", "-loglevel", "error",
    "-f", "image2pipe", "-framerate", String(FPS), "-i", "-",
    "-c:v", "libx264", "-preset", "slow", "-crf", "16",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart", out,
  ], { stdio: ["pipe", "inherit", "inherit"] });
  const total = FPS * DURATION;
  for (let f = 0; f < total; f++) {
    const png = await shot(f / FPS);
    if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once("drain", r));
    if (f % 90 === 0) console.log(`cuadro ${f}/${total}`);
  }
  ff.stdin.end();
  await new Promise((r, j) => ff.on("close", (c) => (c === 0 ? r() : j(new Error("ffmpeg " + c)))));
  console.log(out);
}
await browser.close();
