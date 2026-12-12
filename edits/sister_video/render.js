#!/usr/bin/env node
// Render the sister's video edit: template.html + edit.json + frames/ -> out/<name>.mp4 (audio from audio/mix.wav)
// usage: node render.js [--still 1,12.5] [--workers 4] [--name sister_edit]
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const D = __dirname, args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const STILL = opt('--still', ''), W = +opt('--workers', 4), NAME = opt('--name', 'sister_edit');
const E = JSON.parse(fs.readFileSync(`${D}/edit.json`, 'utf8'));

async function newPage(b) {
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await pg.goto('file://' + path.join(D, 'template.html'));
  await pg.evaluate(e => init(e, ''), E);
  await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(300);
  return pg;
}
(async () => {
  const b = await chromium.launch({ args: ['--font-render-hinting=none', '--allow-file-access-from-files'] });
  if (STILL) {
    fs.mkdirSync(`${D}/stills`, { recursive: true }); const pg = await newPage(b);
    for (const s of STILL.split(',')) { await pg.evaluate(t => renderAt(t), +s); await pg.screenshot({ path: `${D}/stills/t${(+s).toFixed(2).padStart(6, '0')}.png` }); }
    await b.close(); return;
  }
  fs.mkdirSync(`${D}/out`, { recursive: true });
  const N = Math.round(E.duration * E.fps), per = Math.ceil(N / W), parts = [];
  await Promise.all([...Array(W).keys()].map(async k => {
    const f0 = k * per, f1 = Math.min(N, (k + 1) * per), out = `${D}/out/part${k}.mp4`; parts[k] = out;
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(E.fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise(r => ff.on('close', r)); const pg = await newPage(b);
    for (let f = f0; f < f1; f++) {
      await pg.evaluate(t => renderAt(t), f / E.fps);
      const buf = await pg.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((f - f0) % 150 === 0) console.log(`worker ${k}: ${f}/${f1}`);
    }
    ff.stdin.end(); await done;
  }));
  await b.close();
  fs.writeFileSync(`${D}/out/parts.txt`, parts.map(p => `file '${p}'`).join('\n'));
  const silent = `${D}/out/${NAME}_silent.mp4`, fin = `${D}/out/${NAME}.mp4`;
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${D}/out/parts.txt`, '-c', 'copy', silent]);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', silent, '-i', `${D}/audio/mix.wav`, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
    '-shortest', '-movflags', '+faststart', fin]);
  parts.forEach(p => fs.unlinkSync(p)); fs.unlinkSync(`${D}/out/parts.txt`);
  console.log('done:', fin);
})();
