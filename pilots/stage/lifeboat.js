// diogenes decode. One story, two skins:
//   a = Lantern Shadow Theatre (cut paper lit from behind)   b = Red-Figure Vase (painted pottery that turns)
import { W, H, clamp, lerp, ease, out3, back, seg, rng, hash, noise1, canvas, cloud, grain, vignette, captions, centered } from './lib.js';

export const INK = '#140803', CLAY = '#cf6a34', GLAZE = '#15100e';
const TAU = Math.PI * 2;

// ---------- the two skins share one set of drawings; only how a shape and a line are made differs
export function skins(v) {
  const run = (g, fn) => { g.beginPath(); fn(g); };
  if (v === 'a') return {
    body(g, fn, rim = 3) { if (rim) { g.save(); g.globalCompositeOperation = 'destination-out'; run(g, fn); g.lineWidth = rim * 2; g.stroke(); g.restore(); } run(g, fn); g.fillStyle = INK; g.fill(); },
    hair(g, fn) { run(g, fn); g.fillStyle = INK; g.fill(); },
    line(g, fn, w = 3) { g.save(); g.globalCompositeOperation = 'destination-out'; run(g, fn); g.lineWidth = w; g.stroke(); g.restore(); },
    hole(g, fn) { g.save(); g.globalCompositeOperation = 'destination-out'; run(g, fn); g.fill(); g.restore(); },
    dot(g, fn) { run(g, fn); g.fillStyle = INK; g.fill(); },
    sea(g, fn, near) { run(g, fn); g.save(); g.globalCompositeOperation = 'destination-out'; g.fillStyle = 'rgba(0,0,0,.8)'; g.fill(); g.restore(); g.fillStyle = near ? 'rgba(4,66,76,.86)' : 'rgba(3,40,50,.9)'; g.fill(); g.strokeStyle = INK; g.lineWidth = 7; g.stroke(); },
    seaLine(g, fn, w) { run(g, fn); g.strokeStyle = 'rgba(150,214,190,.5)'; g.lineWidth = w; g.stroke(); },
    gel(g, fn, c) { this.hole(g, fn); run(g, fn); g.fillStyle = c; g.fill(); },
  };
  return {
    body(g, fn, rim = 3) { run(g, fn); if (rim) { g.strokeStyle = GLAZE; g.lineWidth = rim * 2.4; g.stroke(); } g.fillStyle = CLAY; g.fill(); },
    hair(g, fn) { run(g, fn); g.fillStyle = GLAZE; g.fill(); g.strokeStyle = CLAY; g.lineWidth = 2.2; g.stroke(); },
    line(g, fn, w = 3) { run(g, fn); g.strokeStyle = GLAZE; g.lineWidth = w; g.stroke(); },
    hole(g, fn) { run(g, fn); g.fillStyle = '#e6955c'; g.fill(); g.strokeStyle = GLAZE; g.lineWidth = 2; g.stroke(); },
    dot(g, fn) { run(g, fn); g.fillStyle = GLAZE; g.fill(); },
    sea(g, fn, near) { run(g, fn); g.fillStyle = near ? GLAZE : CLAY; g.fill(); g.strokeStyle = near ? CLAY : GLAZE; g.lineWidth = 6; g.stroke(); },
    seaLine(g, fn, w, near) { run(g, fn); g.strokeStyle = near ? CLAY : GLAZE; g.lineWidth = w; g.stroke(); },
    gel(g, fn) { run(g, fn); g.fillStyle = '#7c1d1b'; g.fill(); g.strokeStyle = GLAZE; g.lineWidth = 2; g.stroke(); },
  };
}

// ---------- people. Head units: 100 tall, facing right, origin at the middle of the skull
const PEOPLE = [ // x, row (0 back, 1 front), size, look, where they face at rest
  { x: -478, row: 1, s: .92, look: 'cap', f: 1 }, { x: -404, row: 0, s: 1, look: 'beard', f: -1 }, { x: -316, row: 1, s: .88, look: 'bun', f: 1 },
  { x: -232, row: 0, s: 1.04, look: 'hood', f: 1 }, { x: -142, row: 1, s: .95, look: 'curly', f: -1 }, { x: -52, row: 0, s: 1.02, look: 'hat', f: 1 },
  { x: 36, row: 1, s: .74, look: 'child', f: -1 }, { x: 122, row: 0, s: 1, look: 'bald', f: -1 }, { x: 208, row: 1, s: .92, look: 'scarf', f: 1 },
  { x: 300, row: 0, s: 1.02, look: 'long', f: -1 }, { x: 438, row: 1, s: 1, look: 'you', f: -1 }];

export function face(g) { g.moveTo(-30, 84); g.bezierCurveTo(-31, 60, -33, 46, -36, 32); g.bezierCurveTo(-54, 12, -52, -28, -30, -42); g.bezierCurveTo(-10, -55, 20, -52, 32, -34); g.bezierCurveTo(37, -26, 36, -18, 36, -12); g.bezierCurveTo(37, -4, 47, 8, 51, 13); g.bezierCurveTo(52, 18, 43, 18, 40, 19); g.bezierCurveTo(40, 22, 45, 24, 44, 27); g.lineTo(39, 29); g.bezierCurveTo(44, 31, 43, 35, 38, 37); g.bezierCurveTo(41, 42, 39, 51, 29, 52); g.bezierCurveTo(18, 52, 8, 48, 3, 45); g.bezierCurveTo(2, 58, 4, 70, 12, 84); g.closePath(); }
const crown = (g, back = -52, low = 30) => { g.moveTo(34, -30); g.bezierCurveTo(24, -58, -16, -64, -38, -46); g.bezierCurveTo(back - 8, -28, back - 6, 6, back + 10, low); g.bezierCurveTo(-26, 28, -22, 10, -16, 0); g.bezierCurveTo(-12, -12, 4, -20, 18, -22); g.bezierCurveTo(24, -24, 30, -26, 34, -30); };

