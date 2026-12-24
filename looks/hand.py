"""Mechanisms moved by hand. A film model bends what has to stay exact, so these scenes keep the drawing as it is and move only what the voice explains: a rope that trembles, teeth that hold and bite, a pen that adds arrows.
Every scene gets the sharp picture, the film's time and at(word), the moment a word of its line is spoken. Places are in the 704 wide drawing."""
import cv2, numpy as np
RUST = (26, 62, 150)
def ease(x, a, b): q = min(1., max(0., (x - a) / (b - a))); return q * q * (3 - 2 * q)
def ramp(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
class Drawing:
    def __init__(s, im): s.im = im; s.h, s.w = im.shape[:2]; s.k = s.w / 704; s.Y, s.X = np.mgrid[0:s.h, 0:s.w].astype(np.float32); s.x, s.y = s.X / s.k, s.Y / s.k; s.seen = {}
    def where(s, name, f):   # how much each place takes part in a movement, worked out once
        if name not in s.seen: s.seen[name] = f(s.x, s.y).astype(np.float32)
        return s.seen[name]
    def move(s, parts):   # (weight, dx, dy) for every moving part
        a, b = s.X.copy(), s.Y.copy()
        for m, dx, dy in parts:
            if dx: a -= m * (dx * s.k)
            if dy: b -= m * (dy * s.k)
        return cv2.remap(s.im, a, b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    def pen(s, f, pts, p, wide=3.4, head=True, ink=RUST):   # a line drawn by hand through a few points, as far as p says, with an arrow head when it arrives
        if p <= 0: return f
        q = np.float32(pts); t = np.linspace(0, len(q) - 1, 90); i = np.minimum(t.astype(int), len(q) - 2); u = (t - i)[:, None]; g = lambda j: q[np.clip(j, 0, len(q) - 1)]
        c = .5 * (2 * g(i) + (g(i + 1) - g(i - 1)) * u + (2 * g(i - 1) - 5 * g(i) + 4 * g(i + 1) - g(i + 2)) * u ** 2 + (3 * g(i) - g(i - 1) - 3 * g(i + 1) + g(i + 2)) * u ** 3) * s.k; c = c[:max(2, int(90 * p))]
        m = np.zeros((s.h, s.w), np.uint8); L = lambda a, w: cv2.polylines(m, [np.round(a * 16).astype(np.int32)], False, 255, max(1, round(w * s.k)), cv2.LINE_AA, 4); L(c, wide)
        if head and p > .85: d = c[-1] - c[-9]; d = d / np.hypot(*d) * 15 * s.k * ease(p, .85, 1); n = np.float32([-d[1], d[0]]) * .62; L(np.float32([c[-1] - d + n, c[-1], c[-1] - d - n]), wide)
        a = cv2.merge([m] * 3); return cv2.add(cv2.multiply(f, 255 - a, scale=1 / 255), cv2.multiply(np.full_like(f, ink), a, scale=1 / 255))
    def sparks(s, f, t, start, x, y, side, n=46, trickle=11, seed=1):   # gold flies off a bite: a burst, then a thin stream
        r = np.random.default_rng(seed); born = np.r_[np.full(n, start) + r.uniform(0, .10, n), start + .2 + np.arange(60) / trickle]; N = len(born); ang = r.normal(0, .85, N) + (0 if side > 0 else np.pi); v = r.uniform(130, 620, N) * np.r_[np.ones(n), np.full(60, .55)]; life = r.uniform(.35, .95, N); vx, vy = v * np.cos(ang), v * np.sin(ang) - 150
        for j in np.flatnonzero((t > born) & (t < born + life)):
            u = t - born[j]; w = max(0, u - .035); at = lambda q: ((x + vx[j] * q) * s.k, (y + vy[j] * q + 520 * q * q) * s.k); a, b = (tuple(int(round(z * 16)) for z in at(q)) for q in (w, u)); fade = 1 - u / life[j]
            cv2.line(f, a, b, (34, 74, 120), max(2, round((1.2 + 2.6 * fade) * s.k)) + 2, cv2.LINE_AA, 4); cv2.line(f, a, b, (70, 190, 255) if fade > .35 else (40, 130, 225), max(1, round((1.2 + 2.6 * fade) * s.k)), cv2.LINE_AA, 4)
        return f
    def glow(s, f, name, x, y, r, k):   # golden light on the paper
        m = s.where(name, lambda X, Y: np.exp(-((X - x) ** 2 + (Y - y) ** 2) / r ** 2)); return cv2.multiply(f, cv2.merge([1 - m * .62 * k, 1 - m * .16 * k, 1 + m * .10 * k]), dtype=cv2.CV_8U)

def hold(d, t, at):   # the rope pulls the spring up, and the spring keeps both teeth off the rails
    e = ease(t, at("pull") - .1, at("pull") + .55); shake = np.sin(t * 69) * (.5 + 1.1 * e); tug = 1 + .16 * np.sin(t * 7.5) * e
    rope = d.where("rope", lambda X, Y: np.exp(-((X - 354) / 75) ** 4) * (1 - ramp(Y, 505, 660))); mid = d.where("mid", lambda X, Y: np.exp(-((X - 354) / 48) ** 4) * np.exp(-((Y - 215) / 150) ** 2))
    left = d.where("left", lambda X, Y: np.exp(-(((X - 215) / 95) ** 4 + ((Y - 775) / 120) ** 4)) * ramp(X, 160, 186)); right = d.where("right", lambda X, Y: np.exp(-(((X - 490) / 95) ** 4 + ((Y - 775) / 120) ** 4)) * (1 - ramp(X, 520, 546)))
    f = d.move([(rope, 0, -13 * e * tug), (mid, shake, 0), (left, 11 * e * tug, 0), (right, -11 * e * tug, 0)])
    f = d.pen(f, [(428, 424), (432, 348), (427, 266), (430, 186)], ease(t, at("pull"), at("pull") + .5), 4.2)
    p = ease(t, at("holding"), at("holding") + .45); f = d.pen(f, [(268, 800), (296, 797), (330, 799)], p, 4.2); return d.pen(f, [(440, 800), (412, 797), (378, 799)], p, 4.2)
def bite(d, t, at):   # the rope hangs dead, the spring jumps flat, the teeth bite with a burst of sparks
    b = at("bite"); s = at("spring"); u = t - at("rope,"); swing = 13 * np.sin(u * 5.2) * np.exp(-max(0, u) * .45) * ease(u, 0, .3); after = max(0., t - b); jolt = np.exp(-after * 9) * (t >= b); hum = .9 * np.sin(t * 60) * np.exp(-after * 1.6) * (t >= b)
    top = d.where("top", lambda X, Y: np.exp(-((X - 350) / 85) ** 4) * ramp(Y, 60, 470) * (1 - ramp(Y, 480, 520))); end = d.where("end", lambda X, Y: np.exp(-((X - 490) / 48) ** 4) * ramp(Y, 600, 700) * (1 - ramp(Y, 708, 738))); bow = d.where("bow", lambda X, Y: np.exp(-((X - 350) / 150) ** 4) * np.exp(-((Y - 690) / 75) ** 4))
    f = d.move([(top, swing, 0), (end, -swing * .5, 0), (bow, 0, hum * 3 - 9 * np.sin(min(1, after * 5) * np.pi) * (t >= b))])
    k = (t >= b) * (.75 + .25 * np.sin(t * 31) * np.sin(t * 17 + 1)) * (.55 + .45 * np.exp(-after * 2.5))
    if k > 0: f = d.glow(d.glow(f, "g1", 122, 790, 150, k), "g2", 578, 790, 150, k)
    p = ease(t, s, s + .42); f = d.pen(f, [(332, 822), (285, 819), (222, 822)], p, 4.2); f = d.pen(f, [(368, 822), (420, 819), (484, 822)], p, 4.2)
    ring = lambda x, a: [(x + 62 * np.cos(q) * (1 + .05 * np.sin(q * 2)), 790 + 66 * np.sin(q)) for q in np.linspace(a, a + 6.7, 12)]; q = ease(t, b + .12, b + .62); f = d.pen(d.pen(f, ring(122, -1.9), q, 4.2, False), ring(578, -1.2), q, 4.2, False)
    f = d.sparks(d.sparks(f, t, b, 128, 790, 1, seed=3), t, b, 572, 790, -1, seed=4)
    if jolt > .02: f = cv2.warpAffine(f, np.float32([[1, 0, 3 * jolt * np.sin(after * 70) * d.k], [0, 1, 10 * jolt * np.cos(after * 55) * d.k]]), (d.w, d.h), borderMode=cv2.BORDER_REFLECT)
    return f
def hang(d, t, at):   # the windows of the city light up one by one, and the pen rings the two teeth that carry it all
    if "city" not in d.seen:
        q = cv2.cvtColor(d.im, cv2.COLOR_BGR2HSV); m = (q[..., 0] > 12) & (q[..., 0] < 36) & (q[..., 1] > 55) & (q[..., 2] > 190) & (d.x > 160) & (d.x < 492) & (d.y > 830) & (d.y < 1160)
        n, l, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4); r = np.random.default_rng(5); on = r.uniform(.1, 2.6, n); on[(st[:, 4] < 5) | (st[:, 4] > 900 * d.k ** 2)] = -9; d.seen["city"] = l, on
    l, on = d.seen["city"]; u = t - at("two") + .2; k = .34 + .66 * np.clip((u - on) / .16, 0, 1) + .22 * np.exp(-np.maximum(0, u - on) * 2.2) * (u > on) * (on > -5); k[0] = 1
    y0 = int(820 * d.k); g = k[l[y0:]].astype(np.float32); f = d.move([(d.where("sky", lambda X, Y: np.exp(-((X - 330) / 150) ** 4 - ((Y - 510) / 75) ** 4)), 9 * np.sin(u * .8), 0)]); f[y0:] = cv2.multiply(f[y0:], cv2.merge([g] * 3), dtype=cv2.CV_8U)
    ring = lambda x, a: [(x + 70 * np.cos(q) * (1 + .05 * np.sin(q * 2)), 604 + 58 * np.sin(q)) for q in np.linspace(a, a + 6.7, 12)]; a, b = at("iron"), at("teeth") + .05
    return d.pen(d.pen(f, ring(168, -1.9), ease(t, a, a + .45), 4.2, False), ring(466, -1.2), ease(t, b, b + .45), 4.2, False)
