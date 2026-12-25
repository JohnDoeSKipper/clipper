"""The living mediums: how each look draws itself, breathes, and hands over from one shot to the next.
A medium has enter(prev, cur, p) for the first second of a shot (p runs 0..1) and touch(img, t) for every frame.
Pictures are uint8 BGR, 1080x1920."""
import cv2, numpy as np
W, H = 1080, 1920
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
clamp = lambda x, a=0., b=1.: np.clip(x, a, b)
def step(x, a, b): q = clamp((x - a) / (b - a)); return q * q * (3 - 2 * q)
def fbm(seed, cells=5, octaves=5, fall=.55, w=W, h=H):   # cloudy noise, 0..1, evenly spread
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.
    for k in range(octaves):
        n = max(2, int(cells * 2 ** k)); o += a * cv2.resize(r.random((max(2, round(n * h / w)) + 3, n + 3), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC); a *= fall
    return even(o)
def even(o):   # same share of the picture at every level
    lo, hi = float(o.min()), float(o.max()); q = ((o - lo) / max(1e-6, hi - lo) * 1023).astype(np.int32); c = np.bincount(q.ravel(), minlength=1024).cumsum(); return (c[q] / q.size).astype(np.float32)
def mix(a, b, m):   # a where m = 0, b where m = 1
    m = (clamp(m) * 256).astype(np.uint16)[..., None]; return ((a.astype(np.uint16) * (256 - m) + b.astype(np.uint16) * m) >> 8).astype(np.uint8)
def mul(img, k): return cv2.convertScaleAbs(img, alpha=1.) if k is None else np.clip(img * k[..., None], 0, 255).astype(np.uint8)
def paper(seed, base, grain=5., fibre=5.):   # a sheet of paper: colour, slow stains, fibres
    r = np.random.default_rng(seed); g = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8); g /= g.std(); f = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=7, sigmaY=.8); f /= f.std(); s = fbm(seed + 1, 3, 4) - .5
    return np.clip(np.float32(base)[None, None] + (g * grain + f * fibre * .6 + s * 14)[..., None], 0, 255).astype(np.uint8)
