// Jointed full-body cut-paper figures for the Lantern Shadow Theatre, with the light screen they play on.
import { W, H, clamp, lerp, ease, seg, hash, noise1, canvas, cloud, grain, vignette } from './lib.js';
import { INK, head, lantern, paperFrame } from './lifeboat.js';
const TAU = Math.PI * 2;
export const RED = 'rgba(214,28,14,.86)';

export function limb(K, g, x0, y0, x1, y1, w0, w1) { const a = Math.atan2(y1 - y0, x1 - x0); K.body(g, g => { g.arc(x0, y0, w0, a + Math.PI / 2, a - Math.PI / 2); g.arc(x1, y1, w1, a - Math.PI / 2, a + Math.PI / 2); g.closePath(); }, 2.4); }
const from = (x, y, a, l) => [x + Math.sin(a) * l, y + Math.cos(a) * l];   // angles: 0 hangs down, + swings forward
// o: look, dir, s, walk (phase) | sit (0..1), robe 'long'|'tunic'|'rich'|'coat', arm/back [upper, fore] angles, lean, tilt, open, scarf, point, t
export function fig(K, g, o) {
  const s = o.s || 1, sit = o.sit || 0, t = o.t || 0, br = Math.sin(t * 1.9 + (o.i || 0)) * 2, ph = o.walk ?? null;
  g.save(); g.scale((o.dir || 1) * s, s); g.rotate(o.rot || 0);
  const hx = lerp(0, -40, sit), hy = lerp(-262, -(o.seat ?? 130), sit) - (ph !== null ? Math.abs(Math.sin(ph)) * 9 : 0), ln = o.lean || 0, sx = hx + Math.sin(ln) * 178, sy = hy - Math.cos(ln) * 178 + br;
  const leg = k => { const a = ph !== null ? Math.sin(ph + k * Math.PI) * .5 : k ? -.1 : .12, th = lerp(a, 1.42 - k * .12, sit), kn = lerp(ph !== null ? a - Math.max(0, Math.cos(ph + k * Math.PI)) * .75 : a * .4, o.tuck ? -.5 - k * .15 : -.04 + k * .14, sit); const [kx, ky] = from(hx + (k ? -10 : 10), hy, th, 128), [fx, fy] = from(kx, ky, kn, 126);
    limb(K, g, kx, ky, fx, fy, 19, 11); K.body(g, g => { g.moveTo(fx - 12, fy - 8); g.lineTo(fx + 12, fy - 10); g.quadraticCurveTo(fx + 46, fy + 2, fx + 44, fy + 13); g.lineTo(fx - 14, fy + 13); g.closePath(); }, 2); return [kx, ky, fx, fy]; };
  const L1 = leg(1), arm = (a, far) => { const [u, f] = a, X = sx + (far ? 12 : -4), Y = sy + 26, [ex, ey] = from(X, Y, u, 100), [wx, wy] = from(ex, ey, f, 92); limb(K, g, ex, ey, wx, wy, 13, 8.5);
    (K.skin || K.body)(g, g => { g.ellipse(wx + Math.sin(f) * 12, wy + Math.cos(f) * 12, 13, 17, -f, 0, TAU); }, 2); const [px, py] = from(wx, wy, f, 52); if (o.point && !far) limb(K, g, wx + Math.sin(f) * 12, wy + Math.cos(f) * 12, px, py, 5.5, 4); limb(K, g, X, Y, ex, ey, 27, 20); K.line(g, g => { g.arc(ex, ey, 5, 0, TAU); }, 2.4); return from(wx, wy, f, 14); };
  const hands = {}; if (o.back) hands.back = arm(o.back, 1);
  const L0 = leg(0), rich = o.robe === 'rich', long = rich || (o.robe || 'long') === 'long', hem = long ? 214 : 112, sw = ph !== null ? Math.sin(ph) * 16 : Math.sin(t * 1.3) * 4;
  if (sit > .5) K.body(g, g => { g.moveTo(sx - 36, sy + 8); g.bezierCurveTo(hx - 66, sy + 90, hx - 62, hy, hx - 60, hy + 34); g.lineTo(L0[0] + 6, L0[1] + 26 + (long ? 60 : 0)); g.quadraticCurveTo(L0[0] + 34, L0[1] - 8, L0[0] + 8, L0[1] - 28); g.quadraticCurveTo(hx + 60, hy - 34, sx + 36, sy + 8); g.closePath(); }, 3);
  else K.body(g, g => { g.moveTo(sx - 36, sy + 6); g.bezierCurveTo(sx - 58, sy + 60, hx - 44, hy - 20, hx - (long ? 84 : 62) + sw, hy + hem); g.quadraticCurveTo(hx, hy + hem + 16, hx + (long ? 80 : 60) + sw * .6, hy + hem); g.bezierCurveTo(hx + 46, hy - 20, sx + 50, sy + 60, sx + 34, sy + 6); g.closePath(); }, 3);
  for (let k = 0; k < 4; k++) K.line(g, g => { g.moveTo(sx - 26 + k * 17, sy + 44 + (k % 2) * 20); if (sit > .5) g.quadraticCurveTo(hx - 34 + k * 14, hy - 40, hx - 20 + k * 38, hy + 6 + k * 3); else g.quadraticCurveTo(hx - 34 + k * 22, hy, hx - 56 + k * 38 + sw * .8, hy + hem - 12); }, 2.6);
  K.line(g, g => { g.moveTo(hx - 42, hy - 22); g.quadraticCurveTo(hx, hy - 10, hx + 46, hy - 24); }, 4.5);
  o.trim?.(g, { sx, sy, hx, hy, hem });
  if (rich) for (let k = 0; k < 6; k++) K.line(g, g => { const x = hx - 62 + k * 26 + sw * .7, y = hy + hem - 26; g.moveTo(x, y - 10); g.lineTo(x + 9, y); g.lineTo(x, y + 10); g.lineTo(x - 9, y); g.closePath(); }, 2.6);
  limb(K.skin ? { ...K, body: K.skin } : K, g, sx - 2, sy + 14, sx + Math.sin(ln) * 24, sy - 22, 17, 15);
  g.save(); g.translate(sx + 2 + Math.sin(ln) * 40, sy - 84); g.rotate(o.tilt || 0); g.scale((o.turn ?? 1), 1); head(K, g, o.look, o.open || 0); o.hat?.(g); if (o.crown) K.gel(g, g => { g.moveTo(-46, -40); g.lineTo(-56, -98); g.lineTo(-28, -72); g.lineTo(-6, -108); g.lineTo(14, -72); g.lineTo(42, -94); g.lineTo(36, -36); g.closePath(); }, 'rgba(255,196,60,.95)'); g.restore();
  if (o.scarf) { const fl = Math.sin(t * 3) * 10, x = sx, y = sy; K.gel(g, g => { g.moveTo(x - 32, y - 12); g.bezierCurveTo(x - 14, y + 10, x + 18, y + 10, x + 30, y - 10); g.bezierCurveTo(x + 40, y + 8, x + 26, y + 30, x, y + 32); g.bezierCurveTo(x - 28, y + 30, x - 42, y + 10, x - 32, y - 12); g.moveTo(x - 24, y + 6); g.bezierCurveTo(x - 80, y - 8 + fl, x - 100, y + 34 - fl, x - 150, y + 6 + fl); g.lineTo(x - 152, y + 34 + fl); g.bezierCurveTo(x - 100, y + 62 - fl, x - 70, y + 22 + fl, x - 20, y + 30); g.closePath(); }, RED); }
  if (o.arm) hands.front = arm(o.arm, 0);
  o.held?.(g, hands); g.restore(); return hands;
}
export function coins(K, g, n, t, x0, y0, x1, y1, { arc = 160, r = 15, rate = 1.1, spread = 40 } = {}) { for (let i = 0; i < n; i++) { const p = t * rate - i * .11; if (p <= 0 || p >= 1) continue; const x = lerp(x0, x1, p) + (hash(i) - .5) * spread, y = lerp(y0, y1, p) - Math.sin(p * Math.PI) * (arc + hash(i + 4) * 60), q = Math.abs(Math.cos(t * 9 + i)); K.gel(g, g => g.ellipse(x, y, r * (.25 + .75 * q), r, 0, 0, TAU), 'rgba(255,190,50,.95)'); } }

