"""Places and things of the clay films. Every set is a list of objects that can be shown or hidden together."""
from cast import *
SETS = {}
class Set:
    def __init__(s, name): s.name = name; s.obs = []; s.live = []; SETS[name] = s
    def __enter__(s): s.before = set(bpy.data.objects); return s
    def __exit__(s, *a): s.obs = [o for o in bpy.data.objects if o not in s.before]

def ground(col, size=70, bumps=.10, scale=3.0, y0=-30, y1=45, mat=None, n=130, name="ground"):
    V = []; F = []
    for j in range(n + 1):
        for i in range(n + 1):
            x = (i / n - .5) * size; y = y0 + (y1 - y0) * j / n; V.append((x, y, noise.noise(Vector((x / scale, y / scale, 3))) * bumps + noise.noise(Vector((x / scale * 3, y / scale * 3, 9))) * bumps * .35))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    return obj(name, V, F, mat or clay(col, size=2.2, prints=.6))

def copy(ob, loc, rot=(0, 0, 0), scale=1.0, parent=None):
    o = bpy.data.objects.new(ob.name, ob.data); o.location = loc; o.rotation_euler = rot; o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; return link(o, parent)

def scatter(make, n, area, avoid=None, seed=0, size=(.6, 1.3), z=0):
    rnd = random.Random(seed); src = make; out = []
    while len(out) < n:
        x = rnd.uniform(area[0], area[1]); y = rnd.uniform(area[2], area[3])
        if avoid and avoid(x, y): continue
        out.append(copy(src[rnd.randrange(len(src))], (x, y, z), (0, 0, rnd.uniform(0, 6.28)), rnd.uniform(*size)))
    for s in src: s.location = (0, 0, -50)
    return out

def pebbles(cols, seed=1):
    out = []
    for i, c in enumerate(cols): o = ball(.16, scale=(1.2, .9, .55), sub=3, mat=clay(c, size=.5), name="pebble"); dent(o, .05, .16, seed + i); out.append(o)
    return out

def grass(cols, blades=7, h=.75, seed=1, r=.075):
    out = []
    for i, c in enumerate(cols):
        rnd = random.Random(seed + i); P = []
        for k in range(blades):
            a = rnd.uniform(0, 6.28); l = h * rnd.uniform(.6, 1.15); d = Vector((math.cos(a), math.sin(a), 0)); P.append(tube([d * .06, d * .12 + Vector((0, 0, l * .55)), d * (.18 + .25 * rnd.random()) + Vector((0, 0, l))], [r, r * .9, r * .25], seg=8, n=4))
        out.append(join(P, clay(c, size=.6, prints=.2), "grass"))
    return out

def join(obs, mat=None, name="joined"):
    bm = bmesh.new()
    for o in obs: tmp = o.data.copy(); tmp.transform(o.matrix_basis); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp); bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.clear()
    if mat: me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))

def turned(prof, mat, name="pot", seg=72, thick=.12, voxel=None, seed=0, lumps=.03, parent=None):
    """thrown on the wheel: prof = [(radius, height)] outside, from the foot up"""
    P = catmull([Vector((r, 0, z)) for r, z in prof], 8); V = []; F = []; inner = [Vector((max(.02, p.x - thick), 0, p.z + (thick if i < 3 else 0))) for i, p in enumerate(P)]; lipm = [(P[-1] + inner[-1]) / 2 + Vector((0, 0, thick * .5))]; ring = P + lipm + inner[::-1]
    for p in ring:
        for k in range(seg): a = 2 * math.pi * k / seg; V.append((p.x * math.cos(a), p.x * math.sin(a), p.z))
    for i in range(len(ring) - 1):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; F.append((a, b, b + seg, a + seg))
    V.append((0, 0, prof[0][1])); c = len(V) - 1; F += [((k + 1) % seg, k, c) for k in range(seg)]; V.append((0, 0, inner[0].z)); c = len(V) - 1; b0 = (len(ring) - 1) * seg; F += [(b0 + k, b0 + (k + 1) % seg, c) for k in range(seg)]
    o = obj(name, V, F, mat, True, parent); dent(o, lumps, 1.1, seed); return o

