// The Living Canvas machine. A list of camera shots over real paintings becomes a film that paints itself, stroke by stroke.
// A story file (see blossom.js) brings the pictures, the shots and its own moments; everything that makes the look lives here.
import { W, H, clamp, lerp, ease, seg, hash, noise1, canvas, grain, vignette, captions, mark, centered } from './lib.js';
import { strokes, dab, brush, varnish } from './livingcanvas.js';

export const PAINT = .95;                                // seconds a picture takes to paint itself
export const FY = 800;                                   // where the eye rests on the screen

// pic: {name: image or canvas}. shots: [{p, a, A, B, ...own options}], A and B = camera from and to: centre x, centre y, width, turn (fractions of the picture, radians)
// over(g, s, c, t, al): a story's own drawing on top of a shot, inside the paint. after(g, t): on top of everything painted.
export function canvasFilm({ S, out, pic, shots, dark = '#15100a', hook, finale, over, after, tool: ownTool, cut }) {
  const L = S.lines.map(l => l.start), E = S.lines.map(l => l.end), endcard = E.at(-1) + .55;
  shots.forEach((s, i) => { s.i = i; s.b = shots[i + 1]?.a ?? S.total; });
  const cam = (s, t) => { const k = ease(seg(t, s.a - .3, s.b + .5)) * .7 + seg(t, s.a, s.b) * .3, r = s.rock?.(t) || [0, 0, 0, 0]; return [0, 1, 2, 3].map(j => lerp(s.A[j] || 0, s.B[j] || 0, k) + r[j]); };
  const size = im => [im.naturalWidth || im.width, im.naturalHeight || im.height];

  // the part of the painting the camera crosses, rebuilt in brushstrokes
  const kept = new Map();
  function build(s) {
    if (kept.has(s.i)) return kept.get(s.i);
    if (kept.size > 3) kept.delete(kept.keys().next().value);
    const im = pic[s.p], [iw, ih] = size(im), wmin = Math.min(s.A[2], s.B[2]), K = W / wmin;             // canvas px for one picture width
    let x0 = 9, y0 = 9, x1 = -9, y1 = -9;
    for (const c of [s.A, s.B]) { const r = Math.abs(c[3] || 0), up = FY + 50, dn = H - FY + 50, hw = (W * .54 * Math.cos(r) + dn * Math.sin(r)) / W * c[2], u = (up * Math.cos(r) + W * .5 * Math.sin(r)) / W * c[2] * iw / ih, d = (dn * Math.cos(r) + W * .5 * Math.sin(r)) / W * c[2] * iw / ih;
      x0 = Math.min(x0, c[0] - hw); x1 = Math.max(x1, c[0] + hw); y0 = Math.min(y0, c[1] - u); y1 = Math.max(y1, c[1] + d); }
    const k = Math.min(K, 2300 / ((y1 - y0) * ih / iw), 1900 / (x1 - x0)), cw = Math.round((x1 - x0) * k), ch = Math.round((y1 - y0) * k * ih / iw), [c, g] = canvas(cw, ch), ph = k * ih / iw, px = -x0 * k, py = -y0 * ph;
    g.fillStyle = dark; g.fillRect(0, 0, cw, ch); g.imageSmoothingQuality = 'high'; if (s.tone) g.filter = s.tone; g.drawImage(im, px, py, k, ph); g.filter = 'none';
    // where the painting ends its colours run on, darkening
    const top = Math.max(0, Math.round(py)), bot = Math.min(ch, Math.round(py + ph)), lf = Math.max(0, Math.round(px)), rt = Math.min(cw, Math.round(px + k));
    const run = (n, axis, at) => { if (n <= 0) return; const [cc, cg] = canvas(cw, ch); cg.drawImage(c, 0, 0); g.save(); g.filter = 'blur(12px)'; if (axis === 'y') { g.beginPath(); at ? g.rect(0, at, cw, n) : g.rect(0, 0, cw, n); g.clip(); g.translate(0, 2 * (at || n)); g.scale(1, -1); } else { g.beginPath(); at ? g.rect(at, 0, n, ch) : g.rect(0, 0, n, ch); g.clip(); g.translate(2 * (at || n), 0); g.scale(-1, 1); } g.drawImage(cc, 0, 0); g.restore(); };
    run(lf, 'x', 0); run(cw - rt, 'x', rt); run(top, 'y', 0); run(ch - bot, 'y', bot);
    if (bot < ch) { const d = g.createLinearGradient(0, bot, 0, ch); d.addColorStop(0, 'rgba(18,13,8,.1)'); d.addColorStop(1, 'rgba(18,13,8,.85)'); g.fillStyle = d; g.fillRect(0, bot, cw, ch - bot); }
    const list = strokes(g, cw, ch, s.sizes || [[86, 0], [46, 6], [25, 11], [13, 17], [7, 24]], 5 + s.i), [d, dg] = canvas(cw, ch); list.forEach(q => dab(dg, q)); dg.globalAlpha = s.true ?? .6; dg.drawImage(c, 0, 0);
    // painting order: big strokes first, sweeping out from where the eye rests; a story may bring its own order
    const ax = (s.A[0] - x0) * k, ay = (s.A[1] - y0) * ph, when = s.when || (q => Math.hypot(q.x - ax, q.y - ay) / 1400 * .8 + q.li * .11 + hash(q.k * 7) * .16);
    const order = list.filter(q => q.li < 4).map(q => ({ q, t: when(q, cw, ch) })).sort((a, b) => a.t - b.t), [pc, pg] = canvas(cw, ch);
    const v = { d, order, tm: order.at(-1).t, pc, pg, done: 0, last: -1, x0, y0, k, ph, cw, ch, list, big: list.filter(q => q.li < 2), mid: list.filter(q => q.li === 1 || q.li === 2) }; kept.set(s.i, v); return v;
  }
  function place(g, v, c) { const z = W / (c[2] * v.k); g.translate(W / 2, FY); g.rotate(c[3] || 0); g.scale(z, z); g.translate(-(c[0] - v.x0) * v.k, -(c[1] - v.y0) * v.ph); return z; }
  // picture point -> screen
  const at = (s, c, x, y) => { const [iw, ih] = size(pic[s.p]), q = W / c[2], X = (x - c[0]) * q, Y = (y - c[1]) * q * ih / iw, r = c[3] || 0; return [W / 2 + X * Math.cos(r) - Y * Math.sin(r), FY + X * Math.sin(r) + Y * Math.cos(r)]; };

  function picture(g, s, t) {
    const v = build(s), c = cam(s, t), T = s.paint || PAINT, u = t - s.a + (s.head || 0); g.save(); place(g, v, c);
    if (u < T && (s.i || s.head)) { const want = v.tm * 1.02 * Math.pow(u / T, s.paint ? 1 : .8); if (t < v.last) { v.pg.clearRect(0, 0, v.cw, v.ch); v.done = 0; } v.last = t; while (v.done < v.order.length && v.order[v.done].t <= want) dab(v.pg, v.order[v.done++].q);
      g.drawImage(v.pc, 0, 0); g.globalAlpha = ease(seg(u, T * (s.paint ? .86 : .62), T)); g.drawImage(v.d, 0, 0); g.globalAlpha = 1; }
    else { g.drawImage(v.d, 0, 0);                       // the paint never quite sits still (unless the shot is marked still)
      if (!s.still) { const step = Math.floor(t * 7), n = v.mid.length; for (let i = 0; i < 70; i++) { const q = v.mid[Math.floor(hash(step * 13.7 + i * 3.1) * n)]; if (q) dab(g, q, (hash(i + step) - .5) * 7, (hash(i * 3 + step) - .5) * 7, (hash(i * 7 + step) - .5) * .22, .8, .3); } } }
    g.restore(); return c;
  }
  // strokes leave the picture: how = (stroke, h, v) -> [dx, dy, turn, alpha], in canvas px
  function falling(g, s, t, how) { const v = build(s), c = cam(s, t); g.save(); place(g, v, c); for (const q of v.big) { const h = hash(q.k * 51), r = how(q, h, v); if (r && r[3] > .02) dab(g, q, r[0], r[1], r[2], 1, clamp(r[3])); } g.restore(); }

  const linen = grain(W, H, 3, 26), finish = varnish(), [fc, fg] = canvas(), api = { L, E, endcard, cam, at, build, picture, falling, shots, pic };
  const film = async t => {
    const si = Math.max(0, shots.findLastIndex(s => t >= s.a)), s = shots[si], g = fg; g.reset(); g.lineCap = g.lineJoin = 'round'; g.fillStyle = dark; g.fillRect(0, 0, W, H); let life = 1, tool = null;
    if (si > 0 && t - s.a < (s.paint || PAINT)) { const p = shots[si - 1], c = picture(g, p, t); over?.(g, p, c, t, 1 - seg(t, s.a + .1, s.a + .5), api); if (s.dim) { g.fillStyle = `rgba(21,16,10,${s.dim * ease(seg(t, s.a, s.a + .5))})`; g.fillRect(0, 0, W, H); } }
    const c = picture(g, s, t); const r = over?.(g, s, c, t, 1, api); if (r?.life !== undefined) life = r.life; tool = r?.tool || ownTool?.(s, c, t, api) || null;
    if (s.still) life *= 1 - ease(seg(t, s.a + .1, s.a + .9)); else if (shots[si - 1]?.still) life *= ease(seg(t, s.a, s.a + .9));      // a still shot keeps its lines straight
    after?.(g, t, api);
    // last: back to the whole painting, on the wall
    const e = ease(seg(t, endcard, endcard + .9)); if (e > 0 && finale) { finale(g, s, t, e, api); life *= 1 - e; }
    out.drawImage(finish([fc], { t, life: life * .8, wet: 1 }), 0, 0);
    if (tool) brush(out, ...tool);
    out.globalAlpha = .1; out.globalCompositeOperation = 'overlay'; out.drawImage(linen, 0, 0); out.globalAlpha = 1; out.globalCompositeOperation = 'source-over';
    vignette(out, .5, .55, '8,6,3');
    { const q = out.createLinearGradient(0, 1290, 0, 1660); q.addColorStop(0, 'rgba(12,9,5,0)'); q.addColorStop(.5, 'rgba(12,9,5,.72)'); q.addColorStop(1, 'rgba(12,9,5,.82)'); out.globalAlpha = 1 - e; out.fillStyle = q; out.fillRect(0, 1290, W, H - 1290); out.globalAlpha = 1; }
    { const q = out.createLinearGradient(0, 0, 0, 330); q.addColorStop(0, 'rgba(12,9,5,.5)'); q.addColorStop(.62, 'rgba(12,9,5,.34)'); q.addColorStop(1, 'rgba(12,9,5,0)'); out.fillStyle = q; out.fillRect(0, 0, W, 330); }   // the channel's name stays readable on pale paint
    if (hook) { const hk = 1 - ease(seg(t, hook.until - .3, hook.until)); if (hk > 0) { const q = out.createLinearGradient(0, 0, 0, 520); q.addColorStop(0, 'rgba(12,9,5,.75)'); q.addColorStop(1, 'rgba(12,9,5,0)'); out.globalAlpha = hk; out.fillStyle = q; out.fillRect(0, 0, W, 520); out.globalAlpha = 1; centered(out, hook.small, 326, { font: 'Cormorant', size: 84, a: hk, spacing: 6 }); centered(out, hook.big, 348 + (hook.size || 136) * .8, { font: 'Cormorant', size: hook.size || 136, a: hk, spacing: 4, color: '#f6dc98' }); } }
    if (e > 0) centered(out, 'decoded.', 1766, { font: 'Cormorant', size: 100, a: e });
    mark(out, 'davinci decode', { font: 'Cormorant', size: 32, color: 'rgba(240,212,142,.9)' });
    captions(out, S, t, { font: 'Cormorant', size: 88, y: 1500, until: endcard });
  };
  return film;
}

