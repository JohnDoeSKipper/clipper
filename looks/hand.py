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
            if np.any(dx): a -= m * (dx * s.k)
            if np.any(dy): b -= m * (dy * s.k)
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
def said(at, words):   # when each of these words is spoken
    o = []
    for w in words:
        try: o.append(at(w))
        except StopIteration: pass
    return o
def beat(t, starts, up=.09, down=.35):   # a quick push on every word named, that lets go again
    return max([ease(t, a - .04, a - .04 + up) * (1 - ease(t, a + up, a + up + down)) for a in starts] + [0.])
def speak(d, open_, lip, corners, drop, chin, neck, name="mouth"):   # the lower lip and the chin go down together, and the gap is ink. lip: points along the line under the upper teeth. Gives a part for move() and the ink to lay on top
    if name not in d.seen:
        a, b = corners; line = np.interp(d.x, *zip(*lip)); prof = np.clip(np.sin(np.pi * np.clip((d.x - a) / (b - a), 0, 1)), 0, 1) ** .75; v = d.y - line; wide = np.exp(-((d.x - (a + b) / 2 - 6) / ((b - a) * .82)) ** 4) * ramp(v, 10, 48)
        d.seen[name] = v.astype(np.float32), prof.astype(np.float32), ((v > 0) * np.maximum(prof, wide) * (1 - ramp(d.y, chin, neck))).astype(np.float32)
    v, prof, m = d.seen[name]; gap = prof * (drop * open_); ink = np.clip((v + .4) * d.k + .5, 0, 1) * np.clip((gap - v) * d.k + .5, 0, 1) * (gap > .3); return (m, 0, drop * open_), ink
def jab(d, t, at):   # he speaks to us: the jaw follows the words, the hand pushes forward on the strong ones, the brow lifts
    open_ = max(beat(t, said(at, ("have", "idea", "you've", "for")), .07, .16) * .7, beat(t, said(at, ('"you', "no", "who", "caught", "ask", "fifty")), .07, .22)); push = beat(t, said(at, ("no", "caught", "ask", "fifty")), .1, .5); brow = beat(t, said(at, ("idea", "fifty")), .16, .7); sway = np.sin((t - at('"you')) * 1.9)
    jaw, ink = speak(d, open_, [(320, 521), (345, 520), (360, 518.7), (380, 517.3), (400, 512), (410, 507), (420, 502), (430, 497), (446, 489)], (324, 444), 15, 590, 690); browm = d.where("brow", lambda X, Y: np.exp(-(((X - 425) / 70) ** 4 + ((Y - 288) / 26) ** 4)))
    f = d.move([jaw, (browm, 0, -6 * brow)]); y0, y1 = int(470 * d.k), int(570 * d.k); a = cv2.merge([1 - ink[y0:y1].astype(np.float32) * .96] * 3); f[y0:y1] = cv2.multiply(f[y0:y1], a, dtype=cv2.CV_8U)
    hand = d.where("hand", lambda X, Y: np.exp(-(((X - 225) / 215) ** 4 + ((Y - 905) / 185) ** 4))); head = d.where("head", lambda X, Y: 1 - ramp(np.hypot((X - 340) / 1.0, (Y - 330) / 1.18), 270, 420)); z = .035 + .085 * push; a = .012 * sway
    keep, d.im = d.im, f; f = d.move([(hand, (d.x - 200) * z, (d.y - 860) * z + 7 * push), (head, -(d.y - 620) * a + 3 * push, (d.x - 340) * a + 5 * push)]); d.im = keep; return f
