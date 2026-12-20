// Kullanım: node scripts/stills.mjs <outDir> <comp> <frame,frame,...>
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const [outDir, compId, framesArg] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browserExecutable = process.env.REMOTION_BROWSER ?? "/opt/pw-browsers/chromium_headless_shell";
const chromiumOptions = { gl: "swangle" };
const composition = await selectComposition({ serveUrl, id: compId, browserExecutable, chromiumOptions });
for (const f of framesArg.split(",").map(Number)) {
  const output = path.join(outDir, `${compId}_${String(f).padStart(4, "0")}.png`);
  await renderStill({ composition, serveUrl, frame: f, output, browserExecutable, chromiumOptions, scale: 0.5 });
  console.log(output);
}
