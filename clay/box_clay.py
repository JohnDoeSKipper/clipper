"""The beetle in the box, in clay (diogenes decode)."""
import os
from box_cast import *
TIMES = "pilots/work/diogenes_five.json"
SUN = (.42, .72, -.78)
LIGHTS = dict(day=dict(sun=SUN, sunE=6.0, skyE=.80), mid=dict(sun=(.30, .62, -.86), sunE=5.0, skyE=1.05), macro=dict(sun=(.25, .45, -1.0), sunE=4.2, skyE=.95, sky="#ffe9cf"), night=dict(sun=(.50, .42, -.74), sunE=3.4, sunC="#b9d0ff", sky="#7f9fe0", skyE=.95, fill=((3.0, -4.0, 4.0), 170, "#ffd6a0", 3)), study=dict(sun=(.45, .70, -.70), sunE=4.6, sunC="#ffe2b8", sky="#bcd9d4", skyE=.75), dusk=dict(sun=(.78, .52, -.40), sunE=5.6, sunC="#ffc58c", sky="#c9cbe6", skyE=.80))
RED_, TEAL, YEL, BLU, PUR, GRN = "#d2473a", "#2f9c95", "#e8b23a", "#3b6fb0", "#8a5aa8", "#6c9a4a"
COLS = dict(you=RED_, c0=TEAL, c1=YEL, c2=BLU, c3=PUR, c4=GRN)

# ---------- places ----------
def house(x, y, turn=0, w=5.4, h=5.6, wall="#ecdfc2", door=TEAL, seed=0, s=1.0, z=0.0, windows=1, parent=None):
    H = empty("house", (x, y, z), parent); H.rotation_euler = (0, 0, math.radians(turn)); H.scale = (s,) * 3; w_ = .5 * min(1, s) ** 1.5; m = clay(wall, size=1.5, prints=.5 if s == 1 else 0, wear=w_); t = clay("#c4572f", size=1.2, prints=.4, wear=w_); fr = clay("#f6ecd6", size=.8, wear=w_); dk = clay("#3f5a63", size=.6, prints=.2, rough=.4, wear=w_); dm = clay(door, size=.8, prints=.4, wear=w_)      # thumb marks do not get shallower when a house is made small: said here
    box((w, 4.6, h), (0, 2.3, h / 2 - .1), m, "wall", r=.28, lumps=.09, seed=seed, parent=H); a, b = w / 2 + .45, 2.0
    fuse([obj("roof", [(-a, -.55, h - .25), (a, -.55, h - .25), (a, 5.1, h - .25), (-a, 5.1, h - .25), (-a, 2.3, h + b), (a, 2.3, h + b)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)])], .13, 3, "roof", t, H, .05, .8, seed)
    for k in range(4): q = .10 + k * .27; yy, zz = -.55 + 2.85 * q, h - .25 + (b + .25) * q; tube([(xx, yy - .06, zz + .07 + .03 * math.sin(xx * 2 + k)) for xx in np.linspace(-a, a, 9)], .125, mat=t, name="tiles", seg=10, n=3, parent=H)
    dx = (-.24 if seed % 2 else .24) * w if windows else 0; box((2.0, .30, 3.3), (dx, -.05, 1.62), dm, "door", r=.10, parent=H, seed=seed); o = ball(1, (dx, -.05, 3.25), (1.0, .15, .82), sub=4, mat=dm, name="arch", parent=H); ball(.12, (dx + .62, -.28, 1.65), sub=3, mat=clay("#e6b04a", size=.4, rough=.4), name="knob", parent=H); box((2.6, 1.0, .28), (dx, -.45, .10), clay("#d8c39a", size=.8), "step", r=.08, parent=H)
    for k in range(windows):
        wx = -dx * 1.02 if k == 0 else dx; wz = 2.6 if k == 0 else 4.75
        if k and h < 6: continue
        box((1.45, .26, 1.65), (wx, -.04, wz), fr, "frame", r=.07, parent=H); box((1.12, .30, 1.32), (wx, -.04, wz), dk, "pane", r=.04, lumps=0, parent=H); tube([(wx, -.21, wz - .66), (wx, -.21, wz + .66)], .045, mat=fr, name="bar", seg=8, parent=H); tube([(wx - .56, -.21, wz), (wx + .56, -.21, wz)], .045, mat=fr, name="bar", seg=8, parent=H); box((1.7, .5, .16), (wx, -.22, wz - .92), clay(door, size=.6), "sill", r=.05, parent=H)
    box((.85, .85, 1.7), (w * .28 * (-1) ** seed, 3.2, h + 1.6), m, "chimney", r=.12, parent=H, seed=seed); return H

def town():
    with Set("town") as S:
        ground("#dcb176", bumps=.12); walls = ["#ecdfc2", "#e6cf9f", "#f0c9a0", "#e9dcc0", "#e2b48a"]; doors = [TEAL, BLU, RED_, YEL, GRN]
        for i, (x, y, tr, w, h, n) in enumerate(((-13.6, 10.5, 0, 5.6, 5.4, 1), (-7.0, 12.0, 0, 5.4, 7.2, 2), (-.6, 11.0, 0, 5.8, 5.6, 1), (6.0, 12.2, 0, 5.2, 7.4, 2), (12.6, 10.6, 0, 5.6, 5.8, 1), (-15.0, 1.5, 68, 5.6, 6.6, 2), (15.6, .5, -68, 5.6, 6.8, 2), (-3.4, 20.5, 0, 6.0, 9.2, 2), (9.6, 21.0, 0, 6.0, 9.0, 2), (-15.5, 21, 0, 6.5, 8.4, 2))): house(x, y, tr, w, h, walls[i % 5], doors[(i * 2 + 1) % 5], i, windows=n)
        for x, y, h in ((-10.3, 13.5, 8.2), (2.8, 15.5, 9.6), (9.4, 14.2, 8.0), (-17.5, 14, 9), (17.2, 13, 9.5)): cypress((x, y, 0), h, int(x * 3))
        for x, y, r, c in ((-18, 48, 11, "#8fae7a"), (6, 52, 15, "#7fa58a"), (28, 48, 11, "#9ab57c")): o = ball(r, (x, y, -r * .45), (1.7, .6, 1), sub=5, mat=clay(c, size=3.5, prints=.3), name="hill"); dent(o, .5, 5, 3)
        scatter(pebbles(["#c99a62", "#e8d3a8", "#a8764a", "#6fae9f"]), 110, (-14, 14, -13, 9), lambda x, y: abs(x) < 1.6 and abs(y) < 1.2, 4); scatter(grass(["#7d9b4e", "#98ad55"], 6, .7), 60, (-15, 15, -12, 9.5), lambda x, y: (abs(x) < 6 and y > -10) or abs(x) < 2.5, 5)
        st = clay("#d9c6a2", size=.9); w = turned([(1.35, 0), (1.42, .5), (1.38, 1.15), (1.55, 1.45)], st, "well", seg=40, thick=.35, lumps=.05); w.location = (8.4, 5.0, 0)
        for q in (-1, 1): tube([(8.4 + q * 1.35, 5.0, 1.0), (8.4 + q * 1.35, 5.0, 3.7)], .12, mat=clay("#7b5230", size=.7), name="wellpost")
        fuse([obj("wr", [(6.5, 3.9, 3.6), (10.3, 3.9, 3.6), (10.3, 6.1, 3.6), (6.5, 6.1, 3.6), (6.5, 5, 4.8), (10.3, 5, 4.8)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)])], .09, 3, "wellroof", clay("#c4572f", size=1.0), None, .04, .6, 3)
    return S