export function head(K, g, look, open = 0) {
  if (look === 'long') K.hair(g, g => { crown(g); g.moveTo(-10, -30); g.bezierCurveTo(-70, -30, -62, 60, -74, 104); g.bezierCurveTo(-40, 116, -20, 90, -18, 20); });
  K.body(g, face, 2.4);
  const eye = g => { g.moveTo(14, -8); g.quadraticCurveTo(24, -17 - open * 5, 33, -9); g.quadraticCurveTo(24, -3 + open * 3, 14, -8); };
  K.hole(g, eye); K.dot(g, g => g.arc(26, -9, 3.6, 0, TAU));
  K.line(g, g => { g.moveTo(12, -19 - open * 4); g.quadraticCurveTo(24, -27 - open * 5, 35, -19); }, 3);
  K.line(g, g => { g.moveTo(44, 28); g.lineTo(31, 29 + open * 2); }, 2.4);
  const ear = () => K.line(g, g => { g.moveTo(-10, 2); g.bezierCurveTo(-18, -14, -30, -4, -22, 8); g.bezierCurveTo(-20, 14, -14, 16, -12, 11); }, 2.6);
  if (look === 'cap') { K.hair(g, g => crown(g)); K.hair(g, g => { g.moveTo(-44, -28); g.bezierCurveTo(-56, -78, 28, -84, 36, -36); g.lineTo(62, -28); g.quadraticCurveTo(40, -20, -44, -28); }); K.line(g, g => { g.moveTo(-42, -36); g.quadraticCurveTo(0, -34, 38, -40); }, 3); ear(); }
  if (look === 'beard') { K.hair(g, g => crown(g)); K.hair(g, g => { g.moveTo(-16, 6); g.bezierCurveTo(-6, 30, 16, 24, 28, 20); g.quadraticCurveTo(38, 18, 42, 23); g.quadraticCurveTo(34, 27, 40, 34); g.bezierCurveTo(56, 58, 46, 92, 30, 104); g.bezierCurveTo(8, 92, -10, 60, -16, 6); }); for (let i = 0; i < 4; i++) K.line(g, g => { g.moveTo(2 + i * 9, 36 + i * 2); g.quadraticCurveTo(10 + i * 8, 60, 16 + i * 6, 86 - i * 3); }, 2.2); ear(); }
  if (look === 'bun') { K.hair(g, g => { crown(g, -50, 22); }); K.hair(g, g => g.ellipse(-56, -34, 21, 18, .5, 0, TAU)); for (let i = 0; i < 3; i++) K.line(g, g => { g.moveTo(26 - i * 6, -36 - i * 5); g.quadraticCurveTo(-10, -50 + i * 14, -40, -28 + i * 10); }, 2); ear(); }
  if (look === 'hood') { K.hair(g, g => { g.moveTo(30, -44); g.bezierCurveTo(6, -76, -70, -62, -66, 10); g.bezierCurveTo(-66, 50, -76, 70, -80, 96); g.lineTo(26, 96); g.bezierCurveTo(0, 74, -14, 50, -10, 10); g.bezierCurveTo(-8, -16, 8, -34, 30, -44); }); for (let i = 0; i < 3; i++) K.line(g, g => { g.moveTo(10 - i * 10, -48 - i); g.bezierCurveTo(-34 - i * 8, -34, -34 - i * 10, 30, -30 - i * 13, 84); }, 2.4); }
  if (look === 'curly') { K.hair(g, g => { for (let i = 0; i < 13; i++) { const a = -0.35 - i * 0.29, r = 47; g.moveTo(-8 + Math.cos(a) * r + 15, -10 + Math.sin(a) * r * .95); g.arc(-8 + Math.cos(a) * r, -10 + Math.sin(a) * r * .95, 15, 0, TAU); } g.moveTo(26, -26); g.ellipse(-10, -26, 36, 26, 0, 0, TAU); g.ellipse(-32, 0, 16, 30, 0, 0, TAU); }); for (let i = 0; i < 9; i++) { const a = -0.6 - i * 0.36; K.line(g, g => g.arc(-8 + Math.cos(a) * 38, -10 + Math.sin(a) * 36, 6, a, a + 4), 2); } }
  if (look === 'hat') { K.hair(g, g => crown(g)); K.hair(g, g => { g.moveTo(-80, -24); g.quadraticCurveTo(-8, -46, 74, -30); g.quadraticCurveTo(40, -42, 32, -48); g.bezierCurveTo(30, -92, -44, -92, -44, -42); g.quadraticCurveTo(-60, -36, -80, -24); }); K.line(g, g => { g.moveTo(-43, -50); g.quadraticCurveTo(-6, -62, 32, -54); }, 4); ear(); }
  if (look === 'child') { K.hair(g, g => { crown(g, -46, 14); g.moveTo(-6, -54); g.quadraticCurveTo(-14, -78, 6, -72); g.quadraticCurveTo(-2, -68, 4, -54); }); ear(); }
  if (look === 'bald') { K.hair(g, g => { g.moveTo(-50, -10); g.bezierCurveTo(-56, 10, -46, 28, -34, 32); g.bezierCurveTo(-24, 24, -28, 4, -30, -14); g.closePath(); }); K.hair(g, g => { g.moveTo(26, 20); g.quadraticCurveTo(44, 12, 50, 26); g.quadraticCurveTo(40, 24, 22, 32); g.closePath(); }); ear(); }
  if (look === 'scarf') { K.hair(g, g => { g.moveTo(36, -34); g.bezierCurveTo(20, -66, -58, -62, -54, 0); g.bezierCurveTo(-56, 40, -30, 60, 6, 56); g.quadraticCurveTo(12, 50, 14, 44); g.bezierCurveTo(-10, 30, -8, -16, 36, -34); }); for (let i = 0; i < 5; i++) K.line(g, g => g.arc(-36 + (i % 2) * 14, -28 + i * 15, 4, 0, TAU), 2.2); }
  if (look === 'you') { K.hair(g, g => { crown(g); g.moveTo(30, -34); g.quadraticCurveTo(44, -44, 40, -56); g.quadraticCurveTo(20, -58, 6, -52); }); ear(); }
}
export function person(K, g, p, dir, { open = 0, lift = 0, t = 0, i = 0 } = {}) { // origin: where they sit
  const s = p.s, breathe = Math.sin(t * 1.9 + i * 1.7) * 2;
  g.save(); g.scale(s, s);
  const hy = -176 - lift + breathe;
  // cloak
  K.body(g, g => { g.moveTo(-34, hy + 72); g.bezierCurveTo(-58, hy + 92, -84, hy + 104, -88, 60); g.lineTo(88, 60); g.bezierCurveTo(84, hy + 104, 52, hy + 92, 20, hy + 74); g.closePath(); }, 3);
  for (let k = 0; k < 4; k++) K.line(g, g => { g.moveTo(-40 + k * 24, hy + 104 + (k % 2) * 16); g.quadraticCurveTo(-52 + k * 30, hy + 150, -58 + k * 36, 50); }, 2.6);
  if (i % 3 === 0) for (let k = 0; k < 5; k++) K.line(g, g => { const x = -60 + k * 30, y = hy + 150; g.moveTo(x, y - 8); g.lineTo(x + 8, y); g.lineTo(x, y + 8); g.lineTo(x - 8, y); g.closePath(); }, 2);
  g.save(); g.translate(0, hy); g.scale(Math.sign(dir || 1) * Math.max(0.12, Math.abs(dir)), 1); head(K, g, p.look, open); g.restore();
  if (p.look === 'you') K.gel(g, g => { g.moveTo(-40, hy + 56); g.bezierCurveTo(-20, hy + 78, 14, hy + 76, 24, hy + 58); g.bezierCurveTo(34, hy + 74, 20, hy + 98, -6, hy + 100); g.bezierCurveTo(-34, hy + 98, -48, hy + 78, -40, hy + 56); const fl = Math.sin(t * 3) * 10; g.moveTo(20, hy + 84); g.bezierCurveTo(70, hy + 70 + fl, 90, hy + 110 - fl, 134, hy + 88 + fl); g.lineTo(130, hy + 116 + fl); g.bezierCurveTo(90, hy + 136 - fl, 60, hy + 100 + fl, 14, hy + 104); g.closePath(); }, 'rgba(214,28,14,.86)');
  g.restore();
}
function hull(K, g, { open = 0, water = 0, t = 0, v } = {}) {
  const shell = g => { g.moveTo(-640, -46); g.bezierCurveTo(-600, -8, -560, 0, -520, 2); g.lineTo(520, 2); g.bezierCurveTo(566, 0, 604, -10, 640, -46); g.bezierCurveTo(630, 90, 520, 176, 360, 182); g.lineTo(-360, 182); g.bezierCurveTo(-520, 176, -630, 90, -640, -46); };
  K.body(g, shell, 3);
  if (open > 0) { // open-work hull: you can see the water climbing inside
    g.save(); g.beginPath(); shell(g); g.clip();
    for (let i = -5; i <= 5; i++) K.hole(g, g => g.roundRect(i * 94 - 38, 34, 76, 122, 12));
    g.beginPath(); for (let i = -5; i <= 5; i++) g.roundRect(i * 94 - 38, 34, 76, 122, 12); g.clip();
    g.beginPath(); g.moveTo(-660, 170 - water * 140); for (let x = -660; x <= 660; x += 20) g.lineTo(x, 160 - water * 128 + Math.sin(x * .03 + t * 4) * 5); g.lineTo(660, 200); g.lineTo(-660, 200); g.closePath();
    g.fillStyle = v === 'a' ? 'rgba(4,78,88,.88)' : 'rgba(30,20,18,.9)'; g.fill(); g.restore();
    for (let i = -5; i <= 6; i++) K.dot(g, g => g.rect(i * 94 - 52, 30, 10, 130));
  } else {
    K.line(g, g => { g.moveTo(-622, 0); g.bezierCurveTo(-540, 44, -520, 46, -480, 48); g.lineTo(480, 48); g.bezierCurveTo(520, 46, 560, 42, 622, 0); }, 3);
    K.line(g, g => { g.moveTo(-596, 62); g.bezierCurveTo(-520, 98, -500, 98, -450, 99); g.lineTo(450, 99); g.bezierCurveTo(500, 98, 540, 92, 596, 62); }, 3);
    for (let i = -6; i <= 6; i++) K.line(g, g => { g.arc(i * 78, 24, 5, 0, TAU); }, 2.4);
  }
  // the eye Greek ships carried on the prow
  K.hole(g, g => { g.moveTo(-566, 56); g.quadraticCurveTo(-530, 20, -492, 60); g.quadraticCurveTo(-530, 84, -566, 56); }); K.dot(g, g => g.arc(-528, 55, 11, 0, TAU));
}
// a row of curling waves
export function waves(K, g, y, w, h, shift, { depth = 1700, lines = true, from = -1500, to = 1500, amp = 1, near = false } = {}) {
  const n0 = Math.floor((from - shift) / w), n1 = Math.ceil((to - shift) / w);
  const row = g => { g.moveTo(n0 * w + shift, y + depth); for (let i = n0; i < n1; i++) { const x = i * w + shift, k = h * (0.82 + 0.3 * hash(i + 40)) * amp;
      if (i === n0) g.lineTo(x, y);
      g.bezierCurveTo(x + .32 * w, y, x + .46 * w, y - .2 * k, x + .5 * w, y - .6 * k); g.bezierCurveTo(x + .55 * w, y - 1.02 * k, x + .94 * w, y - 1.08 * k, x + .97 * w, y - .7 * k);
      g.bezierCurveTo(x + .98 * w, y - .48 * k, x + .8 * w, y - .42 * k, x + .77 * w, y - .6 * k); g.bezierCurveTo(x + .68 * w, y - .3 * k, x + .8 * w, y, x + w, y); }
    g.lineTo(n1 * w + shift, y + depth); g.closePath(); };
  K.sea(g, row, near);
  if (lines) for (let i = n0; i < n1; i++) { const x = i * w + shift, k = h * (0.82 + 0.3 * hash(i + 40)) * amp;
    K.seaLine(g, g => { g.moveTo(x + .3 * w, y + .12 * k); g.bezierCurveTo(x + .5 * w, y, x + .56 * w, y - .3 * k, x + .6 * w, y - .56 * k); g.bezierCurveTo(x + .66 * w, y - .86 * k, x + .84 * w, y - .86 * k, x + .87 * w, y - .7 * k); }, 3, near);
    K.seaLine(g, g => { g.moveTo(x + .1 * w, y + .34 * k); g.quadraticCurveTo(x + .6 * w, y + .1 * k, x + 1.0 * w, y + .34 * k); }, 2.6, near);
    K.seaLine(g, g => { g.moveTo(x + .55 * w, y + .62 * k); g.quadraticCurveTo(x + 1.05 * w, y + .4 * k, x + 1.5 * w, y + .62 * k); }, 2.2, near); }
}
function standing(K, g, t) { // you, on the edge, looking down. Origin at the feet
  const sway = Math.sin(t * 1.3) * .02; g.save(); g.rotate(.05 + sway);
  K.body(g, g => { g.moveTo(-26, 0); g.lineTo(28, 0); g.lineTo(20, -12); g.lineTo(6, -14); g.lineTo(10, -190); g.lineTo(-34, -190); g.lineTo(-20, -12); g.closePath(); }, 2);
  K.body(g, g => { g.moveTo(4, 2); g.lineTo(58, 2); g.lineTo(50, -11); g.lineTo(34, -14); g.lineTo(42, -190); g.lineTo(-4, -190); g.lineTo(12, -12); g.closePath(); }, 2);
  const w = Math.sin(t * 2.4) * 9;
  K.body(g, g => { g.moveTo(-26, -470); g.bezierCurveTo(-74, -440, -86, -300, -128 + w, -120); g.quadraticCurveTo(-60, -140, 0, -118); g.quadraticCurveTo(40, -128, 62 + w * .3, -132); g.bezierCurveTo(54, -300, 52, -420, 24, -468); g.closePath(); }, 3);
  for (let k = 0; k < 4; k++) K.line(g, g => { g.moveTo(-34 + k * 18, -400 + k * 10); g.quadraticCurveTo(-56 + k * 24, -260, -92 + k * 40 + w * (1 - k * .25), -140); }, 3);
  K.body(g, g => { g.moveTo(-14, -430); g.bezierCurveTo(8, -360, 20, -320, 62, -262); g.lineTo(76, -274); g.bezierCurveTo(50, -330, 40, -390, 26, -436); g.closePath(); }, 2.5);
  g.save(); g.translate(4, -540); g.rotate(.34); head(K, g, 'you', 0); g.restore();
  const fl = Math.sin(t * 3) * 12;
  K.gel(g, g => { g.moveTo(-36, -482); g.bezierCurveTo(-14, -458, 20, -460, 30, -482); g.bezierCurveTo(40, -464, 28, -440, 0, -438); g.bezierCurveTo(-30, -440, -46, -458, -36, -482); g.moveTo(-26, -462); g.bezierCurveTo(-90, -480 + fl, -120, -430 - fl, -180, -462 + fl); g.lineTo(-184, -430 + fl); g.bezierCurveTo(-120, -396 - fl, -80, -450 + fl, -22, -438); g.closePath(); }, 'rgba(214,28,14,.86)');
  g.restore();
}
export const lantern = (g, a = 1) => { g.fillStyle = INK; g.fillRect(-2.5, -300, 5, 214); g.beginPath(); g.arc(0, -76, 13, 0, TAU); g.lineWidth = 6; g.strokeStyle = INK; g.stroke(); g.beginPath(); g.moveTo(-34, -40); g.quadraticCurveTo(0, -88, 34, -40); g.closePath(); g.fill(); g.fillRect(-42, -42, 84, 10); g.fillRect(-38, 52, 76, 14); g.fillRect(-26, 66, 52, 8); for (const x of [-36, -13, 13, 36]) g.fillRect(x - 2.5, -34, 5, 88); };

