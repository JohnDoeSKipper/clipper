// davinci decode: This painting was a present for a baby. Living Canvas.
// Every picture is Vincent van Gogh's own, or a photograph of the real baby; the bedroom and the museum hang his Almond Blossom where it hung.
import { W, H, clamp, lerp, ease, out3, back, seg, hash, noise1, canvas, image, fx } from './lib.js';
import { dab } from './livingcanvas.js';
import { canvasFilm, hang, FY } from './canvasfilm.js';

const NAMES = ['macro', 'blossom', 'sky', 'baby', 'self87', 'self', 'selfnga', 'corridor', 'onions', 'mother', 'theo', 'grief', 'paris', 'cradle', 'jo', 'painter', 'crows', 'road', 'steps', 'bedroom', 'gallery'];

export default async function ({ S, g: out }) {
  const pic = {}; await Promise.all(NAMES.map(async n => { pic[n] = await image(`../img/bl_${n}.jpg`); }));
  const [branches, flowers, grow] = await Promise.all(['branches', 'flowers', 'grow'].map(n => image(`../img/bl_${n}.png`))), F = await (await fetch('../img/bl_flowers.json')).json();
  const L = S.lines.map(l => l.start), E = S.lines.map(l => l.end), w = (li, re, n = 0) => S.lines[li].words.filter(x => re.test(x[0]))[n][1];
  // the name on the door, lettered with a loaded brush on the blossom's own blue
  { const [c, g] = canvas(1500, 2300); g.drawImage(pic.sky, 300, 100, 1300, 1993, 0, 0, 1500, 2300); g.textAlign = 'center'; g.font = '560px Cormorant'; for (const [s, y] of [['Van', 860], ['Gogh', 1300]]) { g.lineJoin = 'round'; g.strokeStyle = 'rgba(28,52,58,.9)'; g.lineWidth = 30; g.strokeText(s, 756, y + 10); g.fillStyle = '#f4ecd0'; g.strokeStyle = '#f4ecd0'; g.lineWidth = 8; g.fillText(s, 750, y); g.strokeText(s, 750, y); } pic.name = c; }

  const CRIB = t => [0, 0, 0, Math.sin((t - L[10]) * 1.9) * .035];                               // rocked like a cradle
  const shots = [
    { p: 'macro', a: 0, A: [.42, .47, .54, -.05], B: [.47, .45, .74, .02], head: .5, petals: 1 },
    { p: 'baby', a: L[1] - .16, A: [.5, .425, .66], B: [.5, .42, .5] },
    { p: 'self87', a: L[2] - .16, A: [.47, .39, .56], B: [.45, .372, .34] },
    { p: 'corridor', a: L[3] - .18, A: [.5, .43, .92], B: [.49, .4, .36] },
    { p: 'onions', a: L[4] - .18, A: [.60, .60, .40, -.05], B: [.69, .68, .29, .03], letter: 1 },
    { p: 'mother', a: w(4, /It/) - .2, A: [.44, .34, .6], B: [.43, .33, .42] },
    { p: 'theo', a: L[5] - .18, A: [.45, .41, .7], B: [.45, .39, .5] },
    { p: 'baby', a: w(5, /making/) - .5, A: [.52, .44, .5, .04], B: [.52, .42, .36, -.03] },
    { p: 'self', a: w(5, /determined/) - .3, A: [.5, .4, .6], B: [.48, .385, .42] },
    { p: 'selfnga', a: L[6] - .18, A: [.42, .40, .66], B: [.30, .66, .46], brush: 1 },
    { p: 'sky', a: L[7] - .18, A: [.52, .60, .36, .05], B: [.46, .43, .42, -.02], tree: 'grow' },
    { p: 'sky', a: L[8] - .12, A: [.50, .36, .25, -.30], B: [.60, .34, .34, .24], tree: 'float', paint: .4 },
    { p: 'grief', a: L[9] - .18, A: [.42, .42, .74], B: [.40, .31, .52], shed: 1, dim: .5 },
    { p: 'paris', a: L[10] - .18, A: [.46, .47, .64], B: [.36, .44, .5], petals: 1 },
    { p: 'cradle', a: w(10, /hang/) - .45, A: [.5, .40, .66], B: [.48, .66, .5], rock: CRIB },
    { p: 'jo', a: L[11] - .18, A: [.43, .59, .57], B: [.41, .56, .48], gift: 1 },
    { p: 'painter', a: L[12] - .18, A: [.40, .46, .5], B: [.56, .47, .56], walk: 1 },
    { p: 'self', a: L[13] - .18, A: [.47, .375, .34], B: [.47, .372, .28], tone: 'brightness(.9)' },
    { p: 'theo', a: w(13, /cradle/) - .1, A: [.42, .395, .4], B: [.42, .39, .33], tear: 1 },
    { p: 'crows', a: L[14] - .18, A: [.68, .42, .24], B: [.84, .36, .255], crows: 1 },
    { p: 'road', a: w(14, /Six/) - .25, A: [.52, .38, .62], B: [.71, .80, .36], night: 1 },
    { p: 'steps', a: L[15] - .18, A: [.72, .52, .27], B: [.52, .53, .42] },
    { p: 'bedroom', a: L[16] - .18, A: [.70, .24, .30], B: [.64, .42, .42], pillow: 1 },
    { p: 'gallery', a: L[17] - .18, A: [.64, .465, .46], B: [.5, .43, .97] },
    { p: 'name', a: L[18] - .18, A: [.5, .47, .84], B: [.5, .46, .92], wreath: 1, true: .92 },
    { p: 'jo', a: w(18, /his/i) - .3, A: [.42, .575, .53], B: [.40, .545, .41], gift: 2 },
    { p: 'macro', a: L[19] - .2, A: [.47, .45, .74, .02], B: [.42, .47, .56, -.03], petals: 1 },
  ];
  shots.forEach(s => { s.sizes ||= s.p === 'name' ? [[80, 0], [44, 8], [24, 12], [13, 16]] : undefined; });

  // the tree grows out of its trunk; one shader keeps it under the same camera as the paint
  const plant = fx(`void main(){ vec2 p=(uv*res-vec2(res.x*.5,${FY}.)); float ca=cos(rot),sa=sin(rot); p=vec2(ca*p.x+sa*p.y,-sa*p.x+ca*p.y)*wide/res.x; vec2 q=c+vec2(p.x,p.y*ar);
    if(q.x<0.||q.y<0.||q.x>1.||q.y>1.){col=vec4(0.);return;} vec4 b=texture(tex0,q); float g=texture(tex1,q).r, n=(vn(q*vec2(420.,330.))-.5)*.03, k=1.-smoothstep(up-.02,up,g+n), tip=exp(-pow((g+n-up+.025)/.02,2.)); col=vec4(b.rgb*(1.+tip*.6),1.)*b.a*k; }`, { c: 'vec2', wide: 'float', rot: 'float', ar: 'float', up: 'float' }, 2);
  const AR = pic.sky.width / pic.sky.height, still = [{ still: 1, src: branches }, { still: 1, src: grow }];
  const shift = (c, k) => [c[0] + k * .010, c[1] - k * .006, c[2] * (1 - k * .035), c[3] || 0];     // a layer nearer to us
  function blooms(g, s, c, u, sway, t) {                                                         // each cluster opens in its own moment
    const FW = flowers.width, FH = flowers.height, z = W / c[2];
    F.forEach(([x, y, r, gr], i) => { const p = back(seg(u, .35 + gr * .75 + hash(i) * .12, .35 + gr * .75 + hash(i) * .12 + .42)); if (p <= 0) return; const q = [x - c[0], (y - c[1]) / AR], X = W / 2 + (q[0] * Math.cos(c[3]) - q[1] * Math.sin(c[3])) * z, Y = FY + (q[0] * Math.sin(c[3]) + q[1] * Math.cos(c[3])) * z, R = r * z;
      if (X < -R || X > W + R || Y < -R || Y > H + R) return; g.save(); g.translate(X, Y); g.rotate(c[3] + sway * Math.sin(t * 1.3 + i * 2.1) * .05 + (1 - Math.min(1, p)) * .5 * (i % 2 ? 1 : -1)); g.scale(p, p); g.beginPath(); g.arc(0, 0, R, 0, 7); g.clip(); g.drawImage(flowers, (x - r) * FW, y * FH - r * FW, 2 * r * FW, 2 * r * FW, -R, -R, 2 * R, 2 * R); g.restore(); });
  }
  // a petal: a rounded, notched leaf of thick white paint, cupped and turning
  const TINT = [['#fffdf6', '#f3dcd8'], ['#fdf3ee', '#ecc4c2'], ['#fbfbee', '#dfe3c6'], ['#ffffff', '#efe4d8']];
  function petal(g, z, c, h) {
    g.beginPath(); g.moveTo(0, 21 * z); g.bezierCurveTo(-13 * z, 15 * z, -23 * z, -4 * z, -14 * z, -17 * z); g.bezierCurveTo(-10 * z, -23 * z, -4 * z, -21 * z, -1 * z, -14 * z); g.bezierCurveTo(4 * z, -22 * z, 12 * z, -22 * z, 15 * z, -15 * z); g.bezierCurveTo(22 * z, -2 * z, 12 * z, 16 * z, 0, 21 * z); g.closePath();
    const f = g.createRadialGradient(-4 * z, -9 * z, 2 * z, 0, 0, 26 * z); f.addColorStop(0, c[0]); f.addColorStop(.62, c[0]); f.addColorStop(1, c[1]); g.fillStyle = f; g.fill(); g.shadowColor = 'transparent';
    const r = g.createLinearGradient(0, 22 * z, 0, -4 * z); r.addColorStop(0, 'rgba(214,128,138,.55)'); r.addColorStop(1, 'rgba(230,180,180,0)'); g.fillStyle = r; g.fill();
    g.lineCap = 'round'; g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 4.5 * z; g.beginPath(); g.moveTo(-3 * z, 9 * z); g.quadraticCurveTo(-11 * z, -2 * z, -7 * z, -13 * z); g.stroke(); g.strokeStyle = 'rgba(214,190,176,.28)'; g.lineWidth = 2.4 * z; g.beginPath(); g.moveTo(1 * z, 15 * z); g.quadraticCurveTo(6 * z, 2 * z, (3 + 5 * h) * z, -12 * z); g.stroke();
    g.strokeStyle = 'rgba(70,84,72,.34)'; g.lineWidth = 1.5 * z; g.beginPath(); g.moveTo(0, 21 * z); g.bezierCurveTo(12 * z, 16 * z, 22 * z, -2 * z, 15 * z, -15 * z); g.stroke();
  }
  function petals(g, t, n, { a = 1, wind = 1, seed = 0, from = 0, big = 1 } = {}) {
    for (let i = 0; i < n; i++) { const h = k => hash(i * 7.3 + k + seed * 31), sp = 130 + h(1) * 170, z = (.6 + h(2) * .8) * big, T = t - from + h(3) * 12, y = (T * sp) % (H + 300) - 150, x = h(4) * (W + 500) - 250 + wind * (y * .28) + Math.sin(T * (1 + h(5)) + h(6) * 6) * 60, rot = Math.sin(T * (.9 + h(7))) * 1.3 + h(8) * 6, fl = .3 + .7 * Math.abs(Math.cos(T * (1.2 + h(9)) + i)); g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(rot); g.scale(1, fl); g.shadowColor = 'rgba(8,18,26,.4)'; g.shadowBlur = 12 * z; g.shadowOffsetY = 12 * z; petal(g, z, TINT[i % 4], h(10)); g.restore(); }
  }
  const feather = (g, x, y, r, z, a) => { g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(r); g.shadowColor = 'rgba(20,20,20,.35)'; g.shadowBlur = 10; g.shadowOffsetY = 10; g.fillStyle = '#fbf8ec'; g.beginPath(); g.moveTo(-34 * z, 4 * z); g.bezierCurveTo(-16 * z, -16 * z, 18 * z, -17 * z, 36 * z, -6 * z); g.bezierCurveTo(22 * z, 10 * z, -8 * z, 14 * z, -34 * z, 4 * z); g.fill(); g.shadowColor = 'transparent'; g.strokeStyle = 'rgba(150,140,112,.7)'; g.lineWidth = 2 * z; g.beginPath(); g.moveTo(-44 * z, 8 * z); g.quadraticCurveTo(-4 * z, -4 * z, 30 * z, -6 * z); g.stroke(); g.lineWidth = 1.2 * z; for (let i = -2; i < 3; i++) { g.beginPath(); g.moveTo(i * 10 * z, 0); g.lineTo(i * 10 * z + 9 * z, -10 * z); g.moveTo(i * 10 * z, 0); g.lineTo(i * 10 * z + 9 * z, 7 * z); g.stroke(); } g.restore(); };

  function over(g, s, c, t, al, api) {
    const u = t - s.a, D = s.b - s.a; let tool = null, life;
    if (s.tree === 'grow') {
      const up = .02 + 1.05 * ease(seg(u, .25, Math.max(1.9, D * .72))), cc = shift(c, .5); g.globalAlpha = al; g.drawImage(plant(still, { c: [cc[0], cc[1]], wide: cc[2], rot: cc[3], ar: AR, up }), 0, 0); blooms(g, s, shift(c, 1), u / Math.max(1.9, D * .72) * 1.35, .6, t); g.globalAlpha = 1;
      const tip = F.reduce((q, f) => Math.abs(f[3] - up) < Math.abs(q[3] - up) ? f : q), z = W / c[2]; if (al === 1 && u > .2 && up < .97) { const X = clamp(W / 2 + (lerp(tip[0], .5, .35) - c[0]) * z + Math.sin(t * 5) * 60, 140, W - 60), Y = clamp(FY + (tip[1] - c[1]) / AR * z + Math.cos(t * 4) * 40, 260, 1250); tool = [X, Y, .7, '#dfe8d8']; }
    }
    if (s.tree === 'float') { const k = 1 + 1.2 * Math.sin(u * .5), cc = shift(c, k); g.globalAlpha = al; g.drawImage(plant(still, { c: [cc[0], cc[1]], wide: cc[2], rot: cc[3], ar: AR, up: 1.2 }), 0, 0); blooms(g, s, shift(c, k * 2.1), 9, 1.2, t); petals(g, t, 7, { a: al * .95, wind: .4, seed: 4, big: 1.5 }); g.globalAlpha = 1; }
    if (s.petals) petals(g, t, s.p === 'paris' ? 26 : 9, { a: al, wind: s.p === 'paris' ? 1.6 : .7, seed: s.i, big: s.p === 'paris' ? .8 : 1.2 });
    if (s.shed && al === 1 && u < 1.5) {                                                          // the blossom comes off the canvas, and he is under it
      const p = shots[s.i - 1], q = ease(seg(u, 0, 1.4)); petals(g, t, 60, { a: 1 - q, wind: .2, seed: 9, big: 1.6 }); }
    if (s.brush) { const k = ease(seg(u, .2, .75)); if (al === 1) tool = [lerp(980, 640, k) + Math.sin(t * 2.2) * 16, lerp(-300, 1010, k) + Math.cos(t * 1.7) * 12, .15, '#5fa7b4']; }
    if (s.gift) {                                                                                // his real face, and the branch he was given growing in from where he looks
      const cc = [.640, .437, .335, .03 * Math.sin(t * .8)], q = seg(u, .3, D * .75), up = s.gift === 2 ? 1.1 : .46 + .5 * ease(q), [m, mg] = layer(); mg.clearRect(0, 0, W, H); mg.drawImage(plant(still, { c: [cc[0], cc[1]], wide: cc[2], rot: cc[3], ar: AR, up }), 0, 0); blooms(mg, s, cc, s.gift === 2 ? 9 : .62 + q * .95, 1, t);
      mg.globalCompositeOperation = 'destination-in'; const f = mg.createRadialGradient(W + 60, 210, 200, W + 60, 210, 585); f.addColorStop(0, '#000'); f.addColorStop(.78, '#000'); f.addColorStop(1, 'rgba(0,0,0,0)'); mg.fillStyle = f; mg.fillRect(0, 0, W, H); mg.globalCompositeOperation = 'source-over'; g.save(); g.globalAlpha = al; g.shadowColor = 'rgba(30,20,10,.5)'; g.shadowBlur = 18; g.shadowOffsetY = 14; g.drawImage(m, 0, 0); g.restore(); petals(g, t, 7, { a: al, wind: -.6, seed: 12, big: 1.1 }); }
    if (s.tear) { const [x, y] = api.at(s, c, .345, .405), q = seg(u, .5, 2.6), yy = y + ease(q) * 210; if (q > 0) { g.save(); g.globalAlpha = al * Math.min(1, u - .3) * .9; const tr = g.createLinearGradient(0, y, 0, yy); tr.addColorStop(0, 'rgba(255,255,255,0)'); tr.addColorStop(1, 'rgba(236,246,255,.6)'); g.strokeStyle = tr; g.lineWidth = 7; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 10, (y + yy) / 2, x + 4, yy); g.stroke(); g.fillStyle = 'rgba(225,240,250,.8)'; g.beginPath(); g.ellipse(x + 4, yy + 4, 9, 13, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x + 1, yy - 1, 3.4, 0, 7); g.fill(); g.restore(); } }
    if (s.crows) {                                                                               // his crows get up and go
      for (let i = 0; i < 22; i++) { const h = k => hash(i * 5.1 + k + 70), v = seg(u, h(1) * .8, D + 1.2), [x0, y0] = api.at(s, c, .60 + h(2) * .34, .22 + h(3) * .24), x = x0 + v * (500 + h(4) * 700), y = y0 - v * (260 + h(5) * 620) + Math.sin(t * 3 + i) * 10, z = (.7 + h(6) * 1.1) * (1 - v * .3), f = Math.sin(t * (9 + h(7) * 4) + i) * .7; for (const m of [-1, 1]) dab(g, { x: x + m * 20 * z, y: y - f * 16 * z, a: m * (-.35 + f * .6), l: 52 * z, w: 13 * z, c: [16, 18, 24], b: 0, k: h(8), q: 9 * z * -1, li: 2 }, 0, 0, 0, 1, al); } }
    if (s.night) { const q = ease(seg(t, w(14, /Theo/) - .5, w(14, /Theo/) + .6)); g.fillStyle = `rgba(8,8,16,${.52 * q * al})`; g.fillRect(0, 0, W, H); }
    if (s.pillow) {                                                                              // it misses the painting, just
      const a = w(16, /pillow/) - .5, q = seg(t, a, a + 1.35); if (q > 0 && q < 1) { const x = lerp(-260, W + 320, q), y = 980 - Math.sin(q * 3.14) * 560 + q * 60; g.save(); g.translate(x, y); g.rotate(q * 7); g.shadowColor = 'rgba(20,10,0,.5)'; g.shadowBlur = 40; g.shadowOffsetY = 40; const B = 165; const body = () => { g.beginPath(); g.moveTo(-B, -B * .6); g.bezierCurveTo(-B * .5, -B * .92, B * .5, -B * .92, B, -B * .6); g.bezierCurveTo(B * 1.16, -B * .2, B * 1.16, B * .2, B, B * .6); g.bezierCurveTo(B * .5, B * .92, -B * .5, B * .92, -B, B * .6); g.bezierCurveTo(-B * 1.16, B * .2, -B * 1.16, -B * .2, -B, -B * .6); g.closePath(); }; g.fillStyle = '#d8c471'; body(); g.fill(); g.shadowColor = 'transparent'; g.save(); g.clip();
        for (let i = 0; i < 150; i++) { const xx = (hash(i) - .5) * 2.3 * B, yy = (hash(i + 90) - .5) * 1.7 * B, r = Math.hypot(xx / B + .25, yy / B * 1.3 + .3), v = clamp(1.25 - r); dab(g, { x: xx, y: yy, a: Math.atan2(yy, xx) + 1.57, l: 66, w: 20, c: [lerp(168, 252, v), lerp(150, 244, v), lerp(84, 196, v)], b: (hash(i + 7) - .5) * 18, k: hash(i + 3), q: 12, li: 1 }); }
        for (const [cx, cy] of [[-1, -.6], [1, -.6], [1, .6], [-1, .6]]) for (const m of [-.25, .1, .4]) dab(g, { x: cx * B * .8, y: cy * B * .8, a: Math.atan2(cy, cx) + m, l: 60, w: 7, c: [128, 112, 64], b: 0, k: .4, q: 8, li: 2 }); g.restore(); g.strokeStyle = 'rgba(66,62,40,.85)'; g.lineWidth = 7; body(); g.stroke(); g.restore(); }
      if (t > a + .3) for (let i = 0; i < 22; i++) { const h = k => hash(i * 3.7 + k + 200), v = t - a - .3 - h(1) * .6; if (v < 0) continue; feather(g, 200 + h(2) * 760 + v * 90 + Math.sin(v * 2.4 + i) * 60, 380 + h(3) * 380 + v * (120 + h(4) * 130), Math.sin(v * 2 + i) * 1.1, .6 + h(5) * .8, al * clamp(3 - v)); } }
    if (s.wreath) blooms(g, s, [.40 + .02 * Math.sin(u), .60, .40, 0], 0, 0, t);
    return { tool, life };
  }
  let LY; const layer = () => LY ||= canvas();
  const finale = (g, s, t, e) => hang(g, pic.blossom, [lerp(.31, .33, 0), .69, .19, -.03], e, { y: 860, wide: 1.2 });
  return canvasFilm({ S, out, pic, shots, over, finale, dark: '#0f1a1e', hook: { small: 'PAINTED FOR', big: 'A BABY', size: 190, until: L[1] - .05 } });
}