def skies():
    for name, col, cl in (("noon", "#84dbd4", "#f6efe0"), ("evening", "#a9b4dc", "#ffd3b0")):
        with Set(name):
            s = obj("sky_" + name, [(-140, 62, -20), (140, 62, -20), (140, 62, 110), (-140, 62, 110)], [(0, 1, 2, 3)], plain(col, 1, emit=.35)); s.visible_shadow = False
            for x, z, k in ((-17, 21, 2.8), (13, 26, 3.4), (28, 17, 2.4), (-32, 30, 3.2), (-3, 33, 2.6)): c = cloud((x, 60, z), k, int(x), clay(cl, size=1.2, prints=.4)); c.visible_shadow = False

def bedroom():
    with Set("room") as S:
        wl = clay("#4a6d9c", size=4.5, prints=0, wear=.14); wood = clay("#8a5a33", size=1.2, prints=.4); obj("roomwall", [(-60, 4.2, -4), (30, 4.2, -4), (30, 4.2, 24), (-60, 4.2, 24)], [(0, 1, 2, 3)], wl); ground("#6d4a34", size=34, bumps=.05, y0=-18, y1=6, n=60)
        box((5.4, 8.6, .8), (0, -.9, .75), wood, "bed", r=.14); box((5.0, 8.2, .6), (0, -.9, 1.35), clay("#efe4cc", size=1.0), "mattress", r=.25); hb = fuse([box((5.7, .45, 3.0), (0, 3.4, 1.9), None, "p", r=.2), ball(1, (0, 3.4, 3.3), (2.5, .22, 1.0), sub=4)], .07, 3, "headboard", wood, None, .04, .6, 2)
        S.pillow = fuse([ball(1, (0, 1.75, 2.05), (1.75, .95, .48), sub=4)], .06, 2, "pillow", clay("#f6eedb", size=1.0), None, .06, .5, 2)
        bl = [box((5.2, 5.6, .42), (0, -2.55, 1.85), None, "p", r=.18), ball(1, (0, -2.2, 1.95), (1.28, 2.75, .98), sub=5)]; S.blanket = fuse(bl, .055, 8, "blanket", clay("#d2683a", size=1.2, prints=.6), None, .09, .8, 4)
        for k in range(-2, 3): pass
        box((2.4, 2.0, .25), (4.5, 2.0, 2.25), wood, "nighttop", r=.08); [tube([(4.5 + q * .95, 2.0 + r * .75, 0), (4.5 + q * .95, 2.0 + r * .75, 2.2)], .11, mat=wood, name="leg") for q in (-1, 1) for r in (-1, 1)]
        b = Chest("nightbox", RED_, seed=1); b.root.location = (4.5, 1.75, 2.38); b.root.rotation_euler = (0, 0, -.35); b.root.scale = (1.15,) * 3; S.box = b
        # the window: night, a moon, a few stars
        fr = clay("#efe4cc", size=.9); box((3.7, .35, 4.0), (-4.4, 4.1, 6.6), fr, "nframe", r=.1); obj("night", [(-5.95, 3.88, 4.9), (-2.85, 3.88, 4.9), (-2.85, 3.88, 8.3), (-5.95, 3.88, 8.3)], [(0, 1, 2, 3)], plain("#1f3566", 1, emit=.5)); o = ball(.62, (-3.75, 3.80, 7.35), (1, .16, 1), sub=4, mat=plain("#ffe9a8", .8, emit=1.6), name="moon")
        for x, z, r in ((-5.4, 7.7, .07), (-5.1, 6.2, .06), (-4.6, 7.1, .05), (-3.2, 5.7, .07), (-5.6, 5.5, .05)): ball(r, (x, 3.82, z), (1, .3, 1), sub=2, mat=plain("#fff6d8", .8, emit=2), name="star")
        tube([(-4.4, 3.78, 4.8), (-4.4, 3.78, 8.4)], .07, mat=fr, name="nbar", seg=8); tube([(-6.0, 3.78, 6.6), (-2.8, 3.78, 6.6)], .07, mat=fr, name="nbar", seg=8)
    return S

def inner(name, wall, cloth):
    """inside a box, seen from above"""
    with Set(name) as S:
        m = clay(wall, size=2.6, prints=0, wear=.16); w, d, h, g = 4.9, 4.1, 2.3, .34; c = clay(cloth, size=2.6, prints=0, rough=.8, wear=.16)      # seen from very near, thumb marks look like rough ground
        ground("#dcb176", size=40, bumps=.10, y0=-20, y1=20, n=60); f = fuse([box((w, d, .3), (0, 0, .15), None, "p", r=.05, lumps=0)], .05, 3, "cloth", c, None, .06, .6, 3)
        fuse([box((w + 2 * g, g, h), (0, q * (d + g) / 2, h / 2), None, "p", r=.10, lumps=0) for q in (-1, 1)] + [box((g, d + 2 * g, h), (q * (w + g) / 2, 0, h / 2), None, "p", r=.10, lumps=0) for q in (-1, 1)], .055, 3, "walls", m, None, .03, .5, 5)
        t = clay("#e6b04a", size=.6, prints=.2, rough=.4, shine=.7); tube([(-w / 2 - g, -d / 2 - g - .03, h - .16), (w / 2 + g, -d / 2 - g - .03, h - .16)], .09, mat=t, name="band"); L = empty("ilid", (0, d / 2 + g, h)); L.rotation_euler = (math.radians(-112), 0, 0); box((w + 2 * g + .2, d + 2 * g + .2, .34), (0, -d / 2 - g, .17), m, "ilidtop", r=.12, parent=L); box((w - .1, d - .1, .06), (0, -d / 2 - g, -.02), c, "ilining", r=.02, parent=L)
    return S
