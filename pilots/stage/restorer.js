// davinci decode, look B: Restorer's Lens. The real painting at night in a conservation lab: raking light, brass loupe.
import { W, H, clamp, lerp, ease, out3, back, seg, rng, hash, noise1, canvas, image, fx, cloud, vignette, captions, mark, centered } from './lib.js';
const PEARL = [0.6255, 0.5465], AR = 4548 / 3840;

export default async function ({ S, g: out }) {
  const src = await image('../img/girl.jpg'), L = S.lines.map(l => l.start), E = S.lines.map(l => l.end), endcard = E[5] + .5;
  // shader: relief from the real paint surface, lit by a low lamp from the side
  const light = fx(`
    float hg(vec2 p){ return lum(texture(tex0,p).rgb); }
    void main(){ vec2 px=1./res, q=uv*res; vec3 c=texture(tex0,uv).rgb;
      vec2 g=vec2(0.); for(int i=1;i<=3;i++){ float r=float(i)*k; g+=vec2(hg(uv+vec2(r,0)*px)-hg(uv-vec2(r,0)*px), hg(uv+vec2(0,r)*px)-hg(uv-vec2(0,r)*px)); }
      float weave=sin(q.x*.9/z)*sin(q.y*.9/z);
      vec3 n=normalize(vec3(-g*relief-vec2(cos(q.x*.9/z),cos(q.y*.9/z))*.025,1.));
      vec2 d=lamp-q; float dist=length(d); vec3 l=normalize(vec3(d/900.,.42)); float dif=max(0.,dot(n,l)); float fall=1./(1.+pow(dist/spread,2.2));
      float sp=pow(max(0.,dot(reflect(-l,n),vec3(0,0,1))),30.)*.3;
      vec3 warm=vec3(1.,.83,.58), cool=vec3(.16,.42,.47);
      vec3 o=c*(warm*dif*fall*1.95*gain + cool*(.30+.10*n.x)*amb) + warm*sp*fall*gain;
      // everything outside the chosen spot can fall back to cold monochrome
      float m=smoothstep(iso.z*1.25,iso.z*.85,length((q-iso.xy)*vec2(1.,isoy))); vec3 cold=vec3(lum(c))*vec3(.13,.34,.40)*.75+cool*.03; o=mix(o,mix(cold,c*1.02+vec3(.02),m),isoa);
      col=vec4(o,1.); }`, { lamp: 'vec2', relief: 'float', spread: 'float', gain: 'float', amb: 'float', iso: 'vec3', isoy: 'float', isoa: 'float', k: 'float', z: 'float' });
  const [vc, vg] = canvas();
  // draw the painting so that point (u, v) sits at (x, y) and the painting is w pixels wide
  const view = (u, v, w, x, y) => { const h = w * AR; vg.reset(); vg.imageSmoothingQuality = 'high'; vg.fillStyle = '#1a1710'; vg.fillRect(0, 0, W, H); vg.drawImage(src, x - u * w, y - v * h, w, h); return vc; };
  const [lens, lg] = canvas(), dust = Array.from({ length: 70 }, (_, i) => [hash(i), hash(i + 100), hash(i + 200)]);
  const wall = cloud(W, H, 12, { cells: 3, lo: 10, hi: 60 });
  const lampAt = t => [W * .5 + Math.cos(t * .42 + 2.6) * 620, 520 + Math.sin(t * .33) * 260];

  function loupe(cx, cy, r, tilt) { // brass ring, handle, glass
    const g = out; g.save(); g.translate(cx, cy);
    g.save(); g.rotate(tilt); g.shadowColor = 'rgba(0,0,0,.65)'; g.shadowBlur = 40; g.shadowOffsetX = 30; g.shadowOffsetY = 44;
    const hd = g.createLinearGradient(-34, 0, 34, 0); hd.addColorStop(0, '#120a06'); hd.addColorStop(.3, '#5a3520'); hd.addColorStop(.42, '#b97c50'); hd.addColorStop(.6, '#3d2213'); hd.addColorStop(1, '#0c0604');
    g.fillStyle = hd; g.beginPath(); g.moveTo(-20, r + 90); g.bezierCurveTo(-44, r + 260, -40, r + 600, -26, r + 900); g.lineTo(26, r + 900); g.bezierCurveTo(40, r + 600, 44, r + 260, 20, r + 90); g.fill();
    const br = g.createLinearGradient(-26, 0, 26, 0); br.addColorStop(0, '#4a340e'); br.addColorStop(.3, '#fbe6a4'); br.addColorStop(.5, '#d2a03f'); br.addColorStop(1, '#3d2a0a'); g.fillStyle = br; g.fillRect(-19, r + 10, 38, 90); g.fillRect(-26, r + 78, 52, 22); g.restore();
    g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 50; g.shadowOffsetX = 22; g.shadowOffsetY = 34; g.lineWidth = 44; g.strokeStyle = '#7a5a1e'; g.beginPath(); g.arc(0, 0, r + 14, 0, 7); g.stroke(); g.shadowColor = 'transparent';
    const cg = g.createConicGradient(tilt + 1, 0, 0); [[0, '#6d4d16'], [.08, '#f8dd8f'], [.14, '#fffbe2'], [.2, '#d6a746'], [.38, '#60430f'], [.5, '#c79738'], [.58, '#ffefb4'], [.66, '#a87826'], [.85, '#4d360c'], [1, '#6d4d16']].forEach(([a, c]) => cg.addColorStop(a, c));
    g.strokeStyle = cg; g.lineWidth = 34; g.beginPath(); g.arc(0, 0, r + 15, 0, 7); g.stroke(); g.lineWidth = 3; g.strokeStyle = 'rgba(40,24,4,.8)'; g.beginPath(); g.arc(0, 0, r - 1, 0, 7); g.stroke(); g.beginPath(); g.arc(0, 0, r + 15, 0, 7); g.strokeStyle = 'rgba(60,38,6,.45)'; g.stroke();
    // reflections on the glass
    const e = g.createRadialGradient(0, 0, r * .72, 0, 0, r); e.addColorStop(0, 'rgba(0,0,0,0)'); e.addColorStop(1, 'rgba(8,14,14,.55)'); g.fillStyle = e; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill();
    g.globalCompositeOperation = 'screen'; g.strokeStyle = 'rgba(255,240,210,.2)'; g.lineWidth = r * .1; g.beginPath(); g.arc(0, 0, r * .86, 3.5, 4.5); g.stroke(); g.lineWidth = r * .035; g.beginPath(); g.arc(0, 0, r * .74, 3.6, 4.2); g.stroke(); g.restore();
  }
  function glass(cx, cy, r, w, u, v, opt) { // what you see through it: the same paint, bigger, slightly bent
    const im = light([view(u, v, w, cx, cy)], opt); lg.reset(); lg.save(); lg.beginPath(); lg.arc(cx, cy, r, 0, 7); lg.clip(); lg.drawImage(im, 0, 0); for (let i = 1; i <= 7; i++) { const q = r * (1 - i * .022); lg.beginPath(); lg.rect(0, 0, W, H); lg.arc(cx, cy, q, 0, 7, true); lg.save(); lg.clip(); const k = 1 - (8 - i) * .012; lg.translate(cx, cy); lg.scale(1 / k, 1 / k); lg.translate(-cx, -cy); lg.restore(); } lg.restore(); out.drawImage(lens, 0, 0);
  }
  return async t => {
    const base = { relief: 2.7, spread: 860, gain: 1, amb: 1, iso: [0, 0, 1], isoy: 1, isoa: 0, k: 1, z: 1 }, lamp = lampAt(t);
    const cuts = [0, L[1] - .1, L[2] - .1, L[3] - .15, L[4] - .1, L[5] - .2], s = cuts.findLastIndex(c => t >= c), u = t - cuts[s], on = ease(seg(t, 0, .55)) * (t < .4 ? .75 + .25 * Math.sign(noise1(t * 30)) : 1);
    if (s <= 1) { // the lamp sweeps over her cheek and collar; the loupe slides in over the pearl
      const w = 2350 + t * 34, py = 800; out.drawImage(light([view(PEARL[0] - .02, PEARL[1], w, W / 2, py)], { ...base, lamp, gain: on }), 0, 0);
      const a = ease(seg(t, .5, 1.5)), r = 330, x = lerp(1500, W / 2 + 26, a) + noise1(t * .5, 4) * 12, y = lerp(1250, py, a) + noise1(t * .5, 7) * 10; if (a > 0) { glass(x, y, r, w * 2.15, PEARL[0], PEARL[1] - .012, { ...base, lamp, relief: 2.8, k: 2, z: 2, gain: 1.25 }); loupe(x, y, r, -.5);
        const W1 = S.lines[1].words, bits = [['no hook', S.lines[0].words.at(-1)[1], -58, -150], ['no wire', W1[1][1], 40, -196], ['no loop', W1[3][1], 92, -140]];
        bits.forEach(([txt, at, dx, dy]) => { const p = back(seg(t, at, at + .35)); if (p <= 0) return; const lx = x + dx * 3.1 - 20, ly = y - 300 + dy * 1.0 - (dx === 40 ? 40 : 0); out.save(); out.globalAlpha = clamp(p) * (1 - ease(seg(t, E[1] - .1, E[1] + .3))); out.strokeStyle = 'rgba(255,224,150,.85)'; out.lineWidth = 2.5; out.beginPath(); out.moveTo(x + 8, y - 92); out.lineTo(lerp(x + 8, lx, p), lerp(y - 92, ly + 16, p)); out.stroke(); out.beginPath(); out.arc(x + 8, y - 92, 20 + 5 * Math.sin(t * 5), 0, 7); out.stroke(); out.font = '58px Cormorant'; out.textAlign = 'center'; out.fillStyle = '#ffe9b8'; out.shadowColor = '#000'; out.shadowBlur = 16; out.fillText(txt, lx, ly); out.restore(); }); }
    } else if (s <= 4) { // through the glass: only paint
      const zoom = s === 2 ? ease(u / 2.4) : 1, w = lerp(5000, 9200, zoom) + (t - cuts[2]) * 40, cx = W / 2, cy = 800, one = ease(seg(t, L[3] - .1, L[3] + .45)), two = ease(seg(t, L[4] - .05, L[4] + .35)), px = w / 3840;
      const A = [cx + 10 * px, cy + 56 * px, 72 * px], B = [cx - 56 * px, cy - 32 * px, 52 * px];
      const iso = [lerp(A[0], B[0], two), lerp(A[1], B[1], two), lerp(A[2], B[2], two)], pull = two > 0 ? 0 : 0;
      const drift = noise1(t * .4) * 10; out.drawImage(light([view(PEARL[0], PEARL[1], w, cx + drift, cy)], { ...base, lamp: [lamp[0], lamp[1]], relief: 3.2, k: 3, z: 3, gain: 1.15, spread: 900, iso: [iso[0] + drift, iso[1], iso[2]], isoy: lerp(1.7, 1, two), isoa: one }), 0, 0);
      loupeRim(t);
      if (one > 0) { const f = two > 0 ? two : one, [lx, ly] = [iso[0] + drift, iso[1]], r = iso[2]; out.save(); out.strokeStyle = `rgba(255,224,150,${.9 * one})`; out.lineWidth = 3.5; out.setLineDash([3000 * f, 9999]); out.beginPath(); out.ellipse(lx, ly, r * 1.25, r * 1.25 / lerp(1.7, 1, two), -.2, -1, 5.3); out.stroke(); out.restore(); }
    } else { // back to the easel, and the lamp goes out on the pearl
      const d = E[5] - cuts[5], k = ease(seg(u, 0, d * .55)), w = Math.exp(lerp(Math.log(9200), Math.log(880), k)), x = W / 2 + (PEARL[0] - .5) * 880 * k, cy = lerp(800, 860 + (PEARL[1] - .5) * 880 * AR, k), wi = S.lines[5].words.findIndex(q => /was/.test(q[0])), vt = S.lines[5].words[wi][1], v = ease(seg(t, vt + .1, vt + 1.1));
      const im = light([view(PEARL[0], PEARL[1], w, x, cy)], { ...base, lamp: [lerp(lamp[0], 230, k), lerp(lamp[1], 420, k)], relief: lerp(3, 1.3, k), k: lerp(3, 1, k), z: lerp(3, 1, k), spread: lerp(900, 1150, k), gain: 1.15 });
      const h = w * AR, x0 = x - PEARL[0] * w, y0 = cy - PEARL[1] * h;
      const bg = out.createRadialGradient(300, 500, 50, 540, 900, 1300); bg.addColorStop(0, '#2d5254'); bg.addColorStop(.5, '#122a2d'); bg.addColorStop(1, '#050c0e'); out.fillStyle = bg; out.fillRect(0, 0, W, H); out.globalCompositeOperation = 'soft-light'; out.drawImage(wall, 0, 0); out.globalCompositeOperation = 'source-over';
      if (k > .3) { // easel and frame
        out.fillStyle = '#1b0f08'; for (const [a, b, c, e] of [[250, 200, 60, 1900], [770, 200, 960, 1900], [540, 120, 540, 1700]]) { out.strokeStyle = '#24140a'; out.lineWidth = 34; out.beginPath(); out.moveTo(a, b); out.lineTo(c, e); out.stroke(); out.strokeStyle = 'rgba(220,160,90,.16)'; out.lineWidth = 6; out.beginPath(); out.moveTo(a - 12, b); out.lineTo(c - 12, e); out.stroke(); }
        out.save(); out.shadowColor = 'rgba(0,0,0,.8)'; out.shadowBlur = 70; out.shadowOffsetY = 40; out.fillStyle = '#5c4015'; out.fillRect(x0 - 62, y0 - 62, w + 124, h + 124); out.restore();
        const fr = out.createLinearGradient(x0 - 62, y0 - 62, x0 + w, y0 + h); [[0, '#f8dd92'], [.18, '#b58632'], [.35, '#e8c66c'], [.6, '#7b581c'], [.8, '#a77a2d'], [1, '#3c2a0c']].forEach(([a, c]) => fr.addColorStop(a, c)); out.strokeStyle = fr; out.lineWidth = 44; out.strokeRect(x0 - 32, y0 - 32, w + 64, h + 64); out.lineWidth = 5; out.strokeStyle = 'rgba(30,18,4,.7)'; out.strokeRect(x0 - 14, y0 - 14, w + 28, h + 28); out.strokeRect(x0 - 40, y0 - 40, w + 80, h + 80); out.fillStyle = '#2d1a0d'; out.fillRect(170, y0 + h + 62, 740, 46); }
      out.save(); out.beginPath(); out.rect(x0, y0, w, h); out.clip(); out.drawImage(im, 0, 0); out.restore();
      if (v > 0) { const r = w * .045, sh = out.createRadialGradient(x, cy, 0, x, cy, r * 1.7); sh.addColorStop(0, `rgba(28,18,12,${v})`); sh.addColorStop(.45, `rgba(28,18,12,${v * .92})`); sh.addColorStop(1, 'rgba(28,18,12,0)'); out.fillStyle = sh; out.beginPath(); out.arc(x, cy, r * 1.7, 0, 7); out.fill(); out.strokeStyle = `rgba(255,224,150,${v})`; out.lineWidth = 3; out.setLineDash([7, 9]); out.beginPath(); out.arc(x, cy, r * 1.0, 0, 7); out.stroke(); out.setLineDash([]); } }
    // dust in the lamp beam
    out.save(); out.globalCompositeOperation = 'screen'; const bm = out.createLinearGradient(0, 0, 760, 1100); bm.addColorStop(0, 'rgba(255,214,150,.15)'); bm.addColorStop(1, 'rgba(255,214,150,0)'); out.fillStyle = bm; out.filter = 'blur(60px)'; out.beginPath(); out.moveTo(-60, 60); out.lineTo(1160, 700); out.lineTo(620, 1700); out.lineTo(-60, 300); out.fill(); out.filter = 'none';
    for (const [a, b, c] of dust) { const x = ((a + t * .012 * (c + .3)) % 1) * W, y = ((b - t * .016 * (c + .2) + 1) % 1) * H; out.fillStyle = `rgba(255,232,190,${.1 + .3 * c * Math.max(0, Math.sin(t * 1.3 + a * 40))})`; out.beginPath(); out.arc(x, y, 1 + c * 2.4, 0, 7); out.fill(); } out.restore();
    vignette(out, .72, .42, '3,8,9');
    const e = ease(seg(t, endcard, endcard + .6));
    if (e > 0) { out.fillStyle = `rgba(3,9,10,${e * .35})`; out.fillRect(0, 0, W, H); centered(out, 'decoded.', 1610, { font: 'Cormorant', size: 116, a: e }); centered(out, 'Follow for tomorrow’s painting', 1676, { font: 'Cormorant', size: 40, a: ease(seg(t, endcard + .4, endcard + 1)) * .85, color: '#f0d48e' }); }
    mark(out, 'davinci decode', { font: 'Cormorant', size: 32, color: 'rgba(240,212,142,.9)' });
    captions(out, S, t, { font: 'Cormorant', size: 88, y: 1500, until: endcard });
    function loupeRim(t) { const g = out, r = 760, cy = 800; g.save(); g.beginPath(); g.rect(0, 0, W, H); g.arc(W / 2, cy, r - 10, 0, 7, true); g.fillStyle = 'rgba(2,8,9,.9)'; g.fill(); const cg = g.createConicGradient(1 + t * .05, W / 2, cy); [[0, '#6d4d16'], [.1, '#f8dd8f'], [.14, '#fffbe2'], [.22, '#d6a746'], [.4, '#60430f'], [.55, '#ffefb4'], [.68, '#a87826'], [1, '#6d4d16']].forEach(([a, c]) => cg.addColorStop(a, c)); g.strokeStyle = cg; g.lineWidth = 46; g.beginPath(); g.arc(W / 2, cy, r + 8, 0, 7); g.stroke(); g.lineWidth = 4; g.strokeStyle = 'rgba(30,18,2,.8)'; g.beginPath(); g.arc(W / 2, cy, r - 14, 0, 7); g.stroke(); g.restore(); }
  };
}