// the painting hangs in its gold frame. e = 0..1, from the last camera c0 to the whole picture
export function hang(g, im, c0, e, { y = 890, wide = 1.16, wall = '#1b130c', frame = [[-6, '#5a3d12'], [-16, '#e9c66a'], [-34, '#a87a24'], [-52, '#f6df9a'], [-60, '#6c4a16']] } = {}) {
  const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height, AR = ih / iw, cw = Math.exp(lerp(Math.log(c0[2]), Math.log(wide), e)), z = W / cw, k = clamp((cw - c0[2]) / (wide - c0[2])), cx = lerp(c0[0], .5, k), cy = lerp(c0[1], .5, k), Y = lerp(FY, y, e), r = (c0[3] || 0) * (1 - e);
  g.save(); g.fillStyle = wall; g.fillRect(0, 0, W, H); g.translate(W / 2, Y); g.rotate(r); g.translate(-W / 2, -Y); const x0 = W / 2 - cx * z, y0 = Y - cy * z * AR; g.imageSmoothingQuality = 'high'; g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 60; g.shadowOffsetY = 40; g.fillRect(x0 - 60, y0 - 60, z + 120, z * AR + 120); g.restore(); g.drawImage(im, x0, y0, z, z * AR);
  for (const [i, c] of frame) { g.strokeStyle = c; g.lineWidth = i === -34 ? 26 : 10; g.strokeRect(x0 + i, y0 + i, z - 2 * i, z * AR - 2 * i); } g.restore();
}