class Boil:   # hand-drawn lines never sit quite still: three small warps, changed eight times a second
    def __init__(s, seed, amp=1.6, cells=16, rate=8, n=4):
        s.rate = rate; s.n = n; s.m = [((XX + (fbm(seed + 2 * k, cells, 2) - .5) * 2 * amp).astype(np.float32), (YY + (fbm(seed + 2 * k + 1, cells, 2) - .5) * 2 * amp).astype(np.float32)) for k in range(n)]; s.m = [cv2.convertMaps(a, b, cv2.CV_16SC2) for a, b in s.m]
    def __call__(s, img, t): a, b = s.m[int(t * s.rate) % s.n]; return cv2.remap(img, a, b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

class Ink:   # wet paper: the next picture blooms out of drops of ink, with a dark wet edge
    name = "ink"; time = 1.15
    def __init__(s, seed=1): s.sheet = paper(seed, (222, 236, 242), 3, 4); s.boil = Boil(seed + 40, 1.3, 9, 6)
    def shot(s, i, focus):
        r = np.random.default_rng(100 + i); d = np.full((H, W), 9e9, np.float32); fx, fy = focus
        for k in range(5): x, y, late = (fx * W, fy * H, 0) if k == 0 else (r.uniform(0, W), r.uniform(0, H * .95), r.uniform(120, 420)); d = np.minimum(d, np.hypot(XX - x, YY - y) + late)
        s.M = even(d / 900 + fbm(200 + i, 6, 6, .62) * .55 + fbm(300 + i, 30, 3) * .10)
    def enter(s, prev, cur, p):
        q = p * 1.25 - .08; a = step(q - s.M, -.012, .045); rim = np.exp(-((q - s.M - .012) / .02) ** 2) * .62 + np.exp(-((q - s.M - .05) / .06) ** 2) * .22
        fade = mix(prev, s.sheet, np.full((H, W), step(p, .0, .55) * .92, np.float32)); o = mix(fade, cur, a); return mul(o, 1 - rim * float(1 - step(p, .8, 1)))
    def touch(s, img, t): return s.boil(img, t)

class Gold:   # leaf by leaf: flakes of gold settle, flash, and turn into the picture
    name = "gold"; time = 1.2
    def __init__(s, seed=2):
        r = np.random.default_rng(seed); s.leaf = np.clip(np.float32((58, 150, 205))[None, None] * (.62 + .62 * fbm(seed, 14, 5)[..., None]) + cv2.GaussianBlur(r.normal(0, 26, (H, W)).astype(np.float32), (0, 0), sigmaX=1, sigmaY=5)[..., None], 0, 255).astype(np.uint8)
        s.spark = fbm(seed + 9, 260, 2, .7); s.lane = (XX * .8 + YY * .5) / 1500; s.seed = seed
    def shot(s, i, focus):
        r = np.random.default_rng(400 + i); w, h = W // 4, H // 4; n = 420; px, py = r.uniform(0, w, n), r.uniform(0, h, n); sub = np.zeros((h, w, 2), np.float32); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); best = np.full((h, w), 9e9, np.float32); idx = np.zeros((h, w), np.int32)
        wob = (fbm(500 + i, 22, 3, w=w, h=h) - .5) * 9; xx = xx + wob; yy = yy + (fbm(501 + i, 22, 3, w=w, h=h) - .5) * 9
        for k in range(n): d = np.abs(xx - px[k]) * r.uniform(.8, 1.2) + np.abs(yy - py[k]) * r.uniform(.8, 1.2); m = d < best; best[m] = d[m]; idx[m] = k
        when = np.hypot(px / w - focus[0], (py / h - focus[1]) * 1.6) * .62 + r.uniform(0, .38, n); when = when.argsort().argsort() / n; tone = r.uniform(.72, 1.28, n)
        up = lambda q: cv2.resize(q.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST); s.M = up(when[idx]); s.T = up(tone[idx]); e = cv2.morphologyEx(cv2.resize(idx.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST), cv2.MORPH_GRADIENT, np.ones((3, 3))); s.edge = cv2.GaussianBlur((e > 0).astype(np.float32), (0, 0), 1.1)
    def enter(s, prev, cur, p):
        q = p * 1.32 - s.M; on = step(q, 0, .03); done = step(q, .13, .32); flash = np.exp(-((q - .07) / .05) ** 2); leaf = np.clip(s.leaf * (s.T * (1 + .75 * flash))[..., None], 0, 255).astype(np.uint8); o = mix(prev, leaf, on); o = mix(o, cur, done); return mul(o, 1 - s.edge * on * (1 - step(q, .25, .5)) * .55)
    def touch(s, img, t):   # wherever the picture is gold, it glitters as the light wanders
        h = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); m = (cv2.inRange(h, (12, 85, 95), (31, 255, 255)) / 255.).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 2)
        g = np.cos(6.283 * (s.spark * 3 + t * .22 + s.lane)); g = clamp(g) ** 22; sweep = np.exp(-(((s.lane - t * .16) % .9 - .45) / .1) ** 2); k = m * (g * .95 + sweep * .16); return np.clip(img + k[..., None] * np.float32((120, 215, 255)), 0, 255).astype(np.uint8)

