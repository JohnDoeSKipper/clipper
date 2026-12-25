"""One painting, told slowly. Three calm ways to film the same story: the camera never cuts, the painting does the talking.
python pilots/calm.py <look|wall|page> <out.mp4>                 the silent film
python pilots/calm.py <look|wall|page> <out.jpg> 1.5 7.2 ...     single moments side by side
Pictures: PAINT (the painting, as large as it exists), OTHER (the one reference picture), WALL (the museum wall, for "wall"). Places are given on a 1500 wide copy of the painting."""
import json, math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); cv2.setNumThreads(1)
W, H, FPS, FY = 1080, 1920, 30, 800
S = json.load(open(f"{HERE}/work/davinci_four.json")); L = S["lines"]; total = S["total"]; PW, PH = 1500., 978.4
A = [l["start"] for l in L]; E = [l["end"] for l in L]
def word(i, w, n=0): return [x[1] for x in L[i]["words"] if x[0].strip(".,!?\"'").lower() == w.lower()][n]
def clamp(x, a=0., b=1.): return min(b, max(a, x))
def ease(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def seg(t, a, b): return clamp((t - a) / (b - a))

# ---------- pictures ----------
def pyramid(im):
    P = [im]
    while min(P[-1].shape[:2]) > 500: P.append(cv2.resize(P[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    return P
def grade(im, gamma=.86, sat=1.12, lift=0):
    lut = np.clip(((np.arange(256) / 255.) ** gamma) * 255 + lift, 0, 255); s = np.arange(256) / 255.; lut = np.clip(lut * .82 + (s * s * (3 - 2 * s)) ** .92 * 255 * .18, 0, 255).astype(np.uint8); im = cv2.LUT(im, lut); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); return cv2.addWeighted(im, sat, cv2.merge([g] * 3), 1 - sat, 0)
def draw(P, cx, cy, w, size, focus, unit=PW, border=None, angle=0.):
    """the picture as seen by a camera: point (cx, cy) lands on focus, w units fill the width"""
    ow, oh = size; k = P[0].shape[1] / unit; z = ow / w / k; i = 0
    while z < .72 and i < len(P) - 1: i += 1; z *= 2; k /= 2
    k = P[i].shape[1] / unit; z = ow / w / k; M = np.float32([[z, 0, focus[0] - cx * k * z + (z - 1) * .5], [0, z, focus[1] - cy * k * z + (z - 1) * .5]])
    if angle: R = cv2.getRotationMatrix2D(focus, angle, 1); M = (R @ np.vstack([M, [0, 0, 1]])).astype(np.float32)
    return cv2.warpAffine(P[i], M, (ow, oh), flags=cv2.INTER_CUBIC if z > .9 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=border or (0, 0, 0))

# ---------- the camera ----------
def glide(a, b, rho=1.05):
    """the smoothest way from one view to another (van Wijk & Nuij): steps back a little when the way is long"""
    (x0, y0, w0), (x1, y1, w1) = a, b; u1 = math.hypot(x1 - x0, y1 - y0)
    if u1 < 1e-3: return lambda p: (x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, w0 * (w1 / w0) ** p)
    r2 = rho * rho; b0 = (w1 * w1 - w0 * w0 + r2 * r2 * u1 * u1) / (2 * w0 * r2 * u1); b1 = (w1 * w1 - w0 * w0 - r2 * r2 * u1 * u1) / (2 * w1 * r2 * u1); r0 = math.log(-b0 + math.sqrt(b0 * b0 + 1)); r1 = math.log(-b1 + math.sqrt(b1 * b1 + 1)); D = (r1 - r0) / rho
    def f(p):
        s = p * D; u = w0 / r2 * (math.cosh(r0) * math.tanh(rho * s + r0) - math.sinh(r0)); q = clamp(u / u1); return x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, w0 * math.cosh(r0) / math.cosh(rho * s + r0)
    return f
class Camera:
    """stops = [(arrive, leave, view on arriving, view on leaving)]; in between it glides; everything is rounded off so that nothing jerks"""
    def __init__(s, stops, soft=.22):
        N = 60; n = int(total * N) + 2; T = np.arange(n) / N; V = np.zeros((n, 3)); G = [glide(stops[i][3], stops[i + 1][2]) for i in range(len(stops) - 1)]; j = 0
        for k, t in enumerate(T):
            while j < len(stops) - 1 and t >= stops[j + 1][0]: j += 1
            a, b, v0, v1 = stops[j]
            if t <= b or j == len(stops) - 1: p = clamp((t - a) / max(1e-3, b - a)); V[k] = [v0[0] + (v1[0] - v0[0]) * p, v0[1] + (v1[1] - v0[1]) * p, v0[2] * (v1[2] / v0[2]) ** p]
            else: V[k] = G[j](ease((t - b) / (stops[j + 1][0] - b)))
        V[:, 2] = np.log(V[:, 2]); g = np.exp(-.5 * (np.arange(-int(3 * soft * N), int(3 * soft * N) + 1) / (soft * N)) ** 2); g /= g.sum(); r = len(g) // 2; V = np.stack([np.convolve(np.pad(V[:, i], r, mode="edge"), g, "valid") for i in range(3)], 1); V[:, 2] = np.exp(V[:, 2]); s.V, s.N = V, N
    def __call__(s, t): x = clamp(t * s.N, 0, len(s.V) - 1.001); i = int(x); q = x - i; return tuple(s.V[i] * (1 - q) + s.V[i + 1] * q)

FULL = (750, 489); LEGS = (1283, 742)
def story(first=1640, full=1500, page=False):
    v = lambda x, y, w: (x, y, w); w = word; k = 1.5 if page else 1
    o = [
        (0, A[2] - .75, v(*FULL, first), v(*FULL, full)),
        (w(2, "farmer") - .05, w(2, "ploughing") + .55, v(575, 655, 640), v(585, 650, 610)), (w(2, "shepherd") + .25, w(2, "sheep") + .5, v(770, 590, 500), v(780, 590, 485)), (w(2, "leaving") + .15, E[2] + .3, v(1195, 500, 600), v(1200, 495, 570)),
        (w(3, "corner") + .1, w(3, "corner") + .35, v(1262, 770, 420 * k ** .5), v(1262, 768, 410 * k ** .5)), (w(3, "two") + .75, w(4, "who") - .05, v(*LEGS, 200 * k), v(*LEGS, 182 * k)),
        (w(4, "sun") + .1, E[4] + .25, v(1000, 292, 420), v(998, 285, 400)), (w(5, "Bruegel") + .1, E[5] + .45, v(1283, 742, 290 * k), v(1283, 742, 270 * k)),
        (w(6, "ploughman") - .1, w(6, "up") + .25, v(*FULL, full), v(*FULL, full * .985)), (w(6, "boy") + .5, E[6] + .1, v(840, 210, 640), v(900, 205, 600)),
        (A[7] + 1.0, E[7] + .1, v(*FULL, full), v(*FULL, full * .97)), (w(8, "watching") - .1, E[8] + .1, v(628, 562, 225 * k), v(626, 564, 212 * k)), (w(9, "staring") - .1, E[9] + .1, v(770, 548, 185 * k), v(768, 546, 174 * k)),
        (w(10, "could") + .1, E[10] + .2, v(1292, 850, 300), v(1294, 862, 270)), (w(11, "saw") - .2, E[11] + .1, v(1237, 806, 165 * k), v(1238, 808, 150 * k)), (w(12, "heard") - .2, E[12] + .15, v(1225, 540, 520), v(1228, 545, 495)),
        (w(13, "back") - .2, E[13] + .2, v(610, 700, 620), v(330, 690, 600)), (w(14, "boy") + .3, A[15] - .35, v(*FULL, full), v(*FULL, full * 1.03)), (w(15, "that") + 1.0, total, v(1278, 745, 430 * k ** .5), v(1280, 744, 385 * k ** .5))]
    if page:   # the detail goes from one to the next instead of standing back
        i = next(i for i, x in enumerate(o) if x[0] == w(6, "ploughman") - .1); o[i:i + 1] = [(w(6, "ploughman") - .2, w(6, "shepherd") + .15, v(690, 600, 560), v(705, 600, 545)), (w(6, "fisherman") - .05, w(6, "up") + .25, v(1285, 850, 420), v(1287, 852, 405))]; i = next(i for i, x in enumerate(o) if x[0] == A[7] + 1.0); o[i:i + 1] = [(A[7] + .9, w(7, "Now") + .2, v(705, 610, 620), v(700, 610, 600))]; i = next(i for i, x in enumerate(o) if x[0] == w(14, "boy") + .3); o[i:] = [(A[14] + .5, w(14, "fell") + .6, v(1283, 744, 480), v(1283, 744, 450)), (A[15] - 1.2, total, v(1281, 744, 450), v(1281, 744, 380))]
    return o
SPOTS = {"ploughman": (640, 640, 125, 200), "shepherd": (768, 575, 70, 100), "fisherman": (1300, 905, 70, 75), "legs": (1283, 750, 120, 105), "sky": (800, 170, 700, 190)}
def lights(t):
    """what is lit while the rest of the painting steps back: [(place, how strongly)], how dark the rest is"""
    w = word; o = []; q = lambda a, b, r=.45: ease(seg(t, a, a + r)) * (1 - ease(seg(t, b - r, b)))
    a, b = w(6, "ploughman") - .15, w(6, "They") - .1; o += [("ploughman", q(a, b)), ("shepherd", q(w(6, "shepherd") - .1, b)), ("fisherman", q(w(6, "fisherman") - .1, b))]; dim = q(a, b)
    a, b = w(7, "three") - .2, E[7] + .45; o += [(n, q(a, b)) for n in ("ploughman", "shepherd", "fisherman")]; dim = max(dim, q(a, b)); a, b = A[15] - .1, total + 9; o.append(("legs", q(a, b, 1.6))); dim = max(dim, q(a, b, 1.6) * .75); return [x for x in o if x[1] > .01], dim * .56
def spotlight(f, t, cam, focus, area=None):
    o, dim = lights(t)
    if dim < .01: return f
    h, w = f.shape[:2]; q = 8; yy, xx = np.mgrid[0:h // q, 0:w // q].astype(np.float32) * q; z = w / cam[2]; m = np.zeros_like(xx)
    for n, k in o: x, y, rx, ry = SPOTS[n]; X, Y = focus[0] + (x - cam[0]) * z, focus[1] + (y - cam[1]) * z; r = np.sqrt(((xx - X) / (rx * z)) ** 2 + ((yy - Y) / (ry * z)) ** 2); m = np.maximum(m, k * np.clip(1.45 - r, 0, 1) ** .8)
    m = cv2.resize(1 - dim * (1 - np.clip(m, 0, 1)), (w, h), interpolation=cv2.INTER_LINEAR); return cv2.multiply(f, cv2.merge([m] * 3), dtype=cv2.CV_8U)
def other(t): return ease(seg(t, A[5] - .15, A[5] + .55)) * (1 - ease(seg(t, word(5, "Bruegel") - .75, word(5, "Bruegel") - .05)))      # when the one reference picture is there

# ---------- words ----------
def font(n, sz): return ImageFont.truetype(f"{ROOT}/assets/fonts/{n}.ttf", sz)
def nice(x): return x.replace("...", "…").replace("'", "’")
def phrases(most=5):
    o = []
    for l in L:
        part = []
        for w in l["words"]:
            part.append(w)
            if w[0][-1] in ".,?!" or w is l["words"][-1]:
                n = -(-len(part) // most); q = [round(k * len(part) / n) for k in range(n + 1)]; o += [part[x:y] for x, y in zip(q, q[1:])]; part = []
    r = []
    for p in o:   # very short pieces of one sentence stay together
        if r and len(r[-1]) + len(p) <= most and p[0][1] - r[-1][-1][2] < .35 and r[-1][-1][0][-1] not in ".?!": r[-1] = r[-1] + p
        else: r.append(p)
    return [dict(a=c[0][1] - .08, b=(r[k + 1][0][1] - .08 if k + 1 < len(r) and r[k + 1][0][1] - c[-1][2] < .7 else c[-1][2] + .55), s=nice(" ".join(x[0] for x in c))) for k, c in enumerate(r)]
CH = phrases()
_c = {}
def caption(f, t, y, size=86, ink=(255, 255, 255), shadow=True, name="Cormorant-700", wide=940):
    c = next((c for c in CH if c["a"] <= t < c["b"]), None)
    if not c: return
    key = (c["a"], size)
    if key not in _c:
        F = font(name, size); W_ = c["s"].split(" "); best = None
        if F.getlength(c["s"]) > wide:
            for k in range(1, len(W_)): a, b = " ".join(W_[:k]), " ".join(W_[k:]); m = max(F.getlength(a), F.getlength(b)); best = min(best or (9e9,), (m, [a, b]))
        T = best[1] if best else [c["s"]]; h = int(size * 1.12 * len(T) + 90); im = Image.new("L", (W, h), 0); d = ImageDraw.Draw(im)
        for i, x in enumerate(T): d.text((W / 2, 45 + size * .86 + i * size * 1.08), x, font=F, fill=255, anchor="ms")
        sh = np.asarray(im.filter(ImageFilter.GaussianBlur(16)), np.float32) * 1.5 + np.asarray(im.filter(ImageFilter.GaussianBlur(4)), np.float32) * .9; _c.clear(); _c[key] = np.asarray(im, np.float32)[..., None] / 255, np.clip(sh, 0, 200)[..., None] / 255, len(T)
    m, s, n = _c[key]; k = ease(seg(t, c["a"], c["a"] + .18)) * (1 - ease(seg(t, c["b"] - .16, c["b"]))); y0 = int(y - (n - 1) * size * .54 - 45); b = f[y0:y0 + m.shape[0]].astype(np.float32)
    if shadow: b *= 1 - s * k * .85
    f[y0:y0 + m.shape[0]] = np.clip(b * (1 - m * k) + np.float32(ink[::-1]) * m * k, 0, 255).astype(np.uint8)
def small(tx, sz, col, spacing=0, name="Cormorant-600"):
    F = font(name, sz); w = int(sum(F.getlength(c) + spacing for c in tx)) + 40; im = Image.new("RGBA", (w, int(sz * 1.6)), (*col, 0)); d = ImageDraw.Draw(im); x = 20
    for c in tx: d.text((x, sz * 1.15), c, font=F, fill=(*col, 255), anchor="ls"); x += F.getlength(c) + spacing
    return np.asarray(im)
def paste(f, a, x, y, k=1., shade=0.):
    h, w = a.shape[:2]; x, y = int(x), int(y)
    if shade: q = 26; r = f[y - q:y + h + q, x - q:x + w + q]; b = cv2.GaussianBlur(cv2.copyMakeBorder(a[..., 3], q, q, q, q, cv2.BORDER_CONSTANT), (0, 0), 9).astype(np.float32) / 255; r[:] = cv2.multiply(r, cv2.merge([1 - np.clip(b * 2.2, 0, 1) * shade * k] * 3), dtype=cv2.CV_8U)
    m = a[..., 3:].astype(np.float32) / 255 * k; f[y:y + h, x:x + w] = np.clip(f[y:y + h, x:x + w] * (1 - m) + a[..., 2::-1].astype(np.float32) * m, 0, 255).astype(np.uint8)
def seen(t, a, b, r=.6): return ease(seg(t, a, a + r)) * (1 - ease(seg(t, b - r, b)))

# ---------- the three ways ----------
class Look:
    """one long look: nothing but the painting, and a camera that never lets go of it"""
    def __init__(s):
        s.P = pyramid(grade(cv2.imread(os.environ["PAINT"]))); s.cam = Camera(story()); o = grade(cv2.imread(os.environ["OTHER"]), .9, 1.05); s.O = pyramid(o); q = s.P[-1]; b = cv2.resize(q, (W, H)); b = cv2.GaussianBlur(cv2.resize(b, (108, 192)), (0, 0), 13); s.back = cv2.convertScaleAbs(cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC), alpha=.20)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); s.vig = cv2.merge([1 - .30 * np.clip(((xx / W - .5) * 1.5) ** 2 + ((yy / H - .45) * 1.25) ** 2, 0, 1) - .30 * np.clip((yy - 1180) / 420, 0, 1)] * 3); s.mark = small("davinci decode", 34, (240, 222, 178), 5); s.lab = [small("Landscape with the Fall of Icarus", 40, (255, 250, 238)), small("Pieter Bruegel the Elder, or an early copy · about 1560", 31, (235, 224, 200))]; s.lab2 = [small("The Fall of Icarus", 40, (255, 250, 238)), small("Jacob Peter Gowy · about 1637", 31, (235, 224, 200))]
    def paint(s, t):
        c = s.cam(t); z = W / c[2]; f = draw(s.P, *c, (W, H), (W / 2, FY)); x0, y0, x1, y1 = (W / 2 - c[0] * z, FY - c[1] * z, W / 2 + (PW - c[0]) * z, FY + (PH - c[1]) * z)
        if x0 > 0 or y0 > 0 or x1 < W or y1 < H:   # around it: its own colours, very dark, and a soft edge
            m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)) - 1, int(round(y1)) - 1), 255, -1); sh = cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4)), (0, 0), 9); sh = cv2.resize(sh, (W, H)).astype(np.float32) / 255; b = cv2.multiply(s.back, cv2.merge([1 - .55 * sh] * 3), dtype=cv2.CV_8U); f = np.where(m[..., None] > 0, f, b)
        return spotlight(f, t, c, (W / 2, FY))
    def frame(s, t):
        f = s.paint(t); k = other(t)
        if k > 0:
            ow, oh = s.O[0].shape[1], s.O[0].shape[0]; z = 1.02 + .05 * seg(t, A[5], E[5]); v = draw(s.O, ow / 2, oh * .47, ow / z, (W, H), (W / 2, FY), ow); y0 = int(FY - oh * .47 * W / (ow / z)); y1 = int(y0 + oh * W / (ow / z)); b = s.back.copy(); b[max(0, y0):min(H, y1)] = v[max(0, y0):min(H, y1)]; f = cv2.addWeighted(f, 1 - k, b, k, 0)
        f = cv2.multiply(f, s.vig, dtype=cv2.CV_8U); paste(f, s.mark, (W - s.mark.shape[1]) / 2, 120, .9, .45)
        for L_, a, b in ((s.lab, A[4] + .3, E[4] + .1), (s.lab2, A[5] + .5, word(5, "Bruegel") - .3)):
            k = seen(t, a, b)
            if k > .01: paste(f, L_[0], (W - L_[0].shape[1]) / 2, 196, k, .55); paste(f, L_[1], (W - L_[1].shape[1]) / 2, 250, k, .55)
        caption(f, t, 1490); return f

