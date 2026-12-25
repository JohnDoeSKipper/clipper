"""The meadow, the cages, the map table, the carriage and the farm."""
from nap_cast import *
SKY = "#ffc95c"

def tree(loc, s=1.0, col="#5f9a45", seed=0, autumn=False):
    rnd = random.Random(seed); P = [ball(rnd.uniform(.85, 1.25), (rnd.uniform(-1, 1), rnd.uniform(-.6, .6), 3.6 + rnd.uniform(-.6, 1.3)), sub=3) for _ in range(9)]; o = fuse(P, .11, 3, "tree", clay(col, size=1.6, prints=.4), None, .12, .5, seed); o.location = loc; o.scale = (s, s * .85, s); t = tube([(0, 0, -.2), (.08, 0, 1.4), (0, 0, 3.0)], [.36, .26, .22], mat=clay("#7b5230", size=.8), name="trunk"); t.location = loc; t.scale = (s,) * 3; return o

def poppy(col, seed=0):
    st = tube([(0, 0, 0), (.04, 0, .5), (0, .02, .95)], [.035, .03, .03], seg=8, n=3, mat=clay("#6d9a3e", size=.4, prints=0)); P = [st]
    for k in range(5): a = k * 1.257; P.append(ball(.17, (math.cos(a) * .13, math.sin(a) * .13, 1.02), (1, 1, .45), (0, 0, 0), sub=2, mat=clay(col, size=.4, prints=.1)))
    P.append(ball(.09, (0, 0, 1.10), sub=2, mat=clay("#3a2a20" if col == RED else "#f0b429", size=.3, prints=0))); me = bundle(P, "poppy"); return link(bpy.data.objects.new("poppy", me))

def meadow():
    with Set("meadow") as S:
        ground("#8fb63f", size=130, bumps=.16, scale=4, y0=-50, y1=80, n=170)
        for x, y, r, c in ((-26, 62, 15, "#86b04c"), (8, 70, 19, "#74a350"), (38, 60, 14, "#9dbb55"), (-6, 52, 9, "#a5c05a")): o = ball(r, (x, y, -r * .52), (1.9, .6, 1), sub=5, mat=clay(c, size=4, prints=.3), name="hill"); dent(o, .6, 6, 3)
        s = obj("sky", [(-140, 78, -20), (140, 78, -20), (140, 78, 120), (-140, 78, 120)], [(0, 1, 2, 3)], plain(SKY, 1, emit=1.0)); s.visible_shadow = False; s.visible_diffuse = False
        for x, z, k in ((-20, 26, 3.6), (14, 33, 4.4), (34, 21, 3.0), (-44, 38, 4.0), (-2, 48, 3.4)): c = cloud((x, 74, z), k, int(x) + 50, clay("#fff4dc", size=1.6, prints=.4)); c.visible_shadow = False
        for i, (x, y, k) in enumerate(((-17, 34, 1.9), (-12.5, 39, 1.5), (15, 33, 2.1), (20, 38, 1.7), (11, 44, 1.4), (-25, 44, 2.2), (28, 30, 1.8), (-31, 32, 1.6))): tree((x, y, 0), k, ("#5f9a45", "#4c8a4a", "#7aa83f")[i % 3], i)
        w = clay("#b98552", size=.8, prints=.4)
        for i in range(-11, 12): tube([(i * 3.2, 27, -.2), (i * 3.2 + .05, 27, 1.9)], [.17, .14], mat=w, name="post", seg=10)
        for z in (.75, 1.45): tube([(x * 3.2, 26.8, z + .10 * math.sin(x * 1.7)) for x in range(-11, 12)], .10, mat=w, name="rail", seg=8, n=3)
        scatter(grass(["#7ba436", "#9cc04a", "#6b9434"], 7, .85, 1, .07), 520, (-30, 30, -30, 26), None, 5, (.55, 1.25)); scatter([poppy(RED), poppy("#fbf3e2", 1), poppy("#f0b429", 2)], 190, (-26, 26, -26, 26), lambda x, y: abs(x) < 1.3 and y < 1, 6, (.6, 1.1)); scatter(pebbles(["#d9c79a", "#b7a27a"]), 60, (-20, 20, -24, 20), None, 8)
    return S