def lic(theta, seed, n=16, fine=1.):   # noise combed along the direction theta: the raw material of an engraver's lines
    r = np.random.default_rng(seed); z = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), fine); dx, dy = np.cos(theta).astype(np.float32), np.sin(theta).astype(np.float32); o = z.copy()
    for sg in (1, -1):
        x, y = XX.copy(), YY.copy()
        for k in range(n): u = cv2.remap(dx, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT); v = cv2.remap(dy, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT); x += sg * u * 1.6; y += sg * v * 1.6; o += cv2.remap(z, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return even(o)
def flow(img, sigma=9):   # which way the forms run, from the picture itself
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (0, 0), 2).astype(np.float32); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1); a, b, c = (cv2.GaussianBlur(q, (0, 0), sigma) for q in (gx * gx, gx * gy, gy * gy)); th = .5 * np.arctan2(2 * b, a - c) + np.pi / 2; co = np.sqrt((a - c) ** 2 + 4 * b * b) / (a + c + 40)
    base = np.float32(-.62); x = np.cos(2 * th) * co + np.cos(2 * base) * .18; y = np.sin(2 * th) * co + np.sin(2 * base) * .18; return .5 * np.arctan2(cv2.GaussianBlur(y, (0, 0), 3), cv2.GaussianBlur(x, (0, 0), 3))
class Engraving:   # every frame is cut again in fine lines that follow the forms; light stays gold
    name = "engraving"; time = 1.1
    def __init__(s, seed=3): s.sheet = paper(seed, (205, 226, 236), 3.2, 3).astype(np.float32); s.keep = {}
    def shot(s, i, focus, first=None):
        th = flow(first); s.a = [lic(th, 600 + i * 7 + k, 15, 1.05) for k in range(2)]; s.b = lic(th + 1.15, 700 + i, 13, 1.05); u = XX * np.cos(.62) - YY * np.sin(.62); v = XX * np.sin(.62) + YY * np.cos(.62); lane = np.floor(v / 46 + (fbm(800 + i, 7, 3) - .5) * 1.4); r = np.random.default_rng(i).random(4096).astype(np.float32); s.M = even(r[(lane.astype(np.int64) * 7919) % 4096] * .55 + (u - u.min()) / (u.max() - u.min()) * .45 + np.hypot(XX / W - focus[0], (YY / H - focus[1]) * 1.6) * .35)
    def cut(s, img, t, k=1.):
        y = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; y = cv2.addWeighted(y, 1.9, cv2.GaussianBlur(y, (0, 0), 3), -.9, 0); d = clamp(1 - y) ** 1.05 * k; a = s.a[int(t * 7) % 2]; ink = step(d - a * .86, -.07, .07); ink = np.maximum(ink, step(d - .42 - s.b * .62, -.07, .07)); return ink
    def touch(s, img, t, k=1.):
        ink = s.cut(img, t, k); h = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); m = (cv2.inRange(h, (8, 70, 110), (34, 255, 255)) / 255.).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 7); g = s.sheet * (1 - m[..., None] * .92) + np.float32((70, 178, 240)) * m[..., None] * (.82 + .18 * s.sheet[..., :1] / 226); return np.clip(g * (1 - ink[..., None] * .93) + np.float32((26, 22, 20)) * ink[..., None] * .93, 0, 255).astype(np.uint8)
    def enter(s, prev, cur, p): q = p * 1.2 - s.M; a = step(q, 0, .05); w = np.exp(-((q - .01) / .018) ** 2) * .5; o = mix(prev, cur, a); return np.clip(o + (w[..., None] * (s.sheet - o)), 0, 255).astype(np.uint8)

class Lines:   # first the pen, then the colour floods in
    name = "lines"; time = 1.35
    def __init__(s, seed=4, base=(214, 232, 240), pen=(52, 44, 40), wash=6): s.sheet = paper(seed, base, 3, 3); s.pen = np.float32(pen); s.wash = wash; s.boil = Boil(seed + 60, 1.1, 14, 8)
    def shot(s, i, focus): u = np.hypot(XX / W - focus[0], (YY / H - focus[1]) * 1.6); s.M = even(u + fbm(900 + i, 5, 4) * .5); s.N = even(u * .7 + fbm(950 + i, s.wash, 6, .6) * .75)
    def draw(s, img): g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32); e = cv2.GaussianBlur(g, (0, 0), 3.2) - cv2.GaussianBlur(g, (0, 0), 1.0); return step(e, 3.5, 15)
    def enter(s, prev, cur, p):
        a = step(p * 1.9 - s.M, 0, .10); back = mix(prev, s.sheet, step(p * 2.1 - s.M, .0, .22)); ln = s.draw(cur) * a; o = np.clip(back * (1 - ln[..., None] * .9) + s.pen * ln[..., None] * .9, 0, 255).astype(np.uint8)
        q = p * 1.75 - .52 - s.N; b = step(q, -.01, .07); rim = np.exp(-((q - .02) / .025) ** 2) * .22 * float(1 - step(p, .85, 1)); return mul(mix(o, cur, b), 1 - rim)
    def touch(s, img, t): return s.boil(img, t)

