// davinci decode: This painting was a present for a baby. Living Canvas, kept simple.
// The painting itself carries the film: slow and close, from blossom to blossom. Four more pictures come in only when the story names somebody:
// Vincent (his own self-portrait), Theo, the real baby (a photograph from 1890), and two paintings for the two dark moments.
import { W, H, clamp, lerp, ease, seg, canvas, image } from './lib.js';
import { canvasFilm, hang } from './canvasfilm.js';

export default async function ({ S, g: out }) {
  const pic = {}; await Promise.all(['whole', 'sky', 'jo', 'self', 'theo', 'grief', 'crows'].map(async n => { pic[n] = await image(`../img/bl_${n}.jpg`); }));
  const L = S.lines.map(l => l.start), E = S.lines.map(l => l.end), w = (li, re, n = 0) => S.lines[li].words.filter(x => re.test(x[0]))[n][1];

  // over the baby's bed: the whole painting in its frame, on a quiet wall
  { const CW = 2700, CH = 4800, [c, g] = canvas(CW, CH), l = g.createRadialGradient(CW / 2, 1850, 200, CW / 2, 2100, 3200); l.addColorStop(0, '#8d8470'); l.addColorStop(.5, '#5d5444'); l.addColorStop(1, '#1f1a13'); g.fillStyle = l; g.fillRect(0, 0, CW, CH);
    const pw = 1960, ph = pw * pic.whole.height / pic.whole.width, x = (CW - pw) / 2, y = 2000 - ph / 2; g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 90; g.shadowOffsetY = 60; g.fillRect(x - 70, y - 70, pw + 140, ph + 140); g.restore(); g.imageSmoothingQuality = 'high'; g.drawImage(pic.whole, x, y, pw, ph);
    for (const [i, k, lw] of [[-6, '#5a3d12', 12], [-18, '#e9c66a', 14], [-40, '#a87a24', 34], [-60, '#f6df9a', 12], [-70, '#6c4a16', 12]]) { g.strokeStyle = k; g.lineWidth = lw; g.strokeRect(x + i, y + i, pw - 2 * i, ph - 2 * i); } pic.wall = c; }

  // the camera's stops on the painting: [centre x, centre y, width shown, turn]
  const STAR = [.292, .668, .185], P = 'whole', SELF = t => ({ p: 'self', ...t }), BABY = t => ({ p: 'jo', ...t });
  const trunkFirst = (q, cw, ch) => Math.hypot((q.x / cw - .5) * .8, 1.02 - q.y / ch) + q.li * .10 + Math.abs(Math.sin(q.k * 91.7)) * .10;      // he starts at the thick branch and works up and out
  const shots = [
    { p: P, a: 0, A: STAR, B: [.300, .655, .235], head: .5 },
    BABY({ a: L[1] - .16, A: [.42, .575, .55], B: [.42, .565, .5] }),
    { p: P, a: L[2] - .16, A: [.535, .40, .33], B: [.555, .315, .33] },
    SELF({ a: L[3] - .18, A: [.5, .44, .72], B: [.48, .385, .42] }),
    { p: 'theo', a: L[4] - .18, A: [.45, .41, .7], B: [.45, .39, .46] },
    BABY({ a: L[5] - .18, A: [.41, .55, .42], B: [.41, .545, .37] }),
    SELF({ a: w(5, /determined/) - .3, A: [.47, .378, .36], B: [.47, .372, .28] }),
    { p: 'sky', a: L[6] - .18, A: [.52, .52, .38], B: [.52, .50, .38], brush: 1 },
    { p: P, a: L[7] - .16, A: [.50, .47, .40], B: [.48, .42, .40], paint: 2.5, when: trunkFirst, brush: 2 },
    { p: P, a: L[8] - .14, A: [.62, .36, .34, -.08], B: [.80, .37, .32, .10] },
    { p: 'grief', a: L[9] - .18, A: [.42, .42, .74], B: [.40, .33, .54] },
    { p: 'wall', a: L[10] - .18, A: [.5, .4167, 1], B: [.5, .4167, .87] },
    BABY({ a: L[11] - .18, A: [.42, .565, .50], B: [.41, .545, .36] }),
    SELF({ a: L[12] - .18, A: [.49, .40, .52], B: [.47, .376, .36] }),
    { p: 'theo', a: L[13] - .18, A: [.43, .40, .46], B: [.42, .39, .36] },
    { p: P, a: w(13, /silent/) - .2, A: [.70, .30, .25], B: [.68, .285, .215] },
    { p: 'crows', a: L[14] - .18, A: [.62, .43, .24], B: [.50, .46, .22] },
    { p: P, a: w(14, /Six/) - .25, A: [.215, .60, .24], B: [.225, .625, .20], tone: 'brightness(.42) saturate(.62)' },
    { p: P, a: L[15] - .18, A: [.555, .265, .22], B: [.56, .25, .26] },
    { p: P, a: L[16] - .18, A: [.14, .46, .27], B: [.30, .43, .27] },
    { p: P, a: L[17] - .18, A: [.46, .68, .36], B: [.52, .345, .36] },
    SELF({ a: L[18] - .18, A: [.5, .43, .69], B: [.49, .40, .56] }),
    BABY({ a: w(18, /his/i) - .3, A: [.41, .55, .46], B: [.405, .545, .38] }),
    { p: P, a: L[19] - .2, A: [.300, .655, .235], B: [.31, .62, .36] },
  ];
  shots.forEach(s => { if (s.p === P) s.true = .8; if (s.p === 'wall') s.true = s.still = 1; });                                                // more of the painting's own surface, less of ours

  // his brush comes in once: a first sweep of blue, then the branches
  const tool = (s, c, t) => { if (!s.brush) return; const u = t - s.a; if (s.brush === 1) return [lerp(180, 860, .5 + .5 * Math.sin(u * 3.1 - 1.2)), lerp(420, 1080, seg(u, 0, s.b - s.a)) + Math.cos(u * 6.2) * 26, .5, '#7fb4c4'];
    const k = seg(u, 0, 2.5); if (k < 1) return [540 + Math.sin(u * 4.6) * lerp(150, 380, k), lerp(1180, 300, ease(k)), .5, '#e6ead2']; const o = ease(seg(u, 2.5, 3.1)); if (o < 1) return [lerp(540 + Math.sin(11.5) * 380, 1180, o), lerp(300, -260, o), .1, '#e6ead2']; };
  const finale = (g, s, t, e) => hang(g, pic.whole, [.31, .62, .36, 0], e, { y: 860, wide: 1.2 });
  return canvasFilm({ S, out, pic, shots, tool, finale, dark: '#0f1a1e', hook: { small: 'PAINTED FOR', big: 'A BABY', size: 190, until: L[1] - .05 } });
}
