"""The key and the lock as a clean 3D model: everything is white until the voice speaks of it, then that one part gets its colour.
python lock.py sheet <out.jpg> <width> <samples> <seconds ...>      python lock.py frames <i/n> <outdir> <width> <samples>   (24 pictures a second)"""
import os, sys, time
from kit import *
import lockstory as K
FPS = 24; PLAN = os.environ.get("BACK", "#bfe3ee")
C = dict(white="#f4f1ea", cut="#dfe4ea", plug="#ffbf1f", low="#ee3f2b", up="#2f6df6", wrong="#8d939e", right="#23a566", dark="#232a3d", wood="#c98f55", wood2="#a86f3c", wood3="#e0b27a", jeans="#3f6fb0", stitch="#f0a23a", skin="#f0b48c", sleeve="#ffbf1f")

def mix(a, b, k): a, b = rgb(a), rgb(b); return tuple(x + (y - x) * k for x, y in zip(a, b))
def paint(m, a, b=None, k=0): m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*mix(a, b or a, k), 1)
def solid(verts, faces): me = bpy.data.meshes.new("t"); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); return link(bpy.data.objects.new("t", me))
def block(lo, hi, bevel=0., seg=4):
    o = solid([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    if bevel: m = o.modifiers.new("b", "BEVEL"); m.width = bevel; m.segments = seg; m.limit_method = "NONE"; bake(o)
    return o
def rod(r, a, b, n=64, bevel=0., r2=None):
    """a round bar from a to b"""
    a, b = Vector(a), Vector(b); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length); q = (b - a).to_track_quat("Z", "Y"); bm.transform(Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()); me = bpy.data.meshes.new("rod"); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new("rod", me))
    if bevel: m = o.modifiers.new("b", "BEVEL"); m.width = bevel; m.segments = 3; m.limit_method = "ANGLE"; m.angle_limit = math.radians(50); bake(o)
    return o
def join(obs):
    bm = bmesh.new()
    for o in obs: t = bpy.data.meshes.new("t"); b2 = bmesh.new(); b2.from_mesh(o.data); b2.transform(o.matrix_basis); b2.to_mesh(t); b2.free(); bm.from_mesh(t); bpy.data.meshes.remove(t); bpy.data.objects.remove(o)
    me = bpy.data.meshes.new("j"); bm.to_mesh(me); bm.free(); return link(bpy.data.objects.new("j", me))
def cut(o, tools, how="DIFFERENCE"):
    for t in tools: m = o.modifiers.new("c", "BOOLEAN"); m.operation = how; m.solver = "EXACT"; m.object = t
    bpy.context.view_layer.update(); bake(o); [bpy.data.objects.remove(t) for t in tools]; return o
def done(o, name, mats, parent=None, face=None, angle=32):
    """names it, colours it (faces that lie in the cut get the second colour), rounds the shading where it should look round"""
    o.name = name; me = o.data; me.materials.clear(); [me.materials.append(m) for m in mats]
    for p in me.polygons: p.material_index = 1 if face and face(p) else 0; p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(angle)); return link(o, parent)
def dup(o): n = o.copy(); n.data = o.data.copy(); return link(n)

class Spring:
    def __init__(s, name, mat, parent=None, r=.22, wire=.045, turns=6.5, n=150, seg=8):
        s.r, s.w, s.k, s.n, s.seg = r, wire, turns, n, seg; V = np.zeros((n * seg, 3)); F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)] + [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))]; s.o = obj(name, V, F, mat, True, parent)
    def put(s, z0, z1):
        u = np.linspace(0, 1, s.n); a = u * s.k * 2 * np.pi; z = z0 + s.w + (z1 - z0 - 2 * s.w) * np.interp(u, [0, .07, .93, 1], [0, .012, .988, 1]); c = np.stack([np.cos(a) * s.r, np.sin(a) * s.r, z], 1); b = 2 * np.pi * np.arange(s.seg) / s.seg; rad = np.stack([np.cos(a), np.sin(a), 0 * a], 1); V = c[:, None] + s.w * (np.cos(b)[None, :, None] * rad[:, None] + np.sin(b)[None, :, None] * np.array([0, 0, 1.])); s.o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); s.o.data.update()