class Brush:   # broad wet strokes sweep the next picture in
    name = "brush"; time = .95
    def __init__(s, seed=5): s.boil = Boil(seed + 80, .9, 7, 6); s.weave = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .9)
    def shot(s, i, focus):
        r = np.random.default_rng(1000 + i); w, h = W // 2, H // 2; M = np.full((h, w), 2., np.float32); n = 46; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); br = fbm(1100 + i, 60, 2, w=w, h=h)
        ps = sorted([(r.uniform(-.05, 1.05) * w, r.uniform(-.03, 1.03) * h) for _ in range(n)], key=lambda q: np.hypot(q[0] / w - focus[0], (q[1] / h - focus[1]) * 1.6) + r.uniform(0, .25))
        for k, (x, y) in enumerate(ps):
            a = -.5 + r.normal(0, .35) + (np.pi if k % 2 else 0); u = (xx - x) * np.cos(a) + (yy - y) * np.sin(a); v = -(xx - x) * np.sin(a) + (yy - y) * np.cos(a) + np.sin(u / 90) * 6; L = r.uniform(190, 300); wd = r.uniform(58, 92); m = (np.abs(v) < wd * (.86 + .2 * br)) & (np.abs(u) < L * (.85 + .3 * br)); q = k / n * .8 + (u + L) / (2 * L) * .2 + br * .02; M[m & (M > 1.5)] = q[m & (M > 1.5)]
        M[M > 1.5] = .95; s.M = cv2.resize(M, (W, H), interpolation=cv2.INTER_LINEAR)
    def enter(s, prev, cur, p): q = p * 1.12 - s.M; a = step(q, 0, .015); rim = np.exp(-((q - .012) / .012) ** 2) * .35; return np.clip(mix(prev, cur, a) + (rim * 60)[..., None], 0, 255).astype(np.uint8)
    def touch(s, img, t): return s.boil(img, t)

class Splash:   # brush-and-ink comics: black ink is thrown at the page and dries into the next panel
    name = "splash"; time = .8
    def __init__(s, seed=6): s.boil = Boil(seed + 90, 1.2, 12, 8)
    def shot(s, i, focus):
        r = np.random.default_rng(1200 + i); d = np.full((H, W), 9., np.float32); ang = np.arctan2(YY - focus[1] * H, XX - focus[0] * W); rad = np.hypot(XX - focus[0] * W, YY - focus[1] * H) / 1100; sp = np.interp(((ang + np.pi) / 6.283 * 64) % 64, np.arange(65), np.r_[(q := r.uniform(.55, 1.5, 64)), q[0]]).astype(np.float32); d = rad / sp
        for _ in range(26): x, y, z = r.uniform(0, W), r.uniform(0, H), r.uniform(20, 120); d = np.minimum(d, np.hypot(XX - x, YY - y) / z * .16 + r.uniform(.1, .7))
        s.M = even(d + fbm(1300 + i, 24, 4) * .16)
    def enter(s, prev, cur, p):
        q = p * 2.3 - s.M; o = mix(prev, np.full_like(prev, (20, 16, 18)), step(q, 0, .03)); o = mix(o, np.full_like(prev, (38, 20, 150)), np.exp(-((q - .05) / .035) ** 2) * .9); return mix(o, cur, step(p * 2.0 - .66 - s.M, 0, .06))
    def touch(s, img, t): return s.boil(img, t)

