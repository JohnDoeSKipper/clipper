"""How a lock works, twice, as simply as it can be drawn. The key and the pins move exactly as clay/lockstory.py says.
flat = big flat shapes, four colours, one thing moves at a time;  line = one black line on white paper that never stops, red only for what the voice speaks of.
python pilots/plain.py <flat|line> <out.mp4>      python pilots/plain.py <flat|line> <out.jpg> <seconds ...>"""
import math, os, random, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, skia
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/../clay"); import lockstory as K
W, H, FPS = 1080, 1920, 30; w_ = K.word; A, E = K.A, K.E
face = lambda n: skia.Typeface.MakeFromFile(f"{HERE}/fonts/{n}.ttf")
def col(h, a=1.): h = h.lstrip("#"); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * a))
def mix(a, b, k): a, b = [[int(x.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)] for x in (a, b)]; return "#%02x%02x%02x" % tuple(int(round(p + (q - p) * k)) for p, q in zip(a, b))
def poly(P, close=True): p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*q) for q in P[1:]]; close and p.close(); return p
def box(x0, y0, x1, y1, r=0): p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r); return p
def disc(x, y, r): p = skia.Path(); p.addCircle(x, y, r); return p
def phrases(most=5):
    o = []
    for l in K.L:
        part = []
        for w in l["words"]:
            part.append(w)
            if w[0][-1] in ".,?!" or w is l["words"][-1]: n = -(-len(part) // most); q = [round(k * len(part) / n) for k in range(n + 1)]; o += [part[x:y] for x, y in zip(q, q[1:])]; part = []
    r = []
    for p in o:
        if r and len(r[-1]) + len(p) <= most and p[0][1] - r[-1][-1][2] < .35 and r[-1][-1][0][-1] not in ".?!": r[-1] = r[-1] + p
        else: r.append(p)
    return [(c[0][1] - .06, r[k + 1][0][1] - .06 if k + 1 < len(r) and r[k + 1][0][1] - c[-1][2] < .7 else c[-1][2] + .6, " ".join(x[0] for x in c).replace("...", "…").replace("'", "’")) for k, c in enumerate(r)]
CH = phrases()
def words(c, t, y, tf, size, ink, wide=940):
    a = next((x for x in CH if x[0] <= t < x[1]), None)
    if not a: return
    F = skia.Font(tf, size); ws = a[2].split(" "); T = [a[2]]
    if F.measureText(a[2]) > wide: T = min(([" ".join(ws[:k]), " ".join(ws[k:])] for k in range(1, len(ws))), key=lambda q: max(map(F.measureText, q)))
    k = K.soft(K.seg(t, a[0], a[0] + .10)); p = skia.Paint(AntiAlias=True, Color=col(ink, k))
    for i, s in enumerate(T): c.drawString(s, W / 2 - F.measureText(s) / 2, y + i * size * 1.16 - (len(T) - 1) * size * .58 + 14 * (1 - k), F, p)

# ---------- the parts of the lock, in units (1 = from pin to pin), height goes up ----------
def keypath(cuts, head="round", squash=1.):
    xs = np.linspace(-3.62, K.TIP, 200); f = lambda z: -z * squash if abs(squash) > .12 else -math.copysign(.12, squash or 1) * (1 if z > 0 else -1) * .8
    p = poly([(x, f(max(K.edge(cuts, x), K.FOOT + max(0, x - K.TIP + .42) + .02))) for x in xs] + [(x, f(K.FOOT + max(0, x - K.TIP + .42))) for x in xs[::-1]]); s = max(.12, abs(squash)); q = skia.Path()
    q.addRoundRect(skia.Rect.MakeLTRB(-3.95, -1.0 * s, -3.5, 1.14 * s), .1, .1); m = skia.Matrix(); m.setScale(1, s); h = skia.Path(); (h.addCircle(-5.1, .08, 1.36) if head == "round" else h.addRoundRect(skia.Rect.MakeLTRB(-6.3, -1.15, -3.9, 1.3), .22, .22)); h.transform(m); z = skia.Path(); z.addCircle(-5.72, .08, .34); z.transform(m); return skia.Op(skia.Op(skia.Op(p, q, skia.kUnion_PathOp), h, skia.kUnion_PathOp), z, skia.kDifference_PathOp)
def lowpin(x, z0, z1, r=.33): return poly([(x - r, -z1), (x + r, -z1), (x + r, -z0 - .30), (x + .11, -z0), (x - .11, -z0), (x - r, -z0 - .30)])
def spring(x, z0, z1, r=.21, n=8): P = [(x, -z0)] + [(x + (r if i % 2 else -r), -(z0 + (z1 - z0) * (i + .5) / n)) for i in range(n)] + [(x, -z1)]; return poly(P, False)

class Flat:
    ORANGE, CREAM, NAVY, TEAL, SUN, GREY, WOOD, WOOD2 = "#ff7a2f", "#fff2dc", "#1c2550", "#12a89d", "#ffce3a", "#a9b1c9", "#a9632f", "#d6924f"
    def __init__(s): s.tf = face("Poppins-800"); s.small = face("Poppins-600")
    def fill(s, c, p, k, a=1., round_=0): q = skia.Paint(AntiAlias=True, Color=col(k, a)); round_ and q.setPathEffect(skia.CornerPathEffect.Make(round_)); c.drawPath(p, q)
    def line(s, c, p, k, w, a=1., dash=None): q = skia.Paint(AntiAlias=True, Color=col(k, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join); dash and q.setPathEffect(skia.DashPathEffect.Make(dash, 0)); c.drawPath(p, q)
    # --- pictures ---
    def door(s, c, t):
        """seen from the street: a door, a round lock, a key that turns"""
        f = s.fill; early = t < 10; op = 0 if early else K.ramp(t, A[7] - .15, 1.35); a = 90 * K.ramp(t, w_(0, "turn") - .1, .55, lambda x: K.back(K.soft(x), 1.1)) if early else 90; f(c, box(0, 0, W, H), s.ORANGE); f(c, box(96, 168, 984, H + 60, 40), s.CREAM); f(c, box(140, 212, 940, H + 60, 18), "#0f8f88" if op > .002 else s.NAVY)
        if op > .002: f(c, poly([(140, H), (940, H), (940, 1330), (140, 1330)]), "#0b7a74"); f(c, disc(640, 560, 150), s.SUN); f(c, box(560, 1040, 760, 1330, 26), s.ORANGE); [s.line(c, poly([(660, 1040), (660 + dx, 1040 - h)], False), s.CREAM, 28) for dx, h in ((0, 270), (-105, 215), (105, 215), (-165, 110), (165, 110))]
        c.save()
        if op > 0: k = math.cos(math.radians(74 * op)); d = .30 * math.sin(math.radians(74 * op)); m = skia.Matrix(); m.setPolyToPoly([skia.Point(140, 212), skia.Point(940, 212), skia.Point(940, H + 60), skia.Point(140, H + 60)], [skia.Point(140, 212), skia.Point(140 + 800 * k, 212 - 800 * d * .5), skia.Point(140 + 800 * k, H + 60 + 800 * d), skia.Point(140, H + 60)]); c.concat(m)
        f(c, box(140, 212, 940, H + 60, 18), s.NAVY); f(c, box(210, 286, 870, 640, 14), mix(s.NAVY, s.TEAL, .30)); f(c, box(210, 1240, 870, H, 14), mix(s.NAVY, s.TEAL, .30)); z = 1 + .16 * K.ramp(t, 0, 2.4, K.soft) if early else 1; c.translate(700, 940); c.scale(z, z); f(c, disc(0, 0, 196), s.CREAM); f(c, disc(0, 0, 132), s.TEAL); c.rotate(a); f(c, box(-15, -104, 15, 104, 15), s.NAVY); f(c, box(-27, -92, 27, 92, 27), s.SUN); c.restore()
        c.save()
        if early:   # the ring and the tag hang from the key
            c.translate(700, 940); c.scale(z, z); x, y = 62 * math.sin(math.radians(a)), 62 * math.cos(math.radians(a)); c.translate(x, y); c.rotate(-14 * K.shake(t, w_(0, "turn") + .1, 1) - 7 * math.sin(max(0, t - 1.4) * 7) * math.exp(-max(0, t - 1.4) * 1.5)); s.line(c, disc(0, 46, 46), s.CREAM, 13); f(c, box(-44, 96, 44, 236, 30), s.ORANGE); f(c, disc(0, 122, 11), s.CREAM)
        c.restore()
    def pinline(s, c, t):   # five pins hop over the key
        s.fill(c, box(0, 0, W, H), s.NAVY); sh = -6.3 + 6.0 * K.seg(t, 2.3, 4.75); c.save(); c.translate(540, 1000); c.scale(178, 178); s.fill(c, s.moved(keypath(K.RIGHT), sh), s.SUN, 1, .06)
        for x, l, h in zip(K.X, K.LOW, K.tips(K.RIGHT, sh)): s.line(c, spring(x, h + l + K.UP, 4.35), s.GREY, .075); s.fill(c, box(x - .36, -(h + l + K.UP), x + .36, -(h + l), .05), s.TEAL); s.fill(c, lowpin(x, h, h + l, .36), s.ORANGE, 1, .05)
        c.restore()
    @staticmethod
    def moved(p, dx, dy=0): q = skia.Path(p); q.offset(dx, dy); return q
    def view(s, t):   # (middle x, middle y, scale) of the lock
        V = [(4.5, 552, 938, 112), (12.9, 552, 938, 112), (14.1, 540, 930, 158), (18.7, 540, 930, 158), (19.9, 600, 938, 118), (31.6, 600, 938, 118), (32.4, 540, 938, 128), (40, 540, 938, 128)]
        for (a, *p), (b, *q) in zip(V, V[1:]):
            if t < b: k = K.smooth(K.seg(t, a, b)); return [x + (y - x) * k for x, y in zip(p, q)]
        return V[-1][1:]
    def lock(s, c, t):
        f = s.fill; q = K.colour(t); P, a = K.pins(t); cuts, sh = K.key(t); bad = K.ramp(t, w_(4, "Stuck") - .1, .2) * (1 - K.ramp(t, E[4] + .1, .4)); good = K.ramp(t, w_(5, "line") - .1, .45); bg = mix(mix(s.ORANGE, "#e2362f", bad), s.TEAL, good); f(c, box(0, 0, W, H), bg); x, y, u = s.view(t); jig = a if t < w_(6, "And") else 0
        c.save(); c.translate(x + jig * 2.2, y); c.scale(u, u); up = mix(s.TEAL, "#3d62d8", good); f(c, box(-3.2, -4.75, 3.2, 1.85, .34), s.CREAM); f(c, box(-3.2, -K.R, 3.2, K.R, .02), mix(mix(s.CREAM, s.NAVY, .16), s.NAVY, q["plug"])); hid = .37 * (1 - K.ramp(t, w_(1, "cut") + .28, .5)); f(c, box(-3.52 + hid, -K.R - .28, -3.14, K.R + .28, .12), mix(mix(s.CREAM, s.NAVY, .16), s.NAVY, q["plug"]))
        for i, x_ in enumerate(K.X): f(c, box(x_ - .39, -K.TOP, x_ + .39, -K.R + .005, .06), mix(s.CREAM, s.NAVY, .16)); f(c, box(x_ - .39, -K.R - .01, x_ + .39, .42, .06), mix(mix(mix(s.CREAM, s.NAVY, .16), s.NAVY, q["plug"]), s.CREAM, .16))
        ang = a if t >= w_(6, "And") else 0; k = math.cos(math.radians(min(90, max(0, ang))))
        if cuts is not None: f(c, s.moved(keypath(cuts, "round" if cuts is K.RIGHT else "square", k), sh), s.SUN if cuts is K.RIGHT else s.GREY, 1, .05)
        for i, (x_, (z0, z1, z2, z3)) in enumerate(zip(K.X, P)):
            s.line(c, spring(x_, z3, K.TOP - .04), mix(s.CREAM, s.NAVY, .62), .07); pale = mix(s.CREAM, s.NAVY, .42); lo = mix(pale, s.ORANGE if good < .5 else s.ORANGE, q["low"]); hi = mix(mix(pale, s.ORANGE, q["low"]), up, q["up"]); f(c, box(x_ - .33, -z3, x_ + .33, -z2, .05), hi)
            if k > .995: f(c, lowpin(x_, z0, z1), lo, 1, .05)
            else: e = .33 * (1 - k); f(c, box(x_ - .33, -z1 * k - e, x_ + .33, -z0 * k + e * .9, .05 + .28 * (1 - k)), lo)     # it turns with the round part, towards us
            m = K.tick(t, i) * (1 - K.aligned(t)); wrong = cuts is K.WRONG and abs(sh) < .02; hot = q["high"] if wrong and z1 > K.R + .2 else q["under"] if wrong and z1 < K.R - .2 else 0
            if m > .01: s.line(c, poly([(x_ - .47 * m, -z1), (x_ + .47 * m, -z1)], False), s.NAVY if z1 > K.R + .05 else s.CREAM, .10 + .05 * hot)
            if hot > .01 and t < E[4] + .2: d = 1 if z1 > K.R else -1; b = .08 * math.sin(t * 9); f(c, s.moved(poly([(-.24, .16), (.24, .16), (0, -.24)]), x_, -K.TOP - 1.05 - b) if d > 0 else s.moved(poly([(-.24, -.24), (.24, -.24), (0, .16)]), x_, 2.35 + b), s.CREAM, hot, .06)
        d = K.line(t) * (1 - K.aligned(t))
        if d > .01: s.line(c, poly([(-3.2, -K.R), (-3.2 + 6.4 * d, -K.R)], False), s.ORANGE if t > A[5] else s.ORANGE, .055, 1, [.16, .16])
        g = K.aligned(t) * (1 - K.ramp(t, w_(6, "it") + .3, .4))
        if g > .01: X0 = (0 - x) / u; s.line(c, poly([(X0, -K.R), (X0 + W / u * g, -K.R)], False), s.SUN, .13)
        c.restore(); fr = 1 - K.ramp(t, w_(1, "cut") + .28, .85, lambda x: x * x * (2.2 - 1.2 * x)); z = K.ramp(t, w_(1, "cut") - .45, .55, K.soft)
        if fr > .001:   # the lock from the front; the front half is cut off and falls away
            c.save(); c.translate(x, y + (1 - fr) * 1500); c.rotate(-16 * (1 - fr)); c.scale(u, u); f(c, box(-3.2, -4.75, 3.2, 1.85, .34), s.CREAM); f(c, disc(0, 0, 1.55), mix(s.CREAM, s.NAVY, .16)); f(c, disc(0, 0, 1.25), s.TEAL); f(c, box(-.13, -.95, .13, .95, .13), s.NAVY); s.line(c, poly([(-3.7, -1.45), (-3.7 + 7.4 * z, -1.45)], False), s.NAVY, .08, 1 if fr > .995 else 0, [.2, .2]) if z > .01 else None; c.restore()
    def wood(s, c, t):
        f = s.fill; w = K.wood(t); lift = .74 * w["lift"]; f(c, box(0, 0, W, H), "#f5dfb3"); c.save(); c.translate(560, 960); c.scale(134, 134); dx = -2.3 * w["slide"]; f(c, box(-2.45, -4.3, 2.45, 1.55, .14), s.WOOD2)
        for x in K.WX: f(c, box(x - .28, -3.75, x + .28, 0, .05), mix(s.WOOD2, s.NAVY, .30))
        f(c, box(-3.0 + dx, -.87, 6.2 + dx, .87, .08), s.WOOD); f(c, box(-3.1 + dx, -.14, 2.0 + dx, .55, .05), mix(s.WOOD, s.NAVY, .45)); [f(c, box(x - .28 + dx, -.9, x + .28 + dx, 0, .04), mix(s.WOOD, s.NAVY, .45)) for x in K.WX]
        kx = dx - 7.5 * (1 - w["key_in"]); f(c, box(-8.2 + kx, .28 - lift, 1.75 + kx, .52 - lift, .08), s.SUN); [f(c, box(x - .17 + kx, -.10 - lift, x + .17 + kx, .40 - lift, .05), s.SUN) for x in K.WX]
        for x in K.WX: b = .14 + (lift if w["key_in"] > .9 else 0) + .0; f(c, box(x - .22, -(b + K.WPEG), x + .22, -b, .06), s.ORANGE)
        c.restore()
    def arm(s, c, t):
        f = s.fill; e = K.ramp(t, 42.05, .7, K.back); g = K.ramp(t, 42.55, .7, K.back); f(c, box(0, 0, W, H), s.TEAL); c.save(); c.translate(0, 1500 * (1 - e)); f(c, box(318, 300, 356, 1330, 14), s.SUN); [f(c, box(232, y, 340, y + 40, 12), s.SUN) for y in (330, 440, 550, 660)]; f(c, box(290, 1180, 384, 1350, 26), s.SUN); c.restore(); c.save(); c.translate(0, 1500 * (1 - g)); skin = "#f7b98a"
        s.line(c, poly([(735, 1300), (735, 560)], False), skin, 124); f(c, disc(735, 478, 92), skin); [s.line(c, poly([(735 + a * 34, 470), (735 + a * 62, 470 - l)], False), skin, 42) for a, l in ((-1.35, 150), (-.45, 172), (.45, 168), (1.3, 138))]; s.line(c, poly([(790, 520), (880, 440)], False), skin, 44); f(c, box(620, 960, 850, H + 1600, 40), s.ORANGE); f(c, box(600, 930, 870, 1030, 36), s.CREAM); c.restore()
    def pocket(s, c, t):
        f = s.fill; w = w_; up = K.ramp(t, w(9, "Smaller") - .55, .5, lambda x: x * x); e = K.ramp(t, w(9, "Smaller") + .05, w(9, "pocket") + .12 - w(9, "Smaller"), lambda x: x * x); f(c, box(0, 0, W, H), "#2f57b8"); f(c, box(252, 868, 828, 960, 10), mix("#2f57b8", s.NAVY, .55)); c.save(); c.translate(600, 1180 - 1700 * up); c.rotate(9 + 1.5 * K.shake(t, w(9, "Same") - .1, 1)); f(c, box(-20, -860, 20, 215, 14), s.SUN); [f(c, box(-116, y, 6, y + 42, 12), s.SUN) for y in (-830, -720, -610, -500)]; c.restore(); y = -560 + (1175 + 560) * e - 0; c.save(); c.translate(530, y); c.rotate(90 - 8 * (1 - e)); c.scale(78, 78); f(c, keypath(K.RIGHT), s.SUN, 1, .05); c.restore()
        p = skia.Path(); p.moveTo(228, 900); p.lineTo(852, 900); p.lineTo(852, 1330); p.lineTo(540, 1450) if False else p.quadTo(852, 1450, 730, 1450); p.lineTo(350, 1450); p.quadTo(228, 1450, 228, 1330); p.close(); f(c, p, "#4774dd"); f(c, box(208, 892, 872, 978, 14), "#5a86ec"); o = "#ffce3a"; s.line(c, poly([(232, 935), (850, 935)], False), o, 7, 1, [22, 15]); q = skia.Path(); q.moveTo(258, 1000); q.lineTo(258, 1330); q.quadTo(258, 1420, 350, 1420); q.lineTo(730, 1420); q.quadTo(822, 1420, 822, 1330); q.lineTo(822, 1000); s.line(c, q, o, 7, 1, [22, 15])
    def frame(s, c, t):
        dark = s.NAVY; ink = s.CREAM
        if t < 2.35: s.door(c, t)
        elif t < 4.62: s.pinline(c, t)
        elif t < A[7] - .25: s.lock(c, t); ink = s.NAVY if K.ramp(t, w_(5, "line"), .4) < .5 and t < 1e9 else s.CREAM
        elif t < 37.0: s.door(c, t)
        elif t < 42.1: s.wood(c, t); ink = s.NAVY
        elif t < 44.95: s.arm(c, t)
        else: s.pocket(c, t)
        F = skia.Font(s.small, 34); m = "daedalus decode"; c.drawString(m, W / 2 - F.measureText(m) / 2, 122, F, skia.Paint(AntiAlias=True, Color=col(ink, .8))); words(c, t, 1560, s.tf, 80, ink)
        k = K.ramp(t, 48.5, .5, K.back)
        if k > .01: F = skia.Font(s.tf, 92 * k); c.drawString("daedalus decode", W / 2 - F.measureText("daedalus decode") / 2, 1610, F, skia.Paint(AntiAlias=True, Color=col(s.SUN)))

class Line:
    """one black line on one long sheet of paper; we only follow it. Red is what the voice speaks of."""
    INK, RED, PAPER = "#1a1a1c", "#e93a2c", "#fbfaf5"; G = 1160; U = 122; AT = (0, 1400, 2900, 4180, 5330)                  # the ground line, how big a unit is, where the five drawings stand
    def __init__(s): s.tf = face("PatrickHand"); s.cache = {}; n = np.random.default_rng(4).normal(0, 1, (H // 2, W // 2)); n = np.kron(n, np.ones((2, 2))); a = np.zeros((H, W, 4), np.uint8); a[..., 3] = np.clip(np.abs(n) * 4, 0, 14); a[..., :3] = 90; s.grain = skia.Image.fromarray(np.ascontiguousarray(a))
    def hand(s, p, seed, amp=2.3, step=13):
        """the same path, drawn by a hand"""
        o = []; m = skia.PathMeasure(p, False)
        while True:
            n = m.getLength()
            if n > 1:
                k = max(3, int(n / step)); r = np.random.default_rng(int(n) * 7 + seed); u = np.linspace(0, n, k + 1); q = max(3, int(n / 95)); g = lambda: np.interp(u, np.linspace(0, n, q + 1), r.normal(0, amp, q + 1)) + r.normal(0, amp * .16, k + 1); dx, dy = g(), g(); P = [m.getPosTan(float(x))[0] for x in u]; o.append(np.array([(a.x() + b, a.y() + d) for a, b, d in zip(P, dx, dy)]))
            if not m.nextContour(): return o
    def ink(s, c, key, p, k=1., w=9., colour=None, fill=None, live=True, amp=2.3):
        """draws the first k of path p; key keeps the drawing in memory; three slightly different drawings take turns, so that the line lives"""
        if k <= .001: return
        i = int(s.t * 6) % 3 if live else 0; K_ = (key, i)
        if key is None or K_ not in s.cache:
            v = [(a, skia.Path().addPoly([skia.Point(*map(float, q)) for q in a], False)) for a in s.hand(p, i, amp)]
            if key is not None: s.cache[K_] = v
        else: v = s.cache[K_]
        if fill is not None: q = skia.Path(); [q.addPath(x) for _, x in v]; q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q, skia.Paint(AntiAlias=True, Color=fill if isinstance(fill, int) else col(fill)))
        P = skia.Paint(AntiAlias=True, Color=col(colour or s.INK), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        if k >= 1: [c.drawPath(x, P) for _, x in v]; return
        n = sum(len(a) for a, _ in v) * k
        for a, x in v:
            if n >= len(a): c.drawPath(x, P)
            elif n > 1: c.drawPath(skia.Path().addPoly([skia.Point(*map(float, q)) for q in a[:max(2, int(n))]], False), P)
            n -= len(a)
            if n <= 0: break
    def on(s, a, d=.6): return K.ramp(s.t, a, d, lambda x: K.soft(x))
    def view(s, t):
        a = s.AT; V = [(0, a[0], 1, 0), (4.25, a[0], 1, 0), (5.2, a[1], 1, 0), (12.9, a[1], 1, 0), (14.1, a[1], 1.32, 40), (18.7, a[1], 1.32, 40), (19.9, a[1] - 46, 1, 0), (31.6, a[1] - 46, 1, 0), (32.5, a[1], 1, 0), (36.75, a[1], 1, 0), (37.9, a[2], 1, 0), (41.75, a[2], 1, 0), (42.7, a[3], 1, 0), (44.7, a[3], 1, 0), (45.5, a[4], 1, 0), (60, a[4], 1, 0)]
        for (x, *p), (y, *q) in zip(V, V[1:]):
            if t < y: k = K.smooth(K.seg(t, x, y)); return [m + (n - m) * k for m, n in zip(p, q)]
        return V[-1][1:]
    def key_(s, c, cuts, head, sh, y, u, squash=1., fill=None, w=9, k=1):
        c.save(); c.translate(sh * u, y); m = skia.Matrix(); m.setScale(u, u); p = keypath(cuts, head, squash); p.transform(m); s.ink(c, (head, round(u)) if squash == 1 else None, p, k, w, None, fill or s.PAPER, True, 1.6); c.restore()
    def scaled(s, p, u): m = skia.Matrix(); m.setScale(u, u); q = skia.Path(p); q.transform(m); return q
    # --- the five drawings ---
    def door(s, c, t):
        G = s.G; o = s.on; s.ink(c, "door", box(96, 330, 500, G, 6), .25 + .75 * o(-.1, .9)); s.ink(c, "door2", box(150, 386, 446, 640, 6), o(.5, .6), 7); s.ink(c, "door3", box(150, 860, 446, G - 50, 6), o(.7, .6), 7); a = 90 * K.ramp(t, w_(0, "turn") - .05, .5, lambda x: K.back(K.soft(x), 1.1)); c.save(); c.translate(420, 752); s.ink(c, "ros", disc(0, 0, 50), o(.3, .5), 8, fill=s.PAPER); c.rotate(a); s.ink(c, "bow", box(-11, -36, 11, 36, 11), o(.6, .3), 7, s.RED, s.RED); c.restore(); k = o(2.25, .6); s.ink(c, "lead", poly([(470, 742), (536, 716)], False), o(2.2, .2), 7); c.save(); c.translate(790, 640); s.ink(c, "lens", disc(0, 0, 262), k, 10)
        if k > .5:
            c.clipPath(disc(0, 0, 256), True); u = 96; sh = -6.6 + 6.2 * K.seg(t, 2.45, 4.6); y = 78; s.key_(c, K.RIGHT, "round", sh, y, u, w=8)
            for i, (x, l, h) in enumerate(zip(K.X, K.LOW, K.tips(K.RIGHT, sh))): c.save(); c.translate(x * u, y); q = o(2.4 + i * .07, .2); s.ink(c, None, s.scaled(spring(x * 0, h + l + K.UP, 3.6, .2, 6), u), q, 5, live=False, amp=.8); c.translate(0, -(h + l) * u); s.ink(c, "du", s.scaled(box(-.32, -K.UP, .32, 0, .04), u), q, 7, None, s.PAPER, True, 1.2); s.ink(c, ("dl", i), s.scaled(lowpin(0, -l, 0, .32), u), q, 7, None, s.RED, True, 1.2); c.restore()
        c.restore()
    def lock(s, c, t):
        u = s.U; o = s.on; w = w_; q = K.colour(t); P, a = K.pins(t); cuts, sh = K.key(t); y = s.G - 1.85 * u; jig = a if t < w(6, "And") else 0; c.save(); c.translate(540 + jig * 2.4, y); S_ = lambda p: s.scaled(p, u); d = o(4.7, 1.0); s.ink(c, "shell", S_(box(-3.2, -4.75, 3.2, 1.85, .34)), d, 10, fill=s.PAPER if d >= 1 else None); cut = K.ramp(t, w(1, "cut") - .05, .95, K.soft); X = -3.6 + 7.2 * cut
        if cut < 1: c.save(); c.clipRect(skia.Rect.MakeLTRB(X * u, -9 * u, 9 * u, 9 * u)); s.ink(c, "face", S_(disc(0, 0, 1.25)), o(5.3, .6), 9); s.ink(c, "slot", S_(box(-.12, -.9, .12, .9, .12)), o(5.7, .4), 7); c.restore()
        if cut > .01:
            c.save(); c.clipRect(skia.Rect.MakeLTRB(-9 * u, -9 * u, X * u if cut < 1 else 9 * u, 9 * u)); plug = q["plug"] * (1 - K.ramp(t, w(2, "pins") - .1, .4)); f = mix(s.PAPER, s.RED, plug); s.ink(c, "flange", S_(box(-3.5, -K.R - .26, -3.2, K.R + .26, .08)), 1, 9, fill=f); s.ink(c, "plug", S_(box(-3.2, -K.R, 3.2, K.R, .02)), 1, 9, fill=f)
            for i, x in enumerate(K.X): s.ink(c, ("ch", i), S_(poly([(x - .38, -K.R), (x - .38, -K.TOP), (x + .38, -K.TOP), (x + .38, -K.R)], False)), 1, 6, "#8b8b8e"); s.ink(c, ("cb", i), S_(poly([(x - .38, -K.R), (x - .38, .42), (x + .38, .42), (x + .38, -K.R)], False)), 1, 6, "#8b8b8e" if plug < .5 else "#ffffff")
            ang = a if t >= w(6, "And") else 0; k = math.cos(math.radians(min(90, max(0, ang))))
            if cuts is not None: s.key_(c, cuts, "round" if cuts is K.RIGHT else "square", sh, 0, u, 1. if k > .995 else k)
            for i, (x, (z0, z1, z2, z3)) in enumerate(zip(K.X, P)):
                s.ink(c, None, S_(spring(x, z3, K.TOP - .04)), 1, 5, live=False, amp=.6); low = mix(s.PAPER, s.RED, q["low"]); up = mix(low, s.PAPER, q["up"]); c.save(); c.translate(x * u, -z2 * u); s.ink(c, "up", S_(box(-.32, -K.UP, .32, 0, .04)), 1, 7.5, None, up, True, 1.2); c.restore(); c.save(); c.translate(x * u, -z1 * u * k)
                if k > .995: s.ink(c, ("low", i), S_(lowpin(0, -K.LOW[i], 0, .32)), 1, 7.5, None, low, True, 1.2)
                else: e = .32 * (1 - k); s.ink(c, None, S_(box(-.32, -e, .32, (z1 - z0) * k + e * .9, .05 + .27 * (1 - k))), 1, 7.5, None, low, False, .8)
                c.restore(); m = K.tick(t, i) * (1 - K.aligned(t)); wrong = cuts is K.WRONG and abs(sh) < .02 and t < E[4] + .1; hot = q["high"] if wrong and z1 > K.R + .2 else q["under"] if wrong and z1 < K.R - .2 else 0
                if m > .01: s.ink(c, None, S_(poly([(x - .47 * m, -z1), (x + .47 * m, -z1)], False)), 1, 13 + 4 * hot, live=False, amp=.8)
                if hot > .01: v = 1 if z1 > K.R else -1; b = .06 * math.sin(t * 9); Y = -K.TOP - .95 - b if v > 0 else 2.12 + b; s.ink(c, None, S_(poly([(x, Y + .62 * v * .5), (x, Y - .62 * v * .5)], False)), hot, 11, s.RED, None, False, 1); s.ink(c, None, S_(poly([(x - .22, Y - .05 * v), (x, Y - .34 * v), (x + .22, Y - .05 * v)], False)), hot, 11, s.RED, None, False, 1)
            g = K.line(t) * (1 - K.aligned(t))
            if g > .01: c.drawPath(S_(poly([(-3.2, -K.R), (-3.2 + 6.4 * g, -K.R)], False)), skia.Paint(AntiAlias=True, Color=col(s.RED), Style=skia.Paint.kStroke_Style, StrokeWidth=6, PathEffect=skia.DashPathEffect.Make([18, 16], 0), StrokeCap=skia.Paint.kRound_Cap))
            c.restore()
        if 0 < cut < 1: s.ink(c, None, S_(poly([(X, -5.4), (X, 2.4)], False)), 1, 11, s.RED, None, False, 1)
        g = K.aligned(t) * (1 - K.ramp(t, A[7] - .3, .4))
        if g > .01: s.ink(c, "straight", poly([(-560, -K.R * u), (560, -K.R * u)], False), g, 13, s.RED, None, True, 1.2)
        x = o(w(4, "Stuck") - .05, .25) * (1 - K.ramp(t, E[4] + .25, .25))
        if x > .01: s.ink(c, "x1", poly([(-62, 300), (62, 424)], False), min(1, x * 2), 20, s.RED); s.ink(c, "x2", poly([(62, 300), (-62, 424)], False), max(0, x * 2 - 1), 20, s.RED)
        x = o(w(6, "turns") + .1, .35)
        if x > .01: s.ink(c, "ok", poly([(-72, 366), (-18, 422), (86, 298)], False), x, 20, s.RED)
        c.restore()
    def wood(s, c, t):
        u = 118; w = K.wood(t); o = s.on; lift = .74 * w["lift"]; dx = -2.3 * w["slide"]; S_ = lambda p: s.scaled(p, u); c.save(); c.translate(560, s.G - 1.55 * u); s.ink(c, "post", S_(box(-2.45, -4.3, 2.45, 1.55, .12)), o(37.3, .8), 10); g = o(38.0, .7); [s.ink(c, ("gr", i), S_(poly([(-2.25, z), (-.9, z - .09), (.6, z + .07), (2.25, z - .03)], False)), g * (0 if -.95 < z < .95 else 1), 4, "#b9b6ae") for i, z in enumerate((-4.05, 1.12, 1.33))]
        for i, x in enumerate(K.WX): s.ink(c, ("wc", i), S_(poly([(x - .27, -.87), (x - .27, -3.75), (x + .27, -3.75), (x + .27, -.87)], False)), g, 6, "#8b8b8e")
        c.save(); c.translate(dx * u, 0); s.ink(c, "bolt", S_(box(-3.05, -.87, 5.2, .87, .06)), o(37.7, .8), 10, fill=s.PAPER if s.t > 38.5 else None); s.ink(c, "hollow", S_(poly([(-3.05, -.12), (K.WX[0] - .27, -.12), (K.WX[0] - .27, -.87)] , False)), g, 7); [s.ink(c, ("hw", i), S_(poly([(K.WX[i] + .27, -.87), (K.WX[i] + .27, -.12), (K.WX[i + 1] - .27, -.12), (K.WX[i + 1] - .27, -.87)], False)), g, 7) for i in range(3)]; s.ink(c, "hollow2", S_(poly([(K.WX[3] + .27, -.87), (K.WX[3] + .27, -.12), (2.0, -.12), (2.0, .56), (-3.05, .56)], False)), g, 7); c.restore(); kx = dx - 7.5 * (1 - w["key_in"])
        if w["key_in"] > .01: k = skia.Path(box(-8.2, .28, 1.75, .52, .07)); [setattr(s, "_", None) or (k := skia.Op(k, box(x - .16, -.10, x + .16, .44, .04), skia.kUnion_PathOp)) for x in K.WX]; c.save(); c.translate(kx * u, -lift * u); s.ink(c, "wkey", S_(k), 1, 8, fill=s.PAPER, amp=1.4); c.restore()
        for i, x in enumerate(K.WX): b = .14 + (lift if w["key_in"] > .9 else 0); c.save(); c.translate(x * u, -b * u); s.ink(c, ("peg", i), S_(box(-.21, -K.WPEG, .21, 0, .05)), g, 7.5, fill=s.RED if g > .8 else None, amp=1.3); c.restore()
        c.restore()
    def arm(s, c, t):
        G = s.G; o = s.on; k = skia.Path(box(300, 330, 338, G, 12)); 
        for y in (356, 462, 568, 674): k = skia.Op(k, box(212, y, 320, y + 38, 10), skia.kUnion_PathOp)
        k = skia.Op(k, box(278, G - 150, 360, G, 20), skia.kUnion_PathOp); s.ink(c, "bigkey", k, o(42.25, .7), 10); a = skia.Path(); a.moveTo(612, G); a.lineTo(640, 900); a.lineTo(668, 640); a.cubicTo(664, 600, 640, 560, 618, 500); a.cubicTo(606, 466, 640, 452, 656, 486); a.lineTo(684, 548); a.lineTo(668, 392); a.cubicTo(664, 350, 704, 346, 710, 388); a.lineTo(726, 516); a.lineTo(728, 352); a.cubicTo(728, 310, 772, 310, 772, 352); a.lineTo(772, 516); a.lineTo(792, 376); a.cubicTo(800, 338, 838, 346, 834, 386); a.lineTo(816, 552); a.lineTo(856, 478); a.cubicTo(878, 446, 908, 468, 894, 500); a.cubicTo(866, 570, 838, 620, 828, 660); a.lineTo(850, 900); a.lineTo(872, G); s.ink(c, "armline", a, o(42.75, 1.1), 10); s.ink(c, "cuff", poly([(618, 930), (868, 930)], False), o(43.7, .3), 9); s.ink(c, "same1", poly([(420, 330), (560, 330)], False), o(43.85, .2), 9, s.RED); s.ink(c, "same2", poly([(420, G - 14), (560, G - 14)], False), o(43.95, .2), 9, s.RED); s.ink(c, "same3", poly([(490, 336), (490, G - 20)], False), o(44.05, .4), 9, s.RED)
    def pocket(s, c, t):
        G = s.G; o = s.on; w = w_; up = K.ramp(t, w(9, "Smaller") - .55, .5, lambda x: x * x); e = K.ramp(t, w(9, "Smaller") + .05, w(9, "pocket") + .12 - w(9, "Smaller"), lambda x: x * x); c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, -900, 1300, 742)); k = skia.Path(box(-19, -640, 19, 300, 12))
        for y in (-612, -506, -400, -294): k = skia.Op(k, box(-108, y, 4, y + 38, 10), skia.kUnion_PathOp)
        c.save(); c.translate(600, 800 - 1500 * up); c.rotate(8 + 1.5 * K.shake(t, w(9, "Same") - .1, 1)); s.ink(c, "bk2", k, o(45.0, .5), 10, fill=s.PAPER); c.restore(); c.save(); c.translate(528, -700 + 1700 * e); c.rotate(90 - 8 * (1 - e)); u = 74; s.ink(c, "smallkey", s.scaled(keypath(K.RIGHT), u), 1, 9, s.INK, s.RED, True, 1.4); c.restore(); c.restore()
        p = skia.Path(); p.moveTo(250, 742); p.lineTo(250, G - 110); p.quadTo(250, G, 360, G); p.lineTo(720, G); p.quadTo(830, G, 830, G - 110); p.lineTo(830, 742); p.close(); s.ink(c, "pocket", p, o(45.05, .7), 10, fill=s.PAPER if s.t > 45.75 else None); s.ink(c, "hem", poly([(250, 800), (830, 800)], False), o(45.6, .3), 8)
        q = skia.Path(); q.moveTo(284, 830); q.lineTo(284, G - 120); q.quadTo(284, G - 34, 370, G - 34); q.lineTo(710, G - 34); q.quadTo(796, G - 34, 796, G - 120); q.lineTo(796, 830); z = o(45.7, .4)
        if z > .3: c.drawPath(q, skia.Paint(AntiAlias=True, Color=col(s.INK, z), Style=skia.Paint.kStroke_Style, StrokeWidth=5, PathEffect=skia.DashPathEffect.Make([18, 15], 0), StrokeCap=skia.Paint.kRound_Cap))
    def frame(s, c, t):
        s.t = t; c.clear(col(s.PAPER)); x, z, dy = s.view(t); c.save(); c.translate(W / 2, 800 + dy); c.scale(z, z); c.translate(-W / 2 - x, -800); tip = x + W / 2 + 900; a = [(-600, s.G), *[(k, s.G) for k in range(-500, int(min(tip, 7200)), 100)]]; P = [q for q in a if x - 900 < q[0] < x + 2000]; hide = lambda i: P
        # the ground line: it never stops; where a drawing stands it runs under it
        if len(P) > 1: s.ink(c, ("ground", int(P[0][0]), len(P)), poly(P, False), 1, 10, None, None, True, 1.6)
        for i, (f, a0, a1) in enumerate(((s.door, 0, 5.3), (s.lock, 4.3, 38), (s.wood, 36.7, 42.8), (s.arm, 41.7, 45.6), (s.pocket, 44.6, 99))):
            if a0 <= t < a1: c.save(); c.translate(s.AT[i], 0); f(c, t); c.restore()
        c.restore(); c.drawImage(s.grain, 0, 0); F = skia.Font(s.tf, 40); m = "daedalus decode"; c.drawString(m, W / 2 - F.measureText(m) / 2, 128, F, skia.Paint(AntiAlias=True, Color=col("#77757a"))); words(c, t, 1540, s.tf, 100, s.INK); k = K.ramp(t, 48.5, .4)
        if k > .01: F = skia.Font(s.tf, 118); m = "daedalus decode"; c.drawString(m, W / 2 - F.measureText(m) / 2, 1540, F, skia.Paint(AntiAlias=True, Color=col(s.INK, k))); s.ink(c, "under", poly([(250, 1586), (830, 1580)], False), s.on(48.8, .5), 11, s.RED)

STYLES = dict(flat=Flat, line=Line)
def picture(f, t): s = skia.Surface(W, H); c = s.getCanvas(); f.frame(c, t); return s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
def part(a):
    name, i, n, tmp = a; f = STYLES[name](); N_ = round(K.total * FPS); p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-threads", "1", tmp], stdin=subprocess.PIPE)
    for k in range(N_ * i // n, N_ * (i + 1) // n): p.stdin.write(np.ascontiguousarray(picture(f, k / FPS)).tobytes())
    p.stdin.close(); p.wait()
if __name__ == "__main__":
    name, out, *ts = sys.argv[1:]
    if ts:
        from PIL import Image; f = STYLES[name](); I = [Image.fromarray(np.ascontiguousarray(picture(f, float(t)))).resize((360, 640), Image.LANCZOS) for t in ts]; n = min(6, len(I)); S = Image.new("RGB", (360 * n, 640 * -(-len(I) // n))); [S.paste(x, (360 * (i % n), 640 * (i // n))) for i, x in enumerate(I)]; S.save(out, quality=90)
    else:
        n = int(os.environ.get("PARTS", 4)); T = [f"{out}.{i}.mp4" for i in range(n)]
        with ProcessPoolExecutor(n) as ex: list(ex.map(part, [(name, i, n, x) for i, x in enumerate(T)]))
        open(out + ".txt", "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in T)); subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-c", "copy", out]); [os.remove(x) for x in T + [out + ".txt"]]