def horde(n=130):
    with Set("horde") as S: S.h = Herd(n, "horde", 4)
def few():
    with Set("few") as S: S.h = Herd(26, "few", 11)

def cages():
    """crates full of rabbits"""
    with Set("cages") as S:
        w = clay("#c48a50", size=1.0, prints=.4); d = clay("#8a5a33", size=.8, prints=.3); dark = plain("#2a1a14", 1); S.doors = []; S.rooms = []; W, H, D = 2.7, 2.15, 2.4
        for r in range(4):
            for c in range(-2, 3):
                x, z = c * (W + .12) + (.12 if r % 2 else -.08), r * (H + .10); y = 3.0
                for sz, lo in (((W, D, .16), (x, y, z + .08)), ((W, D, .16), (x, y, z + H - .08)), ((.16, D, H), (x - W / 2 + .08, y, z + H / 2)), ((.16, D, H), (x + W / 2 - .08, y, z + H / 2))): box(sz, lo, w, "crate", r=.05, seed=r * 7 + c)
                obj("back", [(x - W / 2, y + D / 2 - .1, z), (x + W / 2, y + D / 2 - .1, z), (x + W / 2, y + D / 2 - .1, z + H), (x - W / 2, y + D / 2 - .1, z + H)], [(0, 1, 2, 3)], dark); e = empty("door", (x, y - D / 2 - .06, z)); S.doors.append(e); S.rooms.append((x, y - .25, z + .17))
                for k in range(6): bx = -W / 2 + .30 + k * (W - .6) / 5; tube([(bx, 0, .12), (bx + .02, 0, H - .12)], .070, mat=d, name="bar", parent=e, seg=8, n=3)
                for q in (.16, H - .16): tube([(-W / 2 + .1, 0, q), (W / 2 - .1, 0, q)], .10, mat=d, name="barx", parent=e, seg=8, n=3)
        S.h = Herd(20, "caged", 21, size=.40)
    return S

def bear(parent=None):
    H = empty("bear", (0, 0, 0), parent); f = clay("#7d5032", size=.8, prints=.5); lt = clay("#c79a6b", size=.6)
    fuse([ball(1, (0, 0, .95), (.82, .70, .95), sub=4), ball(.62, (0, -.08, 2.05), (1.08, .95, .95), sub=4), ball(.22, (-.48, 0, 2.55), sub=3), ball(.22, (.48, 0, 2.55), sub=3), tube([(-.70, -.1, 1.45), (-.98, -.40, 1.05), (-.72, -.72, .92)], [.26, .24, .22]), tube([(.70, -.1, 1.45), (.98, -.40, 1.05), (.72, -.72, .92)], [.26, .24, .22]), ball(.34, (-.45, -.32, .22), (1, 1.4, .8), sub=3), ball(.34, (.45, -.32, .22), (1, 1.4, .8), sub=3)], .035, 3, "bearbody", f, H, .03, .3, 5)
    ball(1, (0, -.62, 1.92), (.30, .24, .24), sub=3, mat=lt, parent=H, name="snout"); ball(.10, (0, -.86, 2.02), (1.2, .8, .8), sub=3, mat=plain("#120d0c", .3), parent=H, name="bnose"); wh = clay("#f3ead6", prints=.2, rough=.36, size=.5, wear=.2, shine=.5)
    for q in (-1, 1): ball(.15, (q * .24, -.56, 2.28), sub=3, mat=wh, parent=H, name="beye"); ball(.07, (q * .23, -.69, 2.28), (1, .5, 1), sub=3, mat=plain("#0b0909", .3), parent=H, name="bpup")
    g = gold(); tube([(math.sin(a) * .36, math.cos(a) * .36, 2.66) for a in np.linspace(0, 2 * math.pi, 20)], .075, mat=g, parent=H, name="bcrown", cap=False, seg=8, n=3)
    for k in range(6): a = k * math.pi / 3; tube([(math.sin(a) * .36, math.cos(a) * .36, 2.68), (math.sin(a) * .42, math.cos(a) * .42, 3.02)], [.09, .03], mat=g, parent=H, name="bspike", seg=8, n=3); ball(.055, (math.sin(a) * .42, math.cos(a) * .42, 3.06), sub=2, mat=clay(RED, size=.3), parent=H, name="bjewel")
    return H