class Page(Look):
    """the whole and the part: the full painting never leaves the screen, a small frame shows where we are, the detail is large below"""
    BG = (226, 236, 243); PW_, TOP, GAP, DH = 1020, 140, 150, 700                                                    # how wide the pictures are, where the whole hangs, the room for the words, how high the detail is
    def __init__(s):
        s.P = pyramid(grade(cv2.imread(os.environ["PAINT"]))); s.O = pyramid(grade(cv2.imread(os.environ["OTHER"]), .9, 1.05)); s.cam = Camera(story(page=True)); n = np.random.default_rng(1).normal(0, 1, (H // 2, W // 2)).astype(np.float32); n = cv2.resize(cv2.GaussianBlur(n, (0, 0), .8), (W, H)); s.paper = np.clip(np.float32(s.BG) + n[..., None] * 1.6, 0, 255).astype(np.uint8); s.ink = (58, 44, 34); s.mark = small("davinci decode", 34, (150, 112, 62), 5); pale = (255, 250, 238); s.lab = [small("Landscape with the Fall of Icarus", 40, pale), small("Pieter Bruegel the Elder, or an early copy · about 1560", 31, pale)]; s.lab2 = [small("The Fall of Icarus", 40, pale), small("Jacob Peter Gowy · about 1637", 31, pale)]
    def box(s, f, im, x, y, k=1.):   # a picture lying on the paper, with its shadow
        h, w = im.shape[:2]; p = 40; X0, Y0, X1, Y1 = max(0, x - p), max(0, y - p), min(W, x + w + p), min(H, y + h + p + 14); m = np.zeros((Y1 - Y0, X1 - X0), np.uint8); cv2.rectangle(m, (x - X0, y - Y0 + 12), (x - X0 + w - 1, y - Y0 + 12 + h - 1), 255, -1); m = cv2.GaussianBlur(cv2.resize(m, None, fx=.25, fy=.25), (0, 0), 4); m = cv2.resize(m, (X1 - X0, Y1 - Y0)).astype(np.float32)[..., None] / 255 * .42 * k; q = f[Y0:Y1, X0:X1]; f[Y0:Y1, X0:X1] = (q * (1 - m) + np.float32((40, 52, 66)) * m).astype(np.uint8)
        f[y:y + h, x:x + w] = im if k >= 1 else cv2.addWeighted(f[y:y + h, x:x + w], 1 - k, im, k, 0)
    def frame(s, t):
        p2 = word(14, "fell"); up = ease(seg(t, A[2] - .75, A[2] + .35)) * (1 - ease(seg(t, p2 + .6, p2 + 1.8))) + ease(seg(t, E[14] + .1, A[15] + .05)); there = clamp(up * 1.3 - .3) * (1 - ease(seg(t, p2 + .3, p2 + .75)) * (t < E[14])); f = s.paper.copy(); pw = s.PW_; ph = int(round(pw * PH / PW)); x = (W - pw) // 2; y = int(round(520 + (s.TOP - 520) * up)); c = s.cam(t); z = pw / PW; hide = other(t)
        whole = draw(s.P, 750, PH / 2, PW, (pw, ph), (pw / 2, ph / 2)); dw, dh = pw, s.DH; ar = dw / dh; w = min(c[2], PH * ar); hh = w / ar; cx = clamp(c[0], w / 2, PW - w / 2); cy = clamp(c[1], hh / 2, PH - hh / 2); q = [(cx - w / 2) * z, (cy - hh / 2) * z, (cx + w / 2) * z, (cy + hh / 2) * z]; k = there * clamp((1300 - w) / 300) * (1 - hide)
        if k > .01:   # the rest of the whole steps back a little, a thin frame shows where we are
            r = [int(round(v * 16)) for v in q]; m = np.full((ph, pw), 255 - 72 * k, np.uint8); cv2.rectangle(m, r[:2], r[2:], 255, -1, cv2.LINE_AA, 4); g = cv2.multiply(whole, cv2.merge([m] * 3), scale=1 / 255); cv2.rectangle(g, r[:2], r[2:], (40, 40, 40), 8, cv2.LINE_AA, 4); cv2.rectangle(g, r[:2], r[2:], (252, 254, 255), 5, cv2.LINE_AA, 4); whole = cv2.addWeighted(whole, 1 - k, g, k, 0)
        s.box(f, whole, x, y)
        if there > .01:
            Y = s.TOP + ph + s.GAP; d = draw(s.P, cx, cy, w, (dw, dh), (dw / 2, dh / 2))
            if hide > 0: ow, oh = s.O[0].shape[1], s.O[0].shape[0]; ww = ow / (1.0 + .05 * seg(t, A[5], E[5])); d = cv2.addWeighted(d, 1 - hide, draw(s.O, ow / 2, oh * .40, ww, (dw, dh), (dw / 2, dh / 2), ow), hide, 0)
            for L_, a, b in ((s.lab, A[4] + .3, E[4] + .1), (s.lab2, A[5] + .5, word(5, "Bruegel") - .3)):
                k = seen(t, a, b)
                if k > .01: paste(d, L_[0], (dw - L_[0].shape[1]) / 2, dh - 144, k, .6); paste(d, L_[1], (dw - L_[1].shape[1]) / 2, dh - 90, k, .6)
            s.box(f, d, x, int(Y + 60 * (1 - up)), there)
        paste(f, s.mark, (W - s.mark.shape[1]) / 2, 62, 1); caption(f, t, int(y + ph + 34 + 46 * (1 - up)), 76 if up > .5 else 88, s.ink, False); return f

class Wall(Look):
    """a quiet museum: the painting hangs in its gold frame, we walk up to it, and once we look at the picture beside it"""
    MPU = 1.12 / PW                                                                                                 # metres per unit; the painting is 1.12 m wide
    X0, Z1, WM, HM = -1.9, 3.3, 5.6, 3.3                                                                            # what the wall picture shows, in metres (clay/wall.py)
    OTHER = ((2.05 - .98 * 2362 / 2554 / 2 + .56) / MPU, (PH * MPU / 2 - .49) / MPU, .98 * 2362 / 2554 / MPU, .98 / MPU)       # the second picture: left, top, width, height in units
    def __init__(s):
        s.P = pyramid(grade(cv2.imread(os.environ["PAINT"]))); s.O = pyramid(grade(cv2.imread(os.environ["OTHER"]), .9, 1.05)); s.W = pyramid(cv2.imread(os.environ["WALL"])); o = s.OTHER; ox, oy = o[0] + o[2] / 2, o[1] + o[3] / 2; w = word; st = story(2200, 1800)
        near = (ox, oy - 95, 1760); k = next(i for i, x in enumerate(st) if x[0] == w(4, "sun") + .1); st[k] = (w(4, "The") - .1, w(4, "close") - .1, (1283, 742, 330), (1283, 742, 350)); st.insert(k + 1, (A[5] + .35, w(5, "Bruegel") - .15, near, (ox, oy - 90, 1700))); st[k + 2] = (w(5, "gave") + .35, st[k + 2][1], *st[k + 2][2:]); s.cam = Camera(st, .26); s.C = {i: s.cam(i / 60) for i in range(int(total * 60) + 1)}
        L_ = cv2.imread(os.environ["LIGHT"]).astype(np.float32) / 255; L_ = np.where(L_ < .04045, L_ / 12.92, ((L_ + .055) / 1.055) ** 2.4); ppm = L_.shape[1] / s.WM; s.L = []
        for x, y, ww, hh in ((0, 0, PW, PH), o):
            a = s.metre(x, y); b = s.metre(x + ww, y + hh); q = L_[int(round(a[1] * ppm)) + 1:int(round(b[1] * ppm)) - 1, int(round(a[0] * ppm)) + 1:int(round(b[0] * ppm)) - 1]; g = q.mean(2, keepdims=True); q = (g * .72 + q * .28) / np.percentile(g, 90); s.L.append(cv2.GaussianBlur(np.clip(q, 0, 1.1) ** (1 / 2.2), (0, 0), 1.2))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); s.vig = cv2.merge([1 - .16 * np.clip(((xx / W - .5) * 1.5) ** 2 + ((yy / H - .45) * 1.25) ** 2, 0, 1) - .22 * np.clip((yy - 1180) / 420, 0, 1)] * 3); s.mark = small("davinci decode", 34, (240, 222, 178), 5); s.lab = [small("Landscape with the Fall of Icarus", 40, (255, 250, 238)), small("Pieter Bruegel the Elder, or an early copy · about 1560", 31, (235, 224, 200))]; s.lab2 = [small("The Fall of Icarus", 40, (255, 250, 238)), small("Jacob Peter Gowy · about 1637", 31, (235, 224, 200))]
    def metre(s, x, y): return x * s.MPU - .56 - s.X0, s.Z1 - 1.62 - PH * s.MPU / 2 + y * s.MPU                      # units -> metres from the top left corner of the wall picture
    def turn(s, t): return -.15 * (1 - ease(seg(t, 0, 4.6))) + float(np.clip((s.cam(t + .15)[0] - s.cam(t - .15)[0]) / .3 / s.cam(t)[2] * .16, -.13, .13))        # we look a little sideways while walking
    def H_(s, c, a):   # wall units -> screen, for someone standing before the point (cx, cy) and looking a little sideways
        f = 1.35 * W; d = 1.35 * c[2]; ca, sa = math.cos(a), math.sin(a); return np.float64([[W / 2 * sa + f * ca, 0, 0], [FY * sa, f, 0], [sa, 0, 0]]) @ np.float64([[1, 0, -c[0]], [0, 1, -c[1]], [0, 0, 1]]) + np.float64([[0, 0, W / 2 * d], [0, 0, FY * d], [0, 0, d]])
    def lay(s, f, P, M, rect, light=None):
        """a flat picture that hangs on the wall at rect (units), seen through M"""
        x, y, w, h = rect; q = cv2.perspectiveTransform(np.float64([[[x, y], [x + w, y], [x + w, y + h], [x, y + h]]]), M)[0]; a0, b0 = np.floor(q.min(0)).astype(int); a1, b1 = np.ceil(q.max(0)).astype(int); a0, b0, a1, b1 = max(0, a0), max(0, b0), min(W, a1), min(H, b1)
        if a1 <= a0 or b1 <= b0: return f
        size = max(np.linalg.norm(q[1] - q[0]), 1); i = 0
        while P[i].shape[1] / size > 1.6 and i < len(P) - 1: i += 1
        T = np.float64([[1, 0, -a0], [0, 1, -b0], [0, 0, 1]]) @ M; k = P[i].shape[1] / w; to = lambda k_x, k_y: T @ np.float64([[1 / k_x, 0, x + .5 / k_x], [0, 1 / k_y, y + .5 / k_y], [0, 0, 1]]); v = cv2.warpPerspective(P[i], to(k, P[i].shape[0] / h), (a1 - a0, b1 - b0), flags=cv2.INTER_CUBIC if size > P[i].shape[1] * .9 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if light is not None: l = cv2.warpPerspective(light, to(light.shape[1] / w, light.shape[0] / h), (a1 - a0, b1 - b0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); v = cv2.multiply(v, l, dtype=cv2.CV_8U)
        m = np.zeros((b1 - b0, a1 - a0), np.uint8); cv2.fillConvexPoly(m, np.round((q - [a0, b0]) * 16).astype(np.int32), 255, cv2.LINE_AA, 4); r = f[b0:b1, a0:a1]
        if m.min() == 255: f[b0:b1, a0:a1] = v
        else: m = m[..., None].astype(np.uint16); f[b0:b1, a0:a1] = ((v * m + r * (255 - m) + 127) // 255).astype(np.uint8)
        return f
    def frame(s, t):
        c = s.cam(t); M = s.H_(c, s.turn(t)); f = np.zeros((H, W, 3), np.uint8); inside = c[2] < 1500 and c[0] - c[2] * .55 > 0 and c[0] + c[2] * .55 < PW and c[1] - FY / W * c[2] > 0 and c[1] + (H - FY) / W * c[2] < PH
        if not inside: a = s.metre(0, 0); s.lay(f, s.W, M, (-a[0] / s.MPU, -a[1] / s.MPU, s.WM / s.MPU, s.HM / s.MPU)); s.lay(f, s.O, M, s.OTHER, s.L[1]); k = 1 - .62 * ease(clamp((1500 - c[2]) / 750)); f = cv2.multiply(f, (k, k, k, 0), dtype=cv2.CV_8U)      # close to the painting, all around it steps back
        s.lay(f, s.P, M, (0, 0, PW, PH), s.L[0]); f = spotlight(f, t, c, (W / 2, FY)); f = cv2.multiply(f, s.vig, dtype=cv2.CV_8U); paste(f, s.mark, (W - s.mark.shape[1]) / 2, 120, .9, .45)
        for L_, a, b in ((s.lab, A[4] + .3, E[4] - .5), (s.lab2, A[5] + .5, word(5, "Bruegel") - .1)):
            k = seen(t, a, b)
            if k > .01: paste(f, L_[0], (W - L_[0].shape[1]) / 2, 196, k, .55); paste(f, L_[1], (W - L_[1].shape[1]) / 2, 250, k, .55)
        caption(f, t, 1490); return f

def lookup(name): return dict(look=Look, page=Page, wall=Wall)[name]
_f = None
def part(a):
    global _f; name, i, n, tmp = a; _f = lookup(name)(); N = int(round(total * FPS)); lo, hi = N * i // n, N * (i + 1) // n; p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-threads", "1", tmp], stdin=subprocess.PIPE)
    for k in range(lo, hi): p.stdin.write(_f.frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); return tmp
if __name__ == "__main__":
    name, out, *ts = sys.argv[1:]
    if ts: F = lookup(name)(); a = [cv2.resize(F.frame(float(t)), (W // 3, H // 3), interpolation=cv2.INTER_AREA) for t in ts]; n = min(6, len(a)); a += [np.zeros_like(a[0])] * (-len(a) % n); cv2.imwrite(out, np.vstack([np.hstack(a[i:i + n]) for i in range(0, len(a), n)]), [1, 88])
    else:
        n = int(os.environ.get("PARTS", 4)); T = [f"{out}.{i}.mp4" for i in range(n)]
        with ProcessPoolExecutor(n) as ex: list(ex.map(part, [(name, i, n, T[i]) for i in range(n)]))
        open(out + ".txt", "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in T)); subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-c", "copy", out]); [os.remove(x) for x in T + [out + ".txt"]]
