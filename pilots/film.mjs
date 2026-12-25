// node pilots/film.mjs <pilot> stills <outdir> t1 t2 ...     look at single moments
// node pilots/film.mjs <pilot> video <out.mp4> [workers] [part/parts]     silent video, 30 fps (or one stretch of it)
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
const root = path.dirname(path.dirname(new URL(import.meta.url).pathname));
let pw; try { pw = createRequire(import.meta.url)('playwright'); } catch { pw = createRequire(path.join(root, 'engine/stage/x.js'))('playwright-core'); }
const [pilot, mode, out, ...rest] = process.argv.slice(2), FPS = 30;
const types = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.ttf': 'font/ttf' };
const srv = http.createServer((q, r) => { const f = path.join(root, path.normalize(decodeURIComponent(q.url.split('?')[0]))); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, '127.0.0.1');
await new Promise(r => srv.once('listening', r));
const exe = ['/usr/bin/google-chrome', '/usr/bin/chromium'].find(p => fs.existsSync(p));
const browser = await pw.chromium.launch({ executablePath: exe, args: ['--no-proxy-server', '--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--force-color-profile=srgb'] });
async function open() {
  const p = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('console', m => m.type() === 'error' && console.log('[page]', m.text())); p.on('pageerror', e => console.log('[pageerror]', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/pilots/stage/index.html?pilot=${pilot}`);
  await p.waitForFunction('window.ready || window.failed', null, { timeout: 240000 });
  const bad = await p.evaluate('window.failed'); if (bad) throw new Error(bad);
  return p;
}
const shot = async (p, t) => Buffer.from((await p.evaluate(t => window.shot(t), t)).split(',')[1], 'base64');
if (mode === 'stills') {
  const p = await open(); fs.mkdirSync(out, { recursive: true });
  for (const s of rest) { const t0 = Date.now(); fs.writeFileSync(path.join(out, `${pilot}_${Number(s).toFixed(2).padStart(5, '0')}.jpg`), await shot(p, Number(s))); console.log(s, Date.now() - t0, 'ms'); }
} else {
  const k = Number(rest[0] || 4), pages = await Promise.all(Array.from({ length: k }, open));
  const total = await pages[0].evaluate('window.total'), step = await pages[0].evaluate('window.step'), N = Math.round(total * FPS), t0 = Date.now();
  const [pi, pn] = (rest[1] || '0/1').split('/').map(Number), at = q => Math.min(N, Math.round(N * q / step) * step), from = at(pi / pn), n = (pi + 1 === pn ? N : at((pi + 1) / pn)) - from;
  // each worker films one stretch; frames are held for `step` frames (stop motion "on twos")
  const parts = await Promise.all(pages.map(async (p, i) => {
    const a = from + Math.round(n * i / k / step) * step, b = i + 1 === k ? from + n : from + Math.round(n * (i + 1) / k / step) * step, f = `${out}.${i}.mp4`;
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-threads', '1', '-pix_fmt', 'yuv420p', f], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let x = a; x < b; x += step) { const buf = await shot(p, x / FPS); for (let j = 0; j < Math.min(step, b - x); j++) if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); if (await new Promise(r => ff.on('close', r))) throw new Error('ffmpeg'); return f;
  }));
  const list = out + '.txt'; fs.writeFileSync(list, parts.map(p => `file '${path.resolve(p)}'`).join('\n'));
  await new Promise(r => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', out], { stdio: 'inherit' }).on('close', r));
  for (const p of [...parts, list]) fs.unlinkSync(p);
  console.log(`${pilot}: ${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
await browser.close(); srv.close();