def box(size, loc=(0, 0, 0), mat=None, name="box", r=.08, rot=(0, 0, 0), lumps=.02, seed=0, parent=None, voxel=None):
    """a block of clay with soft edges"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.transform(Matrix.Diagonal((*size, 1))); bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=min(r, min(size) * .45), segments=3, affect="EDGES", profile=.5)
    m = max(size); cuts = 5; bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > m * .25], cuts=cuts, use_grid_fill=True); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if mat: me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me), parent); 
    if lumps: dent(o, lumps, .8, seed + int(loc[0] * 7 + loc[1] * 3))
    o.location = loc; o.rotation_euler = rot; return o

def cloud(loc, s=1.0, seed=0, mat=None, flat=.6):
    rnd = random.Random(seed); P = [ball(rnd.uniform(.5, .95), (k * .62 - 1.6 + rnd.uniform(-.1, .1), rnd.uniform(-.2, .2), rnd.uniform(-.1, .25) + (.35 if 1 < k < 5 else 0)), (1, .7, .85), sub=3) for k in range(6)]; o = fuse(P, .07, 3, "cloud", mat or clay("#f6efe0", size=1.2, prints=.5), None, .05, .5, seed); o.location = loc; o.scale = (s, s * flat, s); return o

def cypress(loc, h=7, seed=0, col="#3f6b45"):
    rnd = random.Random(seed); P = [tube([(0, 0, .3), (.05, 0, h * .35), (0, .05, h * .7), (0, 0, h)], [.5, 1.0, .72, .10], seg=20)]
    for k in range(34): z = rnd.uniform(.7, h * .9); a = rnd.uniform(0, 6.28); r = np.interp(z, [0, h * .35, h * .7, h], [.5, .95, .7, .1]); d = Vector((math.cos(a), math.sin(a), 0)); P.append(tube([d * r * .7 + Vector((0, 0, z - .3)), d * (r + .10) + Vector((0, 0, z + .1)), d * (r * .85) + Vector((0, 0, z + .75))], [.20, .22, .05], seg=10, n=4))
    o = fuse(P, .075, 2, "cypress", clay(col, size=1.2, prints=.4), None, .03, .4, seed); o.location = loc; tube([(loc[0], loc[1], 0), (loc[0], loc[1], .8)], [.22, .2], mat=clay("#6b4a30"), name="trunk"); return o

def column(loc, h=7.5, r=.62, mat=None, seed=0):
    m = mat or clay("#efe2c6", size=1.4, prints=.5); V = []; F = []; seg = 80; nz = 24
    for j in range(nz + 1):
        z = j / nz * h; rr = r * (1 - .14 * j / nz)
        for k in range(seg): a = 2 * math.pi * k / seg; q = rr * (1 - .075 * abs(math.cos(a * 7)) ** .6); V.append((q * math.cos(a), q * math.sin(a), z))
    for j in range(nz):
        for k in range(seg): a, b = j * seg + k, j * seg + (k + 1) % seg; F.append((a, b, b + seg, a + seg))
    o = obj("column", V, F, m); dent(o, .03, .7, seed); o.location = loc; x, y, z = loc
    c = tube([(x, y, z + h - .05), (x, y, z + h + .30)], [r * .92, r * 1.45], mat=m, name="capital", seg=40, cap=True); box((r * 3, r * 3, .38), (x, y, z + h + .55), m, "slab"); box((r * 2.8, r * 2.8, .35), (x, y, z + .1), m, "base"); return o

def coin(mat): return turned([(.02, 0), (.30, .0), (.34, .05), (.30, .10)], mat, "coin", seg=24, thick=.05, lumps=.01)

def street():
    """a sunny corner of Corinth, with a very big jar"""
    with Set("street") as S:
        ground("#dcb176", bumps=.14); stone = clay("#e9dcc0", size=1.4, prints=.5); ter = clay("#bf6a3c", size=1.5, prints=.9); S.jar = empty("jarhold", (0, 0, 0))
        jar = turned([(.6, 0), (1.5, .55), (2.45, 2.2), (2.72, 3.9), (2.45, 5.4), (1.98, 6.3), (1.92, 6.75), (2.25, 7.05)], ter, "jar", seg=96, thick=.26, lumps=.05); jar.parent = S.jar
        dk = clay("#4a2a20", size=.8, prints=.4)
        for z, r in ((4.55, 2.66), (5.25, 2.52)): t = tube([(math.cos(a) * r, math.sin(a) * r, z) for a in np.linspace(0, 2 * math.pi, 40)], .055, mat=dk, name="band", seg=8, n=3, cap=False); t.parent = S.jar
        for k in range(26):
            a0 = 2 * math.pi * k / 26; w = 2 * math.pi / 26; P = [(a0, 4.72), (a0, 5.08), (a0 + w * .62, 5.08), (a0 + w * .62, 4.84), (a0 + w * .34, 4.84)]; t = tube([(math.cos(a) * (np.interp(z, [4.55, 5.25], [2.68, 2.54]) + .015), math.sin(a) * (np.interp(z, [4.55, 5.25], [2.68, 2.54]) + .015), z) for a, z in P], .045, mat=dk, name="key", seg=6, n=2); t.parent = S.jar
        S.jar.rotation_euler = (math.radians(90), 0, 0); S.jar.location = (0, 7.9, 2.45)   # on its side, mouth towards us
        for q in (-1, 1): box((.9, 1.2, .8), (q * 1.9, 3.2, .3), stone, "wedge", r=.25, rot=(0, 0, q * .3))
        rnd = random.Random(3); straw = clay("#e3bf62", size=.5, prints=0); P = []
        for k in range(150): a = rnd.uniform(-1.3, 1.3); y = rnd.uniform(.6, 5.0); x = math.sin(a) * 1.9; p = Vector((x, y, .55 + .55 * abs(a) ** 2 + rnd.uniform(0, .15))); d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.1, .3))).normalized() * .45; P.append(tube([p - d, p, p + d], [.03, .045, .02], seg=6, n=2))
        S.straw = join(P, straw, "straw")
        S.pillow = fuse([ball(1, (0, 0, 0), (1.15, .75, .34), sub=4)], .05, 2, "pillow", clay("#d9583f", size=.8), None, .05, .4, 2); S.pillow.location = (0, 1.55, 1.05); S.pillow.rotation_euler = (math.radians(35), 0, 0)
        # wall, temple, trees, hills
        for i in range(-9, 10):
            for j in range(3): box((2.5, 1.1, .82), (i * 2.55 + (j % 2) * 1.2, 13.5, .4 + j * .84), clay(["#e6cf9f", "#dfc08a", "#ecd9b2"][(i * 3 + j) % 3], size=1.2, prints=.4), "block", r=.14, seed=i * 5 + j)
        for i in range(5): column((-13.5 + i * 3.0, 19, 1.0), 7.2, seed=i)
        box((15.5, 3.4, .9), (-7.5, 19, 9.3), stone, "beam"); box((16.5, 4.2, .9), (-7.5, 19, .6), stone, "step"); V = [(-15.6, 17.4, 9.75), (.6, 17.4, 9.75), (-7.5, 17.4, 12.9), (-15.6, 20.6, 9.75), (.6, 20.6, 9.75), (-7.5, 20.6, 12.9)]; fuse([obj("roof", V, [(0, 1, 2), (4, 3, 5), (1, 4, 5, 2), (3, 0, 2, 5), (0, 3, 4, 1)])], .16, 3, "gable", clay("#c4572f", size=1.5), None, .05, .8, 3)
        for x, y, h in ((6.5, 17, 8.5), (9.4, 18.5, 10.5), (12.6, 17.5, 7.8), (-19, 18, 9)): cypress((x, y, 0), h, int(x * 3))
        for x, y, r, c in ((-16, 38, 9, "#8fae7a"), (4, 42, 12, "#7fa58a"), (22, 38, 9, "#9ab57c")): o = ball(r, (x, y, -r * .45), (1.7, .6, 1), sub=5, mat=clay(c, size=3.5, prints=.3), name="hill"); dent(o, .5, 5, 3)
        S.sky = obj("sky", [(-90, 52, -20), (90, 52, -20), (90, 52, 70), (-90, 52, 70)], [(0, 1, 2, 3)], plain("#84dbd4", 1))
        for x, z, s in ((-15, 19, 2.6), (12, 23, 3.2), (24, 15, 2.2), (-28, 26, 3)): cloud((x, 50.6, z), s, int(x))
        scatter(pebbles(["#c99a62", "#e8d3a8", "#a8764a", "#6fae9f"]), 120, (-14, 14, -10, 13), lambda x, y: abs(x) < 2.4 and y > -3, 4); scatter(grass(["#7d9b4e", "#98ad55"], 6, .7), 46, (-15, 15, 3, 13), lambda x, y: abs(x) < 3.4, 5)
    return S

def blocker():
    """something big between the sun and a face: only its shadow is seen"""
    with Set("shadow") as S:
        o = tube([(0, 0, -3.2), (0, 0, 1.0), (0, 0, 1.9), (0, 0, 3.4)], [1.9, 1.75, .75, 1.05], seg=24, mat=plain("#000000"), name="blocker"); o.visible_camera = False; S.ob = o
    return S
def block(target, sun, off):
    """off 0 = the shadow covers the target, 1 = gone"""
    o = SETS["shadow"].ob; d = Vector(sun).normalized(); side = d.cross(Vector((0, 0, 1))).normalized(); o.location = Vector(target) - d * 12 + side * off * 7.5 + Vector((0, 0, -.6))

def second_sky():
    """what is behind the camera: sky, hills and the clay sun on the other side of the street"""
    with Set("southsky") as S:
        s = obj("sky2", [(-160, -62, -30), (160, -62, -30), (160, -62, 140), (-160, -62, 140)], [(3, 2, 1, 0)], plain("#84dbd4", 1)); s.visible_shadow = False
        for x, z, k in ((-26, 9, 2.2), (6, 26, 2.6), (22, 13, 2.4), (-40, 26, 2.6)): c = cloud((x, -59, z), k, int(x) + 3); c.visible_shadow = False
        for x, r, c in ((-22, 9, "#8fae7a"), (4, 12, "#7fa58a"), (26, 10, "#9ab57c")): o = ball(r, (x, -50, -r * .45), (1.7, .6, 1), sub=5, mat=clay(c, size=3.5, prints=.3), name="hill2"); dent(o, .5, 5, 3); o.visible_shadow = False
    with Set("sun") as S2:
        m = plain("#ffb52e", .8, emit=1.1); S2.sun = empty("sunhold", (-15.2, -37, 21.4)); S2.sun.scale = (1.9,) * 3; o = ball(3.6, sub=5, mat=m, name="sunball", parent=S2.sun); dent(o, .16, 1.1, 2); o.visible_shadow = False
        for k in range(16): a = 2 * math.pi * k / 16; d = Vector((math.cos(a), 0, math.sin(a))); l = 1.5 if k % 2 else 2.4; r = tube([d * 4.3, d * (4.3 + l)], [.52, .14], mat=m, name="ray", parent=S2.sun); r.visible_shadow = False
    return S

def flag(col="#c9352c", mat=None):
    p = tube([(0, 0, 0), (0, 0, 1.5)], [.045, .04], mat=clay("#6b4a30", size=.5), name="pole", seg=8); f = obj("cloth", [(0, 0, 1.45), (.75, .05, 1.2), (0, 0, .95)], [(0, 1, 2)], clay(col, size=.5)); so = f.modifiers.new("s", "SOLIDIFY"); so.thickness = .07; e = empty("flag"); p.parent = f.parent = e; return e

def warmap():
    """the known world in clay, on a wooden table"""
    with Set("map") as S:
        w = clay("#8a5a36", size=1.6, prints=.3)
        for i in range(-5, 6): box((1.9, 22, .5), (i * 1.95, 2, -.45), w, "plank", r=.06, seed=i)
        s = box((11.5, 13.5, .22), (0, 1.5, -.02), clay("#3f9c9a", size=1.4, prints=.8), "sea", r=.12, lumps=.03); L = [("#d98a3d", [(-4.2, 5.0, 1.5), (-3.1, 5.6, 1.6), (-2.2, 4.6, 1.2), (-2.6, 3.5, .8), (-2.0, 2.7, .7), (-1.6, 2.0, .5)]), ("#8fae4e", [(.4, 3.9, 1.0), (1.8, 4.2, 1.3), (3.2, 4.0, 1.4), (4.6, 4.4, 1.3), (4.9, 5.7, 1.2)]), ("#e0b25a", [(4.8, 2.4, 1.0), (4.7, .8, 1.1), (4.4, -.8, 1.2), (3.0, -2.6, 1.3), (1.4, -3.2, 1.4), (-.6, -3.6, 1.3), (-2.8, -3.6, 1.4), (-4.4, -3.2, 1.2)]), ("#d98a3d", [(-.4, .9, .30), (.6, .5, .26), (-1.0, .2, .22), (.2, -.6, .5)])]
        for i, (c, P) in enumerate(L): o = fuse([ball(r, (x, y, .05), (1, .92, .20), sub=4) for x, y, r in P], .07, 3, "land", clay(c, size=.9), None, .05, .4, i + 3)
        S.flags = []
        for x, y in ((-2.1, 2.5), (-3.2, 5.2), (1.2, 4.0), (3.4, 4.0), (4.7, 1.0), (2.2, -2.9), (-.9, -3.5)): f = flag(); f.location = (x, y, .16); f.rotation_euler = (0, .10, .3); S.flags.append(f)
    return S

def palace():
    with Set("palace") as S:
        g = clay("#e2a63a", size=.9, prints=.5, rough=.36, shine=.8); w = clay("#f7e6c4", size=.9); r = clay("#c4482f", size=.7); S.hold = empty("palace"); P = []
        P.append(box((5.0, 3.0, 2.6), (0, 0, 1.3), w)); P.append(box((5.8, 3.8, .5), (0, 0, .1), g)); P.append(box((5.4, 3.4, .4), (0, 0, 2.75), g))
        for x in (-2.9, 2.9): P.append(tube([(x, -.4, 0), (x, -.4, 4.0)], [.72, .62], mat=w, seg=30, name="tower")); P.append(tube([(x, -.4, 4.0), (x, -.4, 4.7), (x, -.4, 5.9)], [.86, .70, .05], mat=r, seg=30, name="spire")); P.append(ball(.20, (x, -.4, 6.0), mat=g))
        P.append(ball(1.5, (0, 0, 3.2), (1, 1, 1.05), sub=4, mat=g)); P.append(tube([(0, 0, 4.6), (0, 0, 5.5)], [.13, .05], mat=g)); P.append(ball(.24, (0, 0, 5.6), mat=r))
        for i in range(5): P.append(column((-1.7 + i * .85, -1.9, .3), 2.0, .19, g, i))
        P.append(box((1.0, .2, 1.5), (0, -1.55, .95), clay("#6b3f22", size=.6), "door", r=.09))
        for i in range(4): P.append(box((3.4 + i * .5, .6, .22), (0, -2.3 - i * .45, .16 - i * .2), w, "stair", r=.07))
        for o in [x for x in bpy.data.objects if x not in S.before and x.parent is None and x is not S.hold]: o.parent = S.hold
        for i, (x, y, z, s) in enumerate(((-3.4, -1.6, -1.1, 1.5), (0, -2.6, -1.7, 1.8), (3.4, -1.6, -1.1, 1.5), (-1.6, 1.6, -1.0, 1.9), (2.0, 1.5, -1.1, 1.9), (-4.7, .8, -.7, 1.1), (4.8, .6, -.8, 1.1))): c = cloud((x, y, z), s, i + 2, clay("#fff6e8", size=1.2, prints=.4), 1.0); c.parent = S.hold
        obj("dream", [(-60, 26, -40), (60, 26, -40), (60, 26, 50), (-60, 26, 50)], [(0, 1, 2, 3)], plain("#e79b8d", 1)); S.stars = []
        for i in range(9): a = i * 2.4; o = ball(.16, (0, 0, 0), sub=2, mat=plain("#ffd45e", .5, emit=2.0), name="spark"); o.location = (math.cos(a) * (3.4 + .3 * (i % 3)), -2.4, 3.2 + math.sin(a) * 2.9); S.stars.append(o)
    return S

def riches(skins=("#c07c52", "#8f5a3c", "#d8a27a", "#c98a63", "#6f452e")):
    """gold rains, hands reach"""
    with Set("riches") as S:
        g = clay("#e6a92f", size=.5, prints=.2, rough=.34, shine=.9); c0 = coin(g); rnd = random.Random(2)
        for i in range(330): a = rnd.uniform(0, 6.28); r = 3.6 * rnd.random() ** .6; h = 2.3 * (1 - r / 3.7) ** 1.1; copy(c0, (math.cos(a) * r, math.sin(a) * r * .8 + .8, h + rnd.uniform(-.05, .1)), (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), rnd.uniform(0, 6)), 1.05)
        fuse([ball(1, (0, .8, .1), (3.4, 2.7, 2.0), sub=4)], .12, 2, "heap", g, None, .1, .5, 1); S.fall = [copy(c0, (0, 0, -50), scale=1.1) for i in range(26)]; c0.location = (0, 0, -60); S.hands = []
        for i, s in enumerate(skins): h = hand("open", clay(s, sss=.1), f"reach{i}", 1 if i % 2 else -1, 1.7); e = empty(f"reachhold{i}"); h.parent = e; t = tube([(0, 0, -.1), (0, .05, 2.6)], [.33, .42], mat=clay(s, sss=.1), name="wristlong", parent=e); sl = tube([(0, .05, 1.7), (0, .08, 3.6)], [.56, .72], mat=clay(["#c9572f", "#3f8f86", "#7a5a9a", "#3a4a5c", "#c98f8a"][i % 5], size=.9), name="sleevelong", parent=e); S.hands.append(e)
        obj("velvet", [(-60, 16, -40), (60, 16, -40), (60, 16, 50), (-60, 16, 50)], [(0, 1, 2, 3)], plain("#1f6f73", 1)); ground("#246b6e", bumps=.05, name="cloth")
    return S

def office():
    """a small room with a big window; the desk looks towards the window"""
    with Set("office") as S:
        obj("wall", [(-30, 5.2, -5), (30, 5.2, -5), (30, 5.2, 30), (-30, 5.2, 30)], [(0, 1, 2, 3)], clay("#7db8ab", size=3, prints=.3)); obj("floor", [(-30, -30, 0), (30, -30, 0), (30, 6, 0), (-30, 6, 0)], [(0, 1, 2, 3)], clay("#c98f62", size=2.5, prints=.3)); box((30, .3, .7), (0, 5.0, .35), clay("#f1e4c8", size=1.4), "skirt")
        co = clay("#dd6b55", size=1.4, prints=.6); box((8.6, 3.4, .34), (0, -1.9, 2.35), co, "desk", r=.12)
        for x in (-3.8, 3.8): box((.4, .4, 2.3), (x, -3.2, 1.15), co, "leg"); box((.4, .4, 2.3), (x, -.6, 1.15), co, "leg")
        gr = clay("#55606e", size=.8, prints=.4); box((1.9, .10, 1.25), (0, -2.62, 3.22), gr, "screen", r=.05, rot=(.24, 0, 0)); box((1.9, 1.2, .10), (0, -1.95, 2.58), gr, "keys", r=.05); ball(.13, (0, -2.72, 3.24), (1, .3, 1), mat=clay("#f1e4c8", size=.4))
        mg = clay("#f0b429", size=.6); o = turned([(.30, 0), (.34, .3), (.33, .72)], mg, "mug", seg=40, thick=.07, lumps=.012); o.location = (-1.95, -2.3, 2.52); tube([(-2.24, -2.3, 3.08), (-2.52, -2.3, 3.0), (-2.50, -2.3, 2.76), (-2.24, -2.3, 2.70)], [.06] * 4, mat=mg, name="handle")
        p = turned([(.34, 0), (.46, .5), (.52, .8)], clay("#c9572f", size=.7), "pot", seg=40, thick=.08, lumps=.015); p.location = (2.7, -1.7, 2.52); rnd = random.Random(1); lf = clay("#5c9150", size=.6, prints=.2)
        for k in range(13): a = k * 2.4; d = Vector((math.cos(a), math.sin(a), 0)); l = rnd.uniform(.9, 1.5); b = Vector((2.7, -1.7, 3.2)); tube([b, b + d * .25 + Vector((0, 0, l * .6)), b + d * .65 + Vector((0, 0, l))], [.05, .17, .03], flat=.3, mat=lf, name="leaf", up=(d.x, d.y, .3))
        for i, (c, h) in enumerate((("#f3ead8", 0), ("#efe0bd", .10), ("#f7f1e2", .20), ("#efe0bd", .30))): box((1.0, 1.35, .09), (1.55, -2.0, 2.57 + h), clay(c, size=.6), "paper", r=.02, rot=(0, 0, .1 * (-1) ** i))
        for x, z, s, c in ((-3.0, 6.6, 1.5, "#e7a13a"), (3.1, 7.2, 1.2, "#c9572f")): box((1.5 * s, .16, 1.9 * s), (x, 5.05, z), clay("#6b4a30", size=.8), "frame", r=.06); box((1.2 * s, .16, 1.6 * s), (x, 4.95, z), clay("#f3ead8", size=.8), "sheet", r=.03); ball(.42 * s, (x, 4.86, z + .1), (1, .2, 1), mat=clay(c, size=.6), name="art")
        cb = clay("#3a4a5c", size=1); tube([(0, 1.0, 1.7), (0, 1.15, 3.0), (0, 1.0, 4.4)], [.9, 1.05, .8], flat=.3, mat=cb, name="chair", up=(0, 1, 0)); S.mull = []
        for ob in (box((.28, .2, 14), (0, -8.2, 6), mat=co, name="mullion"), box((14, .2, .28), (0, -8.2, 6.2), mat=co, name="mullion")): ob.visible_camera = False; S.mull.append(ob)
    with Set("window") as S2:
        fr = clay("#f1e4c8", size=1.2, prints=.4); wl = clay("#7db8ab", size=3, prints=.3)
        for a in ([(-30, -5), (-4.4, -5), (-4.4, 30), (-30, 30)], [(4.4, -5), (30, -5), (30, 30), (4.4, 30)], [(-4.4, -5), (4.4, -5), (4.4, 2.6), (-4.4, 2.6)], [(-4.4, 10.6), (4.4, 10.6), (4.4, 30), (-4.4, 30)]): o = obj("wall2", [(x, -9, z) for x, z in a], [(3, 2, 1, 0)], wl); o.visible_shadow = False
        for sz, lo in (((9.4, .5, .5), (0, -8.9, 2.5)), ((9.4, .5, .5), (0, -8.9, 10.7)), ((.5, .5, 8.6), (-4.5, -8.9, 6.6)), ((.5, .5, 8.6), (4.5, -8.9, 6.6)), ((.26, .3, 8), (0, -8.9, 6.6)), ((9, .3, .26), (0, -8.9, 6.6))): o = box(sz, lo, fr, "winframe"); o.visible_shadow = False
        s = obj("sky3", [(-60, -40, -20), (60, -40, -20), (60, -40, 60), (-60, -40, 60)], [(3, 2, 1, 0)], plain("#a9dfe0", 1)); s.visible_shadow = False
        m = plain("#ffb52e", .8, emit=1.1); S2.sun = empty("sunhold2", (3.2, -30, 14)); o = ball(3.0, sub=5, mat=m, name="sunball2", parent=S2.sun); dent(o, .14, 1.1, 2); o.visible_shadow = False
        for k in range(14): a = 2 * math.pi * k / 14; d = Vector((math.cos(a), 0, math.sin(a))); r = tube([d * 3.6, d * (5.0 if k % 2 else 5.7)], [.42, .12], mat=m, name="ray2", parent=S2.sun); r.visible_shadow = False
        for x, r, c in ((-9, 6, "#8fae7a"), (6, 7, "#7fa58a")): o = ball(r, (x, -34, -1.5), (1.7, .5, 1), sub=4, mat=clay(c, size=3, prints=.3), name="hill3"); o.visible_shadow = False
    return S
