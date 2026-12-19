#!/usr/bin/env node
// Render reel.html (renderAt(t)) to MP4 at 60 fps, then mux audio/mix.wav.
// usage: node render.js [--still 0.5,2.3] [--workers 4]
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const STILL = opt('--still', ''), WK = +opt('--workers', 4), FPS = 60, DUR = 15;
const D = __dirname, OUT = path.join(D, 'out');

async function newPage(b) {
  const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await pg.goto('file://' + path.join(D, 'reel.html'));
  await pg.evaluate(() => document.fonts.load('100px M'));
  await pg.evaluate(() => document.fonts.ready);
  await pg.evaluate(() => renderAt(6)); // warm up (particle targets need the font)
  return pg;
}
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--font-render-hinting=none'] });
  if (STILL) {
    const pg = await newPage(b);
    for (const s of STILL.split(',')) { await pg.evaluate(t => renderAt(t), +s);
      await pg.screenshot({ path: `${OUT}/still_${(+s).toFixed(2).padStart(5, '0')}.png` }); }
    await b.close(); return;
  }
  const N = DUR * FPS, per = Math.ceil(N / WK), parts = [];
  await Promise.all([...Array(WK).keys()].map(async k => {
    const f0 = k * per, f1 = Math.min(N, (k + 1) * per), out = `${OUT}/part${k}.mp4`; parts[k] = out;
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise(r => ff.on('close', r));
    const pg = await newPage(b);
    for (let f = f0; f < f1; f++) {
      await pg.evaluate(t => renderAt(t), f / FPS);
      const buf = await pg.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((f - f0) % 120 === 0) console.log(`worker ${k}: ${f}/${f1}`);
    }
    ff.stdin.end(); await done;
  }));
  await b.close();
  fs.writeFileSync(`${OUT}/parts.txt`, parts.map(p => `file '${p}'`).join('\n'));
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${OUT}/parts.txt`, '-c', 'copy', `${OUT}/reel_silent.mp4`]);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', `${OUT}/reel_silent.mp4`, '-i', `${D}/audio/mix.wav`, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
    '-shortest', '-movflags', '+faststart', `${OUT}/showreel.mp4`]);
  parts.forEach(p => fs.unlinkSync(p)); fs.unlinkSync(`${OUT}/parts.txt`);
  console.log('done', `${OUT}/showreel.mp4`);
})();
