// Living Stone: every story is a relief cut in pale marble, with red stone and gold leaf set into it. The light walks across and the figures move.
import { W, H, clamp, lerp, ease, seg, hash, noise1, canvas, fx, mark, centered, vignette } from './lib.js';
import { SCENES, draw, pair, trace } from './scenes.js';
const w = 540, h = 960;
export default async function ({ g: out }) {
  const A = [canvas(w, h), canvas(w, h)], B = [canvas(w, h), canvas(w, h)];
  const carve = ([[, z], [, c]], i, u) => { z.reset(); c.reset(); z.lineJoin = c.lineJoin = 'round'; z.lineCap = 'round'; z.fillStyle = 'rgb(66,66,66)'; z.fillRect(0, 0, w, h); c.fillStyle = '#000'; c.fillRect(0, 0, w, h); for (const q of [z, c]) { q.translate(w / 2, 410); q.scale(.5, .5); }
    for (const s of draw(i, u)) { const base = 66 + s.h * 17 * (s.back ? .8 : 1), ds = s.tiny ? 2 : s.small ? 8 : s.big ? 40 : 22, amp = s.tiny ? 4 : s.small ? 13 : s.big ? 20 : 30, v = clamp(base + amp, 0, 250) | 0, lo = clamp(base - 4, 0, 250) | 0;
      z.save(); trace(z, s.p); z.closePath(); z.fillStyle = `rgb(${v},${v},${v})`; z.fill(); z.clip(); if (!s.ground) { z.strokeStyle = `rgb(${lo},${lo},${lo})`; if (!s.tiny) z.filter = `blur(${ds * .42}px)`; trace(z, s.p); z.closePath(); z.lineWidth = ds * 1.5; z.stroke(); z.filter = 'none'; }
      if (s.f) { const q = clamp(v - 26, 0, 255) | 0; z.strokeStyle = `rgb(${q},${q},${q})`; z.lineWidth = s.small ? 5 : 8; z.filter = 'blur(1.2px)'; for (const f of s.f) { trace(z, f); z.stroke(); } } z.restore();
      c.fillStyle = s.a === 1 ? '#f00' : s.a === 2 ? '#0f0' : `rgb(0,0,${s.t < .2 ? 200 : 40 + (1 - s.t) * 90 | 0})`; trace(c, s.p); c.closePath(); c.fill(); } };
  const light = fx(`
    float sd(vec2 p){ return vn(p*2.)*.5+vn(p*4.1)*.25+vn(p*8.3)*.125; }
    vec2 tx=vec2(1./540.,1./960.);
    float mk(vec2 u){ return smoothstep(-.02,.02, k*1.5-.25-(u.y*.75+vn(u*vec2(7.,12.))*.3+vn(u*40.)*.05)); }
    float raw(vec2 u){ float m=mk(u); float a=texture(tex2,u).r,b=texture(tex0,u).r; float e=m*(1.-m)*4.; return mix(a,b,m)-e*.12; }
    float hh(vec2 u){ vec2 o=tx*1.15; return (raw(u)*4.+2.*(raw(u+vec2(o.x,0))+raw(u-vec2(o.x,0))+raw(u+vec2(0,o.y))+raw(u-vec2(0,o.y)))+raw(u+o)+raw(u-o)+raw(u+vec2(o.x,-o.y))+raw(u-vec2(o.x,-o.y)))/16.; }
    void main(){ vec2 e=tx*1.5; float z=hh(uv); vec2 q=uv*res; float gx=hh(uv+vec2(e.x,0))-hh(uv-vec2(e.x,0)), gy=hh(uv+vec2(0,e.y))-hh(uv-vec2(0,e.y));
      float rough=(vn(q/3.)-.5)*.012+(vn(q/11.)-.5)*.02; float rx=(vn(q/3.+vec2(.6,0))-vn(q/3.-vec2(.6,0)))*.03, ry=(vn(q/3.+vec2(0,.6))-vn(q/3.-vec2(0,.6)))*.03;
      vec3 n=normalize(vec3(-gx*13.-rx,-gy*13.-ry,1.)); vec2 ld=normalize(vec2(cos(la),sin(la))); vec3 l=normalize(vec3(ld*1.0,.62));
      float sh=1.; for(int i=1;i<=22;i++){ float s=float(i)*3.2; vec2 p=uv+ld*s*tx; float d=raw(p)-z-s*.0052; sh=min(sh,1.-clamp(d*13.,0.,1.)); }
      float ao=0.; for(int i=0;i<8;i++){ float a=float(i)*.785; vec2 d=vec2(cos(a),sin(a)); ao+=max(0.,raw(uv+d*tx*9.)-z)+max(0.,raw(uv+d*tx*22.)-z)*.6; } ao=exp(-ao*1.15);
      vec3 T=mix(texture(tex3,uv).rgb,texture(tex1,uv).rgb,mk(uv));
      vec2 v=uv*vec2(2.2,3.9); float vein=pow(1.-abs(sin((v.x*1.4+v.y*.8+sd(v*.8)*3.4)*3.1)),7.)*(.25+.75*vn(uv*3.+7.)), v2=pow(1.-abs(sin((v.x-v.y*1.3+sd(v*1.1+5.)*4.)*4.)),16.)*vn(uv*4.+2.);
      vec3 mar=vec3(1.0,.972,.925)-vein*vec3(.17,.165,.14)-v2*vec3(.12,.11,.09)+(sd(v*3.)-.42)*.09; mar*=1.-T.b*.62;
      vec3 red=vec3(.60,.105,.075)+(vn(q/7.)-.5)*.14+pow(vn(q/9.)*.6+vn(q/3.)*.4,5.)*.55; vec3 gold=vec3(.95,.66,.21)*(.86+.28*vn(q/16.));
      vec3 alb=mix(mix(mar,red,T.r),gold,T.g); float d=max(0.,dot(n,l)); vec3 hv=normalize(l+vec3(0,0,1)); float sp=pow(max(0.,dot(n,hv)),mix(26.,46.,T.r)); 
      vec3 c=alb*(vec3(1.0,.93,.80)*d*sh*1.5+vec3(.27,.31,.39)*ao*(.75+.25*n.y)); c+=vec3(1.,.92,.75)*sp*sh*(.12+T.g*.75+T.r*.28); c+=gold*T.g*.13;
      c+=(h1(q)-.5)*.02; c=c/(1.+.12*c)*1.06; col=vec4(pow(max(c,0.),vec3(.94)),1.); }`, { k: 'float', la: 'float' }, 4);
  return async t => { const { i, u, k, prev, pu } = pair(t); carve(A, i, u); if (k < 1) carve(B, prev, pu); const la = -2.35 + Math.sin(t * .8) * .42; out.imageSmoothingQuality = 'high'; out.drawImage(light([A[0][0], A[1][0], B[0][0], B[1][0]], { k: k < 1 ? ease(k) : 2, la }), 0, 0);
    if (k < 1) for (let n = 0; n < 240; n++) { const a = hash(n) * .8, q = seg(k, a, a + .35); if (q <= 0 || q >= 1) continue; const y0 = (a * 1.2 + .02) * H, x = hash(n + 7) * W, r = 1.5 + hash(n + 3) ** 3 * 9; out.fillStyle = `rgba(${225 - hash(n) * 60},${218 - hash(n) * 60},${205 - hash(n) * 55},${1 - q})`; out.save(); out.translate(x + (hash(n + 11) - .5) * 120 * q, y0 + q * q * 520); out.rotate(q * 9 * (hash(n + 2) - .5)); out.fillRect(-r, -r * .7, r * 2, r * 1.4); out.restore(); }
    vignette(out, .3, .62, '14,12,16'); mark(out, 'diogenes decode', { font: 'Cinzel', size: 27, color: 'rgba(48,34,24,.85)' }); centered(out, SCENES[i].tag, 1560, { font: 'Cinzel', size: 58, a: k, color: '#2c1f16', shadow: 'rgba(255,245,225,.55)', blur: 10 }); };
}