def keyshape(cuts, bow=1.32, thick=.17):
    """a flat key, seen from its side; the head to the left"""
    x0 = -3.55; xs = np.linspace(x0, K.TIP, 260); top = [K.edge(cuts, x) for x in xs]; low = [K.FOOT + max(0, (x - (K.TIP - .42)) * 1.0) for x in xs]; P = [(x, max(a, b + .02)) for x, a, b in zip(xs, top, low)] + [(x, b) for x, b in zip(xs[::-1], low[::-1])]
    n = len(P); V = [(x, -thick / 2, z) for x, z in P] + [(x, thick / 2, z) for x, z in P]; N = len(xs); F = []
    for i in range(N - 1): j = n - 1 - i; F.append((i, i + 1, j - 1, j)); F.append((n + i, n + j, n + j - 1, n + i + 1))
    for i in range(n): F.append((i, n + i, n + (i + 1) % n, (i + 1) % n))
    blade = solid(V, F); sh = block((x0 - .35, -thick / 2 - .035, K.FOOT - .12), (x0 + .28, thick / 2 + .035, K.BLADE + .16), .05, 3); hx = x0 - bow - .12; head = rod(bow, (hx, -.15, -.09), (hx, .15, -.09), 96, .05); hole = rod(.34, (hx - .62, -1, -.09), (hx - .62, 1, -.09), 48); cut(head, [hole]); return join([blade, sh, head])