class Peg:   # something that can wear a hat
    def __init__(s, name, loc=(0, 0, 0), k=1.0, parent=None): s.name = name; s.seed = 5; s.skull = empty(name, loc, parent); s.skull.scale = (k,) * 3

def table():
    """the emperor's map table"""
    with Set("table") as S:
        w = clay("#7d4f2f", size=1.6, prints=.3)
        for i in range(-5, 6): box((1.95, 24, .5), (i * 2.0, 2, -.48), w, "plank", r=.06, seed=i)
        m = box((12.2, 15.0, .16), (0, 1.0, -.10), clay("#f0dcae", size=1.6, prints=.6), "paper", r=.06, lumps=.05); gr = clay("#8fb64a", size=.9); hl = clay("#6f9a3c", size=.8); bl = clay("#3f8fc0", size=.8)
        for i, P in enumerate(([(-4.2, 5.2, 1.5), (-2.6, 6.0, 1.4), (-4.6, 3.6, 1.0)], [(4.0, -3.4, 1.5), (4.6, -2.0, 1.1), (2.6, -4.2, 1.1)], [(4.4, 5.6, 1.2), (3.2, 6.2, .9)], [(-4.5, -3.8, 1.3), (-3.3, -4.6, 1.0)])): fuse([ball(r, (x, y, .02), (1, .92, .13), sub=4) for x, y, r in P], .07, 3, "land", gr, None, .04, .4, i)
        tube([(-6.0, 1.6, .02), (-3.6, 2.3, .02), (-1.2, 1.2, .02), (1.2, 2.4, .02), (3.4, 1.5, .02), (6.0, 2.6, .02)], [.20, .26, .22, .28, .24, .30], flat=.35, mat=bl, name="river")
        for x, y, k in ((-4.6, 5.4, .5), (-3.2, 6.2, .42), (4.3, -3.0, .5), (3.2, -4.0, .42), (4.6, 5.9, .42), (-4.4, -4.2, .45)): o = ball(1, (x, y, .30), (k, k, k * 1.35), sub=3, mat=hl, name="tinytree"); dent(o, .08, .4, int(x * 3))
        S.bear = bear(); S.bear.scale = (1.15,) * 3; S.peg = Peg("hatpiece", (0, 0, .55), .85); bicorne(S.peg, clay("#211f26", size=1.0, prints=.8, rough=.62, shine=.3), name="tabletop"); tube([(0, 0, -.55), (0, 0, .75)], [.62, .50], mat=clay("#c48a50", size=.7), parent=S.peg.skull, name="stand"); red = clay("#d8372c", size=.8, prints=.6)
        S.arrow = {q: (obj(f"arrow{q}", [(0, 0, -9), (.1, 0, -9), (0, .1, -9)], [(0, 1, 2)], red), obj(f"tip{q}", [(0, -1.25, .0), (-.95, .25, .0), (.95, .25, .0), (0, -1.25, .30), (-.95, .25, .30), (.95, .25, .30)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], red, smooth=False)) for q in (-1, 1)}
        S.hand = empty("flick"); h = hand("point", clay("#e0a77f", sss=.1), "flickh", 1, 2.0); h.parent = S.hand; tube([(0, 0, 0), (0, .1, 1.0)], [.40, .44], mat=clay("#e0a77f", sss=.1), name="flickarm", parent=S.hand); tube([(0, .05, .55), (0, .12, 1.7)], [.66, .74], mat=clay(RED, size=.9), name="flickcuff", parent=S.hand); tube([(0, .10, 1.5), (0, .3, 6.5)], [.66, .95], mat=clay(BLUE, size=.9), name="flicksleeve", parent=S.hand)
    return S