class Ember:   # black paper burns through to the next picture, edges glowing
    name = "ember"; time = 1.2
    def __init__(s, seed=7): s.boil = Boil(seed + 70, 1.5, 12, 8); r = np.random.default_rng(seed); s.sp = [(r.uniform(0, W), r.uniform(0, H), r.uniform(60, 220), r.uniform(-40, 40), r.uniform(0, 9), r.uniform(1.2, 3.2)) for _ in range(46)]
    def shot(s, i, focus): s.M = even(np.hypot(XX / W - focus[0], (YY / H - focus[1]) * 1.6) * .8 + fbm(1400 + i, 7, 6, .62) * .8)
    def enter(s, prev, cur, p):
        q = p * 1.25 - .1 - s.M; a = step(q, -.004, .008); glow = np.exp(-(clamp(np.abs(q), 0, 1) / .02) ** 1.3); char = step(q, -.10, -.01) * (1 - a); o = mul(mix(prev, cur, a), 1 - char * .92); return np.clip(o + glow[..., None] * np.float32((40, 130, 255)) * 1.1 + (glow ** 4)[..., None] * np.float32((120, 190, 255)), 0, 255).astype(np.uint8)
    def touch(s, img, t):   # sparks drift up through every shot
        o = s.boil(img, t); lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, v, d, ph, z in s.sp: Y = (y - v * t) % (H + 80) - 40; X = x + d * np.sin(t * 1.1 + ph); k = .5 + .5 * np.sin(t * 5 + ph * 3); cv2.circle(lay, (int(X / 2), int(Y / 2)), max(1, int(z / 2)), (int(60 * k), int(150 * k), int(255 * k)), -1, cv2.LINE_AA)
        g = cv2.GaussianBlur(lay, (0, 0), 5); return cv2.add(o, cv2.resize(cv2.add(lay, cv2.convertScaleAbs(g, alpha=2.2)), (W, H), interpolation=cv2.INTER_LINEAR))

class Lantern:   # a lantern is lifted in the dark, and its light opens the next picture
    name = "lantern"; time = 1.15
    def __init__(s, seed=8, glow=(96, 176, 255), night=(46, 26, 10)): s.boil = Boil(seed + 50, .9, 9, 6); s.glow = np.float32(glow); s.night = np.float32(night); r = np.random.default_rng(seed); s.dust = [(r.uniform(0, W), r.uniform(0, H), r.uniform(8, 34), r.uniform(0, 9), r.uniform(2, 5)) for _ in range(38)]
    def shot(s, i, focus): fx, fy = focus; s.d = (np.hypot(XX - fx * W, YY - fy * H) / W + (fbm(1500 + i, 7, 4) - .5) * .16).astype(np.float32); s.far = np.exp(-(s.d / .62) ** 2)
    def enter(s, prev, cur, p):
        dark = float(step(p, 0, .42)); r = float(2.25 * step(p, .16, 1.) ** 1.35); o = np.clip(prev * (1 - dark * (.94 - .10 * s.far))[..., None] + s.night * (dark * .55), 0, 255).astype(np.uint8)
        a = step(r - s.d, -.02, .05); o = mix(o, cur, a); k = float(1 - step(p, .7, 1.)); rim = np.exp(-((s.d - r) / .055) ** 2) * .95 * k + np.exp(-(clamp(s.d - r, 0, 9) / .26) ** 1.4) * .34 * k * (1 - a); return np.clip(o + rim[..., None] * s.glow, 0, 255).astype(np.uint8)
    def touch(s, img, t):   # the flame breathes, dust turns in its light
        f = 1 + .018 * np.sin(t * 7.1) + .014 * np.sin(t * 11.7 + 1); o = cv2.convertScaleAbs(s.boil(img, t), alpha=f); lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, v, ph, z in s.dust: Y = (y - v * t) % H; X = x + 26 * np.sin(t * .5 + ph); k = .5 + .5 * np.sin(t * 1.3 + ph * 2); cv2.circle(lay, (int(X / 2), int(Y / 2)), max(1, int(z / 2)), tuple(int(q * k * .55) for q in s.glow), -1, cv2.LINE_AA)
        return cv2.add(o, cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_LINEAR))