class Lock:
    """the lock, cut open; the front half can come away"""
    def __init__(s):
        s.root = empty("lock"); m = s.m = dict(shell=plain(C["white"], .55), cut=plain(C["cut"], .7), plug=plain(C["white"], .5), plugcut=plain(C["cut"], .7), spring=plain("#aab1bd", .35, metal=.6), mark=plain(C["dark"], .6), line=plain(C["dark"], .6)); k = K; x0, x1 = -3.2, 3.2; inside = lambda p: abs(p.normal.y) > .98 and abs(p.center.y) < .004
        def bores(rp, rc): return [rod(rp, (x0 - 1, 0, 0), (x1 + 1, 0, 0), 96)] + [rod(rc, (x, 0, 0), (x, 0, k.TOP), 48) for x in k.X]
        body = block((x0, -1.75, -1.85), (x1, 1.75, 4.75), .30, 5); cut(body, bores(k.R + .035, k.PIN + .035)); front = dup(body); cut(body, [block((-9, -9, -9), (9, 0, 9))]); cut(front, [block((-9, 0, -9), (9, 9, 9))]); s.back = done(body, "back", [m["shell"], m["cut"]], s.root, inside); s.front = done(front, "front", [m["shell"], m["cut"]], s.root, inside)
        s.plug = empty("plug", (0, 0, 0), s.root); p = rod(k.R, (x0 - .02, 0, 0), (x1 - .02, 0, 0), 96); cut(p, [block((-2.78, -9, -9), (2.62, 0, 9)), block((-9, -.115, k.FOOT - .07), (9, .115, k.R - .02 + .5))] + [rod(k.PIN + .035, (x, 0, k.REST - .25), (x, 0, 3), 48) for x in k.X]); f = rod(k.R + .32, (x0 - .30, 0, 0), (x0 - .03, 0, 0), 96, .06); cut(f, [block((-9, -.13, k.FOOT - .09), (9, .13, k.BLADE + .09))]); p = join([p, f]); s.pl = done(p, "plugbody", [m["plug"], m["plugcut"]], s.plug, inside)
        s.low, s.up, s.spr, s.tick = [], [], [], []; m["low"], m["up"] = plain(C["white"], .35), plain(C["white"], .35); m["ghost"] = m["spring"]
        for x, l in zip(k.X, k.LOW):
            a = join([rod(k.PIN, (0, 0, .30), (0, 0, l), 48, .03)]); b = rod(.10, (0, 0, 0), (0, 0, .305), 48, 0, k.PIN); a = join([a, b]); s.low.append(done(a, "low", [m["low"]], s.plug)); s.up.append(done(rod(k.PIN, (0, 0, 0), (0, 0, k.UP), 48, .03), "up", [m["up"]], s.root)); s.spr.append(Spring("spring", m["spring"], s.root)); t = done(rod(.49, (0, 0, -.028), (0, 0, .028), 48), "tick", [m["mark"]], s.root); s.tick.append(t)
        m["wrong"], m["right"] = plain(C["wrong"], .4), plain(C["right"], .4); s.keys = [done(keyshape(k.WRONG), "wrong", [m["wrong"]], s.plug), done(keyshape(k.RIGHT), "right", [m["right"]], s.plug)]
        s.dash = [done(block((-3.05 + i * .47, -.10, k.R - .022), (-3.05 + i * .47 + .27, -.02, k.R + .022)), "dash", [m["line"]], s.root) for i in range(13)]; s.bar = done(block((-3.2, -.42, k.R - .04), (3.2, -.36, k.R + .04)), "bar", [m["line"]], s.root)
    def show(s, on): 
        for o in s.root.children_recursive: o.hide_render = not on
    def pose(s, t, cuts=None, shift=None, parts="all", front=None, col=None):
        k = K; c, sh = k.key(t); c, sh = (cuts, shift) if cuts is not None else (c, sh); a = k.turn(t); g = k.gap(t); P = [(h, h + l, h + l + g, h + l + g + k.UP) for h, l in zip(k.tips(c, sh), k.LOW)]; m = s.m; q = col or k.colour(t); s.show(True); s.plug.rotation_euler = (math.radians(a), 0, 0)
        for i, (x, (z0, z1, z2, z3)) in enumerate(zip(k.X, P)):
            lift = 0
            s.low[i].location = (x, 0, z0); s.up[i].location = (x, 0, z2); s.spr[i].o.location = (x, 0, 0); s.spr[i].put(z3, k.TOP - .02); f = k.tick(t, i) if parts == "all" else 0; hi = q["high"] if c is k.WRONG and z1 > k.R + .2 else q["under"] if c is k.WRONG and z1 < k.R - .2 else 0; e = 1 + .35 * hi * (1 - k.ramp(t, k.E[4] - .1, .3)); s.tick[i].location = (x, 0, z1 + g / 2); s.tick[i].scale = (f * e, f * e, 1 + 1.2 * (e - 1)); s.tick[i].hide_render = f < .02 or k.aligned(t) > .98
        paint(m["plug"], C["white"], C["plug"], q["plug"]); paint(m["plugcut"], C["cut"], "#ffd66e", q["plug"]); paint(m["low"], C["white"], C["low"], q["low"])
        u = q["up"]; r = mix(C["white"], C["low"], q["low"]); b = rgb(C["up"]); m["up"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*(x + (y - x) * u for x, y in zip(r, b)), 1)
        for j, o in enumerate(s.keys): o.hide_render = c is not (k.WRONG, k.RIGHT)[j] or sh < k.OUT + .05; o.location = (sh if c is not None else -30, 0, 0)
        d = k.line(t) * (1 - k.aligned(t)) if parts == "all" else 0
        for i, o in enumerate(s.dash): o.hide_render = d * 13 < i + .5
        w = k.aligned(t) if parts == "all" else 0; w2 = 1 - k.ramp(t, k.word(6, "it") - .1, .25); s.bar.hide_render = w < .01 or w2 < .02; s.bar.scale = (max(.001, w), 1, max(.01, w2)); s.bar.location = (-3.2 * (1 - w), 0, k.R * (1 - max(.01, w2)))
        fr = k.opened(t) if front is None else front; s.front.location = (-1.2 * fr, -7.5 * fr, -9.5 * fr * fr); s.front.rotation_euler = (math.radians(-38 * fr), 0, 0); s.front.hide_render = fr > .97
        if parts == "pins":
            for o in (s.back, s.front, s.pl): o.hide_render = True

