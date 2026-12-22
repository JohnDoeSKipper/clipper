// Four very different scenes described once, as shapes with a tone, so any drawing style can render them.
// A shape: { p: outline points, t: lightness 0..1, a: accent, f: inner lines, h: height above the ground plane }
import { W, H, clamp, lerp, ease, out3, seg, hash, noise1 } from './lib.js';
const TAU = Math.PI * 2, D = Math.PI / 180;

export function smooth(pts, closed = true, n = 6) { // Catmull-Rom through points
  const L = pts.length, out = [], at = i => closed ? pts[(i + L * 2) % L] : pts[clamp(i, 0, L - 1)];
  for (let i = 0; i < (closed ? L : L - 1); i++) { const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)]; for (let k = 0; k < n; k++) { const u = k / n, m = j => .5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3); out.push([m(0), m(1)]); } }
  if (!closed) out.push(pts[L - 1]); return out;
}
export const ell = (x, y, a, b = a, rot = 0, n = 40, a0 = 0, a1 = TAU) => Array.from({ length: n }, (_, i) => { const q = a0 + (a1 - a0) * i / (a1 - a0 > 6.2 ? n : n - 1), u = Math.cos(q) * a, v = Math.sin(q) * b; return [x + u * Math.cos(rot) - v * Math.sin(rot), y + u * Math.sin(rot) + v * Math.cos(rot)]; });
export const box = (x, y, w, h, r = 6) => { const o = []; for (const [cx, cy, a] of [[x + w - r, y + r, -90], [x + w - r, y + h - r, 0], [x + r, y + h - r, 90], [x + r, y + r, 180]]) for (let k = 0; k <= 4; k++) { const q = (a + k * 22.5) * D; o.push([cx + Math.cos(q) * r, cy + Math.sin(q) * r]); } return o; };
// a limb: a centre line with a thickness at each joint, rounded where it bends
export function limb(j, r) {
  const c = []; if (j.length === 2) for (let k = 0; k <= 8; k++) c.push([lerp(j[0][0], j[1][0], k / 8), lerp(j[0][1], j[1][1], k / 8), lerp(r[0], r[1], k / 8)]);
  else { const m = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)], A = m(j[0], j[1], .72), B = m(j[1], j[2], .28); for (let k = 0; k <= 6; k++) c.push([...m(j[0], A, k / 6), lerp(r[0], lerp(r[0], r[1], .8), k / 6)]); for (let k = 1; k <= 8; k++) { const u = k / 8, p = m(m(A, j[1], u), m(j[1], B, u), u); c.push([...p, r[1] * (1 + .06 * Math.sin(u * Math.PI))]); } for (let k = 1; k <= 6; k++) c.push([...m(B, j[2], k / 6), lerp(r[1], r[2], k / 6)]); }
  const a = [], b = []; c.forEach(([x, y, q], i) => { const [x0, y0] = c[Math.max(0, i - 1)], [x1, y1] = c[Math.min(c.length - 1, i + 1)], l = Math.hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / l, ny = (x1 - x0) / l; a.push([x + nx * q, y + ny * q]); b.push([x - nx * q, y - ny * q]); });
  const cap = (p, q, s) => { const cx = (p[0] + q[0]) / 2, cy = (p[1] + q[1]) / 2, rr = Math.hypot(p[0] - q[0], p[1] - q[1]) / 2, an = Math.atan2(p[1] - cy, p[0] - cx); return Array.from({ length: 5 }, (_, i) => { const w = an + s * Math.PI * (i + 1) / 6; return [cx + Math.cos(w) * rr, cy + Math.sin(w) * rr]; }); };
  const n = a.length - 1; return [...a, ...cap(a[n], b[n], -1), ...b.reverse(), ...cap(b[n], a[0], -1)];
}
const HEAD = [[-.06, -.56], [.14, -.53], [.29, -.42], [.355, -.27], [.36, -.15], [.335, -.075], [.375, .0], [.455, .085], [.44, .125], [.365, .135], [.4, .185], [.385, .215], [.355, .222], [.392, .25], [.375, .295], [.345, .315], [.372, .37], [.345, .435], [.255, .465], [.1, .41], [-.03, .3], [-.12, .33], [-.27, .3], [-.38, .14], [-.43, -.08], [-.4, -.3], [-.27, -.48]];
const HAIR = {
  short: [[.33, -.3], [.36, -.42], [.24, -.6], [0, -.68], [-.27, -.6], [-.46, -.38], [-.49, -.08], [-.4, .15], [-.27, .27], [-.2, .12], [-.1, .1], [-.06, -.1], [.02, -.12], [.05, -.28], [.2, -.3]],
  bald: [[-.44, -.14], [-.5, .04], [-.42, .22], [-.28, .33], [-.17, .24], [-.12, .1], [-.09, -.06], [-.18, -.15], [-.3, -.2]],
  curls: [[.36, -.24], [.43, -.38], [.33, -.55], [.17, -.62], [.02, -.74], [-.16, -.68], [-.33, -.64], [-.44, -.48], [-.55, -.33], [-.5, -.14], [-.54, .04], [-.42, .16], [-.36, .3], [-.24, .22], [-.13, .14], [-.07, -.06], [.03, -.14], [.08, -.28], [.22, -.27]],
  bun: [[.32, -.3], [.3, -.47], [.12, -.62], [-.14, -.65], [-.3, -.6], [-.42, -.76], [-.62, -.72], [-.68, -.52], [-.54, -.36], [-.5, -.14], [-.4, .12], [-.26, .2], [-.12, .04], [0, -.16], [.16, -.27]],
  long: [[.32, -.3], [.28, -.5], [.06, -.65], [-.22, -.62], [-.45, -.42], [-.54, -.1], [-.56, .25], [-.62, .6], [-.42, .78], [-.18, .7], [-.12, .4], [-.12, .08], [0, -.14], [.16, -.26]],
};
const BEARD = { full: [[-.1, .02], [-.02, .12], [.1, .17], [.25, .13], [.37, .14], [.42, .2], [.4, .27], [.42, .42], [.4, .62], [.3, .82], [.18, .9], [.1, .76], [0, .62], [-.08, .4], [-.12, .2]], short: [[-.1, .04], [0, .2], [.14, .24], [.28, .15], [.38, .15], [.41, .2], [.4, .3], [.41, .44], [.3, .56], [.12, .52], [-.02, .4], [-.1, .24]] };
export function head(x, y, s, dir, tilt, o = {}) { // x, y: middle of the head
  const ca = Math.cos(tilt * D), sa = Math.sin(tilt * D), at = ([u, v]) => { const a = u * ca - v * sa, b = u * sa + v * ca; return [x + a * s * dir, y + b * s]; }, map = (p, n = 5) => smooth(p, true, n).map(at), line = p => smooth(p, false, 5).map(at), out = [];
  const skin = o.skin ?? .8, blink = o.blink || 0;
  out.push({ p: map(HEAD), t: skin, h: 3, f: [line(blink ? [[.17, -.03], [.23, -.015], [.3, -.03]] : [[.15, -.06], [.22, -.1], [.3, -.065]]), line([[.13, -.17], [.22, -.215], [.325, -.185]]), line([[.355, .222], [.3, .225], [.25, .245 + (o.sad ? .03 : 0)]]), line([[.37, .125], [.33, .1]])] });
  if (!blink) out.push({ p: ell(...at([.255, -.05]), s * .032, s * .038, 0, 14), t: .08, h: 0, tiny: 1 });
  if (o.beard) out.push({ p: map(BEARD[o.beard]), t: o.hair ?? .3, h: 2, f: o.beard === 'full' ? [line([[.05, .3], [.12, .5], [.16, .74]]), line([[.18, .3], [.24, .5], [.24, .72]]), line([[.3, .32], [.34, .5], [.31, .66]])] : [] });
  if (o.cut) out.push({ p: map(HAIR[o.cut]), t: o.hair ?? .25, h: 2, f: o.cut === 'bald' ? [] : [line([[.2, -.45], [0, -.52], [-.2, -.46]]), line([[-.05, -.35], [-.24, -.32], [-.36, -.18]])] });
  out.push({ p: map([[-.05, -.09], [-.12, -.1], [-.15, 0], [-.11, .12], [-.05, .13], [-.03, .03]], 4), t: skin * .93, h: 1, small: 1 });
  if (o.hat) out.push(...o.hat(map, line)); return out;
}
const go = ([x, y], a, l, dir) => [x + Math.sin(a * D) * l * dir, y + Math.cos(a * D) * l]; // 0 = straight down, 90 = forward
export function hand([x, y], a, s, dir, kind = 'open', skin = .8, h = 2) {
  const map = p => smooth(p, true, 4).map(([u, v]) => { const q = -a * D * dir, X = u * dir; return [x + (X * Math.cos(q) - v * Math.sin(q)) * s, y + (X * Math.sin(q) + v * Math.cos(q)) * s]; }); // v runs along the arm
  const P = { open: [[-.13, -.05], [-.15, .16], [-.14, .36], [-.09, .56], [-.03, .58], [.0, .42], [.02, .6], [.08, .57], [.08, .4], [.12, .5], [.16, .46], [.14, .28], [.24, .26], [.28, .18], [.18, .12], [.13, -.05]], point: [[-.13, -.05], [-.16, .16], [-.14, .32], [-.06, .36], [.03, .33], [.06, .5], [.08, .7], [.13, .7], [.15, .48], [.14, .26], [.2, .2], [.16, .08], [.12, -.05]], fist: [[-.13, -.05], [-.17, .12], [-.15, .3], [-.02, .37], [.12, .33], [.18, .2], [.16, .06], [.12, -.05]] }[kind];
  return { p: map(P), t: skin, h, small: 1 };
}
// a person seen from the side. Angles are absolute: 0 hangs down, 90 points where they face, 180 up.
export function person(o) {
  const { x, y, s = 100, dir = 1, lean = 4, tilt = 0, neck = 8, arms = [[10, 20], [-6, 12]], legs = [[4, 0], [-6, -10]], hands = ['open', 'open'], wear = 'shirt', top = .45, low = .25, skin = .8, foot = [0, 0], a } = o, out = [];
  const hip = [x, y], up = (p, a, l) => [p[0] + Math.sin(a * D) * l * dir, p[1] - Math.cos(a * D) * l], chest = up(hip, lean, 1.55 * s), nk = up(hip, lean * 1.15, 2.15 * s), hd = up(nk, lean + neck, .62 * s), sh = up(hip, lean * 1.1, 1.88 * s);
  const legJ = ([a, b]) => { const k = go(hip, a, 1.95 * s, dir); return [hip, k, go(k, b, 1.85 * s, dir)]; }, armJ = ([a, b]) => { const e = go(sh, a, 1.35 * s, dir); return [sh, e, go(e, b, 1.2 * s, dir)]; };
  const robe = wear === 'robe' || wear === 'long', bare = wear === 'robe', lw = robe ? [.2, .17, .11] : [.4, .3, .19];
  const shoe = (p, ang, t, far) => { const map = q => smooth(q, true, 4).map(([u, v]) => { const w = -ang * D * dir, X = u * dir; return [p[0] + (X * Math.cos(w) - v * Math.sin(w)) * s, p[1] + (X * Math.sin(w) + v * Math.cos(w)) * s]; }); return { p: map([[-.2, -.1], [-.24, .1], [-.2, .24], [.1, .25], [.5, .25], [.62, .18], [.52, .06], [.28, -.02], [.18, -.12]]), t, h: 1.5, small: 1, far }; };
  const arm = (i, far) => { const j = armJ(arms[i]), sl = wear === 'tee' || bare ? .5 : 1, r = sl === 1 ? [.27, .22, .17] : [.2, .17, .11], T = sl === 1 ? top : skin; out.push({ p: limb(j, r.map(v => v * s)), t: T * (far ? .8 : 1), h: far ? 1 : 3, a: far ? 0 : a, f: sl === 1 && !far ? [[lerp(j[0][0], j[1][0], .8), lerp(j[0][1], j[1][1], .8) - s * .05], [lerp(j[1][0], j[2][0], .15) + .1 * s * dir, lerp(j[1][1], j[2][1], .15)]].length ? [] : [] : [] }); if (wear === 'tee') { const q = [j[0], [lerp(j[0][0], j[1][0], .62), lerp(j[0][1], j[1][1], .62)]]; out.push({ p: limb(q, [.3 * s, .27 * s]), t: top * (far ? .8 : 1), h: 3, a: far ? 0 : a }); } out.push(hand(j[2], arms[i][1], s * .92, dir, hands[i], skin * (far ? .85 : 1), far ? 1 : 3)); if (sl === 1) out.push({ p: limb([[lerp(j[1][0], j[2][0], .86), lerp(j[1][1], j[2][1], .86)], [lerp(j[1][0], j[2][0], 1.02), lerp(j[1][1], j[2][1], 1.02)]], [.175 * s, .185 * s]), t: top * (far ? .7 : .85), h: far ? 1 : 3, small: 1, a: far ? 0 : a }); };
  const leg = (i, far) => { const j = legJ(legs[i]); out.push(shoe([j[2][0], j[2][1] - .02 * s], foot[i], robe ? skin * .9 : .15, far)); out.push({ p: limb(j, lw.map(v => v * s)), t: (robe ? skin : low) * (far ? .72 : 1), h: far ? 1 : 2, f: robe || far ? [] : [smooth([[lerp(j[0][0], j[1][0], .75), lerp(j[0][1], j[1][1], .75)], [j[1][0] - .05 * s * dir, j[1][1] + .02 * s], [lerp(j[1][0], j[2][0], .2), lerp(j[1][1], j[2][1], .2)]], false, 4)] }); return j; };
  if (o.back) out.push(...o.back({ sh, hip, chest, nk, s, dir }));
  arm(1, 1); const B = leg(1, 1), A = leg(0, 0);
  if (robe) { // cloth falling over the legs
    const k = A[1], f = A[2], bk = B[1], bf = B[2], sit = Math.abs(legs[0][0]) > 45, hem = o.hem ?? .8, q = [lerp(k[0], f[0], hem), lerp(k[1], f[1], hem)], q2 = [lerp(bk[0], bf[0], hem), lerp(bk[1], bf[1], hem)], sw = (o.sway || 0) * s;
    const L = dir; const p = sit ? [[hip[0] - .5 * s * L, hip[1] - .35 * s], [hip[0] + .1 * s * L, hip[1] - .52 * s], [lerp(hip[0], k[0], .6), lerp(hip[1], k[1], .6) - .4 * s], [k[0] + .22 * s * L, k[1] - .28 * s], [k[0] + .36 * s * L, k[1] + .1 * s], [q[0] + .32 * s * L, q[1]], [q[0] + .34 * s * L + sw, q[1] + .1 * s], [lerp(q[0], q2[0], .5), q[1] + .16 * s], [q2[0] - .3 * s * L, q[1] + .06 * s], [lerp(hip[0], k[0], .5), lerp(hip[1], q[1], .62)], [hip[0] - .42 * s * L, hip[1] + .34 * s], [hip[0] - .62 * s * L, hip[1] + .1 * s]]
      : [[hip[0] + .42 * s * L, hip[1] - .4 * s], [hip[0] + .5 * s * L, hip[1] + .4 * s], [Math.max(k[0] * L, bk[0] * L) * L + .36 * s * L, k[1]], [Math.max(q[0] * L, q2[0] * L) * L + .36 * s * L + sw, q[1] + .04 * s], [lerp(q[0], q2[0], .5) + sw, q[1] + .14 * s], [Math.min(q[0] * L, q2[0] * L) * L - .4 * s * L + sw * 1.4, q[1] + .02 * s], [Math.min(k[0] * L, bk[0] * L) * L - .4 * s * L + sw * .5, k[1]], [hip[0] - .48 * s * L, hip[1] + .3 * s], [hip[0] - .44 * s * L, hip[1] - .4 * s]];
    const F = sit ? [0, 1, 2].map(i => smooth([[hip[0] - (.2 - i * .2) * s * L, hip[1] - (.1 + i * .08) * s], [lerp(hip[0], k[0], .55 + i * .1), lerp(hip[1], k[1], .6) + (.1 - i * .12) * s], [k[0] + (-.02 + i * .1) * s * L, k[1] + .3 * s], [q[0] + (-.1 + i * .16) * s * L, q[1] - .05 * s]], false, 6)) : [-.26, -.04, .18].map((v, i) => smooth([[hip[0] + v * .8 * s * L, hip[1] - .2 * s], [lerp(hip[0], q[0], .5) + v * 1.1 * s * L, lerp(hip[1], q[1], .5)], [lerp(q[0], q2[0], .5) + v * 1.5 * s * L + sw, q[1] - .02 * s]], false, 6));
    out.push({ p: smooth(p, true, 5), t: low, h: 2.5, f: F, a: o.a2 }); }
  // body
  const px = (p, u, v) => [p[0] + (Math.cos(lean * D) * u * dir + Math.sin(lean * D) * v * dir) * s, p[1] + (Math.sin(lean * D) * u - Math.cos(lean * D) * v) * s];
  out.push({ p: limb([px(nk, -.05, -.25), px(nk, .02, .32)], [.21 * s, .17 * s]), t: skin * .9, h: 1.5, small: 1 });
  const torso = smooth([px(hip, .36, -.25), px(hip, .4, .2), px(hip, .36, .7), px(hip, .47, 1.35), px(hip, .36, 1.88), px(hip, .13, 2.16), px(hip, -.17, 2.18), px(hip, -.42, 1.95), px(hip, -.5, 1.4), px(hip, -.4, .75), px(hip, -.43, .1), px(hip, -.38, -.3)], true, 5);
  out.push({ p: torso, t: bare ? skin : top, h: 3, a, f: bare ? [smooth([px(hip, .4, 1.25), px(hip, .2, 1.12), px(hip, 0, 1.2)], false, 4), smooth([px(hip, .22, 1.02), px(hip, .24, .5)], false, 4)] : [smooth([px(hip, .3, .25), px(hip, .05, .36), px(hip, -.25, .22)], false, 4), smooth([px(hip, .4, .95), px(hip, .2, .8), px(hip, .1, .55)], false, 4)] });
  if (bare) out.push({ p: smooth([px(hip, .42, -.3), px(hip, .46, .3), px(hip, .2, .62), px(hip, -.12, 1.15), px(hip, -.2, 2.0), px(hip, -.36, 2.12), px(hip, -.52, 1.85), px(hip, -.56, 1.2), px(hip, -.5, .5), px(hip, -.52, -.3)], true, 5), t: low, h: 3, a: o.a2, f: [smooth([px(hip, -.3, 1.9), px(hip, -.34, 1.1), px(hip, .05, .2)], false, 5), smooth([px(hip, -.42, 1.7), px(hip, -.44, .9), px(hip, -.15, 0)], false, 5)] });
  if (wear === 'hoodie') out.push({ p: smooth([px(nk, .2, -.12), px(nk, .02, .1), px(nk, -.22, .14), px(nk, -.46, -.05), px(nk, -.5, -.36), px(nk, -.2, -.42), px(nk, .1, -.32)], true, 5), t: top * .85, h: 3, a });
  if (wear === 'long') out.push({ p: smooth([px(hip, .4, .02), px(hip, .42, .16), px(hip, 0, .2), px(hip, -.42, .14), px(hip, -.42, 0), px(hip, 0, .04)], true, 4), t: .7, h: 1, small: 1 });
  out.push(...head(hd[0], hd[1], s * 1.04, dir, lean * .4 + tilt, { skin, ...o.head }));
  if (o.mid) out.push(...o.mid({ sh, hip, nk, s, dir, px, armJ }));
  arm(0, 0); if (o.front) out.push(...o.front({ sh, hip, nk, s, dir, px, end: armJ(arms[0])[2] })); return out;
}