def star(r=1.0, r2=.52, depth=.34, n=5):
    V = [(0, -depth, 0), (0, depth, 0)]; F = []
    for k in range(2 * n): a = math.pi * k / n; q = r if k % 2 == 0 else r2; V.append((math.sin(a) * q, 0, math.cos(a) * q))
    for k in range(2 * n): a, b = 2 + k, 2 + (k + 1) % (2 * n); F += [(0, b, a), (1, a, b)]
    return obj("star", V, F)
def boxes_inside():
    inner("in_red", RED_, "#3c2a58"); inner("in_pur", PUR, "#e8c9a0"); inner("in_teal", TEAL, "#f1dcae"); inner("in_org", "#dd7f35", "#51616b")
    with Set("button"):
        H = empty("buttonhold", (0, .42, .66)); H.rotation_euler = (math.radians(24), math.radians(-6), .2); m = clay("#e0483a", size=1.6, prints=0, rough=.40, shine=.7, wear=.12); dk = clay("#5b1613", size=.4, prints=0); b = turned([(1.05, 0), (1.42, .10), (1.48, .30), (1.30, .44), (1.08, .34), (.02, .30)], m, "button", seg=72, thick=.04, lumps=.02, parent=H); ball(1, (0, 0, .16), (1.20, 1.20, .16), sub=4, mat=m, name="bmid", parent=H)
        for x in (-1, 1):
            for y in (-1, 1): ball(1, (x * .30, y * .30, .30), (.155, .155, .06), sub=3, mat=dk, name="hole", parent=H)
        th = clay("#f4e8cf", size=.4, prints=.1); [tube([(q * .30, -.32, .33), (q * .31, 0, .45), (q * .30, .32, .33)], .055, mat=th, name="thread", seg=10, parent=H) for q in (-1, 1)]
    with Set("changing") as S:
        S.hold = empty("changing", (0, .05, 1.25)); S.things = []; M = lambda c: clay(c, size=1.6, prints=0, rough=.44, shine=.6, wear=.12)
        a = fuse([star()], .045, 5, "star", M("#f2bd3b"), S.hold, .02, .4, 1); b = fuse([ball(.60, (-.42, 0, .32), sub=4), ball(.60, (.42, 0, .32), sub=4), obj("v", [(-.98, -.42, .18), (.98, -.42, .18), (0, -.30, -1.05), (-.98, .42, .18), (.98, .42, .18), (0, .30, -1.05)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])], .045, 6, "heart", M("#d8483c"), S.hold, .02, .4, 2)
        c = box((1.35, 1.35, 1.35), (0, 0, 0), M("#3b6fb0"), "cube", r=.16, parent=S.hold); d = tube([(math.cos(q) * (.18 + q * .070), -.02 * q, math.sin(q) * (.18 + q * .070)) for q in np.linspace(0, 4.3 * math.pi, 60)], list(np.linspace(.15, .30, 60)), mat=M("#8dbb4c"), name="snail", parent=S.hold, seg=18, n=2); S.things = [a, b, c, d]

def study():
    """the philosopher's table: the whole town stands on it"""
    with Set("study") as S:
        wood = clay("#8a5a33", size=1.8, prints=.4); [box((3.0, 8.4, .5), (i * 3.05, 1.2, -.26), wood, "plank", r=.08, seed=i) for i in range(-3, 4)]; obj("swall", [(-26, 10.4, -10), (26, 10.4, -10), (26, 10.4, 26), (-26, 10.4, 26)], [(0, 1, 2, 3)], clay("#5b9a92", size=4.5, prints=0, wear=.14)); box((11.5, .4, 6.6), (0, 10.0, 5.4), clay("#2f5a4d", size=4.5, prints=0, rough=.8, wear=.12), "board", r=.1, lumps=.03)
        fr = clay("#b07a45", size=1.0, prints=.4); [box(sz, lo, fr, "bframe", r=.08) for sz, lo in (((12.4, .5, .5), (0, 9.8, 8.8)), ((12.4, .7, .5), (0, 9.7, 2.0)), ((.5, .5, 7.2), (-6.0, 9.8, 5.4)), ((.5, .5, 7.2), (6.0, 9.8, 5.4)))]
        ch = clay("#f3efe2", size=.5, prints=.2, rough=.9); L = lambda P, o=(0, 0): tube([(x + o[0], 9.72, z + o[1]) for x, z in P], .055, mat=ch, name="chalk", seg=8, n=4)
        o = (-2.75, 6.0); L([(-1.2, 0), (1.2, 0), (1.2, 1.4), (-1.2, 1.4), (-1.2, 0)], o); L([(-1.2, 1.4), (-1.35, 2.3), (1.05, 2.3), (1.2, 1.4)], o); o = (2.75, 6.9); L([(math.cos(a) * 1.05, math.sin(a) * .75) for a in np.linspace(0, 2 * math.pi, 20)], o); L([(0, .75), (0, -.75)], o)
        for q in (-1, 1): [L([(q * .95, y), (q * 1.5, y + .25 * (j - 1))], o) for j, y in enumerate((-.35, 0, .35))]; L([(q * .25, .72), (q * .6, 1.35)], o)
        cols = ["#ecdfc2", "#e6cf9f", "#f0c9a0", "#e9dcc0", "#e2b48a"]; doors = [TEAL, BLU, RED_, YEL, GRN]; ground("#d9b27c", size=13, bumps=.03, scale=1.2, y0=-1.2, y1=3.4, n=70).location = (0, 0, .04)
        for i, (x, y, tr, w, h) in enumerate(((-3.6, 1.7, 24, 5.4, 5.6), (-2.0, 2.2, 10, 5.2, 7.2), (2.0, 2.2, -10, 5.4, 7.0), (3.6, 1.6, -24, 5.4, 5.6), (-4.6, .1, 60, 5.2, 6.0), (4.6, .0, -60, 5.2, 6.4))): house(x, y, tr, w, h, cols[i % 5], doors[(i * 2 + 1) % 5], i, s=.235, z=.05, windows=1)
        for x, y in ((-2.9, .9), (2.9, .8), (-1.2, 2.7), (1.25, 2.7)): t = tube([(0, 0, 0), (0, 0, .5), (0, 0, 1.5)], [.10, .30, .04], mat=clay("#4c7d4c", size=.4, prints=.2), name="tinytree", seg=16); t.location = (x, y, .04)
        S.folk = []
        for i, (x, y) in enumerate(((-1.35, .35), (-.55, .75), (.45, .55), (1.30, .30), (-.15, -.05))):
            e = empty(f"tiny{i}", (x, y, .05)); c = clay([TEAL, YEL, BLU, PUR, GRN][i], size=.4, prints=.2); tube([(0, 0, 0), (0, 0, .30), (0, 0, .46)], [.15, .12, .07], mat=c, name="tinybody", parent=e, seg=18); ball(.125, (0, 0, .58), (1, 1, 1.12), sub=3, mat=clay("#cf9268", size=.3, prints=.1), name="tinyhead", parent=e); ball(.13, (0, .02, .62), (1, 1, .95), sub=3, mat=clay(["#2c2320", "#8a8178", "#1f1b1a", "#7a3e22", "#d9d2c4"][i], size=.3), name="tinyhair", parent=e); box((.14, .11, .09), (0, -.17, .27), clay([RED_, PUR, TEAL, YEL, BLU][i], size=.3, prints=.1), "tinybox", r=.015, lumps=0, parent=e); S.folk.append(e)
        S.piece = empty("piece", (0, 0, -40)); box((.62, .50, .40), (0, 0, .20), clay(RED_, size=.4, prints=.2), "pbox", r=.04, lumps=0, parent=S.piece); box((.70, .58, .11), (0, 0, .45), clay(RED_, size=.4, prints=.2), "plid", r=.04, lumps=0, parent=S.piece)
    return S