class Wood:
    """the oldest kind: pegs fall into the bolt, a key with teeth lifts them, the bolt slides away"""
    def __init__(s):
        s.root = empty("wooden"); m = s.m = dict(a=plain(C["wood"], .75), ac=plain("#dcae78", .85), b=plain(C["wood2"], .7), bc=plain("#c48d55", .8), k=plain(C["wood3"], .6), peg=plain(C["low"], .45)); k = K; inside = lambda p: abs(p.normal.y) > .98 and abs(p.center.y) < .004; half = lambda: block((-19, -9, -19), (19, 0, 19))
        a = block((-2.55, -1.1, -1.55), (2.55, 1.1, 4.3), .12, 3); cut(a, [block((-9, -.86, -.92), (9, .86, .92))] + [rod(.25, (x, 0, 0), (x, 0, 3.75), 40) for x in k.WX]); cut(a, [half()]); s.a = done(a, "post", [m["a"], m["ac"]], s.root, inside)
        s.slide = empty("slide", (0, 0, 0), s.root); b = block((-3.1, -.80, -.87), (5.4, .80, .87), .06, 2); cut(b, [block((-9, -.42, -.55), (2.05, .42, .12))] + [rod(.25, (x, 0, 0), (x, 0, 2), 40) for x in k.WX]); cut(b, [half()]); s.b = done(b, "bolt", [m["b"], m["bc"]], s.slide, inside)
        s.pegs = [done(join([rod(.225, (0, 0, 0), (0, 0, k.WPEG), 40, .03), rod(.31, (0, 0, k.WPEG - .16), (0, 0, k.WPEG), 40, .03)]) if False else rod(.225, (0, 0, 0), (0, 0, k.WPEG), 40, .03), "peg", [m["peg"]], s.root) for x in k.WX]
        s.key = s.make(m["k"], s.slide)
    @staticmethod
    def make(mat, parent, long=7.4): o = join([block((-long, -.24, -.50), (1.85, .24, -.24), .07, 3)] + [rod(.17, (x, 0, -.30), (x, 0, .10), 32, .03) for x in K.WX] + [rod(.36, (-long + .02, 0, -.37), (-long + .9, 0, -.37), 40, .10)]); return done(o, "woodkey", [mat], parent)
    def show(s, on):
        for o in s.root.children_recursive: o.hide_render = not on
    def pose(s, t): w = K.wood(t); l = .72 * w["lift"]; s.show(True); s.slide.location = (-2.5 * w["slide"], 0, 0); s.key.location = (-7 * (1 - w["key_in"]), 0, l); [setattr(p, "location", (x, 0, .16 + (l if w["key_in"] > .9 else 0) + (.02 if l else 0))) for p, x in zip(s.pegs, K.WX)]

