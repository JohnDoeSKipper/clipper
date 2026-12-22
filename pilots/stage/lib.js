// Shared pieces for the style pilots: seeded noise, easing, textures, captions, channel mark, end card.
export const W = 1080, H = 1920;
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = t => { t = clamp(t); return t * t * (3 - 2 * t); };
export const out3 = t => 1 - (1 - clamp(t)) ** 3;
export const back = t => { t = clamp(t); const c = 1.6; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; };
export const seg = (t, a, b) => clamp((t - a) / (b - a));           // 0..1 progress of t through [a, b]
export function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const hash = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
export function noise1(x, s = 0) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i + s * 57), hash(i + 1 + s * 57), u) * 2 - 1; }
export function canvas(w = W, h = H) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.lineCap = g.lineJoin = 'round'; return [c, g]; }
export const image = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('image ' + src)); i.src = src; });

// soft cloudy noise tile, grey values between lo and hi
export function cloud(w, h, seed, { cells = 5, oct = 5, lo = 0, hi = 255, alpha = false, stretch = 1 } = {}) {
  const [c, g] = canvas(w, h), r = rng(seed);
  g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
  let a = 0.5;
  for (let o = 0; o < oct; o++) {
    const n = Math.round(cells * 2 ** o), m = Math.max(2, Math.round(n * h / w * stretch)), [s, sg] = canvas(n, m), d = sg.createImageData(n, m);
    for (let i = 0; i < n * m; i++) { const v = r() * 255; d.data.set([v, v, v, 255], i * 4); }
    sg.putImageData(d, 0, 0);
    g.globalAlpha = a; g.imageSmoothingQuality = 'high'; g.drawImage(s, 0, 0, w, h); a *= 0.62;
  }
  g.globalAlpha = 1;
  const d = g.getImageData(0, 0, w, h);
  for (let i = 0; i < d.data.length; i += 4) { const v = lerp(lo, hi, clamp((d.data[i] / 255 - 0.28) / 0.44)); if (alpha) { d.data[i] = d.data[i + 1] = d.data[i + 2] = 0; d.data[i + 3] = v; } else d.data[i] = d.data[i + 1] = d.data[i + 2] = v; }
  g.putImageData(d, 0, 0);
  return c;
}
// fine paper or canvas grain, meant for 'overlay' or 'soft-light'
export function grain(w, h, seed, amt = 40, fibres = 0) {
  const [c, g] = canvas(w, h), r = rng(seed), d = g.createImageData(w, h);
  for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (r() - 0.5) * amt * 2; d.data.set([v, v, v, 255], i); }
  g.putImageData(d, 0, 0);
  for (let i = 0; i < fibres; i++) { const x = r() * w, y = r() * h, a = r() * 6.28, l = 12 + r() * 46; g.strokeStyle = r() < 0.5 ? `rgba(40,30,20,${0.1 + r() * 0.2})` : `rgba(255,250,235,${0.1 + r() * 0.25})`; g.lineWidth = 0.6 + r() * 1.1; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l * 0.5 + (r() - 0.5) * 18, y + Math.sin(a) * l * 0.5 + (r() - 0.5) * 18, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  return c;
}
export function vignette(g, a = 0.55, inner = 0.45, col = '0,0,0') { const v = g.createRadialGradient(W / 2, H * 0.45, W * inner, W / 2, H * 0.48, H * 0.66); v.addColorStop(0, `rgba(${col},0)`); v.addColorStop(1, `rgba(${col},${a})`); g.fillStyle = v; g.fillRect(0, 0, W, H); }