def label():
    """a box on a small table, a paper tag on its clasp"""
    with Set("label") as S:
        wood = clay("#8a5a33", size=1.0, prints=.4); t = turned([(1.0, 0), (.95, .22), (.32, .45), (.26, 1.6), (.45, 2.05), (1.28, 2.18), (1.32, 2.42)], wood, "table", seg=60, thick=.1, lumps=.03); ball(1, (0, 0, 2.30), (1.27, 1.27, .15), sub=5, mat=wood, name="tabletop")
        b = Chest("tagged", RED_, w=1.75, d=1.35, h=1.02, seed=3); b.root.location = (0, 0, 2.42); S.box = b; S.tag = empty("tag", (0, -.86, 3.40)); pap = clay("#f6ecd4", size=.6, prints=.2, rough=.8); S.card = empty("card", (0, 0, 0), S.tag); box((1.40, .045, .62), (0, 0, -.50), pap, "paper", r=.02, lumps=.012, parent=S.card); ball(.06, (0, -.03, -.27), (1, .5, 1), sub=3, mat=clay("#c9572f", size=.3), name="eyelet", parent=S.card); tube([(0, 0, .02), (.02, -.03, -.13), (0, -.02, -.26)], .022, mat=clay("#c9a56a", size=.3, prints=0), name="cord", parent=S.card, seg=8)
        c = bpy.data.curves.new("word", "FONT"); c.body = "beetle"; c.font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilots", "fonts", "Caprasimo.ttf")); c.size = .385; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .012; c.materials.append(clay("#5a2a1c", size=.3, prints=0)); o = link(bpy.data.objects.new("word", c), S.card); o.location = (0, -.036, -.545); o.rotation_euler = (math.radians(90), 0, 0)
    return S

def stool():
    with Set("stool"): w = clay("#a06a3c", size=.8, prints=.4); box((2.1, 1.7, .22), (1.05, 1.15, 1.0), w, "stooltop", r=.08); [tube([(1.05 + q * .8, 1.15 + r * .6, 0), (1.05 + q * .72, 1.15 + r * .52, .95)], .10, mat=w, name="sleg") for q in (-1, 1) for r in (-1, 1)]

BOXED = dict(at=(0, -1.22, 1.72), size=1.0)
def mk(i): return lambda: holds(folk(i, f"c{i}"), Chest(f"box{i}", COLS[f"c{i}"], seed=i), (0, -1.28, 1.85))
ACTORS = dict(you=lambda: holds(lad("you"), Chest("ybox", RED_, seed=1), (0, -1.28, 1.62)), mind=lambda: openhead("mind"), kid=lambda: lad("kid", .62), mother=mother, witt=wittgenstein, beetle=lambda: Beetle("beetle", size=.80), **{f"c{i}": mk(i) for i in range(5)})
PLACES = dict(town=town, noon=skies, evening=skies, room=bedroom, in_red=boxes_inside, in_pur=boxes_inside, in_teal=boxes_inside, in_org=boxes_inside, button=boxes_inside, changing=boxes_inside, study=study, label=label, stool=stool)

# ---------- what moves by itself ----------
def soft(t, a, d): return ease(min(1, max(0, (t - a) / d)), "soft")
def morph(s, t, D, k):
    """what is inside never stays the same: every thing grows out of the one before"""
    S = SETS["changing"]; step = (D + .10) / 4; S.hold.location = (0, .05, 1.28 + .05 * math.sin(t * 2.6)); S.hold.rotation_euler = (math.radians(-8), 0, .5 * t)
    for i, o in enumerate(S.things): up = soft(t, i * step - .14, .28) if i else 1; dn = soft(t, (i + 1) * step - .14, .28) if i < 3 else 0; q = max(.001, up * (1 - dn)); o.scale = (q,) * 3; o.rotation_euler = (0, 0, -1.1 * (1 - up) + 1.1 * dn)
def place(s, t, D, k):
    """the philosopher puts one more box into his town"""
    S = SETS["study"]; W = s.actors["witt"]; h = W.wrist[1].matrix_world
    bpy.context.view_layer.update(); p = W.wrist[1].matrix_world.translation; t0 = 2.35; down = t < t0; S.piece.location = (p.x - .05, p.y - .10, p.z - .62) if down else (.72, 1.05, .05)
    for i, e in enumerate(S.folk): e.rotation_euler = (0, 0, .30 * math.sin(t * .9 + i * 1.7)); e.location.z = .05 + .035 * max(0, math.sin(t * 2.1 + i * 1.9))