class Last:
    """an arm beside a wooden key; then a pocket"""
    def __init__(s):
        s.arm = empty("armset"); s.pocket = empty("pocketset"); m = dict(skin=plain(C["skin"], .5), sleeve=plain(C["sleeve"], .7), k=plain(C["wood3"], .6), j=plain(C["jeans"], .85), p=plain("#4f82c6", .85), st=plain(C["stitch"], .7), g=plain(C["right"], .4)); from puppet import hand
        h = hand("open", m["skin"], "h", 1, 2.6, s.arm); h.data.materials.clear(); h.data.materials.append(m["skin"]); h.rotation_euler = (math.radians(180), 0, math.radians(0)); h.location = (1.55, 0, 3.0); tube([(1.55, 0, 3.25), (1.55, 0, 1.4), (1.62, 0, -1.2), (1.6, 0, -3.2)], [.36, .50, .62, .66], 28, 10, m["skin"], "arm", s.arm); tube([(1.6, 0, -2.4), (1.6, 0, -4.4), (1.6, 0, -9)], [.98, 1.08, 1.25], 32, 8, m["sleeve"], "sleeve", s.arm); s.k = Wood.make(m["k"], s.arm, 7.2); s.k.rotation_euler = (0, math.radians(-90), 0); s.k.location = (-1.95, 0, 2.6)
        done(block((-7, .35, -14), (7, 1.0, 9), 0), "denim", [m["j"]], s.pocket); q = block((-2.35, -.85, -3.7), (2.35, .40, 1.0), .42, 6); cut(q, [block((-2.05, -.62, -3.4), (2.05, .30, 3))]); done(q, "pouch", [m["p"]], s.pocket); h = block((-2.42, -.93, .55), (2.42, .30, 1.05), .09, 4); cut(h, [block((-2.05, -.62, -3), (2.05, 3, 3))]); done(h, "hem", [m["p"]], s.pocket)
        for z in (.68, .92): [done(block((-2.10 + i * .252, -.955, z - .028), (-2.10 + i * .252 + .15, -.915, z + .028), .015, 2), "stitch", [m["st"]], s.pocket) for i in range(17)]
        for sx in (-1, 1): [done(block((sx * 1.94 - .028, -.875, -3.10 + i * .252), (sx * 1.94 + .028, -.835, -2.95 + i * .252), .015, 2), "stitch", [m["st"]], s.pocket) for i in range(14)]
        s.g = done(keyshape(K.RIGHT), "small", [m["g"]], s.pocket); s.big = Wood.make(m["k"], s.pocket, 7.6); s.big.scale = (1.08,) * 3; s.big.rotation_euler = (0, math.radians(-90), 0)
    def show(s, which):
        for n, r in (("arm", s.arm), ("pocket", s.pocket)): [setattr(o, "hide_render", n != which) for o in r.children_recursive]
    def pose(s, t):
        w = K.word; up = K.ramp(t, w(9, "Smaller") - .55, .5, lambda x: x * x); e = K.ramp(t, w(9, "Smaller") + .05, w(9, "pocket") + .12 - w(9, "Smaller"), lambda x: x * x); s.big.location = (.35, -.16, 5.0 + 14 * up + .10 * K.shake(t, w(9, "Same") - .1, 1)); s.big.rotation_euler = (0, math.radians(-83), 0)
        s.g.scale = (.62,) * 3; s.g.rotation_euler = (0, math.radians(90 - 10 * (1 - e)), 0); s.g.location = (.2, -.16, 14 - 14.55 * e)

