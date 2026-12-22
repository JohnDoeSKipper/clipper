// davinci decode, look A: Living Canvas. The real painting, broken into brushstrokes that paint, breathe and fall apart.
import { W, H, clamp, lerp, ease, out3, seg, rng, hash, noise1, canvas, image, fx, grain, vignette, captions, mark, centered } from './lib.js';

const PEARL = [0.6255, 0.5465];                        // centre of the pearl, as a fraction of the painting
const AR = 4548 / 3840;                               // height / width

// strokes that follow the forms in the picture, big to small
export function strokes(ctx, w, h, sizes, seed) {
  const r = rng(seed), d = ctx.getImageData(0, 0, w, h).data, L = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) L[i] = d[i * 4] * .3 + d[i * 4 + 1] * .59 + d[i * 4 + 2] * .11;
  const at = (x, y) => L[clamp(y | 0, 0, h - 1) * w + clamp(x | 0, 0, w - 1)], list = [];
  const mean = (x, y, q) => { let a = [0, 0, 0]; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const k = (clamp((y + j * q) | 0, 0, h - 1) * w + clamp((x + i * q) | 0, 0, w - 1)) * 4; a[0] += d[k]; a[1] += d[k + 1]; a[2] += d[k + 2]; } return a.map(v => v / 9); };
  sizes.forEach(([size, need], li) => { const st = size * .62;
    for (let y = -st; y < h + st; y += st) for (let x = -st; x < w + st; x += st) {
      const px = x + (r() - .5) * st * 1.3, py = y + (r() - .5) * st * 1.3, e = Math.max(2, size * .45);
      const gx = at(px + e, py) - at(px - e, py) + .5 * (at(px + e, py + e) - at(px - e, py + e)), gy = at(px, py + e) - at(px, py - e) + .5 * (at(px + e, py + e) - at(px + e, py - e)), m = Math.hypot(gx, gy);
      const keep = m > need || r() < .05; const k0 = r(), k1 = r(), k2 = r(), k3 = r(); if (li && !keep) continue;
      const a = m > 5 ? Math.atan2(gx, -gy) : -.75 + noise1(px / 90 + 3, 1) * .7 + noise1(py / 90, 2) * .7;
      list.push({ x: px, y: py, a: a + (k0 - .5) * .3, l: size * (m > 24 ? 1.5 : 2.3) * (.7 + k1 * .6), w: size * (.75 + k2 * .4), c: mean(px, py, size * .18), b: (k3 - .5) * 16, k: k0, q: (k1 - .5) * size * .6, li }); } });
  return list;
}
export function dab(g, s, dx = 0, dy = 0, da = 0, sc = 1, al = 1) {
  const n = s.w > 26 ? 7 : s.w > 11 ? 5 : 3, ca = Math.cos(s.a + da), sa = Math.sin(s.a + da), l = s.l * sc / 2, bw = s.w * sc / n;
  g.lineWidth = bw * 1.75;
  for (let i = 0; i < n; i++) { const o = (i - (n - 1) / 2) * bw, v = s.b + (hash(s.k * 99 + i) - .5) * 20, e = 1 - Math.abs(o) / (s.w * sc) * .5, x = s.x + dx - sa * o, y = s.y + dy + ca * o;
    g.strokeStyle = `rgba(${clamp(s.c[0] + v, 0, 255) | 0},${clamp(s.c[1] + v, 0, 255) | 0},${clamp(s.c[2] + v * .9, 0, 255) | 0},${al})`; g.beginPath(); g.moveTo(x - ca * l * e, y - sa * l * e); g.quadraticCurveTo(x - sa * s.q, y + ca * s.q, x + ca * l * e, y + sa * l * e); g.stroke(); }
}
export function brush(g, x, y, press, tip = '#ddd') { // a sable brush, tip at x, y
  g.save(); g.translate(x, y); g.rotate(.62); g.translate(0, -press * 14);
  g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 34; g.shadowOffsetX = -46; g.shadowOffsetY = 40;
  const h = g.createLinearGradient(-26, 0, 26, 0); h.addColorStop(0, '#3a1408'); h.addColorStop(.35, '#a8481f'); h.addColorStop(.5, '#f0a070'); h.addColorStop(.62, '#8f3917'); h.addColorStop(1, '#2a0d05');
  g.fillStyle = h; g.beginPath(); g.moveTo(-19, -330); g.bezierCurveTo(-32, -520, -20, -900, -9, -1500); g.lineTo(9, -1500); g.bezierCurveTo(20, -900, 32, -520, 19, -330); g.fill(); g.shadowColor = 'transparent';
  const m = g.createLinearGradient(-22, 0, 22, 0); m.addColorStop(0, '#5b4a22'); m.addColorStop(.3, '#f3dc97'); m.addColorStop(.45, '#fff7d8'); m.addColorStop(.7, '#a98a42'); m.addColorStop(1, '#4b3a18');
  g.fillStyle = m; g.beginPath(); g.moveTo(-23, -170); g.lineTo(-20, -336); g.lineTo(20, -336); g.lineTo(23, -170); g.fill(); g.fillStyle = 'rgba(70,50,10,.6)'; g.fillRect(-23, -200, 46, 5); g.fillRect(-22, -216, 44, 4);
  const b = g.createLinearGradient(0, -172, 0, 0); b.addColorStop(0, '#2c1509'); b.addColorStop(.6, '#7a4320'); b.addColorStop(.86, tip); b.addColorStop(1, tip);
  g.fillStyle = b; const fl = 6 + press * 9; g.beginPath(); g.moveTo(-22, -172); g.bezierCurveTo(-34 - fl, -110, -20 - fl, -40, press * 6, 0); g.bezierCurveTo(20 + fl, -40, 34 + fl, -110, 22, -172); g.fill();
  g.strokeStyle = 'rgba(20,8,2,.35)'; g.lineWidth = 1.6; for (let i = -4; i <= 4; i++) { g.beginPath(); g.moveTo(i * 5, -168); g.quadraticCurveTo(i * 7, -80, i * 1.2, -16); g.stroke(); }
  g.restore();
}

