// The Living Tapestry loom: Flat drawings turned into wool and gold thread on linen, moving in stitched steps.
import { W, H, clamp, lerp, ease, out3, back, seg, rng, hash, noise1, canvas, fx, cloud, captions, mark, centered, vignette } from './lib.js';
import { person, face } from './lifeboat.js';
const TAU = Math.PI * 2;
// natural dyes, plus gold thread (index 4)
const DYE = { ink: '#2a201d', madder: '#a3301f', deep: '#6b1f1a', woad: '#2c5069', gold: '#dca62a', sky: '#7fa3a8', moss: '#566d3c', olive: '#8a8248', umber: '#6f4527', skin: '#5f3a27', cream: '#ecdfbf', clay: '#c4703a', lilac: '#8d7c9c', flesh: '#d8a07a', red: '#cf2a1c', night: '#16283a' };
const names = Object.keys(DYE), rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);

export { DYE };

export function loom(out) {
  const X0 = 40, X1 = W - 40, Y0 = 250, Y1 = 1395;
  const stitch = fx(`
    const int N=${names.length}; const vec3 P[N]=vec3[N](${names.map(n => `vec3(${rgb(DYE[n]).map(v => v.toFixed(3))})`)});
    int dye(vec3 c){ int b=0; float m=9.; for(int i=0;i<N;i++){ vec3 e=(P[i]-c)*vec3(1.,1.15,.9); float d=dot(e,e); if(d<m){m=d;b=i;} } return b; }
    vec4 art(vec2 q){ return texture(tex0,(q*cam.z+cam.xy)/res); }
    float seen(vec2 q){ return step(length(q-org)/2300.+(h1(floor(q/26.))-.5)*.09, grow); }
    void main(){
      vec2 s=uv*res; // the cloth hangs and sways
      float sway=sin(s.x*.0072+t*.7)+.6*sin(s.x*.0131-t*.5+s.y*.0012); s.y+=sway*5.*smoothstep(${Y0}.,${Y1}.,s.y); s.x+=sin(s.y*.004+t*.6)*3.*smoothstep(${Y0}.,${Y1}.,s.y);
      vec2 q=(s-cam.xy)/cam.z;
      float edge=min(min(s.x-${X0}.,${X1}.-s.x),min(s.y-${Y0}.,${Y1}.-s.y));
      float fr=${Y1}.-s.y; bool fringe=fr<0. && fr>-74.-16.*h1(vec2(floor(s.x/13.),3.)) && edge>-90. && s.x>${X0}. && s.x<${X1}.;
      if(edge<0. && !fringe){ col=vec4(0.); return; }
      if(fringe){ float f=fract(s.x/13.); float sh=1.-pow(abs(f-.5)*2.,2.); vec3 c=mix(vec3(.62,.2,.13),vec3(.83,.7,.42),step(.5,fract(s.x/52.))); col=vec4(c*(.25+.75*sh)*(.8+.2*sin(s.y*.8+f*6.))*step(.12,sh),step(.12,sh)); return; }
      // linen ground
      vec2 w=q/4.6; float ov=step(.5,fract((floor(w.x)+floor(w.y))*.5)); vec2 f=fract(w)-.5; float th=mix(1.-3.2*f.x*f.x,1.-3.2*f.y*f.y,ov); float sl=vn(vec2(q.x/90.,floor(w.y)))*.5+vn(vec2(floor(w.x),q.y/90.))*.5;
      vec3 c=vec3(.80,.715,.555)*(.60+.36*th)*(.82+.3*sl)*(.9+.16*vn(q/140.)); float shine=0.;
      vec4 a=art(q); 
      // shadow of the raised threads on the linen
      float sh=max(art(q+vec2(-3.5,-5.)).a*seen(q+vec2(-3.5,-5.)),art(q+vec2(-1.5,-2.5)).a*seen(q)); c*=1.-.5*sh;
      for(int pass=0;pass<2;pass++){ // second pass: neighbours' threads that lie across the edge
        vec4 a0=art(q+(pass==0?vec2(0.):vec2(3.5,2.)*(h1(floor(q/9.))-.5)*2.)); if(a0.a<.5) continue; int d0=dye(a0.rgb);
        float an=float(d0)*2.399+.35; if(d0==0) an=.8; if(d0==4) an=0.12; vec2 r=vec2(cos(an)*q.x+sin(an)*q.y,-sin(an)*q.x+cos(an)*q.y);
        float tw=d0==4?5.2:6.6, ln=d0==0?17.:d0==${names.indexOf('cream')}?10.:d0==4?20.:34.; float row=floor(r.y/tw); float al=r.x/ln+h1(vec2(row,float(d0)))*7.; float ce=floor(al); vec2 m=vec2((ce+.5-h1(vec2(row,float(d0)))*7.)*ln,(row+.5)*tw);
        vec2 mq=vec2(cos(an)*m.x-sin(an)*m.y,sin(an)*m.x+cos(an)*m.y); if(seen(mq)<.5) continue; vec4 ac=art(mq); int d=ac.a>.5?dye(ac.rgb):d0; if(d==0||d0==0) d=d0;
        float v=(fract(r.y/tw)-.5)*2., uu=(fract(al)-.5)*2.; float pr=1.-v*v; float ends=1.-pow(abs(uu),7.); float twist=.5+.5*sin((r.x*1.15+r.y*2.1)); float jit=h1(vec2(row,ce)+float(d));
        c=P[d]*(.34+.74*pr)*(.62+.38*ends)*(.84+.18*twist)*(.80+.4*jit); if(d==4){ shine=pow(max(0.,sin(s.x*.006+s.y*.0042-t*1.1+jit*1.6)),10.)*pr; c+=vec3(1.,.86,.5)*(shine*.75+.10*pr); } else c+=vec3(1.,.9,.75)*.05*pr*pr; break; }
      float fold=.80+.20*sway*.62*smoothstep(${Y0 - 300}.,${Y1}.,s.y)+.06; float lamp=1.18-.62*pow(length((uv-vec2(.42,.36))*vec2(.9,1.15)),1.35);
      float hem=smoothstep(0.,16.,edge); c*=fold*lamp*(.55+.45*hem)*vec3(1.05,.97,.84); col=vec4(c,1.); }`,
    { cam: 'vec3', org: 'vec2', grow: 'float', t: 'float' }, 1);
  const [ac, g] = canvas();
  // ---- drawing kit: flat dye with a dark stem-stitch outline
  const shape = (fn, dye, o = 7) => { g.beginPath(); fn(g); if (dye) { g.fillStyle = DYE[dye]; g.fill(); } if (o) { g.strokeStyle = DYE.ink; g.lineWidth = o; g.stroke(); } };
  const line = (fn, dye = 'ink', w = 7) => { g.beginPath(); fn(g); g.strokeStyle = DYE[dye]; g.lineWidth = w; g.stroke(); };
  const K = (cloth, skin = 'skin', hair = 'ink') => ({ skin: (g, fn) => shape(fn, skin, 6), body: (g, fn) => shape(fn, fn === face ? skin : cloth, 6), hair: (g, fn) => { g.beginPath(); fn(g); g.fillStyle = DYE[hair]; g.fill(); }, line: (g, fn, w) => { if (w > 2.55) line(fn, 'ink', 5.5); }, hole: (g, fn) => { g.beginPath(); fn(g); g.fillStyle = DYE.cream; g.fill(); }, dot: (g, fn) => { g.beginPath(); fn(g); g.fillStyle = DYE.ink; g.fill(); }, gel: (g, fn) => shape(fn, 'gold', 4) });
  function camel(x, y, s, t, i, o = {}) {
    const st = t * 3.4 + i * 1.3, bob = Math.abs(Math.sin(st)) * 7; g.save(); g.translate(x, y - bob * s); g.scale(s, s); const cl = o.coat || (i % 2 ? 'clay' : 'olive');
    const leg = (lx, ph, far) => { const a = Math.sin(st + ph) * .36, k = Math.max(0, Math.cos(st + ph)) * .55, kx = lx + Math.sin(a) * 72, ky = 16 + Math.cos(a) * 72, fx = kx + Math.sin(a - k) * 74, fy = ky + Math.cos(a - k) * 74; line(g => { g.moveTo(lx, 0); g.lineTo(kx, ky); g.lineTo(fx, fy); g.lineTo(fx + 14, fy + 2); }, 'ink', 30); line(g => { g.moveTo(lx, 0); g.lineTo(kx, ky); g.lineTo(fx, fy); g.lineTo(fx + 12, fy + 1); }, far ? 'umber' : cl, 17); };
    leg(-72, 2.2, 1); leg(84, 5.2, 1);
    line(g => { g.moveTo(-108, -30); g.quadraticCurveTo(-140, 10, -126 + Math.sin(st) * 9, 58); }, 'ink', 9);
    shape(g => { g.moveTo(-110, -20); g.bezierCurveTo(-125, -70, -90, -100, -60, -98); g.bezierCurveTo(-45, -152, 5, -160, 25, -100); g.bezierCurveTo(60, -95, 80, -80, 95, -60); g.bezierCurveTo(120, -30, 135, -50, 140, -90); g.bezierCurveTo(145, -130, 150, -165, 175, -174); g.bezierCurveTo(190, -188, 215, -178, 242, -160); g.bezierCurveTo(252, -148, 240, -136, 222, -138); g.bezierCurveTo(205, -140, 195, -138, 190, -126); g.bezierCurveTo(182, -90, 178, -40, 150, 0); g.bezierCurveTo(130, 28, 90, 30, 60, 26); g.lineTo(-70, 26); g.bezierCurveTo(-100, 20, -108, 0, -110, -20); }, cl);
    leg(-88, 0); leg(98, 3.1);
    shape(g => g.arc(194, -162, 4, 0, TAU), 'ink', 4); line(g => { g.moveTo(218, -144); g.lineTo(196, -128); g.lineTo(178, -168); }, 'madder', 7);
    const cloth = ['madder', 'woad', 'moss', 'lilac'][i % 4]; shape(g => { g.moveTo(-66, -104); g.quadraticCurveTo(-16, -168, 34, -104); g.lineTo(50, 0); g.lineTo(-78, 0); g.closePath(); }, cloth); line(g => { g.moveTo(-72, -16); g.lineTo(46, -16); }, 'gold', 11); for (let k = 0; k < 4; k++) shape(g => { const px = -52 + k * 26; g.moveTo(px, -62); g.lineTo(px + 10, -48); g.lineTo(px, -34); g.lineTo(px - 10, -48); g.closePath(); }, 'gold', 0);
    if (o.rider) { g.save(); g.translate(-14, -128); g.scale(.86, .86); person(K(o.rider.cloth), g, { s: 1, look: o.rider.look }, 1, { t, i, open: .3 }); if (o.rider.king) king(); g.restore(); }
    else { shape(g => g.rect(-62, -214, 92, 70), 'umber'); for (let k = 0; k < 9; k++) shape(g => g.arc(-50 + (k % 5) * 17 + (k > 4 ? 8 : 0), -222 - (k > 4 ? 16 : 0), 12, 0, TAU), 'gold', 3.5); line(g => { g.moveTo(-62, -180); g.lineTo(30, -180); }, 'gold', 9); }
    g.restore();
  }
  function king() { shape(g => { g.moveTo(-46, -206); g.lineTo(-56, -262); g.lineTo(-30, -238); g.lineTo(-4, -276); g.lineTo(18, -238); g.lineTo(44, -258); g.lineTo(38, -204); g.quadraticCurveTo(-4, -222, -46, -206); }, 'gold', 6); }
  function coin(x, y, r, sq = 1) { shape(g => g.ellipse(x, y, r, r * sq, 0, 0, TAU), 'gold', 5); if (r > 16) line(g => g.ellipse(x, y, r * .62, r * .62 * sq, 0, 0, TAU), 'umber', 4); }
  function borders(from, to) { // birds, beasts and bars, as in the Bayeux Tapestry
    for (const [y, f] of [[-440, 1], [440, -1]]) { line(g => { g.moveTo(from, y - 58); g.lineTo(to, y - 58); }, 'madder', 9); line(g => { g.moveTo(from, y + 58); g.lineTo(to, y + 58); }, 'madder', 9);
      for (let n = Math.floor(from / 150); n < to / 150; n++) { const x = n * 150; line(g => { g.moveTo(x, y - 52); g.lineTo(x + 22, y + 52); }, n % 2 ? 'woad' : 'moss', 11); g.save(); g.translate(x + 88, y + 4); g.scale(n % 2 ? 1 : -1, 1); const c = ['madder', 'woad', 'olive', 'clay'][((n % 4) + 4) % 4];
        if (n % 3) { shape(g => { g.moveTo(-44, 14); g.bezierCurveTo(-24, -24, 6, -20, 18, -30); g.bezierCurveTo(24, -44, 42, -40, 40, -28); g.lineTo(52, -24); g.lineTo(38, -20); g.bezierCurveTo(34, 14, 0, 26, -16, 16); g.closePath(); }, c, 5); line(g => { g.moveTo(-20, 2); g.quadraticCurveTo(0, -12, 14, 2); }, 'cream', 5); line(g => { g.moveTo(2, 20); g.lineTo(4, 40); g.moveTo(12, 16); g.lineTo(16, 40); }, 'ink', 5); }
        else { line(g => { g.moveTo(0, 42); g.quadraticCurveTo(-4, 0, 0, -34); }, 'moss', 8); for (const m of [-1, 1]) for (let k = 0; k < 3; k++) shape(g => g.ellipse(m * 20, 22 - k * 24, 17, 8, -m * .5, 0, TAU), k % 2 ? 'moss' : 'olive', 4); shape(g => g.arc(0, -36, 9, 0, TAU), 'madder', 4); }
        g.restore(); } } }
  const latin = (txt, x, y, size = 58, dye = 'ink') => { g.save(); g.font = `800 ${size}px Cinzel`; g.textAlign = 'center'; g.letterSpacing = '5px'; g.fillStyle = DYE[dye]; g.fillText(txt, x, y); g.strokeStyle = DYE[dye]; g.lineWidth = dye === 'ink' ? 3 : size * .09; g.strokeText(txt, x, y); g.restore(); };
  function dunes(from, to, y) { shape(g => { g.moveTo(from, 370); g.lineTo(from, y); for (let x = from; x <= to; x += 30) g.lineTo(x, y + Math.sin(x * .0062) * 34 + Math.sin(x * .017) * 10); g.lineTo(to, 370); }, 'clay'); for (let k = 0; k < 2; k++) line(g => { for (let x = from; x <= to; x += 30) g.lineTo(x, y + 62 + k * 44 + Math.sin(x * .0062 + .4 + k) * 24); }, 'umber', 6); }
  function palm(x, y, s) { g.save(); g.translate(x, y); g.scale(s, s); line(g => { g.moveTo(0, 0); g.quadraticCurveTo(16, -120, 0, -230); }, 'ink', 26); line(g => { g.moveTo(0, 0); g.quadraticCurveTo(16, -120, 0, -230); }, 'umber', 14); for (let k = 0; k < 7; k++) { const a = Math.PI + k * Math.PI / 6; shape(g => { g.moveTo(0, -230); g.quadraticCurveTo(Math.cos(a) * 70, -270 + Math.sin(a) * 60, Math.cos(a) * 128, -206 + Math.sin(a) * 66); g.quadraticCurveTo(Math.cos(a) * 60, -236 + Math.sin(a) * 34, 0, -230); }, k % 2 ? 'moss' : 'olive', 5); } g.restore(); }
  function cairo(x, y) { g.save(); g.translate(x, y); const tower = (tx, w, h, c) => { shape(g => g.rect(tx - w / 2, -h, w, h), c); shape(g => g.rect(tx - w / 2 - 10, -h - 22, w + 20, 24), 'cream'); shape(g => g.rect(tx - w * .3, -h - 96, w * .6, 76), c); shape(g => { g.moveTo(tx - w * .36, -h - 94); g.bezierCurveTo(tx - w * .6, -h - 150, tx, -h - 160, tx, -h - 198); g.bezierCurveTo(tx, -h - 160, tx + w * .6, -h - 150, tx + w * .36, -h - 94); g.closePath(); }, 'woad'); for (let k = 0; k < 3; k++) line(g => { g.moveTo(tx, -h + 40 + k * 86); g.lineTo(tx, -h + 74 + k * 86); }, 'ink', 14); };
    tower(-250, 62, 330, 'clay'); tower(262, 62, 380, 'cream'); shape(g => g.rect(-210, -230, 420, 230), 'cream'); shape(g => { g.moveTo(-150, -230); g.bezierCurveTo(-190, -360, -40, -400, 0, -470); g.bezierCurveTo(40, -400, 190, -360, 150, -230); g.closePath(); }, 'madder'); for (let k = -2; k <= 2; k++) line(g => { g.moveTo(k * 50, -236); g.quadraticCurveTo(k * 62, -350, k * 6, -440); }, 'gold', 7); coin(0, -492, 15);
    for (let k = -1; k <= 1; k++) { shape(g => { g.moveTo(k * 130 - 42, 0); g.lineTo(k * 130 - 42, -110); g.quadraticCurveTo(k * 130 - 42, -160, k * 130, -186); g.quadraticCurveTo(k * 130 + 42, -160, k * 130 + 42, -110); g.lineTo(k * 130 + 42, 0); }, k ? 'woad' : 'ink'); } line(g => { g.moveTo(-206, -208); g.lineTo(206, -208); }, 'madder', 10); g.restore(); }
  const wall = cloud(W, H, 31, { cells: 4, oct: 6, lo: 12, hi: 44, stretch: .5 });
  function hang(t, { cam, org, grow }) {
    g.setTransform(1, 0, 0, 1, 0, 0);
    // the hall it hangs in
    out.fillStyle = '#1a100b'; out.fillRect(0, 0, W, H); out.globalAlpha = .55; out.drawImage(wall, 0, 0); out.globalAlpha = 1; const lg = out.createRadialGradient(440, 700, 100, 540, 860, 1200); lg.addColorStop(0, 'rgba(255,170,80,.34)'); lg.addColorStop(1, 'rgba(0,0,0,.35)'); out.fillStyle = lg; out.fillRect(0, 0, W, H);
    const cl = stitch([ac], { cam, org, grow, t }); out.save(); out.shadowColor = 'rgba(0,0,0,.75)'; out.shadowBlur = 46; out.shadowOffsetY = 26; out.shadowOffsetX = 12; out.drawImage(cl, 0, 0); out.restore();
    const rod = out.createLinearGradient(0, 228, 0, 262); rod.addColorStop(0, '#2c1a0c'); rod.addColorStop(.3, '#b98146'); rod.addColorStop(1, '#25140a'); out.fillStyle = rod; out.fillRect(6, 230, W - 12, 30); for (const x of [14, W - 14]) { const q = out.createRadialGradient(x - 6, 238, 2, x, 245, 27); q.addColorStop(0, '#ffe9ac'); q.addColorStop(.5, '#b98732'); q.addColorStop(1, '#3e270a'); out.fillStyle = q; out.beginPath(); out.arc(x, 245, 26, 0, 7); out.fill(); }
    vignette(out, .5, .55, '8,3,0');
  }
  return { ac, g, shape, line, K, camel, king, coin, borders, latin, dunes, palm, cairo, hang };
}