def arrow_path(q, n=40): return catmull([(q * 1.5, 6.4, .14), (q * 2.9, 4.6, .14), (q * 3.15, 2.2, .14), (q * 2.75, .4, .14), (q * 1.95, -.35, .14)], 12)
def draw_arrow(S, q, p):
    C = arrow_path(q); n = max(2, int(len(C) * p)); a, tip = S.arrow[q]; P = C[:n]; w = .42; t = tube(P if n < 3 else [P[int(i)] for i in np.linspace(0, n - 1, max(3, n // 5))], w, flat=.34, seg=14, n=5, mat=a.data.materials[0], name="tmp"); old = a.data; a.data = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(old); d = (P[-1] - P[-2]).normalized(); tip.location = P[-1] + Vector((0, 0, -.12)); tip.rotation_euler = (0, 0, math.atan2(d.x, -d.y)); 
    for o in (a, tip): o.location.z = (0 if o is a else P[-1].z - .12) if p > .02 else -40

def wheel(r, loc, mat, rim, parent, n=8):
    e = empty("wheel", loc, parent); tube([(math.sin(a) * r, 0, math.cos(a) * r) for a in np.linspace(0, 2 * math.pi, 40)], .17, seg=12, n=2, mat=rim, name="rim", parent=e, cap=False); ball(.32, (0, -.05, 0), (1, .8, 1), sub=3, mat=gold(), name="hub", parent=e)
    for k in range(n): a = 2 * math.pi * k / n; tube([(0, 0, 0), (math.sin(a) * r, 0, math.cos(a) * r)], [.12, .09], seg=10, n=3, mat=mat, name="spoke", parent=e)
    return e

def carriage():
    """the emperor's carriage, its door towards us"""
    with Set("carriage") as S:
        S.hold = H = empty("carriage"); red = clay("#b92f2a", size=1.4, prints=.6); cream = clay("#f4e6c6", size=.9); g = gold(); dk = clay("#5a1f22", size=1.2, prints=.4); blk = clay("#2a2326", size=1.0, prints=.4, shine=.5)
        for sz, lo, m in (((2.0, 3.0, 3.5), (-2.1, 0, 3.65), red), ((2.0, 3.0, 3.5), (2.1, 0, 3.65), red), ((2.3, 3.0, .50), (0, 0, 2.10), red), ((2.3, 3.0, .45), (0, 0, 5.30), red), ((6.6, 3.5, .42), (0, 0, 5.68), blk), ((5.4, 2.8, .30), (0, 0, 5.98), blk)): box(sz, lo, m, "panel", r=.22, parent=H)
        obj("dark", [(-1.2, 1.2, 2.2), (1.2, 1.2, 2.2), (1.2, 1.2, 5.3), (-1.2, 1.2, 5.3)], [(0, 1, 2, 3)], dk, parent=H); box((2.2, 1.0, .5), (0, .8, 2.9), clay("#d8a23a", size=.9), "seat", r=.15, parent=H)
        for q in (-1, 1):
            box((1.30, .16, 1.45), (q * 2.12, -1.50, 4.15), g, "winframe", r=.06, parent=H); box((1.02, .18, 1.17), (q * 2.12, -1.53, 4.15), clay("#8fc4cf", size=.9, prints=.2, rough=.3, shine=.7), "glass", r=.04, parent=H); tube([(q * 1.25, -1.54, 2.35), (q * 2.1, -1.60, 2.25), (q * 2.95, -1.54, 2.35)], .06, mat=g, name="line", parent=H, seg=8); ball(.30, (q * 2.1, -1.52, 2.85), (1, .25, 1), sub=3, mat=g, name="crest", parent=H); ball(.17, (q * 2.95, -1.6, 5.05), sub=3, mat=clay("#ffd45e", size=.4, shine=.8), name="lamp", parent=H)
        S.door = empty("cdoor", (-1.12, -1.5, 0), H); box((2.1, .16, 3.1), (1.05, 0, 3.7), red, "doorleaf", r=.07, parent=S.door); box((1.3, .20, 1.3), (1.05, -.01, 4.15), g, "doorframe", r=.05, parent=S.door); box((1.05, .24, 1.05), (1.05, -.01, 4.15), clay("#8fc4cf", size=.9, prints=.2, rough=.3, shine=.7), "doorglass", r=.04, parent=S.door)
        box((1.7, .8, .16), (0, -2.0, 1.25), blk, "stepb", r=.05, parent=H); tube([(-.7, -1.6, 1.9), (-.7, -2.1, 1.3)], .06, mat=g, parent=H, name="hang"); tube([(.7, -1.6, 1.9), (.7, -2.1, 1.3)], .06, mat=g, parent=H, name="hang")
        tube([(-4.2, 0, 1.55), (-2.4, 0, 1.30), (0, 0, 1.45), (2.4, 0, 1.30), (4.4, 0, 1.75)], .20, mat=blk, parent=H, name="spring"); S.wheels = [wheel(1.35, (-3.1, q * 1.75, 1.42), cream, blk, None) for q in (-1, 1)] + [wheel(1.65, (3.0, q * 1.75, 1.72), cream, blk, None) for q in (-1, 1)]; S.r = [1.35, 1.35, 1.65, 1.65]; S.base = [w.location.copy() for w in S.wheels]; S.root = empty("carroot"); H.parent = S.root
        for w in S.wheels: w.parent = S.root
    return S

def inside():
    """on the seat of the carriage"""
    with Set("inside") as S:
        v = clay("#b3312d", size=1.6, prints=.5); g = gold(); S.hold = H = empty("insidehold"); P = []
        for i in range(-4, 5):
            for j in range(5): o = ball(1, (i * 1.5 + (.75 if j % 2 else 0), 2.0, 1.2 + j * 1.35), (.86, .42, .80), sub=4, mat=v, name="pad", parent=H); b = ball(.10, (i * 1.5 + (0 if j % 2 else .75), 1.72, 1.2 + j * 1.35), sub=2, mat=g, name="stud", parent=H)
        obj("wallin", [(-14, 2.1, -4), (14, 2.1, -4), (14, 2.1, 14), (-14, 2.1, 14)], [(0, 1, 2, 3)], v, parent=H); box((14, 3.4, 1.4), (0, .4, .55), clay("#c9403a", size=1.6, prints=.5), "bench", r=.4, parent=H); box((14, .5, 1.6), (0, -1.45, -.6), clay("#8f2a28", size=1.4), "benchfront", r=.2, parent=H); S.trees = []
        for q in (-1, 1):
            box((2.3, .3, 3.0), (q * 4.6, 1.55, 5.9), g, "wf", r=.1, parent=H); w = obj("light", [(q * 4.6 - .95, 1.36, 4.6), (q * 4.6 + .95, 1.36, 4.6), (q * 4.6 + .95, 1.36, 7.2), (q * 4.6 - .95, 1.36, 7.2)], [(0, 1, 2, 3)], plain(SKY, 1, emit=1.3), parent=H)
        S.h = Herd(12, "inside", 31, size=.40)
    return S

def farm():
    """where the rabbits come from: a barn, a hutch, a pen"""
    with Set("farm") as S:
        r = clay("#c8412f", size=1.6, prints=.4); w = clay("#f4e6c6", size=1.0); box((9, 6, 6.2), (-4.6, 19, 3.0), r, "barn", r=.15); fuse([obj("roof", [(-9.8, 15.4, 5.9), (.6, 15.4, 5.9), (-4.6, 15.4, 10.6), (-9.8, 22.6, 5.9), (.6, 22.6, 5.9), (-4.6, 22.6, 10.6)], [(0, 1, 2), (4, 3, 5), (1, 4, 5, 2), (3, 0, 2, 5), (0, 3, 4, 1)])], .16, 3, "barnroof", clay("#7a4a34", size=1.5), None, .05, .8, 3); box((3.4, .3, 4.0), (-4.6, 15.9, 2.0), w, "barndoor", r=.08)
        for a, b in (((-6.1, 15.7, .3), (-3.1, 15.7, 3.8)), ((-3.1, 15.7, .3), (-6.1, 15.7, 3.8))): tube([a, b], .13, mat=r, name="cross", seg=8)
        wd = clay("#c48a50", size=.9, prints=.4)
        for i in range(-3, 4): tube([(i * 1.7, -1.4, -.2), (i * 1.7, -1.4, 1.75)], [.17, .13], mat=wd, name="penpost", seg=10)
        for z in (.7, 1.35): tube([(x * 1.7, -1.55, z + .05 * math.sin(x * 2)) for x in range(-3, 4)], .10, mat=wd, name="penrail", seg=8, n=3)
        S.cab = []
        for i in range(7): h = leafy(.62, i); h.location = (3.2 + (i % 3) * 1.15 + .3 * (i // 3), 3.0 + 1.1 * (i // 3), .02); S.cab.append(h)
    return S
def salad():
    """lettuces for the last scene"""
    with Set("salad") as S:
        w = clay("#c48a50", size=.9, prints=.4)
        for z in (.35, .85): box((2.6, .12, .42), (3.1, -1.9, z), w, "slat", r=.04); box((2.6, .12, .42), (3.1, -.3, z), w, "slat", r=.04); box((.12, 1.6, .42), (1.85, -1.1, z), w, "slat", r=.04); box((.12, 1.6, .42), (4.35, -1.1, z), w, "slat", r=.04)
        for i, (x, y, z) in enumerate(((2.5, -1.5, .75), (3.6, -1.4, .8), (3.0, -.7, .85), (4.0, -.7, .7), (2.3, -.6, .8), (3.2, -1.1, 1.35), (1.2, -3.0, .0), (-2.6, -2.2, 0))): h = leafy(.60, i + 9); h.location = (x, y, z); h.rotation_euler = (.2 * (-1) ** i, .15 * (i % 3 - 1), i)
    return S
def blades():
    """grass in front of a rabbit's eyes"""
    with Set("blades") as S:
        rnd = random.Random(3); G = grass(["#7ba436", "#9cc04a", "#6b9434"], 8, 1.4, 3, .11)
        for i in range(34): x = rnd.uniform(-3.4, 3.4); y = rnd.uniform(-17.5, -13.5); copy(G[i % 3], (x, y, -.1), (0, 0, rnd.uniform(0, 6)), rnd.uniform(.7, 1.35) * (.55 if abs(x) < 1.1 else 1))
        for g in G: g.location = (0, 0, -60)
    return S

class Salad(Puppet):
    """what the rabbits see: a lettuce with a hat and boots"""
    def __init__(s, name="saladman"):
        s.name = name; s.seed = 4; s.root = empty(name); s.body = empty(name + "_b", (0, 0, 0), s.root); s.skull = empty(name + "_s", (0, 0, 2.95), s.body); s.moving = []; h = leafy(1.75, 3, 26, parent=s.body, wide=.22); h.location = (0, 0, 1.5); s.skin = clay("#5f9e3d", size=.8); s.hands = {-1: {}, 1: {}}; bicorne(s, clay("#211f26", size=1.0, prints=.8, rough=.62, shine=.3), z=1.05); s.walk(hip=(.45, 1.75), foot=(.45, .32), r=(.34, .25), mat=clay(WHITE, size=.8), make=lambda q: boot(s, q, "#1f1c20", 1.10, .5), shaft=(clay("#1f1c20", prints=.5, size=.7, shine=.55, rough=.42), .58))
    def act(s, st, jitter=None):
        st = {**s.REST, **st}; R = math.radians; g = st.get("gait", 0) * 2 * math.pi; A = st.get("stride", .6)
        for q, k in ((0, "l"), (math.pi, "r")): a = g + q; st[f"f{k}y"] += -math.cos(a) * A; st[f"f{k}z"] += max(0, -math.sin(a)) * st.get("lift", .4); st[f"f{k}p"] += math.sin(a) * 28
        st["bob"] += abs(math.sin(g)) * .16; s.root.location = (st["x"], st["y"], st["z"]); s.root.rotation_euler = (0, 0, R(st["turn"])); s.body.location = (0, 0, st["bob"]); s.body.rotation_euler = (0, R(st["lean"] + math.sin(g) * 4), 0); s.body.scale = (1 + st["sq"] * .5, 1 + st["sq"] * .5, 1 - st["sq"]); s.step(st)