// the lit paper screen, the frame and the lantern. layers: far, middle, near canvases
export function theatre(out) {
  const layers = [0, 1, 2].map(() => canvas(W, H)), paper = grain(W, H, 5, 34, 2600), blotch = cloud(W, H, 9, { cells: 4, lo: 70, hi: 190 }), [frame, fg] = canvas(), [half, hg] = canvas(W / 4, H / 4); paperFrame(fg);
  const clear = () => layers.forEach(([c, g]) => { g.reset(); g.lineCap = g.lineJoin = 'round'; });
  const cam = (i, x, y, z, dx = 0, dy = 0, r = 0) => { const g = layers[i][1], par = [.6, 1, 1.35][i]; g.setTransform(1, 0, 0, 1, 0, 0); g.translate(W / 2 + dx * par, 900 + dy * par); g.scale(z, z); g.rotate(r); g.translate(-x * par, -y * par); return g; };
  function present(t, { dim = 0, moon = null, night = 0, gel = null, rain = 0, spot = null } = {}) {
    const flick = 1 + noise1(t * 7, 3) * .05 + noise1(t * 17, 5) * .025, flare = 1 - ease(seg(t, 0, .7)), r = (1 - flare * .6) * flick * (1 - dim * .42), k = 1 - dim * .5, lx = W / 2 + Math.sin(t * .9) * 10;
    out.fillStyle = '#1b0702'; out.fillRect(0, 0, W, H);
    const b = out.createRadialGradient(lx, 560, 10, lx, 680, 1250 * r + 20); b.addColorStop(0, `rgba(255,${232 * k | 0},${170 * k * k | 0},1)`); b.addColorStop(.2, `rgba(${255 * (1 - dim * .1) | 0},${186 * k | 0},${74 * k | 0},1)`); b.addColorStop(.5, `rgba(${226 * (1 - dim * .3) | 0},${110 * k | 0},22,1)`); b.addColorStop(.8, `rgba(${128 * k | 0},40,8,1)`); b.addColorStop(1, 'rgba(34,10,3,1)'); out.fillStyle = b; out.fillRect(0, 0, W, H);
    if (night) { const n = out.createRadialGradient(W / 2, 640, 60, W / 2, 760, 1150); n.addColorStop(0, '#9fc3c4'); n.addColorStop(.3, '#3f7b88'); n.addColorStop(.7, '#123b52'); n.addColorStop(1, '#06141f'); out.globalAlpha = night; out.fillStyle = n; out.fillRect(0, 0, W, H); out.globalAlpha = 1; }
    if (gel) { out.globalAlpha = gel[1]; out.globalCompositeOperation = 'multiply'; out.fillStyle = gel[0]; out.fillRect(0, 0, W, H); out.globalCompositeOperation = 'source-over'; out.globalAlpha = 1; }
    out.globalCompositeOperation = 'soft-light'; out.globalAlpha = .4; out.drawImage(blotch, 0, 0); out.globalCompositeOperation = 'multiply'; out.globalAlpha = .35; out.drawImage(paper, 0, 0); out.globalCompositeOperation = 'source-over'; out.globalAlpha = 1;
    if (moon) { const [x, y, q = 1] = moon, m = out.createRadialGradient(x, y, 60 * q, x, y, 190 * q); m.addColorStop(0, 'rgba(255,246,206,.95)'); m.addColorStop(.35, 'rgba(255,226,150,.42)'); m.addColorStop(1, 'rgba(255,200,100,0)'); out.fillStyle = m; out.fillRect(x - 200 * q, y - 200 * q, 400 * q, 400 * q); }
    if (spot) { const [x, y, q, c] = spot, m = out.createRadialGradient(x, y, 0, x, y, q); m.addColorStop(0, c); m.addColorStop(1, 'rgba(0,0,0,0)'); out.globalCompositeOperation = 'lighter'; out.fillStyle = m; out.fillRect(x - q, y - q, 2 * q, 2 * q); out.globalCompositeOperation = 'source-over'; }
    const shake = noise1(t * 9, 8) * 1.6, lay = (c, a, blur, dx) => { hg.reset(); hg.drawImage(c, 0, 0, W / 4, H / 4); out.globalAlpha = a * .5; out.filter = `blur(${blur * 1.6}px)`; out.drawImage(half, dx, 0, W, H); out.filter = 'none'; out.globalAlpha = a; out.drawImage(c, dx, 0); out.globalAlpha = 1; };
    lay(layers[0][0], .4, 6, shake * 2); lay(layers[1][0], 1, 9, shake);
    if (rain) { out.strokeStyle = 'rgba(20,8,3,.4)'; out.lineWidth = 3; for (let i = 0; i < 60; i++) { const q = (hash(i) + t * (1.3 + hash(i + 9) * .5)) % 1, x = hash(i + 77) * 1300 - 60 - q * 160, y = 280 + q * 1200; out.beginPath(); out.moveTo(x, y); out.lineTo(x - 11, y + 74); out.stroke(); } }
    out.filter = 'blur(3px)'; out.drawImage(layers[2][0], shake * 3, 0); out.filter = 'none'; out.drawImage(frame, 0, 0);
    out.save(); out.translate(W / 2, 330); out.rotate(Math.sin(t * .9) * .035); const f = r * (1 - dim * .55) * (1 - night * .45), gl = out.createRadialGradient(0, 14, 0, 0, 14, 210); gl.addColorStop(0, `rgba(255,240,190,${.95 * f})`); gl.addColorStop(.25, `rgba(255,190,80,${.6 * f})`); gl.addColorStop(1, 'rgba(255,140,30,0)'); out.globalCompositeOperation = 'lighter'; out.fillStyle = gl; out.fillRect(-220, -200, 440, 430); out.globalCompositeOperation = 'source-over';
    out.fillStyle = `rgba(255,250,222,${f})`; out.beginPath(); const fh = 34 * f * (1 + noise1(t * 11) * .16); out.moveTo(0, 40 - fh * 1.7); out.bezierCurveTo(16, 26, 13, 46, 0, 47); out.bezierCurveTo(-13, 46, -16, 26, 0, 40 - fh * 1.7); out.fill(); lantern(out); out.restore();
    // a dark foot so the words always read
    const q = out.createLinearGradient(0, 1300, 0, 1560); q.addColorStop(0, 'rgba(14,5,2,0)'); q.addColorStop(1, 'rgba(14,5,2,.72)'); out.fillStyle = q; out.fillRect(0, 1300, W, H - 1300);
    vignette(out, .5, .5, '12,3,0');
    out.save(); out.font = '31px Fell'; out.letterSpacing = '9px'; out.fillStyle = 'rgba(255,206,130,.88)'; out.textAlign = 'right'; out.fillText('DIOGENES', W / 2 - 40, 176); out.textAlign = 'left'; out.fillText('DECODE', W / 2 + 50, 176); out.restore();
  }
  return { layers, clear, cam, present };
}