export const varnish = () => fx(`
    uniform float x;
    float hgt(vec2 p){ return lum(texture(tex0,p).rgb); }
    void main(){ vec2 px=1./res; vec2 q=uv*res;
      // paint that breathes: a very slow swim along the strokes
      vec2 w=vec2(vn(q/70.+vec2(t*.35,0.))-.5, vn(q/70.+vec2(9.,t*.31))-.5)*life*7.;
      vec2 p=uv+w*px; vec3 c=texture(tex0,p).rgb;
      float dx=hgt(p+vec2(1.6,0)*px)-hgt(p-vec2(1.6,0)*px), dy=hgt(p+vec2(0,1.6)*px)-hgt(p-vec2(0,1.6)*px);
      float weave=(sin(q.x*1.05)*sin(q.y*1.05))*.012; vec3 n=normalize(vec3(-dx*2.6,-dy*2.6,1.));
      vec3 l=normalize(vec3(-.55+.25*sin(t*.5),-.6,.75)); float d=dot(n,l)/l.z; float s=pow(max(0.,dot(reflect(-l,n),vec3(0,0,1))),22.);
      c=c*(.42+.58*d)+vec3(1.,.96,.86)*s*.05*wet+weave; col=vec4(c,1.); }`, { t: 'float', life: 'float', wet: 'float' });