export function paperFrame(g) { // cut-paper proscenium with a lace edge
  g.fillStyle = INK; g.beginPath(); g.rect(0, 0, W, H); g.moveTo(54, H); g.lineTo(54, 470); g.bezierCurveTo(60, 330, 250, 300, 330, 292); g.quadraticCurveTo(420, 284, 440, 236); g.lineTo(640, 236); g.quadraticCurveTo(660, 284, 750, 292); g.bezierCurveTo(830, 300, 1020, 330, 1026, 470); g.lineTo(1026, H); g.closePath(); g.fill('evenodd');
  g.globalCompositeOperation = 'destination-out';
  for (const m of [1, -1]) { g.save(); g.translate(W / 2, 0); g.scale(m, 1);
    for (let i = 0; i < 26; i++) { const y = 500 + i * 56; g.beginPath(); g.arc(513, y, 7, 0, TAU); g.fill(); g.beginPath(); g.moveTo(526, y + 28); g.lineTo(519, y + 38); g.lineTo(512, y + 28); g.lineTo(519, y + 18); g.fill(); }
    g.lineWidth = 5; g.strokeStyle = '#000'; for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(500, 420 - k * 34); g.bezierCurveTo(480, 300 - k * 30, 300, 280 - k * 34, 220 + k * 20, 262 - k * 30); g.stroke(); }
    for (let k = 0; k < 6; k++) { g.beginPath(); const a = -0.2 - k * .24, x = 340 + Math.cos(a) * 160, y = 370 + Math.sin(a) * 190; g.ellipse(x, y, 13, 6, a, 0, TAU); g.fill(); }
    g.restore(); }
}