class Poster(Lines):   # an old lithograph: the pen first, then the inks, and gold that catches the light
    name = "poster"; time = 1.35
    def __init__(s, seed=9, base=(196, 222, 234), pen=(34, 40, 58), wash=5): super().__init__(seed, base, pen, wash); s.spark = fbm(seed + 9, 240, 2, .7); s.lane = (XX * .8 + YY * .5) / 1500
    def touch(s, img, t):
        o = s.boil(img, t); h = cv2.cvtColor(o, cv2.COLOR_BGR2HSV); m = cv2.GaussianBlur((cv2.inRange(h, (17, 105, 120), (30, 255, 255)) / 255.).astype(np.float32), (0, 0), 2); g = clamp(np.cos(6.283 * (s.spark * 3 + t * .2 + s.lane))) ** 24; sweep = np.exp(-(((s.lane - t * .2) % 1.3 - .65) / .09) ** 2); k = m * (g * .8 + sweep * .34); return np.clip(o + k[..., None] * np.float32((130, 215, 250)), 0, 255).astype(np.uint8)

class Glass:   # tall panes of cut glass slide across, bending the light, and leave the next picture behind them
    name = "glass"; time = 1.05
    def __init__(s, seed=10):
        s.n = 6; u = (XX + (YY - H / 2) * .16) / W; s.pane = np.clip(((u + .15) / 1.3 * s.n), 0, s.n - .001); s.k = np.floor(s.pane); s.v = (s.pane - s.k) * 2 - 1; s.edge = np.exp(-((1 - np.abs(s.v)) / .045) ** 2).astype(np.float32); s.spark = fbm(seed, 300, 2, .7); s.lane = (XX * .7 + YY * .35) / 1300
    def shot(s, i, focus): r = np.random.default_rng(1600 + i); o = np.arange(s.n) if i % 2 else np.arange(s.n)[::-1]; s.late = (o * .085 + r.uniform(0, .05, s.n)).astype(np.float32)[s.k.astype(np.int64)]
    def enter(s, prev, cur, p):
        q = clamp((p * 1.52 - s.late) / .95); b = np.sin(np.pi * q).astype(np.float32); bend = b * (s.v * 74 + np.sign(s.v) * s.v ** 2 * 60); mx, my = (XX + bend).astype(np.float32), (YY + b * s.v * 16).astype(np.float32); a = step(q - (s.v * .5 + .5) * .18, .36, .52)
        A = cv2.remap(prev, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); B = cv2.remap(cur, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); o = mix(A, B, a)
        c = 5 * b; o[..., 2] = cv2.remap(o[..., 2], XX + c, YY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); o[..., 0] = cv2.remap(o[..., 0], XX - c, YY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); lit = b * (s.edge * .75 + .10 + .22 * clamp(-s.v)); return np.clip(o + lit[..., None] * np.float32((255, 236, 214)), 0, 255).astype(np.uint8)
    def touch(s, img, t):   # light runs along the bright edges
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); hi = cv2.GaussianBlur(np.clip(g.astype(np.float32) - 176, 0, 79) / 79, (0, 0), 1.2); tw = clamp(np.cos(6.283 * (s.spark * 2.6 + t * .3 + s.lane))) ** 18; sweep = np.exp(-(((s.lane - t * .22) % 1.5 - .75) / .10) ** 2); k = hi * (tw * .8 + sweep * .5); o = np.clip(img + k[..., None] * np.float32((255, 244, 226)), 0, 255).astype(np.uint8); s_ = cv2.resize(np.clip(o.astype(np.int16) - 168, 0, 255).astype(np.uint8), (W // 4, H // 4), interpolation=cv2.INTER_AREA); return cv2.add(o, cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(s_, (0, 0), 7), alpha=.55), (W, H), interpolation=cv2.INTER_LINEAR))
