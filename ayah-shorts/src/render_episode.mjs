// Render an episode on the template compositor.
//   node src/render_episode.mjs nahl-16-90                  -> out/<id>_2160x3474.mp4 (+ 1080-wide copy)
//   node src/render_episode.mjs nahl-16-90 --stills 3,20    -> out/stills/<id>_<t>.png
//   --scale 1   renders at the design's own 1080x1737 instead of 2x
import { createRequire } from 'module';
import { spawn, spawnSync } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const id = process.argv[2];
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const scale = Number(arg('--scale', '2'));
const stills = arg('--stills', null);

const ep = JSON.parse(fs.readFileSync(path.join(ROOT, 'timing', `${id}.json`), 'utf8'));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1737 }, deviceScaleFactor: scale });
page.on('pageerror', (e) => console.error('PAGE ERROR', e.message));
await page.addInitScript((e) => { window.EP = e; }, ep);
await page.goto('file://' + path.join(ROOT, 'src', 'template.html'));
await page.waitForFunction('window.READY === true', null, { timeout: 60000 });
const frame = await page.$('#frame');

if (stills) {
  fs.mkdirSync(path.join(ROOT, 'out', 'stills'), { recursive: true });
  for (const t of stills.split(',').map(Number)) {
    await page.evaluate((t) => window.render(t), t);
    await frame.screenshot({ path: path.join(ROOT, 'out', 'stills', `${id}_${t.toFixed(2)}.png`) });
  }
  console.log('stills', stills);
} else {
  const W = 1080 * scale, H = 1737 * scale;
  const out = path.join(ROOT, 'out', `${id}_${W}x${H}.mp4`);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(ep.fps), '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(ROOT, 'timing', `${id}.wav`),
    '-vf', `crop=${W}:${H - (H % 2)}:0:0`,
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '5.2',
    '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '256k', '-shortest', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = 0; f < ep.frames; f++) {
    await page.evaluate((t) => window.render(t), f / ep.fps);
    const buf = await frame.screenshot({ type: 'jpeg', quality: 96 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(id, `frame ${f}/${ep.frames}`, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  console.log('wrote', out);
  if (scale === 2) {
    const small = path.join(ROOT, 'out', `${id}_1080x1736.mp4`);
    spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', out, '-vf', 'scale=1080:1736:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow',
      '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'copy', small], { stdio: 'inherit' });
    console.log('wrote', small);
  }
}
await browser.close();