export default async function ({ S, g: out, v }) {
  const K = skins(v), L = S.lines.map(l => l.start), endcard = S.lines[5].end + 0.55;
  const cut = [0, L[1] - .12, L[2] - .15, L[3] - .15, L[4] - .15, L[5] - .12];
  const sceneAt = t => cut.findLastIndex(c => t >= c);
  const LW = v === 'a' ? W : 1500, layers = [0, 1, 2].map(() => canvas(LW, H));
  const paper = grain(W, H, 5, 34, 2600), blotch = cloud(W, H, 9, { cells: 4, lo: 70, hi: 190 }), speck = cloud(W, H, 21, { cells: 30, oct: 3, lo: 60, hi: 200 });
  const [frame, fg] = canvas(); if (v === 'a') paperFrame(fg);
  const [art, ag] = canvas(1500, 1140), [pot, pg] = canvas(), [half, hg] = canvas(W / 4, H / 4);

  // each scene draws on three layers (far, middle, near); the camera is a transform per layer
  function scene(t, cx, cy, B = layers) {
    const s = sceneAt(t), u = t - cut[s], d = (cut[s + 1] ?? S.total) - cut[s];
    const cam = (i, x, y, z, r = 0) => { const g = B[i][1], par = [0.6, 1, 1.35][i]; g.translate(cx, cy); g.scale(z, z); g.rotate(r); g.translate(-x * par, -y * par); return g; };
    const bob = Math.sin(t * 1.5) * 12, roll = Math.sin(t * 1.05 + .6) * .035;
    const boat = (g, level, dirs, o = {}) => { g.save(); g.translate(0, bob + (o.sink || 0)); g.rotate(roll + (o.tilt || 0));
      for (const row of [0, 1]) PEOPLE.forEach((p, i) => { if (p.row !== row || o.skip?.(i)) return; g.save(); g.translate(p.x, row ? 6 : -46); person(K, g, p, dirs(i), { t, i, open: o.open || 0, lift: o.lift?.(i) || 0 }); g.restore(); });
      hull(K, g, { ...o.hull, t, v }); g.restore(); };
    const rest = i => PEOPLE[i].f;
    if (s === 0) { const z = lerp(.8, .92, ease(u / d)), a = [cam(0, 0, -110, z), cam(1, 0, -110, z), cam(2, 0, -110, z)];
      waves(K, a[0], 70, 250, 90, t * 34); boat(a[1], 90, rest); waves(K, a[1], 150, 210, 84, -t * 46); waves(K, a[2], 330, 300, 120, t * 70 + 90, { near: true }); waves(K, a[2], 560, 340, 130, -t * 50 + 20, { near: true }); }
    if (s === 1) { const k = ease(u / (d * .75)), z = lerp(.95, 1.75, k), x = lerp(-240, 410, k), y = lerp(-110, -130, k), a = [0, 1, 2].map(i => cam(i, x, y, z));
      waves(K, a[0], 60, 250, 90, t * 34); boat(a[1], 90, rest, { lift: i => i === 10 ? out3((u - d * .5) / .5) * 26 : 0 }); waves(K, a[1], 150, 210, 84, -t * 46); waves(K, a[2], 290, 300, 110, t * 70 + 500, { near: true }); }
    if (s === 2) { const k = u / d, z = lerp(1.2, 1.34, k), a = [0, 1, 2].map(i => cam(i, -90, lerp(-10, -40, k), z)), rise = ease(k) * 88;
      waves(K, a[0], 40 - rise * .8, 250, 130, t * 60); boat(a[1], 90, rest, { hull: { open: 1, water: ease(k * 1.05) }, tilt: .03 * k }); waves(K, a[1], 292 - rise, 210, 110, -t * 80); waves(K, a[2], 400 - rise * 1.1, 300, 150, t * 120 + 90, { near: true }); }
    if (s === 3) { const k = u / d, z = lerp(.98, .84, ease(k)), a = [0, 1, 2].map(i => cam(i, 0, -60, z)), sink = ease(seg(u, d * .3, d)) ;
      waves(K, a[0], 60 - 60 * sink, 250, 170, t * 70); boat(a[1], 90, i => (Math.sin(t * 5 + i * 2) > 0 ? 1 : -1), { sink: sink * 190, tilt: sink * .24, open: 1 }); waves(K, a[1], 150 - 30 * sink, 210, 130, -t * 90, { amp: 1 + sink * .5 }); waves(K, a[2], 330 - 90 * sink, 300, 180, t * 130 + 90, { near: true }); }
    if (s === 4) { const z = lerp(1.72, 1.98, ease(u / d)), a = [0, 1, 2].map(i => cam(i, 70, -166, z)), step = d * .72 / 10;
      waves(K, a[0], 40, 250, 70, t * 30); // one after another, every head turns to look at you
      boat(a[1], 90, i => { if (i === 10) return -1; const w = clamp((u - .25 - [7, 3, 8, 1, 6, 2, 9, 0, 5, 4][i] * step * .8) / .34); return PEOPLE[i].f > 0 ? (w < 1 && w > 0 ? Math.cos(w * TAU) : 1) : -Math.cos(w * Math.PI); }, { open: ease(u / d) * .9 });
      waves(K, a[1], 190, 210, 60, -t * 46); }
    if (s === 5) { const z = lerp(1.0, .9, ease(u / 5)), a = [0, 1, 2].map(i => cam(i, 40, -210, z));
      waves(K, a[0], 170, 250, 80, t * 30); const g = a[1]; g.save(); g.translate(0, bob * .7); g.rotate(roll * .6);
      g.save(); g.translate(-640, 0); PEOPLE.slice(7, 10).forEach((p, i) => { g.save(); g.translate(p.x - 20, p.row ? 6 : -46); person(K, g, p, 1, { t, i, open: .7 }); g.restore(); }); hull(K, g, { t, v }); g.restore();
      g.translate(-62, -6); standing(K, g, t); g.restore();
      waves(K, a[1], 180, 210, 84, -t * 40); waves(K, a[2], 330, 300, 120, t * 60 + 90, { near: true }); waves(K, a[2], 560, 340, 130, -t * 50 + 20, { near: true }); }
    return s;
  }
  const clear = () => layers.forEach(([c, g]) => { g.reset(); g.lineCap = g.lineJoin = 'round'; });

  function shadowScreen(t, s, u) {
    const flick = 1 + noise1(t * 7, 3) * .05 + noise1(t * 17, 5) * .025, flare = 1 - ease(seg(t, 0, .9)), dim = s === 5 ? ease(seg(t, L[5] + .2, endcard + .6)) : s === 3 ? .28 * ease(u / 2) : 0;
    const r = (1 - flare * .92) * flick * (1 - dim * .42);
    const lx = W / 2 + Math.sin(t * .9) * 10, ly = 560;
    out.fillStyle = '#1b0702'; out.fillRect(0, 0, W, H);
    const b = out.createRadialGradient(lx, ly, 10, lx, ly + 120, 1250 * r + 20); const k = 1 - dim * .5;
    b.addColorStop(0, `rgba(255,${232 * k | 0},${170 * k * k | 0},1)`); b.addColorStop(.2, `rgba(${255 * (1 - dim * .1) | 0},${186 * k | 0},${74 * k | 0},1)`); b.addColorStop(.5, `rgba(${226 * (1 - dim * .3) | 0},${110 * k | 0},22,1)`); b.addColorStop(.8, `rgba(${128 * k | 0},40,8,1)`); b.addColorStop(1, 'rgba(34,10,3,1)');
    out.fillStyle = b; out.fillRect(0, 0, W, H);
    out.globalCompositeOperation = 'soft-light'; out.globalAlpha = .4; out.drawImage(blotch, 0, 0); out.globalCompositeOperation = 'multiply'; out.globalAlpha = .35; out.drawImage(paper, 0, 0); out.globalCompositeOperation = 'source-over'; out.globalAlpha = 1;
    // moon behind the paper
    if (s !== 4) { const m = out.createRadialGradient(806, 560, 60, 806, 560, 190); m.addColorStop(0, 'rgba(255,246,206,.95)'); m.addColorStop(.35, 'rgba(255,226,150,.42)'); m.addColorStop(1, 'rgba(255,200,100,0)'); out.globalAlpha = 1 - dim * .6; out.fillStyle = m; out.fillRect(600, 350, 420, 420); out.globalAlpha = 1; }
    const shake = noise1(t * 9, 8) * 1.6;
    const lay = (c, a, blur, dx) => { hg.reset(); hg.drawImage(c, 0, 0, W / 4, H / 4); out.globalAlpha = a * .5; out.filter = `blur(${blur * 1.6}px)`; out.drawImage(half, dx, 0, W, H); out.filter = 'none'; out.globalAlpha = a; out.drawImage(c, dx, 0); out.globalAlpha = 1; };
    lay(layers[0][0], .42, 6, shake * 2); lay(layers[1][0], 1, 9, shake);
    if (s === 2 || s === 3) { out.strokeStyle = 'rgba(20,8,3,.4)'; out.lineWidth = 3; for (let i = 0; i < 60; i++) { const q = (hash(i) + t * (1.3 + hash(i + 9) * .5)) % 1, x = hash(i + 77) * 1300 - 60 - q * 160, y = 280 + q * 1200; out.beginPath(); out.moveTo(x, y); out.lineTo(x - 11, y + 74); out.stroke(); } }
    out.filter = 'blur(3px)'; out.drawImage(layers[2][0], shake * 3, 0); out.filter = 'none';
    out.drawImage(frame, 0, 0);
    // the lantern of Diogenes
    out.save(); out.translate(W / 2, 330); out.rotate(Math.sin(t * .9) * .035);
    const f = r * (1 - dim * .55), gl = out.createRadialGradient(0, 14, 0, 0, 14, 210); gl.addColorStop(0, `rgba(255,240,190,${.95 * f})`); gl.addColorStop(.25, `rgba(255,190,80,${.6 * f})`); gl.addColorStop(1, 'rgba(255,140,30,0)'); out.globalCompositeOperation = 'lighter'; out.fillStyle = gl; out.fillRect(-220, -200, 440, 430); out.globalCompositeOperation = 'source-over';
    out.fillStyle = `rgba(255,250,222,${f})`; out.beginPath(); const fh = 34 * f * (1 + noise1(t * 11) * .16); out.moveTo(0, 40 - fh * 1.7); out.bezierCurveTo(16, 26, 13, 46, 0, 47); out.bezierCurveTo(-13, 46, -16, 26, 0, 40 - fh * 1.7); out.fill(); lantern(out); out.restore();
    vignette(out, .5, .5, '12,3,0');
    const nm = { font: 'Fell', size: 31, y: 176, color: 'rgba(255,206,130,.88)' };
    out.save(); out.font = '31px Fell'; out.letterSpacing = '9px'; out.fillStyle = nm.color; out.textAlign = 'right'; out.fillText('DIOGENES', W / 2 - 40, 176); out.textAlign = 'left'; out.fillText('DECODE', W / 2 + 50, 176); out.restore();
  }

  // ---------- vase
  function meander(g, y, h, shift, w) { g.save(); g.fillStyle = CLAY; g.fillRect(0, y, w, h); g.fillStyle = GLAZE; const u = h / 7, n = 8 * u; g.fillRect(0, y + u * .55, w, u * .5); g.fillRect(0, y + h - u * 1.05, w, u * .5); g.strokeStyle = GLAZE; g.lineWidth = u * .82; g.lineJoin = 'miter'; g.lineCap = 'butt'; const c = y + h / 2; for (let x = -n + ((shift % n) + n) % n; x < w + n; x += n) { g.beginPath(); g.moveTo(x, c + 2 * u); g.lineTo(x + u * 6.4, c + 2 * u); g.lineTo(x + u * 6.4, c - 1.9 * u); g.lineTo(x + u * 1.5, c - 1.9 * u); g.lineTo(x + u * 1.5, c + .7 * u); g.lineTo(x + u * 4.4, c + .7 * u); g.lineTo(x + u * 4.4, c - .6 * u); g.lineTo(x + u * 3, c - .6 * u); g.stroke(); g.beginPath(); g.moveTo(x + u * 6, c + 2 * u); g.lineTo(x + n + 1, c + 2 * u); g.stroke(); } g.restore(); }
  function vase(t, s, u) {
    const turn = t * 26; ag.reset(); ag.fillStyle = GLAZE; ag.fillRect(0, 0, 1500, 1140);
    ag.save(); ag.beginPath(); ag.rect(0, 96, 1500, 948); ag.clip();
    // scenes follow one another round the pot: the old one turns away, the new one turns in
    ag.drawImage(layers[0][0], 0, -390); ag.globalAlpha = 1; ag.fillStyle = 'rgba(21,16,14,.5)'; ag.fillRect(0, 0, 1500, 1140); ag.drawImage(layers[1][0], 0, -390); ag.drawImage(layers[2][0], 0, -390); ag.restore();
    meander(ag, 8, 88, turn, 1500); meander(ag, 1044, 88, -turn, 1500);
    ag.globalCompositeOperation = 'multiply'; ag.globalAlpha = .34; ag.drawImage(speck, 0, 0, 1500, 1140); ag.globalCompositeOperation = 'soft-light'; ag.globalAlpha = .75; ag.drawImage(blotch, 0, 0, 1500, 1140); ag.globalAlpha = 1; ag.globalCompositeOperation = 'source-over';
    const swing = cut.slice(1).reduce((a, c) => a + (Math.abs(t - c) < .3 ? -Math.sign(c - t || 1) * ((1 - Math.abs(t - c) / .3) ** 2) * 560 : 0), 0);
    pg.reset(); pg.fillStyle = GLAZE; pg.fillRect(0, 0, W, H);
    // wrap the frieze round the curve of the pot
    const R = 640, y0 = 290; for (let x = 0; x < W; x += 3) { const th = Math.asin((x + 1.5 - W / 2) / R), sx = 750 + th * R * 1.0 - swing, bulge = (1 - Math.cos(th)) * 60; const q = ((sx % 1500) + 1500) % 1500; pg.drawImage(art, Math.min(q, 1496), 0, 3.4, 1140, x, y0 + bulge * .0 - bulge, 3.6, 1140 + 0); }
    pg.fillStyle = CLAY; for (let i = -14; i <= 14; i++) for (const [ya, yb, sg] of [[1740, 1990, 1], [130, -120, 1]]) { const a = i * .13 + ((t * .035) % .13), x = W / 2 + Math.sin(a) * R; if (Math.abs(a) > 1.45) continue; const w = 26 * Math.cos(a); pg.beginPath(); pg.moveTo(x - w, yb); pg.quadraticCurveTo(x - w, ya, x, ya); pg.quadraticCurveTo(x + w, ya, x + w, yb); pg.fill(); pg.fillStyle = GLAZE; pg.beginPath(); pg.moveTo(x - w * .5, yb); pg.quadraticCurveTo(x - w * .5, lerp(ya, yb, .12), x, lerp(ya, yb, .12)); pg.quadraticCurveTo(x + w * .5, lerp(ya, yb, .12), x + w * .5, yb); pg.fill(); pg.fillStyle = CLAY; }
    const shade = pg.createLinearGradient(0, 0, W, 0); shade.addColorStop(0, 'rgba(0,0,0,.78)'); shade.addColorStop(.2, 'rgba(0,0,0,.16)'); shade.addColorStop(.5, 'rgba(0,0,0,0)'); shade.addColorStop(.8, 'rgba(0,0,0,.2)'); shade.addColorStop(1, 'rgba(0,0,0,.82)'); pg.fillStyle = shade; pg.fillRect(0, 0, W, H);
    pg.globalCompositeOperation = 'screen'; const sh = (x, w, a) => { const q = pg.createLinearGradient(x - w, 0, x + w, 0); q.addColorStop(0, 'rgba(255,225,190,0)'); q.addColorStop(.5, `rgba(255,225,190,${a})`); q.addColorStop(1, 'rgba(255,225,190,0)'); pg.fillStyle = q; pg.fillRect(x - w, 0, 2 * w, H); }; sh(230 + Math.sin(t * .4) * 14, 150, .13); sh(214 + Math.sin(t * .4) * 14, 34, .06); sh(905, 60, .06); pg.globalCompositeOperation = 'source-over';
    // opening: the whole pot on a plinth, then we move into the picture
    const z = ease(seg(t, .25, 2.1)); out.fillStyle = '#2a1710'; out.fillRect(0, 0, W, H);
    if (z < 1) { const bg = out.createRadialGradient(400, 700, 60, 540, 900, 1200); bg.addColorStop(0, '#a5583a'); bg.addColorStop(.5, '#5d2a1c'); bg.addColorStop(1, '#1c0c08'); out.fillStyle = bg; out.fillRect(0, 0, W, H);
      const k = Math.exp(lerp(Math.log(.6), Math.log(1.35), z)); out.save(); out.translate(W / 2, lerp(930, 860, z)); out.scale(k, k); out.translate(-W / 2, -860);
      out.fillStyle = 'rgba(0,0,0,.45)'; out.filter = 'blur(24px)'; out.beginPath(); out.ellipse(600, 1700, 420, 46, 0, 0, TAU); out.fill(); out.filter = 'none';
      out.strokeStyle = '#0e0a09'; out.lineWidth = 46; for (const m of [1, -1]) { out.beginPath(); out.moveTo(540 + m * 170, 150); out.bezierCurveTo(540 + m * 520, 60, 540 + m * 560, 330, 540 + m * 420, 470); out.stroke(); out.strokeStyle = 'rgba(255,215,180,.13)'; out.lineWidth = 8; out.stroke(); out.strokeStyle = '#0e0a09'; out.lineWidth = 46; }
      const P = new Path2D('M330 -40 L750 -40 Q770 -40 768 0 Q764 26 730 34 C706 120 716 190 800 250 C1010 360 1090 560 1080 800 C1070 1130 860 1400 740 1540 Q716 1580 730 1610 L830 1680 L830 1712 L250 1712 L250 1680 L350 1610 Q364 1580 340 1540 C220 1400 10 1130 0 800 C-10 560 70 360 280 250 C364 190 374 120 350 34 Q316 26 312 0 Q310 -40 330 -40 Z');
      out.save(); out.clip(P); out.fillStyle = GLAZE; out.fillRect(-20, -60, 1120, 1800); out.drawImage(pot, 0, 0); out.fillStyle = CLAY; for (let i = 0; i < 26; i++) { const a = (i - 12.5) * .12, x = 540 + Math.sin(a) * 420; out.beginPath(); out.moveTo(x - 9, 226); out.lineTo(x + 9, 226); out.lineTo(x + Math.sin(a) * 40, 120); out.fill(); } for (let i = 0; i < 22; i++) { const x = 540 + (i - 10.5) * 34; out.beginPath(); out.moveTo(x - 11, 1540); out.lineTo(x + 11, 1540); out.lineTo(540 + (x - 540) * 1.25, 1440); out.fill(); }
      const e = out.createLinearGradient(0, 0, W, 0); e.addColorStop(0, 'rgba(0,0,0,.7)'); e.addColorStop(.28, 'rgba(255,225,190,.12)'); e.addColorStop(.5, 'rgba(0,0,0,0)'); e.addColorStop(1, 'rgba(0,0,0,.7)'); out.fillStyle = e; out.fillRect(-20, -60, 1120, 1800); out.restore(); out.restore(); }
    if (z > .55) { out.globalAlpha = ease(seg(z, .55, .95)); out.drawImage(pot, 0, 0); out.globalAlpha = 1; }
    vignette(out, .55, .55);
    centered(out, 'DIOGENES DECODE', 212, { font: 'Fell', size: 31, spacing: 9, color: 'rgba(232,150,98,.95)', a: ease(seg(t, 1.6, 2.2)) });
  }
  const film = async t => {
    clear(); const cy = v === 'a' ? 900 : 960, s = scene(t, LW / 2, cy), u = t - cut[s];
    if (v === 'a') shadowScreen(t, s, u); else vase(t, s, u);
    const e = ease(seg(t, endcard, endcard + .5));
    captions(out, S, t, { font: 'Fell', size: 82, y: v === 'a' ? 1500 : 1560, until: endcard });
    if (e > 0) { out.fillStyle = `rgba(10,4,2,${e * .5})`; out.fillRect(0, 0, W, H); centered(out, 'Would you?', 1500, { font: 'Fell', size: 132, a: e }); centered(out, 'Follow for tomorrow’s dilemma', 1580, { font: 'Fell', size: 42, a: ease(seg(t, endcard + .4, endcard + .9)) * .9, color: '#ffcf8e' }); }
  };
  film.step = 2;
  return film;
}