export default async function ({ S, g: out }) {
  const src = await image('../img/girl.jpg'), L = S.lines.map(l => l.start), E = S.lines.map(l => l.end), endcard = E[5] + .5;
  // whole painting in strokes
  const PW = 1296, PH = Math.round(PW * AR), [wc, wg] = canvas(PW, PH); wg.drawImage(src, 0, 0, PW, PH);
  // macro view of the pearl: 0.17 of the width of the painting fills the screen
  const MF = .17, MW = Math.round(W * 1.12), MH = Math.round(H * 1.12), [mc, mg] = canvas(MW, MH), cw = MF * 1.12 * 3840, ch = cw * H / W;
  const macro = (g, im = src) => g.drawImage(im, PEARL[0] * 3840 - cw / 2, PEARL[1] * 4548 - ch / 2, cw, ch, 0, 0, MW, MH);
  mg.filter = 'blur(3px)'; macro(mg); mg.filter = 'none';
  const whole = strokes(wg, PW, PH, [[70, 0], [34, 10], [17, 16], [9, 22], [5, 26]], 4), near = strokes(mg, MW, MH, [[92, 0], [52, 5], [30, 9], [17, 15]], 8);
  // the same macro view with the pearl painted out: neighbours of the shadow close over it
  const [nc, ng] = canvas(MW, MH); ng.drawImage(mc, 0, 0); const PX = MW / 2, PY = MH / 2, PR = 152;
  { const [q, qg] = canvas(MW, MH); qg.filter = 'blur(36px)'; qg.drawImage(mc, PR * 1.95, -30, MW, MH); qg.filter = 'none'; qg.globalCompositeOperation = 'destination-in'; const m = qg.createRadialGradient(PX, PY, PR * .82, PX, PY, PR * 1.3); m.addColorStop(0, '#000'); m.addColorStop(1, 'rgba(0,0,0,0)'); qg.fillStyle = m; qg.fillRect(0, 0, MW, MH); ng.drawImage(q, 0, 0); }
  const bare = strokes(ng, MW, MH, [[92, 0], [52, 5], [30, 9], [17, 15]], 8);
  const paint = (list, w, h) => { const [c, g] = canvas(w, h); list.forEach(s => dab(g, s)); return c; };
  const macroDone = paint(near, MW, MH), bareDone = paint(bare, MW, MH), wholeDone = paint(whole, PW, PH);
  { const g = wholeDone.getContext('2d'); g.globalAlpha = .62; g.drawImage(src, 0, 0, PW, PH); }           // keep her face hers
  // the whole painting without its pearl
  const [wn, wng] = canvas(PW, PH); wng.drawImage(wholeDone, 0, 0); { const s = PW * MF * 1.12, k = s / MW, x = PEARL[0] * PW - s / 2, y = PEARL[1] * PH - MH * k / 2; const [q, qg] = canvas(MW, MH); qg.drawImage(ng.canvas, 0, 0); qg.globalCompositeOperation = 'destination-in'; const m = qg.createRadialGradient(PX, PY, PR * 1.15, PX, PY, PR * 1.6); m.addColorStop(0, '#000'); m.addColorStop(1, 'rgba(0,0,0,0)'); qg.fillStyle = m; qg.fillRect(0, 0, MW, MH); wng.drawImage(q, x, y, s, MH * k); }
  // order for the self-painting: rough strokes first, spreading outwards from the pearl
  const order = whole.map(s => ({ s, t: Math.hypot(s.x / PW - PEARL[0], (s.y / PH - PEARL[1]) * AR) * .75 + s.li * .1 + hash(s.k * 7) * .1 })).sort((a, b) => a.t - b.t); const tmax = order.at(-1).t;
  const [pc, pg] = canvas(PW, PH); let done = 0, lastT = -1;
  const linen = grain(W, H, 3, 26), finish = varnish();
  const [fc, fg] = canvas();
  const cut = [0, L[1] - .12, L[2] - .1, L[3] - .15, L[5] - .2];
  const macroAt = (g, im, z) => { g.save(); g.translate(W / 2, 860); g.scale(z, z); g.drawImage(im, -MW / 2, -MH / 2); g.restore(); };
  const toScreen = (z, x, y) => [W / 2 + (x - MW / 2) * z, 860 + (y - MH / 2) * z];

  return async t => {
    const s = cut.findLastIndex(c => t >= c), u = t - cut[s], g = fg; g.reset(); g.lineCap = g.lineJoin = 'round'; g.fillStyle = '#17130c'; g.fillRect(0, 0, W, H);
    let life = 1, wet = 1, tool = null;
    const z0 = 1.06 + t * .02;
    if (s === 0) macroAt(g, macroDone, z0);
    if (s === 1) { macroAt(g, macroDone, z0);
      // where the fittings ought to be: drawn, then painted out again
      const W1 = S.lines[1].words, at = [W1[1][1], W1[3][1], W1[5][1] + .15]; const [x, y] = toScreen(z0, PX + 6, PY - PR * .92);
      const forms = [g => { g.moveTo(x, y); g.lineTo(x, y - 60); g.bezierCurveTo(x, y - 190, x + 120, y - 190, x + 112, y - 76); }, g => { for (let i = 0; i <= 40; i++) { const q = i / 40; g.lineTo(x + Math.sin(q * 16) * 24, y - q * 215); } }, g => g.ellipse(x, y - 46, 40, 50, 0, 1.6, 1.6 + 6.28)];
      const spans = [[L[1] - .1, at[0] + .5], [at[0] + .45, at[1] + .55], [at[1] + .45, E[1] - .1]];
      forms.forEach((f, i) => { const [a, b] = spans[i], p = ease(seg(t, a, a + .4)), gone = ease(seg(t, b - .15, b + .22)); if (p <= 0 || gone >= 1) return; g.save(); g.globalAlpha = 1 - gone; g.setLineDash([700 * p, 2000]); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 14; g.strokeStyle = '#f4dfa4'; g.lineWidth = 10; g.beginPath(); f(g); g.stroke(); g.shadowBlur = 0; g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 3; g.beginPath(); f(g); g.stroke(); g.restore();
        if (gone > 0) { g.save(); g.setLineDash([]); g.strokeStyle = 'rgba(208,60,38,.95)'; g.lineWidth = 15; g.beginPath(); const k = out3(seg(t, b - .15, b + .1)); g.moveTo(x - 120, y - 180); g.lineTo(lerp(x - 120, x + 150, k), lerp(y - 180, y + 10, k)); g.globalAlpha = 1 - ease(seg(t, b + .08, b + .22)); g.stroke(); g.restore(); } }); }
    if (s === 2) { const d = cut[3] - cut[2], k = u / d, fall = Math.max(0, (u - .35) / (d - .35)); life = 0; wet = .6;
      if (u < .35) macroAt(g, macroDone, z0 + ease(u / .35) * .03); else { const z = z0 + .03 + fall * .5; macroAt(g, bareDone, z); g.fillStyle = `rgba(20,16,10,${ease(fall * 1.6) * .93})`; g.fillRect(0, 0, W, H);
        g.save(); g.translate(W / 2, 860); g.scale(z, z); g.translate(-MW / 2, -MH / 2);
        for (const q of near) { if (q.li === 0 && hash(q.k * 31) > .5) continue; const h = hash(q.k * 51), dist = Math.hypot(q.x - PX, q.y - PY), f = Math.max(0, fall * 1.5 - .62 * (1 - Math.min(1, dist / 760)) - h * .22), e = f * f, a = Math.atan2(q.y - PY, q.x - PX) + (h - .5) * .9;
          dab(g, q, Math.cos(a) * e * (260 + h * 760), Math.sin(a) * e * (260 + h * 760) - e * 90, e * (h - .5) * 5, 1 + e * h * .7, clamp(1.25 - e * 1.3)); } g.restore(); } }
    if (s === 3) { const z = 1.55 + u * .012, A = L[3], B = L[4]; macroAt(g, bareDone, z); life = .7;
      const im = macroDone, reveal = (fn) => { const [q, qg] = canvas(); macroAt(qg, im, z); qg.globalCompositeOperation = 'destination-in'; qg.filter = 'blur(9px)'; const [m, m2] = canvas(); fn(m2); qg.drawImage(m, 0, 0); g.drawImage(q, 0, 0); };
      const r = PR * z, [cx, cy] = toScreen(z, PX, PY);
      // the smudge: one curved pull of the brush round the bottom of the pearl
      const p = ease(seg(t, A + .1, A + .95)), arc = [cx + r * .02, cy + r * .02, r * .6], a0 = -.75, a1 = 3.35;
      if (p > 0) reveal(m => { m.lineWidth = r * .92; m.strokeStyle = '#000'; m.beginPath(); m.arc(arc[0], arc[1], arc[2] * .8, a0, lerp(a0, a1, p)); m.stroke(); });
      const hx = cx - r * .36, hy = cy - r * .34, q = ease(seg(t, B + .15, B + .5));
      if (q <= 0) { g.save(); g.filter = 'blur(26px)'; g.fillStyle = '#5b4c3e'; g.globalAlpha = p; g.beginPath(); g.ellipse(hx - r * .02, hy, r * .47, r * .52, 0, 0, 7); g.fill(); g.restore(); }
      else { g.save(); g.filter = 'blur(26px)'; g.fillStyle = '#5b4c3e'; g.globalAlpha = 1 - q; g.beginPath(); g.ellipse(hx - r * .02, hy, r * .47, r * .52, 0, 0, 7); g.fill(); g.restore(); reveal(m => { m.beginPath(); m.ellipse(hx, hy, r * .62 * q, r * .66 * q, 0, 0, 7); m.fill(); }); }
      const hv = noise1(t * 1.6) * 8, ang = lerp(a0, a1, p), P1 = [arc[0] + Math.cos(ang) * arc[2], arc[1] + Math.sin(ang) * arc[2]], P0 = [P1[0] + 210, P1[1] - 240], inn = ease(seg(t, A - .15, A + .1)), leave = ease(seg(t, A + 1, B - .05));
      const mid = [cx + 180, cy - 250]; let x = lerp(P0[0], P1[0], inn), y = lerp(P0[1], P1[1], inn), pr = inn * (1 - leave); x = lerp(x, mid[0], leave); y = lerp(y, mid[1], leave);
      const to = ease(seg(t, B - .05, B + .2)), off = ease(seg(t, B + .55, B + 1.2)); x = lerp(x, hx, to); y = lerp(y, hy, to); if (to) pr = to * (1 - off); x += off * 620; y -= off * 700; tool = [x + hv * (1 - pr), y + hv * (1 - pr), pr, t > (A + B) / 2 + .3 ? '#fffdf4' : '#a39a8c'];
      if (t > B + .3) { const k = seg(t, B + .3, B + 1), fl = Math.sin(k * Math.PI); g.save(); g.globalCompositeOperation = 'lighter'; const gl = g.createRadialGradient(hx, hy, 0, hx, hy, 330); gl.addColorStop(0, `rgba(255,250,230,${.75 * fl})`); gl.addColorStop(.2, `rgba(255,240,205,${.22 * fl})`); gl.addColorStop(1, 'rgba(255,230,180,0)'); g.fillStyle = gl; g.fillRect(hx - 330, hy - 330, 660, 660); g.restore(); } }
    if (s === 4) { const d = E[5] - cut[4], k = ease(seg(u, 0, d * .62)), want = tmax * 1.02 * seg(u, 0, d * .58), van = S.lines[5].words.findIndex(w => /was/.test(w[0])), vt = S.lines[5].words[van][1];
      if (t < lastT || u < .04) { pg.clearRect(0, 0, PW, PH); done = 0; } lastT = t; while (done < order.length && order[done].t <= want) dab(pg, order[done++].s);
      // pull back from the pearl to the whole girl
      const zw = Math.exp(lerp(Math.log(W / (MF * PW) * 1.45), Math.log(W * 1.0 / PW), k)), fx0 = lerp(PEARL[0], .5, k), fy0 = lerp(PEARL[1], .5, k), cy = lerp(860, 880, k);
      g.save(); g.translate(W / 2, cy); g.scale(zw, zw); g.translate(-fx0 * PW, -fy0 * PH);
      g.fillStyle = '#6d5537'; g.fillRect(0, 0, PW, PH); g.drawImage(pc, 0, 0); const fin = ease(seg(u, d * .42, d * .66)); if (fin) { g.globalAlpha = fin; g.drawImage(wholeDone, 0, 0); }
      const ms = PW * MF * 1.12, q = 1 - ease(seg(k, .12, .5)); g.globalAlpha = q; if (q > 0) g.drawImage(macroDone, PEARL[0] * PW - ms / 2, PEARL[1] * PH - MH * ms / MW / 2, ms, MH * ms / MW);
      const gone = ease(seg(t, vt + .15, vt + 1.2)); g.globalAlpha = gone; if (gone) g.drawImage(wn, 0, 0); g.restore();
      if (t > vt - .3) { const px = W / 2 + (PEARL[0] - fx0) * PW * zw, py = cy + (PEARL[1] - fy0) * PH * zw, f = Math.sin(seg(t, vt - .3, vt + 1.3) * Math.PI); g.save(); g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 26; i++) { const q = seg(t, vt + .1 + hash(i) * .4, vt + 1.5 + hash(i + 5) * .8); if (q <= 0 || q >= 1) continue; const a = hash(i + 9) * 6.28; g.fillStyle = `rgba(255,240,205,${(1 - q) * .9})`; g.beginPath(); g.arc(px + Math.cos(a) * q * 70, py + Math.sin(a) * q * 50 - q * 120, 3.6 * (1 - q) + .8, 0, 7); g.fill(); } const gl = g.createRadialGradient(px, py, 0, px, py, 120); gl.addColorStop(0, `rgba(255,248,225,${.8 * f})`); gl.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = gl; g.fillRect(px - 120, py - 120, 240, 240); g.restore(); }
      life = 1 - k * .75;
      // the dark of the painting runs on past its edges
      for (const [y0, y1, a, b] of [[0, cy - fy0 * PH * zw, 1, 0], [cy + (1 - fy0) * PH * zw, H, 0, 1]]) if (y1 > y0 && k > .3) { g.fillStyle = '#15120b'; g.fillRect(0, y0, W, y1 - y0); } }
    out.drawImage(finish([fc], { t, life, wet }), 0, 0);
    if (tool) brush(out, ...tool);
    out.globalAlpha = .1; out.globalCompositeOperation = 'overlay'; out.drawImage(linen, 0, 0); out.globalAlpha = 1; out.globalCompositeOperation = 'source-over';
    vignette(out, .5, .55, '8,6,3');
    const e = ease(seg(t, endcard, endcard + .7));
    { const q = out.createLinearGradient(0, 1330, 0, 1660); q.addColorStop(0, 'rgba(12,9,5,0)'); q.addColorStop(.45, 'rgba(12,9,5,.55)'); q.addColorStop(1, 'rgba(12,9,5,.3)'); out.globalAlpha = 1 - e; out.fillStyle = q; out.fillRect(0, 1330, W, H - 1330); out.globalAlpha = 1; }
    if (e > 0) { // it settles into a gold frame
      const y0 = 880 - W * AR / 2, m = lerp(-70, 34, e); out.save(); for (const [i, c] of [[0, '#5a3d12'], [10, '#e9c66a'], [22, '#a87a24'], [40, '#f6df9a'], [48, '#6c4a16']]) { out.strokeStyle = c; out.lineWidth = i === 22 ? 22 : 9; out.shadowColor = 'rgba(0,0,0,.6)'; out.shadowBlur = i ? 0 : 30; out.strokeRect(m + i, y0 + m + i - 30, W - 2 * (m + i), W * AR - 2 * (m + i) + 60); } out.restore();
      centered(out, 'decoded.', 1700, { font: 'Cormorant', size: 104, a: e }); centered(out, 'Follow for tomorrow’s painting', 1762, { font: 'Cormorant', size: 40, a: ease(seg(t, endcard + .4, endcard + 1)) * .85, color: '#f0d48e' }); }
    mark(out, 'davinci decode', { font: 'Cormorant', size: 32, color: 'rgba(240,212,142,.9)' });
    captions(out, S, t, { font: 'Cormorant', size: 88, y: 1500, until: endcard });
  };
}