// ---- timeline: S = {total, lines:[{start,end,words:[[w,t0,t1]]}]}
export function chunks(S, max = 4, chars = 22) {
  const res = [];
  S.lines.forEach((l, li) => { let cur = []; const push = () => { if (cur.length) res.push({ line: li, words: cur, a: cur[0][1] }); cur = []; };
    l.words.forEach((w, i) => { const len = cur.reduce((n, x) => n + x[0].length + 1, 0) + w[0].length; if (cur.length && (cur.length >= max || len > chars)) push(); cur.push(w); if (/[.,?!…]$/.test(w[0])) push(); });
    push(); });
  // a lone short word joins the phrase before it when they belong to one sentence
  for (let i = res.length - 1; i > 0; i--) if (res[i].words.length === 1 && res[i].line === res[i - 1].line && !/[.,?!…]$/.test(res[i - 1].words.at(-1)[0]) && res[i - 1].words.length < max + 1) { res[i - 1].words.push(...res[i].words); res.splice(i, 1); }
  res.forEach((c, i) => { c.b = i + 1 < res.length ? Math.min(res[i + 1].a, c.words.at(-1)[2] + 0.55) : c.words.at(-1)[2] + 0.6; });
  return res;
}
export function captions(g, S, t, { font, size = 76, y = 1470, upper = false, shadow = 'rgba(0,0,0,.85)', until = 1e9, color = '#fff' }) {
  S._ch ||= chunks(S);
  const c = S._ch.find(c => t >= c.a - 0.05 && t < c.b - 0.05);
  if (!c || t > until) return;
  const a = out3((t - c.a + 0.05) / 0.14);
  g.save(); g.font = `${size}px ${font}`; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  const txt = c.words.map(w => (upper ? w[0].toUpperCase() : w[0]).replace('...', '…').replace(/^"/, '“').replace(/"/g, '”').replace(/'/g, '’')), sp = g.measureText(' ').width, ws = txt.map(x => g.measureText(x).width);
  const tot = ws.reduce((p, q) => p + q, 0) + sp * (txt.length - 1), k = Math.min(1, 930 / tot);
  g.translate(W / 2, y); g.scale(k, k); let x = -tot / 2;
  txt.forEach((s, i) => { g.globalAlpha = a * (c.words[i][1] - 0.05 <= t ? 1 : 0.5);
    g.fillStyle = color; for (const [b, dy] of [[26, 5], [9, 3], [3, 2]]) { g.shadowColor = shadow; g.shadowBlur = b; g.shadowOffsetY = dy; g.fillText(s, x, 0); }
    x += ws[i] + sp; });
  g.restore();
}
export function mark(g, text, { font, size = 27, y = 212, color = 'rgba(255,255,255,.8)', spacing = 9, a = 1 }) {
  g.save(); g.globalAlpha = a; g.font = `${size}px ${font}`; g.letterSpacing = spacing + 'px'; g.textAlign = 'center'; g.fillStyle = color; g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 10; g.fillText(text.toUpperCase(), W / 2 + spacing / 2, y); g.restore();
}
export function centered(g, text, y, { font, size, color = '#fff', a = 1, spacing = 0, blur = 18, shadow = 'rgba(0,0,0,.7)' }) {
  g.save(); g.globalAlpha = a; g.font = `${size}px ${font}`; g.letterSpacing = spacing + 'px'; g.textAlign = 'center'; g.fillStyle = color; g.shadowColor = shadow; g.shadowBlur = blur; g.fillText(text, W / 2 + spacing / 2, y); g.restore();
}
// full-frame shader pass: const f = fx(body, {name:'float'|'vec2'|'vec3'}, textures); f({tex0: canvas}, {name: value}) -> canvas
export function fx(body, uniforms = {}, n = 1, w = W, h = H) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }), sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
  const p = gl.createProgram(), head = `#version 300 es\nprecision highp float;\nin vec2 uv; out vec4 col; uniform vec2 res;\n${Array.from({ length: n }, (_, i) => `uniform sampler2D tex${i};`).join('')}\n${Object.entries(uniforms).map(([k, v]) => `uniform ${v} ${k};`).join('')}
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);} float lum(vec3 c){return dot(c,vec3(.3,.59,.11));}\n`;
  gl.attachShader(p, sh(gl.VERTEX_SHADER, '#version 300 es\nin vec2 a; out vec2 uv; void main(){uv=vec2(a.x,1.-a.y); gl_Position=vec4(a*2.-1.,0,1);}'));
  gl.attachShader(p, sh(gl.FRAGMENT_SHADER, head + body)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); const a = gl.getAttribLocation(p, 'a'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
  const tx = Array.from({ length: n }, (_, i) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.uniform1i(gl.getUniformLocation(p, 'tex' + i), i); return { t, last: null }; });
  gl.uniform2f(gl.getUniformLocation(p, 'res'), w, h); gl.viewport(0, 0, w, h);
  return (texs, u = {}) => { texs.forEach((s, i) => { if (!s || (s.still && tx[i].last === s.src)) return; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tx[i].t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, s.still ? s.src : s); tx[i].last = s.still ? s.src : null; });
    for (const [k, v] of Object.entries(u)) { const l = gl.getUniformLocation(p, k); uniforms[k] === 'float' ? gl.uniform1f(l, v) : gl[`uniform${uniforms[k].slice(-1)}f`](l, ...v); }
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); return c; };
}
