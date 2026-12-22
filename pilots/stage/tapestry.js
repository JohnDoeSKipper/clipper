// dionysus decode, look B: Living Tapestry. Flat drawings turned into wool and gold thread on linen, moving in stitched steps.
import { W, H, clamp, lerp, ease, out3, back, seg, rng, hash, noise1, canvas, fx, cloud, captions, mark, centered, vignette } from './lib.js';
import { person, face } from './lifeboat.js';
const TAU = Math.PI * 2;
// natural dyes, plus gold thread (index 4)
const DYE = { ink: '#2a201d', madder: '#a3301f', deep: '#6b1f1a', woad: '#2c5069', gold: '#dca62a', sky: '#7fa3a8', moss: '#566d3c', olive: '#8a8248', umber: '#6f4527', skin: '#5f3a27', cream: '#ecdfbf', clay: '#c4703a', lilac: '#8d7c9c' };
const names = Object.keys(DYE), rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);

export default async function ({ S, g: out }) {
  const L = S.lines.map(l => l.start), E = S.lines.map(l => l.end), endcard = E[5] + .5;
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
        float tw=d0==4?5.2:6.6, ln=d0==0?17.:34.; float row=floor(r.y/tw); float al=r.x/ln+h1(vec2(row,float(d0)))*7.; float ce=floor(al); vec2 m=vec2((ce+.5-h1(vec2(row,float(d0)))*7.)*ln,(row+.5)*tw);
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
  const K = (cloth, skin = 'skin', hair = 'ink') => ({ body: (g, fn) => shape(fn, fn === face ? skin : cloth, 6), hair: (g, fn) => { g.beginPath(); fn(g); g.fillStyle = DYE[hair]; g.fill(); }, line: (g, fn, w) => { if (w > 2.55) line(fn, 'ink', 5.5); }, hole: (g, fn) => { g.beginPath(); fn(g); g.fillStyle = DYE.cream; g.fill(); }, dot: (g, fn) => { g.beginPath(); fn(g); g.fillStyle = DYE.ink; g.fill(); }, gel: (g, fn) => shape(fn, 'gold', 4) });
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
  const latin = (txt, x, y, size = 58) => { g.save(); g.font = `800 ${size}px Cinzel`; g.textAlign = 'center'; g.letterSpacing = '5px'; g.fillStyle = DYE.ink; g.fillText(txt, x, y); g.strokeStyle = DYE.ink; g.lineWidth = 3; g.strokeText(txt, x, y); g.restore(); };
  function dunes(from, to, y) { shape(g => { g.moveTo(from, 370); g.lineTo(from, y); for (let x = from; x <= to; x += 30) g.lineTo(x, y + Math.sin(x * .0062) * 34 + Math.sin(x * .017) * 10); g.lineTo(to, 370); }, 'clay'); for (let k = 0; k < 2; k++) line(g => { for (let x = from; x <= to; x += 30) g.lineTo(x, y + 62 + k * 44 + Math.sin(x * .0062 + .4 + k) * 24); }, 'umber', 6); }
  function palm(x, y, s) { g.save(); g.translate(x, y); g.scale(s, s); line(g => { g.moveTo(0, 0); g.quadraticCurveTo(16, -120, 0, -230); }, 'ink', 26); line(g => { g.moveTo(0, 0); g.quadraticCurveTo(16, -120, 0, -230); }, 'umber', 14); for (let k = 0; k < 7; k++) { const a = Math.PI + k * Math.PI / 6; shape(g => { g.moveTo(0, -230); g.quadraticCurveTo(Math.cos(a) * 70, -270 + Math.sin(a) * 60, Math.cos(a) * 128, -206 + Math.sin(a) * 66); g.quadraticCurveTo(Math.cos(a) * 60, -236 + Math.sin(a) * 34, 0, -230); }, k % 2 ? 'moss' : 'olive', 5); } g.restore(); }
  function cairo(x, y) { g.save(); g.translate(x, y); const tower = (tx, w, h, c) => { shape(g => g.rect(tx - w / 2, -h, w, h), c); shape(g => g.rect(tx - w / 2 - 10, -h - 22, w + 20, 24), 'cream'); shape(g => g.rect(tx - w * .3, -h - 96, w * .6, 76), c); shape(g => { g.moveTo(tx - w * .36, -h - 94); g.bezierCurveTo(tx - w * .6, -h - 150, tx, -h - 160, tx, -h - 198); g.bezierCurveTo(tx, -h - 160, tx + w * .6, -h - 150, tx + w * .36, -h - 94); g.closePath(); }, 'woad'); for (let k = 0; k < 3; k++) line(g => { g.moveTo(tx, -h + 40 + k * 86); g.lineTo(tx, -h + 74 + k * 86); }, 'ink', 14); };
    tower(-250, 62, 330, 'clay'); tower(262, 62, 380, 'cream'); shape(g => g.rect(-210, -230, 420, 230), 'cream'); shape(g => { g.moveTo(-150, -230); g.bezierCurveTo(-190, -360, -40, -400, 0, -470); g.bezierCurveTo(40, -400, 190, -360, 150, -230); g.closePath(); }, 'madder'); for (let k = -2; k <= 2; k++) line(g => { g.moveTo(k * 50, -236); g.quadraticCurveTo(k * 62, -350, k * 6, -440); }, 'gold', 7); coin(0, -492, 15);
    for (let k = -1; k <= 1; k++) { shape(g => { g.moveTo(k * 130 - 42, 0); g.lineTo(k * 130 - 42, -110); g.quadraticCurveTo(k * 130 - 42, -160, k * 130, -186); g.quadraticCurveTo(k * 130 + 42, -160, k * 130 + 42, -110); g.lineTo(k * 130 + 42, 0); }, k ? 'woad' : 'ink'); } line(g => { g.moveTo(-206, -208); g.lineTo(206, -208); }, 'madder', 10); g.restore(); }
  // Mansa Musa as the Catalan Atlas drew him in 1375: seated, crowned, holding up a gold disc
  function musa(st, lift = 0) {
    const b = Math.sin(st * 1.6) * 3, a = -.06 + Math.sin(st * 1.1) * .03 - lift * .16;
    shape(g => g.roundRect(-236, 196, 472, 58, 6), 'clay'); shape(g => g.roundRect(-206, 92, 412, 112, 4), 'clay'); line(g => { g.moveTo(-206, 128); g.lineTo(206, 128); g.moveTo(-226, 224); g.lineTo(226, 224); }, 'gold', 9); for (let k = -3; k <= 3; k++) line(g => { g.moveTo(k * 56, 136); g.lineTo(k * 56, 192); }, 'umber', 7);
    for (const m of [-1, 1]) { shape(g => g.ellipse(m * 196, 44, 50, 74, m * .08, 0, TAU), 'madder'); for (let k = 0; k < 6; k++) shape(g => g.arc(m * (180 + (k % 2) * 32), 2 + k * 17, 6, 0, TAU), 'gold', 0); }
    // sceptre behind the far shoulder
    line(g => { g.moveTo(40, 40); g.lineTo(176, -236); }, 'ink', 20); line(g => { g.moveTo(40, 40); g.lineTo(176, -236); }, 'gold', 11); g.save(); g.translate(182, -248); g.rotate(.46); for (const m of [-1, 0, 1]) shape(g => { g.moveTo(m * 5, 6); g.bezierCurveTo(m * 44 - 13, -10, m * 46 - 12, -44, m * 24, -58 - (m ? 0 : 20)); g.bezierCurveTo(m * 30 + 13, -40, m * 16 + 13, -16, m * 5, 6); }, 'gold', 5); g.restore();
    // robe
    shape(g => { g.moveTo(-46, -126 + b); g.bezierCurveTo(-104, -112 + b, -124, -60, -112, 30); g.bezierCurveTo(-190, 40, -206, 110, -168, 188); g.quadraticCurveTo(-90, 228, -8, 206); g.quadraticCurveTo(80, 232, 172, 190); g.bezierCurveTo(206, 104, 176, 38, 110, 28); g.bezierCurveTo(126, -60, 108, -112 + b, 46, -126 + b); g.closePath(); }, 'olive');
    for (const [x1, y1, x2, y2, x3, y3] of [[-70, -90, -84, -20, -66, 40], [-30, -80, -40, 0, -20, 50], [14, -84, 10, -10, 24, 46], [-140, 70, -60, 120, -20, 196], [-150, 120, -90, 160, -60, 204], [146, 70, 70, 110, 40, 200], [156, 120, 110, 160, 96, 204], [0, 70, -14, 130, 4, 196]]) line(g => { g.moveTo(x1, y1 + b); g.quadraticCurveTo(x2, y2, x3, y3); }, 'lilac', 9);
    line(g => { g.moveTo(-112, 30); g.quadraticCurveTo(0, 74, 110, 28); }, 'ink', 7); line(g => { g.moveTo(-52, -108 + b); g.quadraticCurveTo(0, -78 + b, 52, -108 + b); }, 'gold', 15);
    for (const x of [-44, 26]) { shape(g => { g.moveTo(x - 20, 200); g.lineTo(x + 18, 200); g.lineTo(x + 14, 238); g.lineTo(x - 38, 240); g.quadraticCurveTo(x - 34, 224, x - 20, 220); g.closePath(); }, 'skin', 6); }
    // arm on the sceptre
    shape(g => { g.moveTo(88, -112 + b); g.bezierCurveTo(168, -70, 176, 10, 150, 44); g.lineTo(84, 40); g.bezierCurveTo(98, 6, 80, -30, 64, -50); g.closePath(); }, 'olive'); shape(g => { g.moveTo(110, 38); g.quadraticCurveTo(80, 62, 40, 50); g.lineTo(36, 24); g.quadraticCurveTo(76, 32, 104, 6); g.closePath(); }, 'skin', 6); shape(g => g.arc(44, 36, 19, 0, TAU), 'skin', 6);
    // raised arm with the disc
    g.save(); g.translate(-76, -92 + b); g.rotate(a); shape(g => { g.moveTo(8, -20); g.bezierCurveTo(-60, -10, -92, 40, -112, 76); g.lineTo(-62, 112); g.bezierCurveTo(-40, 74, -4, 60, 22, 44); g.closePath(); }, 'olive'); line(g => { g.moveTo(-104, 72); g.lineTo(-60, 104); }, 'gold', 11); shape(g => { g.moveTo(-104, 84); g.lineTo(-172, -30); g.lineTo(-146, -46); g.lineTo(-72, 58); g.closePath(); }, 'skin', 6); shape(g => { g.moveTo(-180, -28); g.bezierCurveTo(-204, -56, -196, -82, -184, -92); g.lineTo(-136, -88); g.quadraticCurveTo(-126, -56, -144, -36); g.closePath(); }, 'skin', 6); coin(-162, -128, 52); line(g => { for (let k = 0; k < 8; k++) { const q = k * TAU / 8; g.moveTo(-162 + Math.cos(q) * 10, -128 + Math.sin(q) * 10); g.lineTo(-162 + Math.cos(q) * 24, -128 + Math.sin(q) * 24); } }, 'umber', 5); for (let k = 0; k < 3; k++) line(g => { g.moveTo(-186 + k * 15, -84); g.lineTo(-184 + k * 15, -62); }, 'ink', 4); g.restore();
    // head, in profile like the map
    g.save(); g.translate(-4, -196 + b); g.scale(-1.3, 1.3); const k = K('olive'); person({ ...k, body: (q, fn, r) => fn === face ? k.body(q, fn, r) : 0, line: (q, fn, w) => w < 3.2 ? k.line(q, fn, w) : 0 }, g, { s: 1, look: 'beard' }, 1, { t: 0, lift: -176, i: 1, open: .4 }); g.translate(0, 176); king(); g.restore();
  }
  const wall = cloud(W, H, 31, { cells: 4, oct: 6, lo: 12, hi: 44, stretch: .5 });
  const cut = [0, L[1] - .12, L[2] - .15, L[3] - .12, L[4] - .15, L[5] - .15];

  const film = async t => {
    const s = cut.findLastIndex(c => t >= c), u = t - cut[s], d = (cut[s + 1] ?? endcard) - cut[s], st = Math.floor(t * 10) / 10; g.reset(); g.lineCap = g.lineJoin = 'round';
    let cam = [W / 2, 822, 1], grow = 9, org = [0, 0]; const use = (x, y, z) => { cam = [W / 2 - x * z, 822 - y * z, z]; g.translate(cam[0], cam[1]); g.scale(z, z); };
    if (s === 0 || s === 5) { const near = s === 5; const z = near ? lerp(1.7, .86, ease(u / (d * .75))) : lerp(.92, 1.0, ease(u / d)); const fx0 = near ? lerp(-250, 0, ease(u / (d * .75))) : 0, fy0 = near ? lerp(-250, 0, ease(u / (d * .75))) : 0; use(fx0, fy0, z); if (!near) { grow = .02 + ease(u / 1.9) * .7; org = [0, -120]; } borders(-760, 760); g.save(); g.translate(20, 78); g.scale(1.08, 1.08); musa(st, near ? 1 : 0); g.restore();
      if (near) { const orb = [-261, -127]; for (let k = 0; k < 16; k++) { const a = k / 16 * TAU + st * .5, r = 92 + 12 * Math.sin(st * 4 + k * 2); line(g => { g.moveTo(orb[0] + Math.cos(a) * 66, orb[1] + Math.sin(a) * 66); g.lineTo(orb[0] + Math.cos(a) * r, orb[1] + Math.sin(a) * r); }, 'gold', 8); } } else latin('MUSA', -260, -322, 54), latin('REX', 290, -322, 54); }
    if (s === 1) { use(lerp(-200, 260, u / d), 0, 1); borders(-900, 1000); shape(g => g.arc(330, -236, 62, 0, TAU), 'gold'); for (let k = 0; k < 12; k++) line(g => { const a = k * TAU / 12 + st * .15; g.moveTo(330 + Math.cos(a) * 78, -236 + Math.sin(a) * 78); g.lineTo(330 + Math.cos(a) * 104, -236 + Math.sin(a) * 104); }, 'madder', 9); latin('HIC REX MUSA', -120, -300, 56); latin('IT AD MECCAM', -120, -238, 56); dunes(-900, 1000, 210); palm(-420, 232, 1); palm(560, 236, 1.1);
      const go = st * 104; for (let k = 0; k < 6; k++) camel(300 + go - k * 330 - 260, 84 + Math.sin((300 + go - k * 330) * .0062) * 20, .94, st, k, k === 1 ? { rider: { cloth: 'olive', look: 'beard', king: 1 }, coat: 'cream' } : k === 3 ? { rider: { cloth: 'woad', look: 'scarf' } } : {}); }
    if (s === 2) { use(lerp(-70, 60, ease(u / d)), 0, 1.04); borders(-800, 800); dunes(-800, 800, 262); cairo(190, 268); latin('CAIRO', -300, -290, 70); camel(-470 + ease(u / d) * 190, 150, .98, st, 1, { rider: { cloth: 'olive', look: 'beard', king: 1 }, coat: 'cream' });
      for (let k = 0; k < 16; k++) { const q = u * 1.25 - k * .09 - .5; if (q <= 0) continue; const p = Math.min(1, q / .9), x0 = -300 + ease(u / d) * 190, x = lerp(x0, -60 + hash(k) * 420, p), y = lerp(-120, 300 + hash(k + 9) * 30, p) - Math.sin(p * Math.PI) * 190; coin(x, y, 19); } }
    if (s === 3) { const ws = S.lines[3].words, at = [ws[0][1], ws[2][1], ws[4][1]], fo = at.findLastIndex(a => t >= a - .12), pan = [-330, 0, 330], x = fo <= 0 ? pan[0] : lerp(pan[fo - 1], pan[fo], ease((t - at[fo] + .12) / .4)); use(x, 40, lerp(1.24, 1.06, ease(seg(t, at[2], at[2] + 1)))); borders(-1000, 1000); dunes(-1000, 1000, 292);
      const crowd = [[-480, 'madder', 'hat'], [-318, 'woad', 'beard'], [-120, 'lilac', 'scarf'], [20, 'moss', 'curly'], [170, 'olive', 'bald'], [300, 'clay', 'hood'], [410, 'cream', 'bun'], [520, 'madder', 'child'], [640, 'woad', 'cap']];
      crowd.forEach(([cx, c, look], k) => { const lit = st > at[k < 2 ? 0 : k < 4 ? 1 : 2] + (k % 3) * .12, hop = lit ? Math.abs(Math.sin(st * 6 + k)) * 14 : 0; g.save(); g.translate(cx, 232 - hop); g.scale(1.42, 1.42); person(K(c, ['clay', 'skin', 'umber'][k % 3]), g, { s: look === 'child' ? .74 : 1, look }, k % 2 ? -1 : 1, { t: st, i: k, open: lit ? 1 : 0 });
        line(g => { g.moveTo(34, -40); g.quadraticCurveTo(80, -30, 84, lit ? -112 : -40); }, 'ink', 27); line(g => { g.moveTo(34, -40); g.quadraticCurveTo(80, -30, 84, lit ? -112 : -40); }, c, 15); shape(g => g.arc(85, lit ? -118 : -34, 13, 0, TAU), ['clay', 'skin', 'umber'][k % 3], 5); if (lit) coin(85, -142 - Math.abs(Math.sin(st * 4 + k)) * 10, 18); g.restore(); });
      for (let k = 0; k < 24; k++) { const q = ((st * .55 + hash(k)) % 1), cx = -620 + hash(k + 40) * 1360; if (st < at[cx < -200 ? 0 : cx < 100 ? 1 : 2]) continue; coin(cx, -400 + q * 640, 15, .4 + .6 * Math.abs(Math.sin(st * 5 + k))); } }
    if (s === 4) { const f = S.lines[4].words.findIndex(w => /fell/.test(w[0])), ft = S.lines[4].words[f][1], yr = L[4] + (S.lines[4].words[f + 1][1] - L[4]); use(0, 0, 1); borders(-600, 600); const R = 236, p = ease(seg(t, ft - .15, E[4])) * .74, top = -R + p * 2 * R, cy = -66;
      // one great coin, and its gold thread being pulled out row by row
      g.save(); g.beginPath(); g.rect(-400, cy + top, 800, 700); g.clip(); shape(g => g.arc(0, cy, R, 0, TAU), 'gold', 10); line(g => g.arc(0, cy, R * .82, 0, TAU), 'umber', 7); for (let k = 0; k < 24; k++) line(g => { const a = k * TAU / 24; g.moveTo(Math.cos(a) * R * .88, cy + Math.sin(a) * R * .88); g.lineTo(Math.cos(a) * R * .93, cy + Math.sin(a) * R * .93); }, 'umber', 8); shape(g => { for (let k = 0; k < 16; k++) { const a = k * TAU / 16 - Math.PI / 2, r = k % 2 ? 62 : 138; g.lineTo(Math.cos(a) * r, cy + Math.sin(a) * r); } g.closePath(); }, 'umber', 5); shape(g => g.arc(0, cy, 42, 0, TAU), 'gold', 6); g.restore();
      if (p > 0) { g.setLineDash([7, 13]); line(g => g.arc(0, cy, R, Math.PI + Math.asin(clamp(-top / R, -1, 1)), TAU - Math.asin(clamp(-top / R, -1, 1))), 'umber', 5); g.setLineDash([]); const hw = Math.sqrt(Math.max(0, R * R - top * top)), side = Math.sin(st * 9) * hw; line(g => { g.moveTo(side, cy + top); g.bezierCurveTo(side + 120, cy + top - 90 + Math.sin(st * 7) * 40, 210, cy - 210 + Math.sin(st * 5) * 50, 330, cy - 60 + Math.cos(st * 6) * 40); g.bezierCurveTo(420, cy + 60, 400, cy - 190, 640, cy - 150 + Math.sin(st * 8) * 40); }, 'gold', 8); }
      if (t > yr - .1) { const n = Math.min(12, Math.floor((t - yr + .1) / Math.max(.3, E[4] - yr) * 12) + 1); for (let k = 0; k < 12; k++) { const x = (k - 5.5) * 78; shape(g => g.arc(x, 268, 23, 0, TAU), k < n ? 'woad' : null, 5); if (k < n) line(g => { g.moveTo(x - 13, 255); g.lineTo(x + 13, 281); g.moveTo(x + 13, 255); g.lineTo(x - 13, 281); }, 'cream', 6); } latin('XII ANNI', 0, 352, 44); } }
    g.setTransform(1, 0, 0, 1, 0, 0);
    // the hall it hangs in
    out.fillStyle = '#1a100b'; out.fillRect(0, 0, W, H); out.globalAlpha = .55; out.drawImage(wall, 0, 0); out.globalAlpha = 1; const lg = out.createRadialGradient(440, 700, 100, 540, 860, 1200); lg.addColorStop(0, 'rgba(255,170,80,.34)'); lg.addColorStop(1, 'rgba(0,0,0,.35)'); out.fillStyle = lg; out.fillRect(0, 0, W, H);
    const cl = stitch([ac], { cam, org, grow, t }); out.save(); out.shadowColor = 'rgba(0,0,0,.75)'; out.shadowBlur = 46; out.shadowOffsetY = 26; out.shadowOffsetX = 12; out.drawImage(cl, 0, 0); out.restore();
    const rod = out.createLinearGradient(0, 228, 0, 262); rod.addColorStop(0, '#2c1a0c'); rod.addColorStop(.3, '#b98146'); rod.addColorStop(1, '#25140a'); out.fillStyle = rod; out.fillRect(6, 230, W - 12, 30); for (const x of [14, W - 14]) { const q = out.createRadialGradient(x - 6, 238, 2, x, 245, 27); q.addColorStop(0, '#ffe9ac'); q.addColorStop(.5, '#b98732'); q.addColorStop(1, '#3e270a'); out.fillStyle = q; out.beginPath(); out.arc(x, 245, 26, 0, 7); out.fill(); }
    vignette(out, .5, .55, '8,3,0');
    const e = ease(seg(t, endcard, endcard + .6));
    mark(out, 'dionysus decode', { font: 'Cinzel', size: 27, y: 196, color: 'rgba(244,206,128,.92)' });
    captions(out, S, t, { font: 'Cinzel', size: 68, y: 1580, until: endcard });
    if (e > 0) { centered(out, 'decoded.', 1610, { font: 'Cinzel', size: 92, a: e }); centered(out, 'Follow for tomorrow’s story', 1676, { font: 'Cinzel', size: 32, a: ease(seg(t, endcard + .4, endcard + 1)) * .9, color: '#f4ce80' }); }
  };
  film.step = 3; return film;
}