def stare(d, t, at):   # he does not blink: the fire in his eyes grows, the head comes slowly nearer, the red sky breathes and embers rise
    s = at("he"); u = max(0., t - s + .3); near = 1 - np.exp(-u * .55); fire = ease(t, s, at("joking") + .3); flick = .8 + .12 * np.sin(t * 13) + .08 * np.sin(t * 29 + 1)
    head = d.where("head", lambda X, Y: (1 - ramp(np.hypot((X - 365) / 1.0, (Y - 380) / 1.5), 230, 330)) * ramp(Y, 26, 190)); f = d.move([(head, (d.x - 365) * .062 * near, (d.y - 470) * .062 * near + 5 * near)])
    if "red" not in d.seen: q = cv2.cvtColor(d.im, cv2.COLOR_BGR2HSV); d.seen["red"] = cv2.GaussianBlur((((q[..., 0] < 9) | (q[..., 0] > 168)) & (q[..., 1] > 120)).astype(np.float32) * (d.y < 700), (0, 0), 6 * d.k)
    r = 1 + d.seen["red"] * (.16 * np.sin(u * 2.1) + .22 * fire); f = cv2.multiply(f, cv2.merge([r] * 3), dtype=cv2.CV_8U); z = 1 + .062 * near
    for x, y in ((280, 403), (452, 403)):   # light in the eyes, on top of the drawing
        X, Y = 365 + (x - 365) * z, 470 + (y - 470) * z + 5 * near; R = int(74 * d.k); cx, cy = int(X * d.k), int(Y * d.k); w = np.hypot(d.X[cy - R:cy + R, cx - R:cx + R] - cx, d.Y[cy - R:cy + R, cx - R:cx + R] - cy) / d.k
        g = (np.exp(-(w / 9) ** 2) * .85 + np.exp(-(w / 27) ** 2) * .30) * flick * (.25 + .75 * fire); f[cy - R:cy + R, cx - R:cx + R] = cv2.add(f[cy - R:cy + R, cx - R:cx + R], (g[..., None] * np.float32([28, 120, 255])).clip(0, 255).astype(np.uint8))
    r = np.random.default_rng(8)
    for x, v, b, sz, ph in zip(r.uniform(30, 674, 46), r.uniform(90, 230, 46), r.uniform(-4, 4.5, 46), r.uniform(1.2, 3.1, 46), r.uniform(0, 6, 46)):
        y = 1130 - v * (u - b); a = tuple(int(round(c * d.k * 16)) for c in (x + 16 * np.sin(u * 1.7 + ph), y)); e = tuple(int(round(c * d.k * 16)) for c in (x + 16 * np.sin((u - .03) * 1.7 + ph), y + v * .045))
        if u > b and 60 < y < 1130: cv2.line(f, a, e, (40, 110, 235) if np.sin(t * 9 + ph) < .3 else (90, 190, 255), max(1, round(sz * d.k)), cv2.LINE_AA, 4)
    return f
def tell(d, t, at):   # the same words from a face drawn with its mouth wide open: between words the jaw comes up again, the corners of the mouth stay where they are
    w = max(beat(t, said(at, ("have", "you've", "for")), .07, .15) * .6, beat(t, said(at, ("no", "who", "caught")), .07, .2) * .85, beat(t, said(at, ('"you', "idea", "ask", "fifty")), .08, .26)); push = beat(t, said(at, ("no", "caught", "ask", "fifty")), .1, .5); u = t - at('"you'); a = .014 * np.sin(u * 1.9)
    def shape(X, Y):
        line = np.interp(X, (349, 355, 360, 372, 384, 390, 394), (367, 358, 352, 351, 351, 357, 363)); c = np.clip((X - 349) / 45, 0, 1); lip = .13 + .87 * np.clip(np.sin(np.pi * c), 0, 1) ** .6; soft = ramp(Y, 350, 425); inside = (X > 349) & (X < 394)
        return np.where(inside, np.where(Y > line, np.maximum(lip, soft), 0), soft) * np.exp(-((X - 373) / 88) ** 6) * (1 - ramp(Y, 442, 530))
    f = d.move([(d.where("jaw", shape), 0, -16 * (1 - w))]); hand = d.where("hand", lambda X, Y: np.exp(-(((X - 285) / 118) ** 4 + ((Y - 545) / 112) ** 4))); head = d.where("head", lambda X, Y: 1 - ramp(np.hypot((X - 370) / 1.0, (Y - 300) / 1.25), 150, 235))
    keep, d.im = d.im, f; f = d.move([(hand, 9 * push + (d.x - 290) * .05 * push, -6 * push + (d.y - 530) * .05 * push), (head, -(d.y - 450) * a + 2.5 * push, (d.x - 372) * a + 3 * push)]); d.im = keep; return f
