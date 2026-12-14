// Render a variant to MP4 (or a few stills) by driving compose.html in Chromium.
//   node src/render.mjs B                 -> out/B.mp4
//   node src/render.mjs B --stills 1,8,14 -> out/stills/B_1.00.png ...
import { createRequire } from 'module';
import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const key = process.argv[2];
const stillsArg = process.argv.indexOf('--stills');
const stills = stillsArg > 0 ? process.argv[stillsArg + 1].split(',').map(Number) : null;
const names = { A: 'A_recitation-meaning_no-narrator', B: 'B_recitation-narrator-meaning', C: 'C_recitation-narrator-tafsir' };

const timing = JSON.parse(fs.readFileSync(path.join(ROOT, 'timing', `${key}.json`), 'utf8'));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
page.on('pageerror', (e) => console.error('PAGE ERROR', e.message));
page.on('console', (m) => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
await page.addInitScript((t) => { window.TIMING = t; }, timing);
await page.goto('file://' + path.join(ROOT, 'src', 'compose.html'));
await page.waitForFunction('window.READY === true', null, { timeout: 60000 });
const frame = await page.$('#frame');

if (stills) {
  fs.mkdirSync(path.join(ROOT, 'out', 'stills'), { recursive: true });
  for (const t of stills) {
    await page.evaluate((t) => window.render(t), t);
    await frame.screenshot({ path: path.join(ROOT, 'out', 'stills', `${key}_${t.toFixed(2)}.png`) });
  }
  console.log('stills', stills.join(' '));
} else {
  const out = path.join(ROOT, 'out', `${names[key]}.mp4`);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(timing.fps), '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(ROOT, 'timing', `${key}.wav`),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = 0; f < timing.frames; f++) {
    await page.evaluate((t) => window.render(t), f / timing.fps);
    const buf = await frame.screenshot({ type: 'jpeg', quality: 94 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(key, `frame ${f}/${timing.frames}`, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  console.log('wrote', out);
}
await browser.close();