def untie(s, t, D, k):
    """the tag comes off, sails down and lies on the ground"""
    S = SETS["label"]; t0 = s.clock("11:label") - s.at0 - .05; q = max(0, t - t0); f = min(1, q / 1.65); sw = math.sin(t * 2.2) * 5 * math.exp(-t * .4); z = 3.40 - 3.0 * (f * f * (1.8 - .8 * f)); a = math.sin(q * 3.6) * min(1, q * 1.4) * (1 - f ** 3)
    S.tag.location = (.50 * a + .35 * f, -.86 - 1.75 * (1 - (1 - f) ** 4), z + .16 * math.sin(min(1, q / .3) * math.pi)); S.tag.rotation_euler = (math.radians(-78 * ease(f, "soft")), math.radians(sw * (1 - min(1, q * 2)) + 24 * a), math.radians(18 * f))

# ---------- the story ----------
Y = "you"; TOWN = ["town", "noon"]
HOLD = dict(lid=.30, mouth="line")
PEEK = dict(nod=20, ly=-.55, lid=.42, mouth="smile")
SAY = lambda w, back="line", o="talk", hold=.14: [(w, 0, {"mouth": o}), (w + f"+{hold}", 0, {"mouth": back})]
ROW = lambda i, x, y, turn, **k: dict(x=x, y=y, turn=turn, lid=.28, mouth="smile", **k)
def gait(a, b, n, x0, x1, t0=0.0): return (t0, a, dict(gait=n, x=x1), "lin")
SHOTS = [
 # 0 You've got a box. / And nobody but you can ever look inside.
 dict(at="0", act={Y: [dict(nod=26, ly=-.7, lid=.44, mouth="smile", bz=.05), (.55, .9, dict(bz=.42, by=-.25, btilt=6)), (1.35, .45, dict(nod=8, ly=.05, lid=.22, brow=.5)), ("blink", 1.2)]}, cam=((.70, -5.95, 2.75), (.02, -1.30, 1.72), 50, 2.0), to=((.35, -9.6, 4.1), (0, -.3, 3.55)), sets=TOWN),
 dict(at="0:nobody-.1", act={Y: [dict(PEEK, bturn=180, bz=.18, by=-.05, mouth="line", yaw=-6), (.10, .55, dict(open=.60, glow=1.6, brow=.9, lid=.12, mouth="smile")), (1.3, .4, dict(tip=7, lid=.25)), ("blink", 1.35)]}, cam=((-1.6, -9.2, 5.0), (0, -.5, 3.80), 54, 1.4), to=((-1.1, -8.0, 5.1), (0, -.5, 3.95)), light="mid", sets=TOWN),
 # 1 There's a beetle in it. / That's what you call it, anyway.
 dict(at="1", act={"beetle": [dict(y=.62, z=.32, turn=16, k=1.25, nod=-4), (.25, .55, dict(turn=-8, nod=-12, lift=1)), (1.05, .5, dict(turn=4, nod=0, lift=.2))]}, cam=((.3, -5.6, 7.4), (0, .15, .75), 47, 2.0), to=((.15, -4.9, 6.4), (0, .10, .85)), light="macro", sets=["in_red"]),
 dict(at="1:That's", act={Y: [dict(nod=6, bz=.30, by=.0, open=.5, bturn=180, glow=.7, lid=.28, mouth="line"), (.05, .55, dict(open=0, glow=0)), (.10, .4, dict(ly=.05, brow=.6, mouth="smile")), ("1:anyway-.15", .4, dict(tip=9, brow=1.0, browr=.3, lx=.35)), ("blink", .95), *SAY("1:anyway", "smile")]}, cam=((.7, -8.4, 4.4), (0, -.3, 3.85), 50, 1.5), to=((.5, -7.9, 4.4), (0, -.3, 3.9)), sets=TOWN),
 # 2 Everyone in town has a box of their own. / And everyone calls the thing inside... a beetle.
 dict(at="2", act={Y: [dict(x=0, y=-3.6, turn=4, bz=.1, lid=.25, mouth="smile", yaw=-14), (.8, .9, dict(yaw=16))], "c0": [ROW(0, -4.1, -1.2, 14, yaw=10), (1.0, .8, dict(yaw=-12)), ("blink", .8)], "c1": [ROW(1, -2.3, 2.2, 8), (.6, .8, dict(yaw=14))], "c2": [ROW(2, 2.6, 1.6, -10), (.7, .8, dict(yaw=-14)), ("blink", 1.5)], "c3": [ROW(3, 4.3, -1.6, -16), (.9, .8, dict(yaw=12))], "c4": [ROW(4, .3, 4.6, 0)]}, cam=((-2.2, -22.5, 9.6), (0, 1.0, 3.5), 44, 3.0), to=((.5, -18.2, 6.6), (0, .6, 3.6)), sets=TOWN),
 dict(at="2:And", act={"c0": [dict(x=-2.5, y=0, turn=8, nod=22, ly=-.6, lid=.42, open=.5, bturn=180, glow=.8, bz=.4, mouth="smile"), (.5, .7, dict(nod=14, brow=.6))], "c2": [dict(x=0, y=.2, turn=0, nod=20, ly=-.6, lid=.42, open=.5, bturn=180, glow=.8, bz=.4, mouth="smile"), (.8, .7, dict(nod=26, tip=6)), ("blink", 1.3)], "c3": [dict(x=2.5, y=0, turn=-8, nod=22, ly=-.6, lid=.42, open=.5, bturn=180, glow=.8, bz=.4, mouth="smile"), (1.1, .7, dict(nod=14, brow=.7))]}, cam=((-1.7, -11.2, 5.4), (-1.3, 0, 4.1), 46, 1.6), to=((1.7, -11.2, 5.4), (1.3, 0, 4.1)), light="mid", sets=TOWN),
 dict(at="2:a#1", act={"c4": [dict(nod=0, lid=.22, brow=.5, mouth="smile", bz=.25), (.12, .4, dict(bz=.75, by=-.2, nod=-6, brow=1.0)), ("2:beetle-.02", 0, dict(mouth="talk")), ("2:beetle+.16", 0, dict(mouth="grin")), ("blink", .95)]}, cam=((-.7, -7.6, 4.9), (0, 0, 4.55), 55, 1.3), to=((-.5, -7.0, 4.9), (0, 0, 4.6)), sets=TOWN),
 # 3 "How's your beetle?" "Fine. Yours?" "Fine."
 dict(at="3", act={"c3": [dict(x=2.15, y=-.2, turn=-58, yaw=-14, lid=.25, mouth="line", bz=.05, brow=.3), *SAY("3:How's", "line"), *SAY("3:your", "line"), ("3:beetle-.02", 0, dict(mouth="talk")), ("3:beetle+.22", 0, dict(mouth="smile")), ("3:your-.1", .4, dict(tip=8, brow=.8))], Y: [dict(x=-2.15, y=-.2, turn=58, yaw=12, lid=.28, mouth="line", bz=.05), ("3:beetle", .4, dict(brow=.7, tip=-5)), ("blink", .5)]}, cam=((.4, -16.4, 5.0), (0, 0, 3.7), 47, 2.0), to=((.2, -15.0, 4.8), (0, 0, 3.8)), sets=TOWN),
 dict(at="3:Fine-.05", act={Y: [dict(x=-1.75, y=-.2, turn=36, yaw=16, lid=.26, mouth="smile", bz=.05, lx=.2), ("3:Fine-.02", 0, dict(mouth="talk")), ("3:Fine+.24", 0, dict(mouth="smile")), ("3:Fine", .3, dict(nod=9)), ("3:Fine+.4", .35, dict(nod=0)), ("3:Yours-.05", .3, dict(brow=1.0, tip=8)), ("3:Yours-.02", 0, dict(mouth="talk")), ("3:Yours+.24", 0, dict(mouth="line")), ("blink", 1.0)]}, cam=((1.3, -8.0, 4.5), (-1.55, -.3, 4.2), 52, 1.3), to=((1.0, -7.5, 4.5), (-1.55, -.3, 4.25)), sets=TOWN),
 dict(at="3:Fine#1-.10", act={"c3": [dict(x=1.75, y=-.2, turn=-36, yaw=-16, lid=.26, mouth="line", bz=.05, lx=-.2), ("3:Fine#1-.02", 0, dict(mouth="talk")), ("3:Fine#1+.24", 0, dict(mouth="smile")), ("3:Fine#1", .3, dict(nod=9)), ("3:Fine#1+.42", .32, dict(nod=0, lx=.5, lid=.44))]}, cam=((-1.3, -8.0, 4.8), (1.55, -.3, 4.45), 52, 1.3), to=((-1.0, -7.5, 4.8), (1.55, -.3, 4.5)), sets=TOWN),
 # 4 Then one night, you can't sleep. / Because you've never seen anybody else's.
 dict(at="4", act={Y: [dict(held=0, y=-3.75, z=1.95, pitch=-77, nod=24, lid=.10, low=.05, mouth="line", ly=.15, hlk="grip", hlx=-.62, hly=-1.12, hlz=2.75, hrk="grip", hrx=.62, hry=-1.12, hrz=2.75, flp=-20, frp=-20), (1.0, .6, dict(lx=.45)), (1.9, .6, dict(lx=-.35)), ("blink", .55, 2.3)]}, cam=((-.9, -12.8, 10.2), (.5, .4, 2.7), 44, 2.2), to=((-.5, -11.2, 9.2), (.5, .5, 2.8)), light="night", sets=["room"]),
 dict(at="4:Because", act={Y: [dict(held=0, y=-3.75, z=1.95, pitch=-77, nod=24, yaw=0, lid=.12, low=.05, mouth="line", ly=.1, hlk="grip", hlx=-.62, hly=-1.12, hlz=2.75, hrk="grip", hrx=.62, hry=-1.12, hrz=2.75, flp=-20, frp=-20), (.15, .7, dict(yaw=66, lx=.45, tip=-4)), (1.35, .4, dict(brow=.8, lid=.05)), ("blink", 1.15)]}, cam=((9.0, -2.8, 5.2), (2.0, 1.15, 2.7), 33, 1.7, 8.6), to=((8.5, -2.2, 4.9), (2.0, 1.15, 2.75)), light="night", sets=["room"]),
 # 5 Maybe hers is a button. / Maybe his keeps changing. / Maybe one of the boxes is empty.
 dict(at="5", cam=((.4, -5.8, 7.6), (0, .15, .75), 47, 2.0), to=((.15, -5.0, 6.6), (0, .1, .75)), light="macro", sets=["in_pur", "button"]),
 dict(at="5:Maybe#1", cam=((-.4, -6.2, 7.4), (0, .15, .95), 47, 2.0), to=((-.2, -5.6, 6.7), (0, .1, .95)), light="macro", fx=morph, sets=["in_teal", "changing"]),
 dict(at="5:Maybe#2", cam=((.3, -5.9, 7.8), (0, .15, .6), 47, 2.2), to=((0, -3.5, 5.4), (0, .15, .4)), light="macro", sets=["in_org"]),
 # 6 And nobody would ever find out. / They'd all just go on saying... beetle.
 dict(at="6", act={Y: [dict(y=-1.6, bz=.35, by=.18, lid=.08, brow=.5, mouth="line", yaw=-34, lx=-.5), (.75, .55, dict(yaw=34, lx=.5)), (1.6, .3, dict(sq=.03)), ("blink", .85)], "c0": [ROW(0, -3.4, .6, 10, yaw=8), (.8, .8, dict(yaw=22))], "c3": [ROW(3, 3.4, .5, -10, yaw=-8), (.6, .8, dict(yaw=-22))], "c1": [ROW(1, -1.9, 3.4, 4)], "c2": [ROW(2, 2.0, 3.6, -4)]}, cam=((0, -14.2, 5.4), (0, 0, 3.8), 46, 1.8), to=((0, -12.6, 5.0), (0, 0, 3.9)), sets=TOWN),
 dict(at="6:They'd", act={f"c{j}": [dict(x=(-2.0, 0, 2.0)[n], y=(0, .75, 0)[n], turn=(9, 0, -9)[n], lid=.24, mouth="smile", bz=.1, brow=.3), (.3 + .25 * n, .7, dict(tip=(5, -5, 5)[n])), ("6:beetle-.42", .42, dict(bz=.45, brow=.9, tip=0)), ("6:beetle-.02", 0, dict(mouth="talk")), ("6:beetle+.24", 0, dict(mouth="grin")), ("blink", .6 + .35 * n)] for n, j in enumerate((1, 4, 2))}, cam=((0, -16.0, 5.3), (0, 0, 3.95), 46, 1.8), to=((0, -13.9, 5.1), (0, 0, 4.1)), sets=TOWN),
 # 7 A philosopher called Wittgenstein made up this town. / Because the box is your head. / And the beetle is your pain.
 dict(at="7", act={"witt": [dict(y=6.3, z=-1.75, bow=14, nod=20, ly=-.55, lid=.40, mouth="line", angry=-.25, hlk="rest", hlx=-1.9, hly=-1.9, hlz=2.05, hrk="grip", hrx=1.2, hry=-2.0, hrz=4.1), (1.35, .95, dict(hrx=.80, hry=-2.15, hrz=2.62)), (2.45, .45, dict(hrz=3.35, hrx=1.3, hrk="open")), (2.35, .5, dict(mouth="smile", brow=.6)), (3.0, .5, dict(nod=8, ly=.1, lid=.25)), ("blink", 1.9)]}, cam=((-.25, -3.3, .95), (0, 1.6, .62), 46, 2.2), to=((.25, -7.0, 4.3), (0, 3.6, 2.65)), light="study", pull=(.75, 1.75, 3.75, 11.2, .40, 2.4), fx=place, sets=["study"]),
 dict(at="7:Because", act={"mind": [dict(nod=2, lid=.22, mouth="line", ly=.1), (.28, .75, dict(lidup=.92, brow=.9, ly=.8, lid=.08, mouth="oh")), (1.2, .4, dict(tip=4))]}, cam=((.7, -8.6, 5.3), (0, 0, 4.7), 48, 1.5), to=((.5, -8.0, 5.7), (0, 0, 4.85)), sets=TOWN),
 dict(at="7:And", act={"mind": [dict(nod=16, lid=.40, mouth="line", lidup=.95, brow=0, ly=0), ("7:pain-.28", .36, dict(pulse=1.0, lid=.86, low=.5, angry=.6, mouth="ouch", sq=.03)), ("7:pain+.25", .4, dict(pulse=.45, lid=.72)), ("7:pain+.66", .4, dict(pulse=1.0, lid=.88))]}, cam=((.35, -5.6, 9.0), (0, -.25, 4.95), 50, 1.6), to=((.2, -5.0, 8.5), (0, -.25, 5.0)), light="mid", sets=TOWN),
 # 8 You say "it hurts". / And nobody can open you up and check.
 dict(at="8", act={"mind": [dict(nod=6, lid=.45, low=.3, mouth="sad", angry=.6, hlk="rest", hrk="rest", hrx=.91, hry=-.83, hrz=4.34, cheek=1), ("8:it-.02", 0, dict(mouth="talk")), ("8:it+.12", 0, dict(mouth="sad")), ("8:hurts-.02", 0, dict(mouth="ouch")), ("8:hurts+.30", 0, dict(mouth="sad")), ("8:hurts-.1", .35, dict(tip=7, lid=.62)), ("blink", .35)]}, cam=((-.8, -8.0, 4.6), (0, 0, 4.2), 52, 1.4), to=((-.6, -7.5, 4.6), (0, 0, 4.25)), sets=TOWN),
 dict(at="8:And", act={"mind": [dict(nod=0, lid=.30, mouth="sad", ly=.6, angry=.3, hlk="rest", hrk="rest"), ("8:open-.25", .45, dict(neck=.30, sq=-.03, lid=.05, brow=1.0, mouth="oh")), ("8:up+.05", .28, dict(neck=0, sq=.03)), ("8:up+.35", .3, dict(sq=0, mouth="line", lid=.4, brow=.2, ly=.2)), ("blink", 2.3)], "c1": [dict(held=0, x=1.05, y=1.15, z=1.12, turn=10, nod=22, ly=-.5, lid=.35, mouth="line", hlk="grip", hlx=-1.72, hly=-1.0, hlz=4.15, hrk="grip", hrx=-.42, hry=-1.05, hrz=4.10, angry=-.3), ("8:open-.25", .45, dict(hlz=4.45, hrz=4.40, angry=-.8, lid=.6, mouth="ouch", lean=3)), ("8:up+.05", .28, dict(hlz=4.12, hrz=4.08, lean=0)), ("8:check-.1", .4, dict(hlk="open", hrk="open", hlx=-1.9, hly=-.7, hlz=4.35, hrx=.9, hrz=4.1, brow=1.0, angry=0, lid=.2, mouth="line", tip=8))]}, cam=((-1.0, -13.0, 6.0), (.35, .2, 4.75), 48, 1.8), to=((-.8, -12.0, 6.0), (.35, .2, 4.85)), sets=[*TOWN, "stool"]),
 # 9 So how did you ever learn the word?
 dict(at="9", act={"mind": [dict(nod=2, lid=.25, mouth="line", lx=0, ly=.1), (.35, .5, dict(lx=-.45, ly=.7, tip=-8, brow=.8, browr=.3)), (1.7, .5, dict(lx=.1, ly=.8, tip=-3)), ("blink", 1.25)]}, cam=((.6, -7.6, 4.6), (0, 0, 4.45), 52, 1.2), to=((.35, -6.2, 4.6), (0, 0, 4.55)), light="mid", sets=TOWN),
 # 10 You fell. / You cried. / And somebody came running, / and gave you a word to use instead.
 dict(at="10", act={"kid": [dict(x=-5.3, y=-2.0, turn=82, gait=0, stride=.95, lift=.7, pump=.9, mouth="grin", lid=.15, hlk="rest", hrk="rest", yaw=-10), (0, .62, dict(x=-3.1, gait=1.45), "lin"), (.44, .30, dict(pitch=84, z=.30, x=-2.75, stride=.2, lift=.1, mouth="oh", lid=.02, brow=1.0, hlx=-.7, hly=-1.5, hlz=3.6, hrx=.7, hry=-1.5, hrz=3.6), "soft"), (.76, .20, dict(sq=.05, mouth="ouch", lid=.95)), (.95, .2, dict(sq=0))]}, cam=((-1.4, -13.6, 2.9), (-1.7, -2.0, 1.9), 45, 2.0), to=((-1.0, -12.8, 2.6), (-1.0, -2.0, 1.6)), ease="lin", sets=TOWN),
 dict(at="10:You#1", act={"kid": [dict(x=.2, y=-2.4, turn=-8, z=-.55, fly=-1.15, fry=-1.15, flz=.52, frz=.52, flp=-60, frp=-60, nod=-8, lid=.9, low=.6, angry=.9, tears=1, mouth="cry", hlk="rest", hlx=-.55, hly=-1.15, hlz=1.5, hrk="rest", hrx=.55, hry=-1.15, hrz=1.5), *[(.05 + .34 * j, .34, dict(nod=-14 if j % 2 else -4, sq=.03 if j % 2 else -.01), "soft") for j in range(5)]]}, cam=((-.5, -8.6, 2.7), (.15, -2.4, 2.05), 52, 1.4), to=((-.3, -8.0, 2.6), (.15, -2.4, 2.1)), sets=TOWN),
 dict(at="10:And", act={"mother": [dict(x=4.2, y=9.6, turn=-22, gait=0, stride=.46, lift=.20, pump=.2, mouth="oh", lid=.05, brow=1.0, angry=.5, hlk="open", hlx=-1.5, hly=-1.0, hlz=3.2, hrk="open", hrx=1.5, hry=-1.0, hrz=3.2, bow=8), (0, 1.75, dict(y=-.6, x=.75, gait=3.6), "lin")], "kid": [dict(x=-1.5, y=-3.2, turn=140, z=-.55, fly=-1.15, fry=-1.15, flz=.52, frz=.52, flp=-60, frp=-60, nod=-6, tears=1, angry=.8, hlk="rest", hlx=-.55, hly=-1.15, hlz=1.5, hrk="rest", hrx=.55, hry=-1.15, hrz=1.5), (.5, .5, dict(yaw=-14))]}, cam=((.6, -11.4, 3.2), (.7, 1.0, 3.0), 42, 2.0), to=((.3, -10.8, 3.0), (.1, .5, 2.8)), sets=TOWN),
 dict(at="10:and#1", act={"mother": [dict(x=1.55, y=-1.7, z=-1.95, turn=-42, bow=12, nod=10, lid=.40, mouth="line", brow=.4, angry=.4, yaw=-14, hlk="rest", hlx=-1.36, hly=-.71, hlz=4.14, hrk="open", hrx=.55, hry=-1.75, hrz=2.9), ("10:word-.02", 0, dict(mouth="talk")), ("10:word+.26", 0, dict(mouth="smile")), ("10:gave", .5, dict(tip=6)), ("blink", 1.2)], "kid": [dict(x=-1.15, y=-2.3, turn=34, z=-.55, fly=-1.15, fry=-1.15, flz=.52, frz=.52, flp=-60, frp=-60, nod=-8, yaw=12, lid=.50, low=.4, angry=.8, tears=.9, mouth="sad", ly=.4, hlk="rest", hlx=-.55, hly=-1.15, hlz=1.5, hrk="rest", hrx=.55, hry=-1.15, hrz=1.5), (.5, .5, dict(nod=-12, lid=.28, ly=.5)), (1.2, .8, dict(tears=0)), ("10:use-.02", 0, dict(mouth="ouch")), ("10:use+.30", 0, dict(mouth="sad")), ("10:instead+.1", .4, dict(mouth="smile", angry=.2, tip=6)), ("blink", 1.0)]}, cam=((-.4, -11.8, 3.1), (-.05, -2.0, 2.25), 47, 1.5), to=((-.2, -10.8, 3.0), (-.05, -2.0, 2.35)), sets=TOWN),
 # 11 So it was never a label for the thing in the box.
 dict(at="11", cam=((-.6, -8.0, 3.7), (0, -.4, 2.85), 50, 1.6), to=((.4, -10.6, 3.4), (.1, -.6, 1.75)), fx=untie, sets=[*TOWN, "label"]),
 # 12 Nobody can look in there. / But say the word... / and somebody can still come running.
 dict(at="12", act={Y: [dict(x=-.9, y=-1.0, turn=14, nod=20, ly=-.5, lid=.52, low=.2, mouth="sad", angry=.7, bz=-.1), (.7, .7, dict(nod=25)), ("blink", 1.2)]}, cam=((-3.2, -17.5, 5.6), (-.2, 0, 3.5), 45, 2.4), to=((-2.6, -15.6, 5.2), (-.3, 0, 3.6)), light="dusk", sets=["town", "evening"]),
 dict(at="12:But", act={Y: [dict(x=-.9, y=-1.0, turn=14, nod=16, ly=-.4, lid=.50, low=.2, mouth="sad", angry=.7, bz=-.1), ("12:say-.1", .5, dict(nod=0, ly=.15, lid=.35)), ("12:word-.02", 0, dict(mouth="ouch")), ("12:word+.34", 0, dict(mouth="sad")), ("blink", .45)]}, cam=((1.0, -8.4, 4.5), (-.75, -1.0, 4.2), 53, 1.3), to=((.8, -7.8, 4.5), (-.75, -1.0, 4.25)), light="dusk", sets=["town", "evening"]),
 dict(at="12:and", act={Y: [dict(x=-.9, y=-1.0, turn=14, nod=4, ly=.1, lid=.38, mouth="sad", angry=.6, bz=-.1), (.55, .5, dict(yaw=44, lx=.5, brow=.8, lid=.12, angry=.2, mouth="oh")), (2.0, .5, dict(mouth="smile", lid=.34, yaw=30, lx=.6, angry=0)), (3.1, .7, dict(yaw=18, nod=10, tip=9)), ("blink", 1.5, 2.9)], "c3": [dict(x=11.4, y=.6, turn=-80, gait=0, stride=.46, lift=.20, held=1, free="l", bx=.22, bz=.1, hlk="open", hlx=-1.25, hly=-1.0, hlz=3.1, mouth="oh", brow=.9, lid=.08, angry=.4), (0, 1.62, dict(x=2.5, y=-.75, gait=3.7), "lin"), (1.50, .55, dict(stride=0, lift=0, turn=-34)), (1.62, .5, dict(hlx=-2.77, hly=-.72, hlz=3.35)), (1.75, .5, dict(yaw=-20, lx=-.6, mouth="smile", lid=.36, tip=-6, angry=0)), (3.1, .7, dict(yaw=-14, nod=8, tip=-8)), ("blink", 2.4)]}, cam=((-1.6, -15.0, 5.0), (.4, 0, 3.7), 45, 2.2), to=((0, -19.5, 6.6), (.2, 0, 4.4)), light="dusk", sets=["town", "evening"]),
]