def rise(d, t, at):   # the lift glides up its glass shaft: the car and its rope slide between two straight glass edges, the wheels on the roof turn, the lamps glitter
    u = max(0., t); q = ease(u, .25, 5.2); dy = 62 - 128 * q
    car = d.where("car", lambda X, Y: ((X > 261) & (X < 443)) * ramp(Y, 110, 345) * (1 - ramp(Y, 762, 905))); f = d.move([(car, 0, dy)])
    for x, y, r in ((313, 380, 21), (400, 382, 21)):   # the two wheels
        Y = y + dy; R = r * d.k; cx, cy = x * d.k, Y * d.k; a, b = int(cx - R - 3), int(cy - R - 3); n = int(2 * R + 7); p = f[b:b + n, a:a + n]; M = cv2.getRotationMatrix2D((cx - a, cy - b), -dy / r * 57.3, 1); g = cv2.warpAffine(p, M, (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        yy, xx = np.mgrid[0:n, 0:n]; m = np.clip(R * .86 - np.hypot(xx - (cx - a), yy - (cy - b)), 0, 2)[..., None] / 2; f[b:b + n, a:a + n] = (p * (1 - m) + g * m).astype(np.uint8)
    if "lamps" not in d.seen:
        v = d.im.max(2); m = cv2.morphologyEx((v > 236).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, l, st, c = cv2.connectedComponentsWithStats(m); d.seen["lamps"] = [(c[i][0] / d.k, c[i][1] / d.k) for i in range(1, n) if 12 < st[i, 4] / d.k ** 2 < 160 and max(st[i, 2], st[i, 3]) < 2.2 * min(st[i, 2], st[i, 3]) + 2][:40]
    for i, (x, y) in enumerate(d.seen["lamps"]):
        k = max(0., np.sin(t * (1.3 + .37 * (i % 5)) + i * 2.1)) ** 6
        if k < .05: continue
        if 261 < x < 443: y += dy * float(car[min(d.h - 1, int(y * d.k)), int(x * d.k)])
        L = (10 + 16 * k) * d.k; R = int(28 * d.k); X, Y = int(x * d.k), int(y * d.k)
        if min(X, Y, d.w - X, d.h - Y) <= R: continue
        p = f[Y - R:Y + R, X - R:X + R]; o = p.copy()
        for ax, ay in ((1, 0), (0, 1)): cv2.line(o, *(tuple(int(round(z * 16)) for z in (R + s * ax * L, R + s * ay * L)) for s in (-1, 1)), (225, 242, 255), max(1, round(1.1 * d.k)), cv2.LINE_AA, 4)
        p[:] = cv2.addWeighted(o, .55 * k, p, 1 - .55 * k, 0)
    return f
def bored(d, t, at):   # nobody in the lift is scared: she reads, he sips, he checks the time and taps his foot, the dog tilts its head, and the pen asks why
    u = t - at("and"); blob = lambda x, y, a, b: lambda X, Y: np.exp(-(((X - x) / a) ** 4 + ((Y - y) / b) ** 4)); sip = ease(u, .3, 1.0) * (1 - ease(u, 2.0, 2.7)); why = at("why")
    turn = lambda m, x, y, a: (m, -(d.y - y) * a, (d.x - x) * a)   # a small turn round a point
    she = d.where("she", lambda X, Y: blob(175, 424, 50, 52)(X, Y) * (1 - ramp(Y, 450, 486))); he = d.where("he", lambda X, Y: blob(272, 402, 46, 56)(X, Y) * (1 - ramp(Y, 432, 462))); old = d.where("old", lambda X, Y: blob(466, 402, 48, 56)(X, Y) * (1 - ramp(Y, 432, 466)))
    dog = d.where("dog", lambda X, Y: np.exp(-(np.hypot(X - 386, Y - 584) / 40) ** 6) * ramp(X, 363, 376)); body = d.where("body", lambda X, Y: ramp(X, 363, 380) * (1 - ramp(X, 412, 428)) * ramp(Y, 610, 660) * (1 - ramp(Y, 760, 790)))
    f = d.move([turn(she, 176, 470, .045 * np.sin(u * 1.5)), (he, 0, 7 * sip), turn(he, 276, 452, -.04 * sip), turn(old, 462, 452, .05 * np.sin(u * 1.1 + 1) * ease(u, .8, 1.6)), (d.where("cup", lambda X, Y: blob(275, 480, 40, 40)(X, Y) * (1 - ramp(Y, 494, 516))), 1 * sip, -17 * sip), turn(d.where("paper", blob(214, 556, 96, 58)), 200, 560, .022 * np.sin(u * 2.6)),
                turn(dog, 384, 608, .24 * ease(t, why - .25, why + .15) + .03 * np.sin(u * 3)), (body, 2.6 * np.sin(t * 11), 0), (d.where("paw", blob(406, 684, 20, 22)), 0, -6 * abs(np.sin(t * 5.5))), (d.where("toe", lambda X, Y: blob(490, 851, 36, 22)(X, Y) * ramp(Y, 830, 846) * (1 - ramp(Y, 860, 867))), 0, -4 * max(0., np.sin(t * 13)))])
    for x, y, k, s in ((199, 350, .95, at("do")), (323, 366, 1.05, at("know")), (404, 372, 1.15, why)):   # three question marks
        f = d.pen(f, [(x - 14 * k, y - 14 * k), (x - 3 * k, y - 29 * k), (x + 13 * k, y - 20 * k), (x + 10 * k, y - 5 * k), (x, y + 5 * k), (x, y + 17 * k)], ease(t, s, s + .28), 4.6, False); f = d.pen(f, [(x - .6, y + 28 * k), (x + .6, y + 29 * k)], ease(t, s + .28, s + .34), 7.5, False)
    return f