def cams():
    w = K.word; V = lambda *a: a      # (seconds, where the camera stands, what it looks at, how many units fit in the width)
    return [[(0, V(-20, -9.5, 5.5), V(-3.6, -.5, 1.5), 11.5), (2.45, V(-20, -8.6, 5.0), V(-3.6, -.4, 1.2), 10.2)], [(2.45, V(-3.5, -17, 3.2), V(-.35, 0, 1.0), 7.4), (4.6, V(-3.2, -17, 3.2), V(-.2, 0, 1.0), 7.0)],
            [(4.6, V(-7.0, -16, 5.2), V(0, 0, 1.15), 10.2), (6.8, V(-6.0, -16.5, 4.6), V(0, 0, 1.2), 9.6), (8.4, V(-4.4, -17, 3.6), V(-.1, 0, 1.25), 8.7), (12.9, V(-4.0, -17, 3.3), V(-.1, 0, 1.25), 8.3), (14.2, V(-2.2, -17, 2.4), V(0, 0, 1.15), 6.3), (18.7, V(-2.0, -17, 2.3), V(0, 0, 1.15), 6.1), (20.0, V(-3.4, -17, 3.0), V(-.35, 0, 1.05), 8.2), (25.6, V(-3.2, -17, 2.9), V(-.3, 0, 1.05), 7.9), (31.2, V(-3.0, -17, 2.8), V(-.2, 0, 1.1), 7.5), (33.6, V(-3.2, -17, 3.0), V(-.2, 0, 1.1), 7.4), (35.3, V(-4.6, -16.5, 4.2), V(-.5, 0, .9), 8.8), (37.0, V(-5.6, -16, 4.6), V(-.6, 0, .9), 9.8)],
            [(37.0, V(-4.2, -17, 4.0), V(.1, 0, 1.1), 7.9), (42.2, V(-3.6, -17, 3.6), V(-.3, 0, 1.1), 7.5)], [(42.2, V(-2.0, -17, 1.4), V(0, 0, .55), 8.0), (44.95, V(-1.6, -17, 1.2), V(0, 0, .6), 7.7)], [(44.95, V(-1.6, -17, 4.6), V(0, 0, 1.3), 8.2), (50.9, V(-1.2, -17, 4.0), V(0, 0, .7), 7.2)]]

class Door:
    """a front door, seen by somebody who comes home"""
    def __init__(s, key):
        s.root = empty("door"); m = dict(d=plain("#e8604c", .6), p=plain("#dd5442", .6), w=plain(C["white"], .45), k=key); done(block((-3.02, -14, -30), (-2.0, 9, 30)), "slab", [m["d"]], s.root)
        for z0, z1 in ((-16, -4.6), (8.8, 24)): done(block((-3.14, -11.4, z0), (-3.0, 6.4, z1), .12, 3), "panel", [m["p"]], s.root); done(block((-3.24, -10.4, z0 + 1), (-3.05, 5.4, z1 - 1), .18, 4), "panel", [m["d"]], s.root)
        done(rod(2.45, (-3.35, 0, 0), (-2.9, 0, 0), 96, .12), "rose", [m["w"]], s.root); done(rod(1.45, (-3.9, 0, 5.6), (-2.9, 0, 5.6), 96, .15), "rose2", [m["w"]], s.root); done(rod(.62, (-5.2, 0, 5.6), (-3.8, 0, 5.6), 64, .1), "neck", [m["w"]], s.root); tube([(-5.0, 0, 5.6), (-5.1, -1.4, 5.62), (-5.05, -3.4, 5.6), (-4.95, -5.2, 5.5)], [.62, .60, .56, .54], 28, 10, m["w"], "lever", s.root)
    def show(s, on): [setattr(o, "hide_render", not on) for o in s.root.children_recursive]