const GROUND = 470, floor = (y = GROUND, t = .42) => ({ p: [[-900, y], [-300, y - 3], [300, y + 3], [900, y], [900, 1300], [-900, 1300]], t, h: .6, big: 1, ground: 1 });
const line = (...p) => smooth(p, false, 6);

export const SCENES = [
  { tag: 'an ancient story', dur: 3.4, cam: [.97, 6, 0], draw(t, u) { // Alexander offers Diogenes anything he wants. "Stand out of my light."
    const o = [], k = ease(seg(t, .5, 1.5)), sway = Math.sin(t * 1.7) * .07, wave = Math.sin(t * 5) * 7 * k;
    o.push({ p: ell(272, -430, 150, 150), t: .97, a: 2, h: 1.2, sun: 1 });
    o.push({ p: smooth([[-900, 300], [-620, 180], [-300, 230], [0, 150], [300, 235], [620, 170], [900, 260], [900, 700], [-900, 700]], true, 5), t: .55, h: .4, big: 1, back: 1 });
    for (let i = 0; i < 4; i++) o.push({ p: box(-110 + i * 62, 40, 24, 150, 3), t: .7, h: .5, back: 1, small: 1 }); o.push({ p: [[-140, 40], [5, -30], [150, 40]], t: .72, h: .5, back: 1, small: 1 }); o.push({ p: box(-140, 34, 292, 20, 3), t: .64, h: .5, back: 1, small: 1 });
    o.push(floor());
    o.push({ p: smooth([[-560, 60], [-420, -20], [-250, -10], [-150, 60], [-118, 220], [-150, 400], [-250, 472], [-420, 480], [-580, 440], [-650, 250]], true, 7), t: .5, h: 4, f: [line([-430, -16], [-370, 220], [-430, 478]), line([-530, 40], [-480, 240], [-540, 456]), line([-300, -8], [-236, 220], [-300, 470])] });
    o.push({ p: ell(-196, 232, 78, 222, .06), t: .66, h: 1.5 }, { p: ell(-186, 234, 58, 186, .06), t: .1, h: -2 });
    o.push(...person({ x: -176, y: 372, s: 118, lean: 7, tilt: -14, neck: 14, wear: 'robe', low: .74, skin: .78, legs: [[86, 12], [78, -4]], arms: [[lerp(30, 66, k), lerp(60, 142, k) + wave], [22, 62]], hands: ['open', 'open'], hem: .72, head: { cut: 'bald', beard: 'full', hair: .9, blink: t % 2.4 < .12 } }));
    o.push(...person({ x: 352, y: 62, s: 122, dir: -1, lean: 3, tilt: 9, neck: 12, wear: 'long', top: .3, low: .34, skin: .8, hem: .5, sway, legs: [[7, 2], [-9, -8]], arms: [[lerp(24, 14, k), lerp(66, 34, k)], [-8, 14]], a: 0, head: { cut: 'curls', hair: .34, blink: t % 2.9 < .1, hat: (m, l) => [{ p: m([[-.4, -.2], [-.2, -.36], [.1, -.4], [.33, -.34], [.34, -.28], [.1, -.33], [-.18, -.29], [-.4, -.12]], 4), t: .9, a: 2, h: 1.5, small: 1 }] },
      back: ({ nk, hip, s }) => [{ p: smooth([[nk[0] + 10, nk[1] + 20], [nk[0] + 66, nk[1] + 40], [hip[0] + 92, hip[1] - 40], [hip[0] + 130 + sway * 200, hip[1] + 180], [hip[0] + 170 + sway * 420, hip[1] + 350], [hip[0] + 60 + sway * 300, hip[1] + 372], [hip[0] - 20, hip[1] + 300], [hip[0] - 10, hip[1]]], true, 6), t: .5, a: 1, h: 2, f: [line([nk[0] + 50, nk[1] + 60], [hip[0] + 66, hip[1] + 60], [hip[0] + 104 + sway * 360, hip[1] + 340]), line([nk[0] + 30, nk[1] + 60], [hip[0] + 30, hip[1] + 80], [hip[0] + 40 + sway * 300, hip[1] + 340])] }] }));
    return o; } },
  { tag: 'modern life', dur: 3.2, cam: [1, -92, 10], draw(t) { // two in the morning, one more scroll
    const o = [], nod = Math.sin(t * 1.1) * 2, y = 268;
    o.push({ p: box(-430, -560, 380, 470, 8), t: .24, h: -1, back: 1 }, { p: ell(-300, -430, 58), t: .95, h: 1, back: 1 }, { p: ell(-276, -442, 50), t: .24, h: 0, back: 1, small: 1 });
    [[-400, 120, 170], [-300, 90, 220], [-200, 110, 130], [-130, 74, 260]].forEach(([x, w, h], i) => o.push({ p: box(x - 24, -98 - h, w, h, 2), t: .13, h: .6, back: 1, small: 1 })); for (let i = 0; i < 9; i++) o.push({ p: box(-405 + (i * 73) % 330, -130 - (i * 47) % 120, 15, 20, 1), t: hash(i + Math.floor(t * .8)) > .4 ? .9 : .2, a: hash(i + Math.floor(t * .8)) > .4 ? 2 : 0, h: .3, back: 1, tiny: 1 });
    o.push({ p: box(-446, -110, 412, 26, 4), t: .7, h: 1, back: 1, small: 1 }, { p: box(-254, -560, 16, 452, 2), t: .7, h: 1, back: 1, small: 1 }); for (const q of o) q.p = q.p.map(([x, y]) => [x + 84, y]);
    o.push(floor(GROUND, .34));
    o.push({ p: box(-640, 200, 60, 276, 14), t: .3, h: 2 }, { p: box(-600, 392, 860, 60, 10), t: .28, h: 2 }, { p: smooth([[-590, 300], [-300, 286], [100, 292], [250, 300], [272, 350], [250, 404], [-590, 404]], true, 5), t: .8, h: 3, f: [line([-560, 366], [-200, 352], [220, 362])] }, { p: smooth([[-580, 250], [-480, 216], [-392, 240], [-376, 292], [-480, 312], [-580, 306]], true, 5), t: .92, h: 2, f: [line([-540, 262], [-480, 270], [-430, 260])] });
    o.push({ p: smooth([[-360, 300], [-250, 252], [-130, 262], [-20, 296], [40, 380], [20, 452], [-120, 462], [-200, 430], [-340, 440], [-392, 370]], true, 6), t: .55, h: 3, f: [line([-330, 340], [-220, 320], [-120, 400]), line([-240, 290], [-120, 320], [-40, 420])] });
    const ph = [250, 34 + nod];
    o.push(...person({ x: 60, y, s: 124, lean: 24 + nod * .4, tilt: 20 + nod, neck: 24, wear: 'hoodie', top: .42, low: .22, skin: .82, legs: [[84, 6], [76, -6]], arms: [[34, 112 + Math.sin(t * 6) * 1.6], [28, 104]], hands: ['fist', 'fist'], a: 1, head: { cut: 'short', hair: .16, blink: t % 2.6 < .1, sad: 1 },
      front: ({ end: [x, y] }) => { ph[0] = x + 32; ph[1] = y - 30; const c = Math.cos(-.34), s = Math.sin(-.34); return [{ p: box(-20, -78, 26, 150, 7).map(([u, v]) => [ph[0] + u * c - v * s, ph[1] + u * s + v * c]), t: .98, a: 2, h: 2, glow: 1 }]; } }));
    for (let i = 0; i < 7; i++) { const q = (t * .34 + i / 7) % 1, z = Math.sin(q * Math.PI), x = ph[0] + 24 + Math.sin(i * 2.3 + q * 3) * 74 + q * 20, y = ph[1] - 40 - q * 620, r = 34 * z + 4; if (z < .1) continue; o.push(i % 2 ? { p: smooth([[x, y + r * .9], [x - r, y - r * .1], [x - r * .55, y - r * .8], [x, y - r * .35], [x + r * .55, y - r * .8], [x + r, y - r * .1]], true, 5), t: .9, a: 2, h: 1.5, small: 1 } : { p: [...box(x - r * 1.2, y - r * .8, r * 2.4, r * 1.5, r * .4)], t: .86, h: 1.5, small: 1, f: [line([x - r * .7, y - r * .3], [x + r * .7, y - r * .3]), line([x - r * .7, y + r * .2], [x + r * .3, y + r * .2])] }); }
    return o; } },
  { tag: 'a psychology study', dur: 3.4, cam: [.82, -46, 20], draw(t) { // which line matches? Everyone gives the same wrong answer, and one person has to choose
    const o = []; o.push(floor(GROUND, .38));
    o.push({ p: box(-330, -640, 200, 380, 6), t: .93, h: 2 }, { p: box(-60, -640, 390, 380, 6), t: .93, h: 2 });
    o.push({ p: box(-238, -560, 17, 236, 2), t: .1, h: 1, small: 1 }); [[20, 150], [128, 236], [236, 292]].forEach(([x, h], i) => o.push({ p: box(x, -324 - h, 17, h, 2), t: .1, a: i === 1 ? 2 : 0, h: 1, small: 1 }));
    const cut = ['short', 'bun', 'curls', 'short', 'long'], tone = [.5, .62, .36, .56, .5], sk = [.82, .5, .74, .4, .86], hr = [.2, .3, .75, .1, .3];
    for (let i = 0; i < 5; i++) { const x = -430 + i * 196, me = i === 4, up = out3(seg(t, .35 + i * .28, .75 + i * .28)), mine = ease(seg(t, 1.7, 2.2)) * .42 + noise1(t * 2.4) * .05 * seg(t, 1.7, 2.2), q = me ? mine : up, bx = x, by = 246;
      o.push({ p: box(bx - 66, by + 8, 118, 26, 6), t: .3, h: 1.5, small: 1 }, { p: box(bx - 56, by + 30, 15, 196, 3), t: .26, h: 1, small: 1 }, { p: box(bx + 28, by + 30, 15, 196, 3), t: .26, h: 1, small: 1 }, { p: box(bx - 72, by - 190, 17, 210, 5), t: .3, h: 1, small: 1 });
      o.push(...person({ x: bx, y: by - 26, s: 92, lean: 3 + (me ? 5 * q : 0), tilt: me ? lerp(4, -4 + Math.sin(t * 3) * 5, seg(t, .6, 1)) : -6 * q, neck: 6, wear: i === 1 ? 'tee' : 'shirt', top: tone[i], low: .2, skin: sk[i], legs: [[84, 2], [78, -8]], arms: [[lerp(28, 152, q), lerp(70, 172, q)], [22, 66]], hands: ['open', 'open'], a: me ? 1 : 0, head: { cut: cut[i], hair: hr[i], blink: (t + i * .7) % 2.7 < .1, sad: me } })); }
    return o; } },
  { tag: 'an abstract idea', dur: 3.8, cam: [.86, 6, 40], draw(t) { // the maze inside a mind, and the small part of us that walks it with a light
    const o = [], S = 1180, cx = -20, cy = 10, h = head(cx, cy, S, 1, 0, { skin: .62, blink: 1 }); o.push({ p: smooth([[-350, 330], [-330, 480], [-350, 640], [-620, 760], [-900, 900], [-900, 1300], [900, 1300], [700, 900], [300, 760], [150, 640], [120, 480], [60, 330], [-140, 270]], true, 6), t: .5, h: 2, big: 1 });
    h[0].h = 5; h[0].big = 1; o.push(h[0]);
    // the open mind: rings of wall with gaps, slowly turning
    const mx = -95, my = -270, R = [312, 246, 180, 114]; o.push({ p: ell(mx, my, 340, 322, 0, 80), t: .16, h: -3 });
    const turn = [t * .16, -t * .22 + 1, t * .3 + 2.4, -t * .4 + .6], gap = .42;
    R.forEach((r, i) => { const a0 = turn[i] + gap / 2, a1 = turn[i] + TAU - gap / 2; o.push({ p: [...ell(mx, my, r, r * .95, 0, 70, a0, a1 - .02), ...ell(mx, my, r - 26, (r - 26) * .95, 0, 70, a0, a1 - .02).reverse()], t: .8, h: 4 }); for (let k = 0; k < 2; k++) { const a = turn[i] + 1.5 + k * 2.3, r1 = r - 24, r0 = (R[i + 1] ?? 70) + 2; if (i < 3) o.push({ p: [[mx + Math.cos(a) * r1, my + Math.sin(a) * r1 * .95], [mx + Math.cos(a + .06) * r1, my + Math.sin(a + .06) * r1 * .95], [mx + Math.cos(a + .1) * r0, my + Math.sin(a + .1) * r0 * .95], [mx + Math.cos(a) * r0, my + Math.sin(a) * r0 * .95]], t: .72, h: 3.5, small: 1 }); } });
    const w = Math.sin(t * 5.4), px = mx - 8, py = my + 36; o.push({ p: ell(mx + 40, my - 2, 74, 72), t: .96, a: 2, h: .5, glow: 1 });
    o.push(...person({ x: px, y: py, s: 27, lean: 8, tilt: 0, wear: 'shirt', top: .3, low: .2, skin: .5, legs: [[22 * w, 22 * w - 12], [-22 * w, -22 * w - 12]], arms: [[62, 100], [-14 * w, 4]], hands: ['fist', 'open'], a: 1, head: { cut: 'short', hair: .12 }, front: ({ end: [x, y] }) => [{ p: ell(x + 9, y + 12, 9), t: 1, a: 2, h: 1, glow: 1, small: 1 }] }));
    return o; } },
];
// scene i at its own time u, with its camera and a slow push in
export function draw(i, u) { const { cam: [z, x, y], dur } = SCENES[i], k = z * (1 + .035 * u / dur); const m = ([a, b]) => [(a + x) * k, (b + y) * k]; return SCENES[i].draw(Math.max(0, u)).map(s => ({ ...s, p: s.p.map(m), f: s.f?.map(l => l.map(m)) })); }
export const DUR = SCENES.map(s => s.dur), START = DUR.map((_, i) => DUR.slice(0, i).reduce((a, b) => a + b, 0)), TOTAL = DUR.reduce((a, b) => a + b, 0);
export function when(t) { let i = START.findLastIndex(a => t >= a); i = Math.max(0, i); return { i, u: t - START[i], d: DUR[i] }; }

export const TR = .75;                                   // seconds one picture takes to become the next
export function pair(t) { const w = when(t), k = w.i ? clamp(w.u / TR) : 1; return { ...w, k, prev: w.i - 1, pu: DUR[w.i - 1] + w.u }; }
export const trace = (g, p) => { g.beginPath(); for (let i = 0; i < p.length; i++) g.lineTo(p[i][0], p[i][1]); };
