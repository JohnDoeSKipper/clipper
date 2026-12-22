// One Line: a single line of ink that never breaks. It draws every picture, then lets go and becomes the next one.
import { W, H, clamp, lerp, ease, seg, hash, noise1, canvas, grain, cloud, vignette, mark, centered } from './lib.js';
import { SCENES, draw, pair, trace } from './scenes.js';
const INK = '#1b2036', PAPER = '#f1e8d6', RED = '#d8452e', GOLD = '#f0ae2c', N = 3400;
function chain(sh) { // all outlines, in order, joined into one line that enters on the left and leaves on the right
  const pts = [[-700, 560], [-560, 470]]; for (const s of sh) { if (s.ground || s.tiny || s.big && s.back) continue; const q = s.p, [x, y] = pts.at(-1); let b = 0, bd = 1e9; q.forEach((p, i) => { const d = (p[0] - x) ** 2 + (p[1] - y) ** 2; if (d < bd) { bd = d; b = i; } }); for (let i = 0; i <= q.length; i++) pts.push(q[(b + i) % q.length]); } pts.push([560, 470], [700, 420]);
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); const out = new Array(N), T = L.at(-1); let j = 0; for (let i = 0; i < N; i++) { const d = T * i / (N - 1); while (j < L.length - 2 && L[j + 1] < d) j++; const f = (d - L[j]) / (L[j + 1] - L[j] || 1); out[i] = [lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f)]; } return out;
}
export default async function ({ g }) {
  const paper = grain(W, H, 5, 22, 500), stain = cloud(W, H, 8, { cells: 3, lo: 205, hi: 255 });
  const pen = (pts, wd, a = 1) => { g.strokeStyle = INK; g.globalAlpha = a; for (let i = 0; i < pts.length - 1; i += 3) { const e = Math.min(pts.length - 1, i + 3); g.lineWidth = wd * (.72 + .42 * (noise1(i * .021, 3) + 1) / 2 + .1); g.beginPath(); for (let k = i; k <= e; k++) g.lineTo(pts[k][0], pts[k][1]); g.stroke(); } g.globalAlpha = 1; };
  function settled(sh, a, t) { if (a <= 0) return; g.save(); g.globalAlpha = a; const step = Math.floor(t * 8);
    sh.forEach((s, i) => { const j = ([x, y], k) => [x + noise1(k * .11 + i, step) * 1.1, y + noise1(k * .13 + i * 3, step + 5) * 1.1], p = s.p.map(j);
      if (s.ground) { g.fillStyle = PAPER; g.fillRect(-600, s.p[0][1], 1200, 900); g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.moveTo(-600, s.p[0][1]); g.lineTo(600, s.p[0][1]); g.stroke(); return; }
      g.fillStyle = PAPER; trace(g, p); g.closePath(); g.fill();
      if (s.a || s.t < .2) { g.save(); g.globalAlpha = a * (s.a ? .93 : .95); g.fillStyle = s.a === 1 ? RED : s.a === 2 ? GOLD : INK; if (s.a && !s.tiny) g.translate(7, 6); trace(g, p); g.closePath(); g.fill(); g.restore(); }
      g.strokeStyle = INK; g.lineWidth = s.tiny ? 2 : s.small ? 4 : 5.4; trace(g, p); g.closePath(); g.stroke();
      for (const f of s.f || []) { g.lineWidth = s.small ? 2.6 : 3.4; trace(g, f.map(j)); g.stroke(); } }); g.restore(); }
  return async t => { const { i, u, k, prev, pu } = pair(t); g.fillStyle = PAPER; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'multiply'; g.globalAlpha = .16; g.drawImage(stain, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    g.save(); g.translate(W / 2, 820); const cur = draw(i, u);
    if (!i && u < 1.1) { const c = chain(cur), n = Math.floor(N * ease(u / .9)); if (n > 4) pen(c.slice(0, n), 5.4, 1 - ease(seg(u, .9, 1.1))); settled(cur, ease(seg(u, .85, 1.1)), t); }
    else if (k < 1) { const A = draw(prev, pu), ca = chain(A), cb = chain(cur); settled(A, 1 - seg(k, 0, .22), t); const m = ca.map((p, j) => { const q = ease(seg(k, .1 + .22 * j / N, .62 + .22 * j / N)), z = Math.sin(q * Math.PI); return [lerp(p[0], cb[j][0], q) + noise1(j * .006, 2) * 190 * z, lerp(p[1], cb[j][1], q) + noise1(j * .007, 9) * 190 * z]; }); pen(m, 5.4, Math.min(1, seg(k, 0, .15)) * (1 - seg(k, .88, 1))); settled(cur, seg(k, .8, 1), t); }
    else settled(cur, 1, t);
    g.restore(); g.globalAlpha = .28; g.globalCompositeOperation = 'overlay'; g.drawImage(paper, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; vignette(g, .16, .7, '90,60,20');
    const o = { font: 'Playfair', shadow: 'rgba(0,0,0,0)', blur: 0 }; mark(g, 'diogenes decode', { font: 'Playfair', size: 27, color: INK }); centered(g, SCENES[i].tag, 1560, { ...o, size: 66, color: INK, a: k }); };
}
