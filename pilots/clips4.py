"""Turns the moving AI scenes of a look into a silent film: plain cuts, captions, mark and end name. Sound comes after that, from mix4.py.
python pilots/clips4.py <diogenes_water|diogenes_felt|dionysus_cinema> <folder with clip_<look>_<n>.mp4 or pic_<look>_<n>.png> <out.mp4>
python pilots/clips4.py ... <out.jpg> <seconds ...>"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np, skia
cv2.setNumThreads(1)   # before anything is drawn: four helpers start later, and they hang if OpenCV already runs threads of its own
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, f"{HERE}/../looks"]
from join4 import H, LOOKS, W, Text, captions, lay
from smooth import Smooth
FPS = 24
LOOKS.update(diogenes_water=dict(font="PlaypenSans-800", size=80, fill="#3a2a20", y=1476, line=1.12, shade=None, brand=("#5a4636", .8, 112, 36)),
             diogenes_felt=dict(font="Baloo2-800", size=98, fill="#fff6e2", y=1480, line=1.0, shade=("#2a1a10", .80, 15, 6), brand=("#fff6e2", .85, 128, 38)),
             dionysus_cinema=dict(font="LibreCaslon-700", size=78, fill="#ffffff", y=1500, line=1.18, shade=("#1a120a", .85, 18, 4), tight=.8, ring=14, brand=("#ffffff", .75, 128, 32)))
# hold: poses are held for this many frames, like drawings and puppets. zoom: how far the camera eases in. bloom: the seconds a picture takes to arrive on the paper. page: how large and how low each picture stands on the page. wash: scenes in the shadow, with the second it arrives and the second it leaves.
# shade: the same for the wool puppets, as a real shadow.
# shots, for single scenes: keep = only the first frames are good, at = where in the clip it begins, back = played backwards, loop = there and back again, rate = pictures a second, still = a part of the picture that stays as it was in the first one
SET = dict(diogenes_water=dict(hold=2, zoom=.0, bloom=.5, wash={3: (.62,), 10: (-9,), 11: (-9,), 17: (.95,), 18: (-9, 1.35)}, page={11: (.90, -60), 16: (.84, -20), 3: (.95, -110), 4: (.86, -130), 5: (.92, -190), 6: (.95, -480), 8: (.86, -73), 10: (.93, -20), 12: (1.0, -322), 13: (.90, -20), 14: (.86, -215), 17: (.86, -60)}, shots={2: dict(keep=23, still=(0, 0, 1080, 772)), 5: dict(keep=31), 7: dict(keep=20, still=(0, 0, 1080, 690)), 12: dict(keep=13, loop=1), 17: dict(keep=24)}), diogenes_felt=dict(hold=2, zoom=.0, sewn=True, shade={3: (.62,), 10: (-9,), 11: (-9,), 17: (.95,), 18: (-9, 1.35)}), dionysus_cinema=dict(hold=1, zoom=.05, film=True, shots={2: dict(keep=29), 4: dict(at=2, keep=32, crop=(1.45, 1, .52)), 10: dict(keep=19, sky=410), 13: dict(pick=[28, 24, 22, 20, 18, 16, 14, 12, 11, 10, 8, 6, 4, 2, 0]), 15: dict(keep=15)}))
look, clips, out, *ts = sys.argv[1:]; K = SET[look]; ch = look.split("_")[0]; S = json.load(open(f"{HERE}/work/{ch}_four.json")); SHOTS = json.load(open(f"{HERE}/../looks/shots4.json"))[look]; USE = json.load(open(f"{HERE}/../looks/newstyles.json"))[look].get("use", {}); OPT = K.get("shots", {}); total = S["total"]
cut = []
for i, s in enumerate(SHOTS):   # a hair before its sentence, or before a word in it
    l = S["lines"][s["line"]]; cut.append(0 if i == 0 else next(w[1] for w in l["words"] if s["word"].lower() in w[0].lower()) - .2 if s.get("word") else l["start"] - .22)
ends = cut[1:] + [total]

def frames(i):
    """the pictures of a scene, all held to the colours of the first one"""
    o = OPT.get(i, {}); p = next((q for q in (f"{clips}/own_{look}_{i}.mp4", f"{clips}/clip_{look}_{i}.mp4") if os.path.exists(q)), ""); f = []   # own = moved by code (looks/alive.py)
    if not os.path.exists(p):
        q = next((q for q in (f"{clips}/pic_{look}_{USE.get(str(i), i)}.png", f"{clips}/pic_{look}_{i}.png") if os.path.exists(q)), None); a = cv2.imread(q) if q else np.full((1280, 704, 3), 200, np.uint8); return [cv2.resize(a, (W, round(a.shape[0] * W / a.shape[1])), interpolation=cv2.INTER_CUBIC)]
    c = cv2.VideoCapture(p)
    while True:
        ok, x = c.read()
        if not ok: break
        f.append(x)
    if "/own_" in p: return f
    if o.get("crop"):      # a closer view: (zoom, right edge, middle height), when something at the side does not belong there
        z, r, m = o["crop"]; h, w = f[0].shape[:2]; M = np.float32([[z, 0, w - r * w * z], [0, z, -min(max(0, m * h - h / z / 2), h - h / z) * z]]); f = [cv2.warpAffine(q, M, (w, h), flags=cv2.INTER_LANCZOS4) for q in f[o.get("at", 0):o.get("keep", len(f))]]; return [cv2.addWeighted(q, 1.45, cv2.GaussianBlur(q, (0, 0), 1.6), -.45, 0) for q in f]
    if o.get("pick"): f = [f[q] for q in o["pick"]]      # only these pictures, in this order: without the bad ones, or from the last to the first
    f = f[o.get("at", 0):o.get("keep", len(f))]; rm, rs = (q.ravel() for q in cv2.meanStdDev(cv2.cvtColor(f[0], cv2.COLOR_BGR2LAB)))
    for k in range(1, len(f)):
        q = cv2.cvtColor(f[k], cv2.COLOR_BGR2LAB); m, d = (z.ravel() for z in cv2.meanStdDev(q)); g = np.clip(rs / np.maximum(d, 1), .6, 1.15) * .85 + .15; b = (rm - m) * .85 + m
        f[k] = cv2.cvtColor(cv2.merge([cv2.LUT(q[..., c], np.clip((np.arange(256) - m[c]) * g[c] + b[c], 0, 255).astype(np.uint8)) for c in range(3)]), cv2.COLOR_LAB2BGR)
    if o.get("sky"):      # above this line, thin white scratches are taken out of the sky
        for q in f: t = q[:o["sky"]]; q[:o["sky"]] = np.minimum(t, cv2.add(cv2.medianBlur(t, 45), (5, 5, 5, 0)))
    if o.get("still"):
        x0, y0, x1, y1 = o["still"]; m = np.zeros(f[0].shape[:2], np.float32); m[y0:y1, x0:x1] = 1; m = cv2.GaussianBlur(m, (0, 0), 7, borderType=cv2.BORDER_REPLICATE)[..., None]; f = [f[0]] + [(q * (1 - m) + f[0] * m).astype(np.uint8) for q in f[1:]]
    if o.get("loop"): f = (f + f[-2:0:-1]) * 9; f = f[:max(2, round((ends[i] - cut[i]) * FPS / K["hold"]))]
    return f[::-1] if o.get("back") else f

FOOT = 1372   # below this line the page is empty paper, for the words
class Patch(Text):
    """words cut from felt and sewn on to a patch"""
    def __init__(s, look, thread="#ffe3a1", patch="#b8432f", letters="#fff4dc"):
        super().__init__(look); s.col = [skia.Color(*[int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in (patch, thread, letters)]; r = np.random.default_rng(4); f = sum(cv2.GaussianBlur(r.normal(0, 1, (420, W)).astype(np.float32), (0, 0), sigmaX=a, sigmaY=b) * k for a, b, k in ((5, .7, 26), (.7, 5, 26), (1.1, 1.1, 14))); s.wool = np.clip(1 + f * .022, .72, 1.22)[..., None]
    def draw(s, lines, scale=1.0, alpha=1.0, size=None, y=None, fill=None, shade=True):
        if size and fill: return super().draw(lines, scale, alpha, size, y, fill, shade)      # the small mark stays plain
        key = (tuple(lines), round(scale, 3), round(alpha, 2), size)
        if key in s.mem: return s.mem[key]
        k = s.k; q = size or k["size"]; f = skia.Font(s.face, q); wide = max(f.measureText(l) for l in lines)
        if wide > 880: q *= 880 / wide; f.setSize(q)
        lh = q * k["line"]; h = int(lh * len(lines) + 170); top = int(k["y"] - h / 2); m = f.getMetrics(); base = -(m.fAscent + m.fDescent) / 2; text = skia.Path()
        for i, l in enumerate(lines):
            x = -f.measureText(l) / 2; g = f.textToGlyphs(l)
            for gl, w in zip(g, f.getWidths(g)):
                pth = f.getPath(gl)
                if pth and not pth.isEmpty(): text.addPath(pth, x, base + (i - (len(lines) - 1) / 2) * lh)
                x += w
        aa = dict(AntiAlias=True); new = lambda: skia.Surface.MakeRasterN32Premul(W, h); arr = lambda sf: sf.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).astype(np.float32)
        def put(sf): c = sf.getCanvas(); c.translate(W / 2, h / 2); c.scale(scale, scale); return c
        sf = new(); put(sf).drawPath(text, skia.Paint(**aa, Color=s.col[2])); let = arr(sf); far = cv2.distanceTransform((let[..., 3] < 128).astype(np.uint8), cv2.DIST_L2, 5); far = cv2.GaussianBlur(far, (0, 0), 3); piece = lambda d: np.clip(d * scale - far + .5, 0, 1)
        seam = new(); c = seam.getCanvas()      # the thread follows the edge of the patch, a little inside
        for q in cv2.findContours((far < 27 * scale).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
            q = q[::4, 0].astype(np.float32); q = np.stack([np.convolve(np.r_[z[-4:], z, z[:4]], np.ones(9) / 9, "valid") for z in q.T], 1); pt = skia.Path(); pt.addPoly([skia.Point(*map(float, a)) for a in q], True); c.drawPath(pt, skia.Paint(**aa, Color=s.col[1], Style=skia.Paint.kStroke_Style, StrokeWidth=4.5, StrokeCap=skia.Paint.kRound_Cap, PathEffect=skia.DashPathEffect.Make([13, 12], 0)))
        over = lambda a, b: b + a * (1 - b[..., 3:] / 255); rgb = lambda c: np.float32([skia.ColorGetR(c), skia.ColorGetG(c), skia.ColorGetB(c)]); flat = lambda m, c, o=1.: np.dstack([m[..., None] * c * o, m * 255 * o]); m = piece(40); wool = s.wool[:h]
        a = flat(np.roll(cv2.GaussianBlur(m, (0, 0), 9), 9, 0), np.float32((30, 14, 6)), .6); a = over(a, np.dstack([m[..., None] * np.clip(rgb(s.col[0]) * wool, 0, 255), m * 255])); a = over(a, arr(seam)); a = over(a, flat(np.roll(cv2.GaussianBlur(let[..., 3] / 255, (0, 0), 3), 4, 0), np.float32((40, 10, 0)), .5)); let[..., :3] = np.minimum(let[..., :3] * (1 + (wool - 1) * .35), let[..., 3:]); a = np.clip(over(a, let), 0, 255) * alpha; a = a.astype(np.uint16); s.mem[key] = (top, a[:, :, :3], 255 - a[:, :, 3:4]); return s.mem[key]

class Page:
    """every picture stands on one and the same sheet of paper, and ends in a painted edge above the words"""
    def __init__(s):
        r = np.random.default_rng(3); g = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.6); big = cv2.resize(r.normal(0, 1, (24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); s.paper = np.clip(np.float32((244, 250, 253)) + (g * 5 + big * .8)[..., None], 0, 255)
        n = sum(cv2.resize(r.normal(0, 1, (H // q, W // q)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * a for q, a in ((160, 20), (46, 9), (12, 3))); y, x = np.mgrid[0:H, 0:W].astype(np.float32); s.foot = np.clip((FOOT + n - y) / 26, 0, 1)
    def set(s, i, im):   # measured once for each scene
        f = im.astype(np.float32); lo = f.min(2); a = f[lo > 232]; s.own = np.median(a, 0) if len(a) > 20000 else np.float32((250, 252, 254)); h, w = im.shape[:2]
        col = np.abs(cv2.GaussianBlur(f, (0, 0), 6) - s.own).max(2) > 14; rows = np.where(col[:, 20:-20].mean(1) > .02)[0]; b = rows[-1] if len(rows) else h; z, dy = K["page"].get(i) or (1., min(0, FOOT - 6 - b * W / w)); s.z = z * W / w; s.M = np.float32([[s.z, 0, (W - w * s.z) / 2], [0, s.z, dy]])
        e = np.zeros((h, w), np.float32); e[14:-14, 14:-14] = 1; e = cv2.GaussianBlur(e, (0, 0), 7); top = dy < -10
        if top: e[:60] = np.maximum(e[:60], np.clip(cv2.GaussianBlur(np.pad(np.ones((60, w - 28), np.float32), ((0, 0), (14, 14))), (0, 0), 7), 0, 1))
        s.mask = (cv2.warpAffine(e, s.M, (W, H), flags=cv2.INTER_LINEAR) * s.foot)[..., None]
    def __call__(s, im):   # the paper of each single picture becomes the same white, or the page would flicker
        q = im[::5, ::5].reshape(-1, 3).astype(np.float32); m = np.median(q[q.min(1) > 232], 0) if (q.min(1) > 232).mean() > .04 else s.own; q = q[np.abs(q - m).max(1) < 7]; own = q.mean(0) if len(q) > 900 else m
        o = cv2.warpAffine(im, s.M, (W, H), flags=cv2.INTER_CUBIC if s.z > 1.01 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) * (1.012 / own); o = np.minimum(o, 1) * s.mask + (1 - s.mask); return (o * s.paper).astype(np.uint8)   # the colours lie on the paper like a glaze

class Bloom:
    """a picture arrives on the white paper the way it was painted: first the ink line, then the colour runs out from the middle"""
    def __init__(s, paper):
        s.p = paper; r = np.random.default_rng(5); n = sum(cv2.resize(r.random((H // q, W // q)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * a for q, a in ((240, .5), (90, .3), (30, .2))); y, x = np.mgrid[0:H, 0:W].astype(np.float32); s.when = .62 * np.clip(np.hypot((x - W / 2) / W, (y - H * .42) / H * 1.3) / .95, 0, 1) + .38 * n
    def __call__(s, im, u):
        if u >= 1: return im
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); ink = np.clip((cv2.GaussianBlur(g, (0, 0), 9) - g - 14) / 40, 0, 1) * min(1, u * 3.2); m = np.clip((u * 1.25 - s.when) / .22, 0, 1); m = np.maximum(m * m * (3 - 2 * m), ink)[..., None]; return (s.p + (im.astype(np.float32) - s.p) * m).astype(np.uint8)

class Wash:
    """a shadow, painted: a thin blue glaze that runs across the picture with a wet edge"""
    def __init__(s, page):
        r = np.random.default_rng(9); n = sum(cv2.resize(r.normal(0, 1, (H // q, W // q)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * a for q, a in ((300, 70), (90, 26), (24, 7))); y, x = np.mgrid[0:H, 0:W].astype(np.float32); s.pos = (W - x) + (y - 500) * .28 + n; s.in_ = np.clip(page.foot * 1.0, 0, 1) * np.clip((np.minimum(x, W - x) - 26 + n * .12) / 14, 0, 1)
        s.thick = .85 + .05 * cv2.resize(r.normal(0, 1, (18, 10)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) + .03 * cv2.resize(r.normal(0, 1, (90, 50)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    def front(s, u):
        e = min(1, max(0, u / .75)); f = -260 + (1 - (1 - e) ** 2.2) * (W + 720); return np.clip((f - s.pos) / 34, 0, 1), np.clip(1 - np.abs(f - 26 - s.pos) / 26, 0, 1) * .5
    def __call__(s, im, u, on, off=None):
        if u <= on: return im
        m, edge = s.front(u - on); m = np.minimum(1, m * s.thick + edge * m)
        if off and u > off: m = m * (1 - s.front(u - off)[0])
        m = m * s.in_; f = im.astype(np.float32); y = np.clip((np.minimum(f[..., 1], f[..., 2]) - f[..., 0] - 34) / 70, 0, 1) * m; f[..., 0] += y * (f[..., 1] - f[..., 0]) * .62; f[..., 1] -= y * 10      # yellow sunlight loses its yellow first: blue over yellow would turn green
        return (f * (1 - m[..., None] * np.float32((.16, .34, .46)))).astype(np.uint8)

class Shade:
    """a real shadow: somebody steps between the sun and the puppets, and it slides over everything with a soft edge"""
    def __init__(s): y, x = np.mgrid[0:H, 0:W].astype(np.float32); s.pos = (W - x) + (y - 700) * .22 + 46 * np.sin(y / 170) + 22 * np.sin(y / 71 + 1)
    def front(s, u): e = min(1, max(0, u / .6)); f = -420 + (e * e * (3 - 2 * e)) * (W + 1000); return np.clip((f - s.pos) / 150, 0, 1)
    def __call__(s, im, u, on, off=None):
        if u <= on: return im
        m = s.front(u - on)
        if off and u > off: m = m * (1 - s.front(u - off))
        return (im.astype(np.float32) * (1 - m[..., None] * np.float32((.22, .37, .46)))).astype(np.uint8)

X = np.linspace(0, 1, 256); TONE = X - .036 * np.sin(2 * np.pi * X); TONE = np.stack([np.clip(q, 0, 1) for q in (TONE * .93 + .02, TONE * .985 + .004, TONE * 1.02)], 1); TONE = (TONE * 255).astype(np.uint8)[None]   # blue, green, red: deeper shadows, warm light
GRAIN = [cv2.merge([cv2.GaussianBlur(np.random.default_rng(k).normal(0, 4.4, (H, W)).astype(np.float32), (0, 0), .8).round().astype(np.int16)] * 3) for k in range(4)] if K.get("film") else None
def cinema(im, n): return np.clip(cv2.LUT(im, TONE).astype(np.int16) + GRAIN[n % 4], 0, 255).astype(np.uint8)

class Film:
    def __init__(s): s.tx = (Patch if K.get("sewn") else Text)(look); s.caps, _ = captions(ch); s.i = None; s.page = Page() if "page" in K else None; s.bloom = Bloom(s.page.paper) if K.get("bloom") else None; s.wash = Wash(s.page) if K.get("wash") else None; s.shade = Shade() if K.get("shade") else None
    def frame(s, n):
        n -= n % K["hold"]; t = n / FPS; i = max(k for k in range(len(cut)) if cut[k] <= t + 1e-6); D = ends[i] - cut[i]; u = t - cut[i]
        if i != s.i: s.i = i; s.f = frames(i); s.m = Smooth(s.f); s.page and s.page.set(i, s.f[0])
        N = len(s.f) - 1; top = 24 / K["hold"]; r = OPT.get(i, {}).get("rate") or min(top, max(4., N / max(D, .1))); x = u * r; im = (s.f[min(N, round(x))] if r >= top * .97 else s.m.at(x)) if N else s.f[0]
        if s.page: im = s.page(im)
        if i in K.get("wash", {}): im = s.wash(im, u, *K["wash"][i])
        h, w = im.shape[:2]; p = u / D; z = 1 + K["zoom"] * (p if i % 2 == 0 else 1 - p) if K["zoom"] else 1; z *= max(W / w, H / h); fx, fy = SHOTS[i].get("focus", (.5, .4)); cx = np.clip(w * fx, W / 2 / z, w - W / 2 / z); cy = np.clip(h * fy, H / 2 / z, h - H / 2 / z)
        im = im[(h - H) // 2:(h - H) // 2 + H].copy() if z == 1 and w == W else cv2.warpAffine(im, np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if i in K.get("shade", {}): im = s.shade(im, u, *K["shade"][i])
        if K.get("film"): im = cinema(im, n)
        if s.bloom: im = s.bloom(im, u / min(K["bloom"], .45 * D))
        im = im[:, :, ::-1].copy(); k = LOOKS[look]; c, a, y, q = k["brand"]; name = [f"{ch} decode"]; end = s.caps[-1][1] + .10
        if t < end: lay(im, s.tx.draw(name, 1, a, q, y, c))
        for t0, t1, lines in s.caps:
            if t0 <= t < t1: p = min(1, (t - t0 + 1 / FPS) / .125); e = 1 - (1 - p) ** 3; lay(im, s.tx.draw(lines, .90 + .10 * e, min(1, .35 + .65 * p)))
        if t >= end: p = min(1, (t - end) / .4); e = 1 - (1 - p) ** 3; lay(im, s.tx.draw(name, .9 + .1 * e, p, k["size"] * 1.12))
        return im

def piece(a):
    n0, n1, p = a; cv2.setNumThreads(1); F = Film(); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-threads", "1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", p], stdin=subprocess.PIPE); last = None
    for n in range(n0, n1):
        if last is None or n % K["hold"] == 0: last = F.frame(n).tobytes()
        ff.stdin.write(last)
    ff.stdin.close(); assert not ff.wait(), p

if __name__ == "__main__":
    if ts:
        F = Film(); I = [cv2.resize(F.frame(round(float(t) * FPS)), (W // 3, H // 3) if len(ts) > 1 else (W, H), interpolation=cv2.INTER_AREA) for t in ts]; c = min(8, len(I)); I += [np.zeros_like(I[0])] * (-len(I) % c); cv2.imwrite(out, np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)])[:, :, ::-1], [1, 90])
    else:
        N = round(total * FPS); d = tempfile.mkdtemp(); e = [0] + [int(np.ceil(c * FPS - 1e-6)) for c in cut[1:]] + [N]; P = [(a, b, f"{d}/{i:02d}.mp4") for i, (a, b) in enumerate(zip(e, e[1:]))]
        with ProcessPoolExecutor(4) as ex: list(ex.map(piece, sorted(P, key=lambda q: q[0] - q[1])))
        open(f"{d}/l.txt", "w").write("".join(f"file '{p}'\n" for _, _, p in P)); subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{d}/l.txt", "-c", "copy", out]); print(out, N, "frames")