class Film:
    def __init__(s, w, spp):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; s.lock, s.wood, s.last = Lock(), Wood(), Last(); s.door = Door(s.lock.m["right"]); s.cuts = cams(); back = plain(PLAN, 1.0, spec=0, emit=.42); paint(back, "#000000", PLAN, .72); s.floor = obj("sweep", *s.sweep(), back)
        sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = spp; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; sc.render.resolution_x = w; sc.render.resolution_y = int(round(w * 16 / 9)); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.render.use_persistent_data = True
        wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*mix("#ffffff", PLAN, .35), 1); bg.inputs[1].default_value = .62
        def area(loc, at, size, e, col="#ffffff"): l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = e; l.color = rgb(col); o = link(bpy.data.objects.new("a", l)); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
        area((-7, -9, 12), (0, 0, 1), 7, 1280, "#fff6e8"); area((9, -11, 5), (0, 0, 1), 9, 420, "#e8f2ff"); cam = bpy.data.cameras.new("c"); s.cam = link(bpy.data.objects.new("c", cam)); cam.lens = 85; cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 36; cam.clip_end = 300; sc.camera = s.cam
    @staticmethod
    def sweep():   # a floor that bends up into a wall, without an edge
        P = [(-60, -1.95)] + [(-60 + 66 * i / 6, -1.95) for i in range(1, 7)] + [(6 + 9 * math.sin(a), -1.95 + 9 * (1 - math.cos(a))) for a in np.linspace(.05, math.pi / 2, 24)] + [(15, 60)]; n = len(P); return [(x, y, z) for x in (-70, 70) for y, z in P], [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)]
    def total(s): return round(K.total * FPS)
    def look(s, t):
        for q, tr in enumerate(s.cuts):
            if t < tr[-1][0] or q == len(s.cuts) - 1: break
        i = max(0, min(len(tr) - 2, next((i for i in range(len(tr) - 1) if t < tr[i + 1][0]), len(tr) - 2))); a, b = tr[i], tr[i + 1]; p = K.seg(t, a[0], b[0]); p = K.soft(p) if len(tr) > 2 else p; f = lambda u, v: tuple(x + (y - x) * p for x, y in zip(u, v)); eye, at, wide = Vector(f(a[1], b[1])), Vector(f(a[2], b[2])), a[3] + (b[3] - a[3]) * p
        d = wide * s.cam.data.lens / 36; dirn = (at - eye).normalized(); s.cam.location = at - dirn * d; s.cam.rotation_euler = dirn.to_track_quat("-Z", "Y").to_euler(); s.cam.data.shift_y = -.10; return q
    def pose(s, n):
        t = n / FPS; w = K.word; q = s.look(t); s.cam.data.shift_y = -.04 if q == 0 else -.10; s.lock.show(False); s.wood.show(False); s.last.show(None); s.door.show(q == 0); s.floor.hide_render = q in (0, 5); full = dict(plug=1, low=1, up=1, high=0, under=0); bare = dict(plug=0, low=0, up=0, high=0, under=0)
        if q == 0:   # the key turns in the closed lock
            s.lock.pose(0, K.RIGHT, 0, "closed", 0, bare); s.lock.back.hide_render = s.lock.front.hide_render = True; s.lock.plug.rotation_euler = (math.radians(88 * K.back(K.soft(K.seg(t, w(0, "turn") - .15, w(0, "key") + .15)), .8)), 0, 0)
        elif q == 1:   # five pins hop as the key slides under them
            s.lock.pose(0, K.RIGHT, -5.6 + 5.6 * K.seg(t, 2.35, 4.75), "pins", 0, full)
        elif q == 2: s.lock.pose(t)
        elif q == 3: s.wood.pose(t)
        elif q == 4: s.last.show("arm")
        else: s.last.show("pocket"); s.last.pose(t)
        s.floor.location = (0, 0, (0, 0, 0, .35, -12, 0)[q])
    def shoot(s, n, path): s.pose(n); s.sc.render.filepath = path; bpy.ops.render.render(write_still=True)

def film(mode, *a):
    if mode == "sheet":
        from PIL import Image; out, w, spp, *ts = a; F = Film(int(w), int(spp)); print("built", flush=True); I = []
        for i, t in enumerate(ts): t0 = time.time(); p = f"/tmp/lock_{os.getpid()}_{i}.jpg"; F.shoot(round(float(t) * FPS), p); I.append(Image.open(p).convert("RGB")); print(t, round(time.time() - t0, 1), "s", flush=True)
        n = min(6, len(I)); W, H = I[0].size; S = Image.new("RGB", (W * n, H * -(-len(I) // n))); [S.paste(x, (W * (i % n), H * (i // n))) for i, x in enumerate(I)]; S.save(out, quality=90)
    else:
        part, out, w, spp = a; i, n = map(int, part.split("/")); os.makedirs(out, exist_ok=True); F = Film(int(w), int(spp)); N = F.total(); t0 = time.time()
        for k in range(N * i // n, N * (i + 1) // n): F.shoot(k, f"{out}/f_{k:05d}.jpg"); print(k, round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": film(*sys.argv[1:])
