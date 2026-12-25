// Ink & Press: every scene is a hand-pulled print in four inks, slightly out of line, shaded with engraved cuts.
import { W, H, clamp, lerp, ease, out3, seg, hash, noise1, canvas, fx, mark, centered } from './lib.js';
import { SCENES, draw, pair, trace } from './scenes.js';
const INK = '#1a2145', RED = '#e4482c', GOLD = '#f6b52f', CREAM = '#f4ead2', BG = ['#2f8f8a', '#3a3f86', '#ef9f2f', '#d9482f'], MIDS = ['#8fc9b8', '#7f8bd0', '#c9d6c0', '#f0a08a'];
export default async function ({ g: out }) {
  const [ca, a] = canvas(), [cb, b] = canvas(), press = fx(`
    void main(){ vec2 q=uv*res; vec2 n=vec2(vn(q/5.+t*7.)-.5,vn(q/5.+31.+t*7.)-.5)*2.6/res; vec2 off=vec2(5.,-4.)+vec2(h1(vec2(floor(t*6.),1.))-.5,h1(vec2(floor(t*6.),2.))-.5)*3.;
      float edge=vn(vec2(q.x/60.,k*3.))*50.; float wa=step(q.y+edge, k*(res.y+500.)-60.), wb=step(q.y+edge, k*(res.y+500.)-120.);
      vec3 c0=mix(texture(tex2,uv+n+off/res).rgb, texture(tex0,uv+n+off/res).rgb, wa); vec4 l1=mix(texture(tex3,uv+n), texture(tex1,uv+n), wb);
      float sp=smoothstep(.80,.90,vn(q/2.2)*.6+vn(q/9.)*.5); float mott=vn(q/130.)*.09+vn(q/26.)*.05; vec3 paper=vec3(.955,.915,.82);
      vec3 c=mix(c0,paper,sp*.5)+mott-.06; float ink=l1.a*(1.-.55*smoothstep(.74,.9,vn(q/1.8+9.)*.55+vn(q/14.)*.5)); c=mix(c,vec3(.095,.12,.26),ink);
      float bar=smoothstep(46.,0.,abs(q.y+edge-(k*(res.y+500.)-60.)))*step(k,.999)*step(.001,k); c=mix(c,vec3(.98,.95,.86),bar*.65);
      c*=.965+.07*h1(q+.5); col=vec4(c,1.); }`, { t: 'float', k: 'float' }, 4), [cc, c] = canvas(), [cd, d] = canvas();
  function pull(ga, gb, i, u, t) { const sh = draw(i, u), bg = BG[i], mid = MIDS[i]; ga.reset(); gb.reset(); gb.lineCap = gb.lineJoin = 'round'; ga.fillStyle = bg; ga.fillRect(0, 0, W, H); ga.translate(W / 2, 820); gb.translate(W / 2, 820);
    // rays or rings cut into the background
    ga.save(); ga.fillStyle = CREAM; ga.globalAlpha = .17; const [cx, cy] = [[240, -420], [230, 40], [0, -400], [-80, -200]][i]; for (let k = 0; k < 26; k++) { const q = k / 26 * 6.283 + t * .05; ga.beginPath(); ga.moveTo(cx, cy); ga.lineTo(cx + Math.cos(q) * 2200, cy + Math.sin(q) * 2200); ga.lineTo(cx + Math.cos(q + .11) * 2200, cy + Math.sin(q + .11) * 2200); ga.fill(); } ga.restore();
    sh.forEach((s, n) => { const fill = s.a === 1 ? (i === 3 ? GOLD : RED) : s.a === 2 ? GOLD : s.back ? (s.t > .8 ? CREAM : s.t < .3 ? INK : mid) : s.t > .66 ? CREAM : s.t > .4 ? mid : INK, dark = fill === INK; ga.fillStyle = fill; trace(ga, s.p); ga.closePath(); ga.fill();
      gb.save(); gb.globalCompositeOperation = 'destination-out'; trace(gb, s.p); gb.closePath(); gb.fill(); gb.restore();
      gb.strokeStyle = gb.fillStyle = INK; if (!s.ground) { gb.lineWidth = s.tiny ? 2 : s.small ? 4.5 : 7; trace(gb, s.p); gb.closePath(); gb.stroke(); }
      if (dark && s.tiny) { trace(gb, s.p); gb.fill(); }
      if (dark) { ga.strokeStyle = s.ground ? mid : CREAM; ga.lineCap = 'round'; for (const f of s.f || []) { ga.lineWidth = 4; trace(ga, f); ga.stroke(); } } else for (const f of s.f || []) { gb.lineWidth = s.small ? 3 : 4.6; trace(gb, f); gb.stroke(); }
      if (s.tiny || s.sun || s.glow) return; // engraved shading on the side away from the light: cuts that swell and taper
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const [x, y] of s.p) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } x0 = Math.max(x0, -560); x1 = Math.min(x1, 560); y1 = Math.min(y1, 1120); const wd = Math.min(x1 - x0, y1 - y0), sd = clamp(wd * .32, 8, 74), G = dark ? ga : gb;
      if (s.ground) { G.strokeStyle = dark ? mid : INK; for (let y = y0 + 16, m = 0; y < y1; y += 12 + m * 2.4, m++) { G.lineWidth = 2 + m * .22; G.globalAlpha = .7; G.beginPath(); for (let x = -560; x <= 560; x += 40) G.lineTo(x, y + noise1(x * .01 + m, 4) * 5); G.stroke(); } G.globalAlpha = 1; return; }
      G.save(); const P = new Path2D(), Q = new Path2D(); s.p.forEach(([x, y]) => { P.lineTo(x, y); Q.lineTo(x - sd, y - sd * .55); }); P.closePath(); Q.rect(-3000, -3000, 6000, 6000); Q.closePath(); G.clip(P); G.clip(Q, 'evenodd'); G.strokeStyle = dark ? (s.back ? '#5560a8' : mid) : INK; const stp = s.small ? 8 : 10.5; for (let q = x0 + y0 * .5 - 40; q < x1 + y1 * .5 + 40; q += stp) { G.lineWidth = dark ? 2 : 2.4 + hash(Math.round(q / stp) + n) * 1.5; G.beginPath(); G.moveTo(q - (y0 - 4) * .5, y0 - 4); G.lineTo(q - (y1 + 4) * .5, y1 + 4); G.stroke(); } G.restore(); }); }
  return async t => { const T = Math.floor(t * 12) / 12, { i, u, k, prev, pu } = pair(t); pull(a, b, i, u - (t - T), T); if (k < 1) pull(c, d, prev, pu - (t - T), T); out.drawImage(press([ca, cb, cc, cd], { t: Math.floor(t * 6) / 6, k: k < 1 ? ease(k) : 1 }), 0, 0);
    const o = { font: 'Barlow', blur: 0, shadow: 'rgba(0,0,0,0)' }; mark(out, 'diogenes decode', { font: 'Barlow', size: 27, color: CREAM }); out.save(); out.globalAlpha = k; out.translate(W / 2, 1540); out.rotate(-.018); out.font = '62px Barlow'; const w = out.measureText(SCENES[i].tag).width + 74; out.fillStyle = CREAM; out.fillRect(-w / 2, -64, w, 96); out.fillStyle = INK; out.textAlign = 'center'; out.fillText(SCENES[i].tag, 0, 6); out.restore(); };
}
