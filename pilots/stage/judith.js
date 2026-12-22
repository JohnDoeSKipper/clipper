// davinci decode, full pilot: This hand has been tied before. Living Canvas.
// Every picture is Artemisia's own work (or the painting being talked about), repainted stroke by stroke over the last one.
import { W, H, clamp, lerp, ease, out3, seg, hash, noise1, canvas, image, grain, vignette, captions, mark, centered } from './lib.js';
import { strokes, dab, brush, varnish } from './livingcanvas.js';

const FY = 800;                                          // where the eye rests on the screen
const DARK = '#15100a';

export default async function ({ S, g: out }) {
  const pic = {}; for (const n of ['judith', 'caravaggio', 'pittura', 'susanna', 'rome', 'catherine', 'lute']) pic[n] = await image(`../img/art_${n}.jpg`);
  const L = S.lines.map(l => l.start), E = S.lines.map(l => l.end), endcard = E.at(-1) + .55;
  const w = (li, re, n = 0) => S.lines[li].words.filter(x => re.test(x[0]))[n][1];
  // [picture, start, camera from, camera to] with a camera = centre x, centre y, width, all as fractions of the picture
  const HAND = [.292, .447, .2], CORD = [.41, .672, .21];
  const shots = [
    ['judith', 0, [.3, .45, .235], [.292, .447, .2]],
    ['judith', L[1] - .14, [.275, .452, .135], [.272, .455, .112]],
    ['pittura', L[2] - .2, [.56, .33, .5], [.5, .4, .74]],
    ['rome', L[3] - .2, [.3, .46, .24], [.42, .46, .25]],
    ['catherine', w(3, /Artemisia/) - .3, [.55, .3, .46], [.55, .29, .4]],
    ['susanna', L[4] - .2, [.55, .19, .26], [.555, .205, .235]],
    ['pittura', w(4, /promised/) - .35, [.2, .5, .3], [.2, .5, .28], { ring: 1 }],
    ['catherine', L[6] - .2, [.52, .4, .5], [.46, .55, .36]],
    ['catherine', w(6, /wrap/) - .4, [.41, .676, .235], CORD, { cords: 1 }],
    ['pittura', L[7] - .2, [.135, .15, .24], [.13, .145, .21]],
    ['catherine', L[8] - .2, CORD, [.41, .672, .2], { cords: 1 }],
    ['catherine', L[9] - .2, [.55, .27, .34], [.55, .26, .3]],
    ['catherine', w(9, /ring/) - .45, [.41, .672, .19], [.41, .67, .17], { cords: 1, gold: 1 }],
    ['catherine', L[10] - .15, CORD, [.41, .672, .18], { cords: 1 }],
    ['catherine', w(10, /story/) - .4, [.56, .255, .22], [.56, .25, .2]],
    ['lute', L[11] - .2, [.62, .27, .42], [.62, .25, .34]],
    ['susanna', L[12] - .2, [.6, .18, .23], [.6, .19, .22]],
    ['rome', L[13] - .2, [.62, .47, .25], [.8, .47, .25]],
    ['pittura', L[15] - .25, [.42, .3, .72], [.47, .35, .74]],
    ['judith', L[16] - .2, [.84, .25, .3], [.74, .33, .5]],
    ['caravaggio', L[17] - .2, [.755, .38, .34], [.745, .36, .31]],
    ['judith', w(17, /Hers/) - .35, [.6, .33, .44], [.52, .37, .46]],
    ['judith', L[18] - .2, [.83, .215, .2], [.832, .21, .175]],
    ['judith', L[19] - .2, [.3, .45, .22], HAND, { loose: 1 }],
  ].map(([p, a, A, B, o = {}], i) => ({ p, a, A, B, o, i })); shots.forEach((s, i) => s.b = shots[i + 1]?.a ?? S.total);
  const cam = (s, t) => { const k = ease(seg(t, s.a - .3, s.b + .5)) * .7 + seg(t, s.a, s.b) * .3; return s.A.map((v, j) => lerp(v, s.B[j], k)); };

  // a shot's picture: the part of the painting the camera crosses, rebuilt in brushstrokes
  const kept = new Map();
  function build(s) {
    if (kept.has(s.i)) return kept.get(s.i);
    if (kept.size > 3) kept.delete(kept.keys().next().value);
    const im = pic[s.p], iw = im.width, ih = im.height, wmin = Math.min(s.A[2], s.B[2]), q = Math.min(1.25, 1), K = W * q / wmin;   // K: canvas px for one picture width
    let x0 = 9, y0 = 9, x1 = -9, y1 = -9; for (const c of [s.A, s.B]) { const hh = c[2] * iw / ih; x0 = Math.min(x0, c[0] - c[2] * .54); x1 = Math.max(x1, c[0] + c[2] * .54); y0 = Math.min(y0, c[1] - hh * (FY + 50) / W); y1 = Math.max(y1, c[1] + hh * (H - FY + 50) / W); }
    const k = Math.min(K, 2300 / ((y1 - y0) * ih / iw), 1900 / (x1 - x0)), cw = Math.round((x1 - x0) * k), chh = Math.round((y1 - y0) * k * ih / iw), [c, g] = canvas(cw, chh);
    g.fillStyle = DARK; g.fillRect(0, 0, cw, chh); const px = -x0 * k, py = -y0 * k * ih / iw, ph = k * ih / iw; g.imageSmoothingQuality = 'high';
    if (s.p === 'rome') g.filter = 'saturate(.55) sepia(.28) brightness(1.02)'; if (s.p === 'rome') g.drawImage(im, iw * .035, ih * .085, iw * .93, ih * .83, px + .035 * k, py + .085 * ph, .93 * k, .83 * ph); else g.drawImage(im, px, py, k, ph);
    g.filter = 'none';
    // where the painting ends its colours run on, darkening
    const top = Math.max(0, Math.round(py + (s.p === 'rome' ? .085 * ph : 0))), bot = Math.min(chh, Math.round(py + (s.p === 'rome' ? .915 : 1) * ph)), lf = Math.max(0, Math.round(px));
    const [cc, cg] = canvas(cw, chh); cg.drawImage(c, 0, 0);
    if (top > 0) { g.save(); g.filter = 'blur(14px)'; g.translate(0, top * 2 + 2); g.scale(1, -1); g.drawImage(cc, 0, top + 2, cw, top + 2, -0, top, cw, top + 2); g.restore(); }
    if (bot < chh) { const m = chh - bot; g.save(); g.filter = 'blur(14px)'; g.translate(0, bot + m); g.scale(1, -1); g.drawImage(cc, 0, bot - m, cw, m, 0, 0, cw, m); g.restore(); const d = g.createLinearGradient(0, bot, 0, chh); d.addColorStop(0, 'rgba(18,13,8,.1)'); d.addColorStop(1, 'rgba(18,13,8,.9)'); g.fillStyle = d; g.fillRect(0, bot, cw, m); }
    if (lf > 0) { g.save(); g.filter = 'blur(10px)'; g.translate(lf * 2, 0); g.scale(-1, 1); g.drawImage(cc, lf, 0, lf, chh, lf, 0, lf, chh); g.restore(); }
    const list = strokes(g, cw, chh, [[86, 0], [46, 6], [25, 11], [13, 17], [7, 24]], 5 + s.i), [d, dg] = canvas(cw, chh); list.forEach(q => dab(dg, q)); dg.globalAlpha = .6; dg.drawImage(c, 0, 0);
    // painting order: big strokes first, sweeping out from where the eye rests
    const [ax, ay] = [(s.A[0] - x0) * k, (s.A[1] - y0) * ph], order = list.filter(q => q.li < 4).map(q => ({ q, t: Math.hypot(q.x - ax, q.y - ay) / 1400 * .8 + q.li * .11 + hash(q.k * 7) * .16 })).sort((a, b) => a.t - b.t), [pc, pg] = canvas(cw, chh);
    const v = { d, order, tm: order.at(-1).t, pc, pg, done: 0, last: -1, x0, y0, k, ph, cw, chh, big: list.filter(q => q.li < 2), mid: list.filter(q => q.li === 1 || q.li === 2) }; kept.set(s.i, v); return v;
  }
  function place(g, v, c) { const z = W / (c[2] * v.k); g.translate(W / 2, FY); g.scale(z, z); g.translate(-(c[0] - v.x0) * v.k, -(c[1] - v.y0) * v.ph); return z; }
  const at = (s, c, x, y) => { const im = pic[s.p], q = W / c[2]; return [W / 2 + (x - c[0]) * q, FY + (y - c[1]) * q * im.height / im.width]; };   // picture point -> screen
  const PAINT = .95;                                     // seconds a picture takes to paint itself

  function picture(g, s, t) {
    const v = build(s), c = cam(s, t), u = t - s.a; g.save(); place(g, v, c);
    if (u < PAINT && s.i) { const want = v.tm * 1.02 * Math.pow(u / PAINT, .8) ; if (t < v.last) { v.pg.clearRect(0, 0, v.cw, v.chh); v.done = 0; } v.last = t; while (v.done < v.order.length && v.order[v.done].t <= want) dab(v.pg, v.order[v.done++].q);
      g.drawImage(v.pc, 0, 0); g.globalAlpha = ease(seg(u, PAINT * .62, PAINT)); g.drawImage(v.d, 0, 0); g.globalAlpha = 1; }
    else { g.drawImage(v.d, 0, 0);                       // the paint never quite sits still
      const step = Math.floor(t * 7), n = v.mid.length; for (let i = 0; i < 70; i++) { const q = v.mid[Math.floor(hash(step * 13.7 + i * 3.1) * n)]; if (q) dab(g, q, (hash(i + step) - .5) * 7, (hash(i * 3 + step) - .5) * 7, (hash(i * 7 + step) - .5) * .22, .8, .3); } }
    g.restore(); return c;
  }
  // strokes leave the picture: how = (stroke, h) -> [dx, dy, turn, alpha], in canvas px
  function falling(g, s, t, how) { const v = build(s), c = cam(s, t); g.save(); place(g, v, c); for (const q of v.big) { const h = hash(q.k * 51), r = how(q, h, v); if (r && r[3] > .02) dab(g, q, r[0], r[1], r[2], 1, clamp(r[3])); } g.restore(); }

  // a twisted cord along points, drawn from its start to p
  function cord(g, pts, p, wd, gold = 0) {
    const [c0, c1, c2] = gold > .5 ? ['#4a2d06', '#d99a22', '#ffe9a6'] : ['#2a1a0c', '#a98352', '#ecd2a0']; const f = []; for (let i = 0; i < pts.length - 1; i++) { const a = pts[Math.max(0, i - 1)], b = pts[i], c = pts[i + 1], d = pts[Math.min(pts.length - 1, i + 2)]; for (let k = 0; k < 14; k++) { const u = k / 14, h = (m) => .5 * (2 * b[m] + (c[m] - a[m]) * u + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * u * u + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * u ** 3); f.push([h(0), h(1)]); } }
    const n = Math.floor(f.length * clamp(p)); if (n < 2) return null; const path = () => { g.beginPath(); for (let i = 0; i < n; i++) g.lineTo(...f[i]); };
    g.save(); g.lineCap = 'round'; g.save(); g.shadowColor = 'rgba(0,0,0,.75)'; g.shadowBlur = 16; g.shadowOffsetX = 7; g.shadowOffsetY = 11; g.strokeStyle = c0; g.lineWidth = wd; path(); g.stroke(); g.restore(); g.strokeStyle = c1; g.lineWidth = wd * .74; path(); g.stroke();
    let run = 0; for (let i = 1; i < n; i++) { const dx = f[i][0] - f[i - 1][0], dy = f[i][1] - f[i - 1][1], l = Math.hypot(dx, dy) || 1; for (let o = (13 - run % 13); o < l; o += 13) { const x = f[i - 1][0] + dx / l * o, y = f[i - 1][1] + dy / l * o, ux = dx / l, uy = dy / l, q = wd * .32; g.lineWidth = 3.4; g.strokeStyle = c0; g.beginPath(); g.moveTo(x - uy * q - ux * 4, y + ux * q - uy * 4); g.lineTo(x + uy * q + ux * 4, y - ux * q + uy * 4); g.stroke(); g.lineWidth = 2.6; g.strokeStyle = c2; g.beginPath(); g.moveTo(x - uy * q * .5 + ux * 3, y + ux * q * .5 + uy * 3); g.lineTo(x + uy * q * .8 + ux * 7, y - ux * q * .8 + uy * 7); g.stroke(); } run += l; }
    g.restore(); return f[n - 1];
  }
  // her four fingers in the self-portrait as St Catherine, each as [x, y, direction x, direction y, half thickness], in picture fractions of width
  const FING = [[.396, .6435, .0115], [.4, .6735, .0108], [.408, .699, .0098], [.402, .7135, .0085]];
  // one turn of cord over a finger that points along angle a: round edge to round edge, bulging toward the fingertip
  function turn(g, x, y, r, a, p, wd, gold) { const [cx, cy] = [Math.cos(a), Math.sin(a)], q = (u, v) => [x + cx * u - cy * v, y + cy * u + cx * v]; return cord(g, [q(-7, -r), q(6, -r * .55), q(11, 0), q(8, r * .55), q(-3, r)], p, wd, gold); }
  function cords(g, s, c, t, wrap, tight, gold) { // three turns round each finger, passing behind to the next; the two ends run off the picture
    const u = W / c[2], n = FING.length, wd = 21, a = -.2, jit = tight > 0 && tight < 1 ? noise1(t * 40) * 3 : 0, P = FING.map(([x, y]) => at(s, c, x, y)), R = FING.map(f => f[2] * u * (1.1 - tight * .12)), gap = 25 - tight * 5;
    const p = wrap * (n + 1.6), A = [P[0][0] + 120 - tight * 70 + jit, -70], Z = [P[n - 1][0] - 60 + tight * 50 - jit, H + 70];
    // the skin whitens and reddens where it is squeezed
    if (tight > 0) FING.forEach((f, i) => { const [x, y] = P[i], r = R[i]; g.save(); g.globalAlpha *= tight * .55; g.globalCompositeOperation = 'multiply'; g.translate(x + 74, y - 14); g.rotate(a); g.scale(1.5, .8); const m = g.createRadialGradient(0, 0, 0, 0, 0, r * 1.25); m.addColorStop(0, '#c04a34'); m.addColorStop(1, '#fff'); g.fillStyle = m; g.beginPath(); g.arc(0, 0, r * 1.25, 0, 7); g.fill(); g.restore(); });
    for (let i = 0; i < n - 1; i++) { const q = clamp(p - 1.75 - i); if (q <= 0) continue; const [x, y] = P[i], [x2, y2] = P[i + 1]; cord(g, [[x + gap - 4, y + R[i] - 6], [(x + x2) / 2 + 20 + (1 - tight) * 16, (y + R[i] + y2 - R[i + 1]) / 2], [x2 - gap, y2 - R[i + 1] + 6]], q * 4, 19, gold); }
    cord(g, [A, [lerp(A[0], P[0][0], .55) + (1 - tight) * 60, lerp(A[1], P[0][1] - R[0], .55)], [P[0][0] - gap - 6, P[0][1] - R[0] + 4]], p * 1.3, wd, gold);
    FING.forEach((f, i) => { const [x, y] = P[i]; for (let j = 0; j < 3; j++) { const q = clamp((p - .75 - i) * 3 - j); if (q > 0) turn(g, x + (j - 1) * gap, y - (j - 1) * gap * .2, R[i], a, q, wd, gold); } });
    const e = clamp((p - n - .7) * 1.4); if (e > 0) cord(g, [[P[n - 1][0] + gap, P[n - 1][1] + R[n - 1] - 6], [lerp(P[n - 1][0], Z[0], .4) - (1 - tight) * 70, lerp(P[n - 1][1], Z[1], .4)], Z], e, wd, gold);
  }
  const [rc, rg] = canvas(); // the ring he never gave: painted by hand, then it comes apart
  const ringDabs = Array.from({ length: 900 }, (_, i) => { const a = -1.9 + (i / 900) * 6.6, h = hash(i), o = hash(i * 3) - .5, r = 205 + o * 46, sh = clamp(.62 - o * 1.1 * Math.cos(a + 2.2) + .3 * Math.sin(a * 2 + .7) - Math.abs(o) * .5), c = sh > .8 && h < .5 ? [255, 238, 178] : [lerp(116, 236, sh), lerp(70, 178, sh), lerp(18, 66, sh)]; return { x: Math.cos(a) * r, y: Math.sin(a) * r * .94, a: a + 1.57 + (hash(i * 5) - .5) * .1, l: 50 + h * 30, w: 7 + h * 5, c, b: (hash(i * 7) - .5) * 14, k: h, q: -5, ang: a }; });

  const linen = grain(W, H, 3, 26), finish = varnish(), [fc, fg] = canvas(); let whole = null;
  const Q9 = w(9, /ring/), PULL = w(8, /pull/), T10 = w(10, /tighten/), EXILE = w(12, /exile/), BACK = w(13, /back/), GONE = w(14, /finished/), NOW = w(19, /pulling/);
  const s3men = { ...shots[16], i: 90, a: BACK - .45, b: L[14] + 2, A: [.57, .2, .27], B: [.57, .2, .25] }, romeEarly = { ...shots[17], i: 91, a: 0, b: L[13], A: [.55, .47, .25], B: [.62, .47, .25] };

  return async t => {
    const si = shots.findLastIndex(s => t >= s.a), s = shots[Math.max(0, si)], g = fg; g.reset(); g.lineCap = g.lineJoin = 'round'; g.fillStyle = DARK; g.fillRect(0, 0, W, H); let life = 1, wet = 1, tool = null;
    // the cords jerk the picture when they are pulled
    const kick = (a) => { const u = t - a; return u > 0 && u < .5 ? Math.exp(-u * 9) : 0; }, kk = Math.max(kick(PULL + .05), kick(T10 + .05)); if (kk > .02) g.translate(noise1(t * 31) * 26 * kk, noise1(t * 27, 4) * 30 * kk);
    if (si > 0 && t - s.a < PAINT) { const p = shots[si - 1], c = picture(g, p, t); extras(g, p, c, t, 1 - seg(t, s.a + .1, s.a + .5)); }
    const c = si === 18 && false ? null : picture(g, s, t); extras(g, s, c, t, 1);
    function extras(g, s, c, t, al) {
      if (al <= 0) return; g.save(); g.globalAlpha = al;
      if (s.o.cords) { const wrap = s.i === 8 ? ease(seg(t, s.a + .45, Math.max(s.a + 1.6, E[6] + .1))) : 1, tight = s.i === 8 ? 0 : s.i === 10 ? out3(seg(t, PULL, PULL + .16)) : s.i === 12 ? .55 : lerp(.55, 1, out3(seg(t, T10, T10 + .2))); cords(g, s, c, t, wrap, tight, s.o.gold && t > Q9 - .02 ? 1 : 0);
        if (s.o.gold) { const f = Math.sin(seg(t, Q9 - .1, Q9 + .9) * Math.PI); g.save(); g.globalCompositeOperation = 'lighter'; const [x, y] = at(s, c, .405, .672), q = g.createRadialGradient(x, y, 0, x, y, 520); q.addColorStop(0, `rgba(255,200,90,${.38 * f})`); q.addColorStop(1, 'rgba(255,180,60,0)'); g.fillStyle = q; g.fillRect(0, 0, W, H); g.restore(); } }
      if (s.o.ring) { const n = ringDabs.length, p = ease(seg(t, s.a + .5, Math.max(s.a + 1.5, E[4]))) * n, fall = seg(t, w(5, /never/) - .05, E[5] + .75); rg.clearRect(0, 0, W, H); rg.save(); rg.translate(W / 2, 800); ringDabs.forEach((q, i) => { if (i > p) return; const h = hash(i * 11), f = clamp(fall * 1.7 - h * .7), e = f * f; dab(rg, q, (h - .5) * 240 * e, e * (500 + h * 700), (h - .5) * 6 * e, 1, clamp(1.4 - e * 1.4)); }); rg.restore(); g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 22; g.shadowOffsetY = 14; g.drawImage(rc, 0, 0); g.restore();
        if (al === 1 && t < L[5] + .3) { const q = ringDabs[Math.min(n - 1, p | 0)], inn = ease(seg(t, s.a + .1, s.a + .5)), off = ease(seg(t, E[4] - .05, E[4] + .6)); tool = [W / 2 + q.x + (1 - inn) * 400 + off * 500, 800 + q.y - (1 - inn) * 500 - off * 700, inn * (1 - off), '#e8b23e']; } }
      if (s.o.loose) { // nothing is left of the cords but a memory, and it slips off
        const f = ease(seg(t, NOW - .15, NOW + 1.1)), a = ease(seg(t, L[19] + .5, L[19] + 1.2)) * (1 - seg(t, NOW + .6, NOW + 1.2));
        if (a > 0) { g.globalAlpha = al * a * .95; const F = [[.2655, .4335, .0085], [.2585, .4498, .0085], [.2575, .4668, .0085], [.2645, .4832, .0075]], u = W / c[2]; F.forEach(([x, y, r], i) => { const [X, Y] = at(s, c, x, y), d = clamp(f * 1.5 - (3 - i) * .16) ** 2, R = r * u * (1.05 + d * .5); for (let j = 0; j < 2; j++) { g.save(); g.translate(X + 24 + j * 24 - d * 150, Y + d * (620 + i * 40)); g.rotate(-d * (1.2 + i * .3)); turn(g, 0, 0, R, Math.PI, 1, 19, 0); g.restore(); }
            if (i < 3 && f < .02) { const [x2, y2] = at(s, c, F[i + 1][0], F[i + 1][1]); cord(g, [[X + 26, Y + R - 5], [x2 + 44, y2 - F[i + 1][2] * u + 5]], 1, 16); } }); } }
      g.restore();
    }
    if (s.i === 16) { const f = seg(t, EXILE - .35, L[13] - .1); if (f > 0) { picture(g, romeEarly, t); falling(g, s, t, (q, h, v) => { const e = clamp(f * 1.75 - .75 * (1 - q.x / v.cw) * .6 - h * .4) ** 2; return [e * (900 + h * 900), -e * (200 + h * 500) + Math.sin(e * 6 + h * 9) * 60 * e, (h - .5) * 5 * e, 1.5 - e * 1.6]; }); life = .5; } }
    if (s.i === 17) { // he is painted back into Rome, and then the page goes dark
      if (t > s3men.a) picture(g, s3men, t);
      const f = seg(t, GONE - .2, E[14] + .5); if (f > 0) { g.fillStyle = `rgba(17,12,8,${ease(f * 1.5)})`; g.fillRect(-60, -60, W + 120, H + 120); falling(g, s3men, t, (q, h, v) => { const e = clamp(f * 1.6 - h * .6) ** 2; return [(h - .5) * 160 * e, e * (900 + h * 1100), (h - .5) * 4 * e, 1.35 - e * 1.4]; }); life = 1 - f; } }
    if (s.i === 18) { // she goes on painting: the brush in her hand is the one making the picture
      const u = t - s.a, inn = ease(seg(u, .1, .5)), off = ease(seg(u, 1.05, 1.7)), [x, y] = at(s, c, .1, .135); tool = [x + Math.sin(u * 7) * 60 * (1 - off) + off * 700 + (1 - inn) * 500, y + Math.cos(u * 5) * 50 - off * 700 - (1 - inn) * 500, .7 * inn * (1 - off), '#b98a5a']; }
    if (s.i === 19) { const u = t - s.a, off = ease(seg(u, 1.3, 2)); if (off < 1) tool = [560 + Math.sin(u * 6) * 280 + off * 700, 380 + u * 520 - off * 900, .8 * (1 - off), '#3b63b8']; }
    // last: back to the whole painting, on the wall
    const e = ease(seg(t, endcard, endcard + .9));
    if (e > 0) { const im = pic.judith, AR = im.height / im.width; if (!whole) { const [c, q] = canvas(W, Math.round(W * AR)); q.imageSmoothingQuality = 'high'; q.drawImage(im, 0, 0, W, W * AR); whole = c; }
      const c0 = cam(s, endcard), cw = Math.exp(lerp(Math.log(c0[2]), Math.log(1.16), e)), z = W / cw, k = clamp((cw - c0[2]) / (1.16 - c0[2])), cx = lerp(c0[0], .5, k), cy = lerp(c0[1], .5, k), y = lerp(FY, 890, e); g.save(); g.fillStyle = '#1b130c'; g.fillRect(0, 0, W, H); const x0 = W / 2 - cx * z, y0 = y - cy * z * AR; g.drawImage(z > W * 1.5 ? im : whole, x0, y0, z, z * AR);
      for (const [i, c] of [[-6, '#5a3d12'], [-16, '#e9c66a'], [-34, '#a87a24'], [-52, '#f6df9a'], [-60, '#6c4a16']]) { g.strokeStyle = c; g.lineWidth = i === -34 ? 26 : 10; g.strokeRect(x0 + i, y0 + i, z - 2 * i, z * AR - 2 * i); } g.restore(); life *= 1 - e; }
    out.drawImage(finish([fc], { t, life: life * .8, wet }), 0, 0);
    if (tool) brush(out, ...tool);
    out.globalAlpha = .1; out.globalCompositeOperation = 'overlay'; out.drawImage(linen, 0, 0); out.globalAlpha = 1; out.globalCompositeOperation = 'source-over';
    vignette(out, .5, .55, '8,6,3');
    { const q = out.createLinearGradient(0, 1290, 0, 1660); q.addColorStop(0, 'rgba(12,9,5,0)'); q.addColorStop(.5, 'rgba(12,9,5,.72)'); q.addColorStop(1, 'rgba(12,9,5,.82)'); out.globalAlpha = 1 - e; out.fillStyle = q; out.fillRect(0, 1290, W, H - 1290); out.globalAlpha = 1; }
    const hk = 1 - ease(seg(t, L[2] - .5, L[2] - .2)); if (hk > 0) { const q = out.createLinearGradient(0, 0, 0, 520); q.addColorStop(0, 'rgba(12,9,5,.75)'); q.addColorStop(1, 'rgba(12,9,5,0)'); out.globalAlpha = hk; out.fillStyle = q; out.fillRect(0, 0, W, 520); out.globalAlpha = 1; centered(out, 'LOOK AT', 338, { font: 'Cormorant', size: 84, a: hk, spacing: 6 }); centered(out, 'HER HANDS', 458, { font: 'Cormorant', size: 136, a: hk, spacing: 4, color: '#f6dc98' }); }
    if (e > 0) centered(out, 'decoded.', 1766, { font: 'Cormorant', size: 100, a: e });
    mark(out, 'davinci decode', { font: 'Cormorant', size: 32, color: 'rgba(240,212,142,.9)' });
    captions(out, S, t, { font: 'Cormorant', size: 88, y: 1500, until: endcard });
  };
}
