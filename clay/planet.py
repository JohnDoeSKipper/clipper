"""The little planet: a whole story on one small round world. Nothing is ever cut: the planet turns, and the next place comes up over the horizon.
python film3d.py planet sheet <out.jpg> <width> <samples> <seconds ...>      python film3d.py planet frames <i/n> <outdir> <width> <samples>   (24 pictures a second)"""
import os, sys, time
from kit import *
FPS = 24; R = 5.0; HERE = os.path.dirname(os.path.abspath(__file__)); rad = math.radians
P = dict(grass="#74bf58", grass2="#66b14e", grass3="#88cc66", trunk="#8a5a3a", leaf="#3f9b4b", leaf2="#58b154", leaf3="#2f8552", white="#fffaf0", navy="#2b3f92", red="#e2453a", gold="#f3b534", black="#23222d", skin="#f5c49f", wood="#c98d54", wood2="#a56f3d", straw="#f2cf6b", bear="#8a5637", lettuce="#8fd14f", lettuce2="#c8ec8a", barn="#d9463c", cream="#fff0d0", grey="#b9bcc6")

# ---------- small helpers ----------
_m = {}
def mat(col, rough=.62, spec=.35, emit=0):
    k = (col, rough, spec, emit)
    if k not in _m: _m[k] = plain(P.get(col, col), rough, spec=spec, emit=emit)
    return _m[k]
def cl(x, a=0., b=1.): return max(a, min(b, x))
def soft(p): p = cl(p); return p * p * (3 - 2 * p)
def seg(t, a, d): return cl((t - a) / d)
def ramp(t, a, d, f=soft): return f(seg(t, a, d))
def back(p, s=1.7): p = cl(p) - 1; return 1 + (s + 1) * p ** 3 + s * p * p
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def wob(t, a, amp=1., f=5., d=4.): q = t - a; return amp * math.sin(q * f * 2 * math.pi) * math.exp(-q * d) if q > 0 else 0.
def geo(fill, material, name="part", parent=None, bevel=0., seg_=3, smooth=True, sharp=35):
    """one mesh from a function that fills a bmesh"""
    bm = bmesh.new(); fill(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me), parent)
    if bevel: m = o.modifiers.new("b", "BEVEL"); m.width = bevel; m.segments = seg_; m.limit_method = "ANGLE"; m.angle_limit = rad(40); bake(o)
    me = o.data; me.materials.clear(); me.materials.append(mat(material) if isinstance(material, str) else material); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    if smooth and sharp: me.set_sharp_from_angle(angle=rad(sharp))
    return o
def box(lo, hi, m, parent=None, bevel=.03, rot=None, name="box"):
    lo, hi = Vector(lo), Vector(hi); M = Matrix.Translation((lo + hi) / 2) @ (Euler(rot).to_matrix().to_4x4() if rot else Matrix()) @ Matrix.Diagonal((*(hi - lo), 1)); return geo(lambda bm: bmesh.ops.create_cube(bm, size=1, matrix=M), m, name, parent, bevel)
def rod(a, b, r, m, parent=None, r2=None, n=28, bevel=0., name="rod", smooth=True):
    a, b = Vector(a), Vector(b); d = b - a; M = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); return geo(lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length, matrix=M), m, name, parent, bevel, smooth=smooth)
def orb(r, loc, m, parent=None, scale=(1, 1, 1), rot=(0, 0, 0), sub=3, name="orb"): return ball(r, loc, scale, rot, sub, mat(m) if isinstance(m, str) else m, name, parent)
def lathe(prof, m, parent=None, n=40, flat=1., name="lathe"):
    V = [(math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r * flat, z) for r, z in prof for k in range(n)]; F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple((len(prof) - 1) * n + k for k in range(n))]; o = obj(name, V, F, mat(m) if isinstance(m, str) else m, True, parent); o.data.set_sharp_from_angle(angle=rad(50)); return o
def one(obs, name, parent=None):
    """many parts become one object that keeps all its colours (fast to repeat a thousand times)"""
    mats = []; bm = bmesh.new()
    for o in obs:
        t = o.data.copy(); t.transform(o.matrix_basis); idx = []
        for m in t.materials:
            if m not in mats: mats.append(m)
            idx.append(mats.index(m))
        for p in t.polygons: p.material_index = idx[p.material_index] if idx else 0
        bm.from_mesh(t); bpy.data.meshes.remove(t); bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; return link(bpy.data.objects.new(name, me), parent)

# ---------- standing on a ball ----------
def at(u, v, head=0., z=0., roll=0.):
    """u, v: how far from the middle of the scene, in units along the ground (u to the right, v towards us); head: 0 looks at us, 90 to the right"""
    r = math.hypot(u, v) / R; q = Quaternion((v, u, 0), r) if r > 1e-6 else Quaternion(); return Matrix.Rotation(roll, 4, "Y") @ q.to_matrix().to_4x4() @ Matrix.Rotation(rad(head), 4, "Z") @ Matrix.Translation((0, 0, R + z))
def face(u, v, tu=0., tv=0.): return math.degrees(math.atan2(tu - u, tv - v))

# ---------- people ----------
class Toy:
    """a little toy person: stiff arms and legs, a big head, a face that can change"""
    def __init__(s, coat="navy", trousers="white", boots="black", hair="#4a2f22", vest="white", cuff="red", hat="bicorne", plume=None, moust=None, skin="skin", trim="gold", size=.80, belly=1.0, apron=None):
        s.size = size; s.root = empty("toy"); s.hip = empty("hip", (0, 0, .52), s.root); s.chest = empty("chest", (0, 0, -.52), s.hip); s.parts = {}; b = []; w = belly
        b += [lathe([(.40 * w, .50), (.45 * w, .56), (.44 * w, .85), (.38 * w, 1.10), (.27, 1.28), (.14, 1.34)], coat, flat=.88)]
        if vest: b += [orb(1, (0, -.135, .86), vest, scale=(.27 * w, .30 * w, .40))]
        if apron: b += [orb(1, (0, -.10, .78), apron, scale=(.34 * w, .34 * w, .44))]
        if trim: b += [orb(.035, (0, -.445 * w + .035 * abs(k - 1), .74 + .14 * k), trim, sub=2) for k in range(3)] + [orb(1, (q * .40, 0, 1.17), trim, scale=(.17, .16, .055)) for q in (-1, 1)]
        if cuff: b += [tube([(math.sin(a) * .20, -math.cos(a) * .185, 1.30 - .03 * math.cos(a)) for a in np.linspace(.3, 2 * math.pi - .3, 14)], .062, seg=10, n=3, mat=mat(cuff), name="collar")]
        if hat == "bicorne": b += [orb(1, (q * .17, .30, .60), coat, scale=(.15, .10, .34), rot=(.22, 0, 0)) for q in (-1, 1)]     # coat tails
        s.body = one(b, "body", s.chest); s.legs, s.arms = [], []
        for q in (-1, 1):
            e = empty("leg", (q * .17, 0, .60), s.root); one([rod((0, 0, .02), (0, 0, -.34), .135, trousers, r2=.125), rod((0, 0, -.26), (0, 0, -.54), .150, boots, r2=.128, bevel=.02), orb(1, (0, -.07, -.525), boots, scale=(.155, .235, .10))], "leg", e); s.legs.append(e)
            e = empty("arm", (q * .37, 0, 1.17), s.chest); one([tube([(0, 0, .02), (q * .05, 0, -.22), (q * .06, -.02, -.44)], [.115, .112, .105], seg=16, n=4, mat=mat(coat)), rod((q * .058, -.018, -.38), (q * .064, -.022, -.47), .125, cuff or coat, bevel=.02), orb(.105, (q * .066, -.025, -.55), skin)], "arm", e); s.arms.append(e)
        s.head = empty("head", (0, 0, 1.30), s.chest); h = [orb(.50, (0, 0, .42), skin, scale=(1.0, .94, .98), sub=4), orb(.085, (0, -.485, .35), "#e9a883", scale=(1, .9, .95))] + [orb(.10, (q * .49, .02, .38), skin, scale=(.6, .9, 1.1)) for q in (-1, 1)] + [orb(1, (q * .27, -.385, .26), "#f0a58c", scale=(.075, .03, .05), rot=(0, 0, q * .5)) for q in (-1, 1)]
        if hair: h += [orb(.515, (0, .055, .455), hair, scale=(1.0, .95, .98), sub=4)] + [tube([(x, -.36, .80), (x + .03, -.475, .66), (x + .07, -.49, .57)], [.07, .06, .02], seg=8, n=4, mat=mat(hair)) for x in (-.18, -.06, .06)] + [orb(.10, (q * .455, -.10, .36), hair, scale=(.5, .9, 1.5)) for q in (-1, 1)]
        if moust: h += [tube([(0, -.50, .245), (q * .11, -.50, .235), (q * .24, -.455, .27)], [.045, .06, .012], seg=10, n=4, mat=mat(moust)) for q in (-1, 1)]
        s.skull = one(h, "skull", s.head); s.hat = empty("hat", (0, 0, .74), s.head); s.make_hat(hat, plume, trim)
        dark = "black"; E = s.parts; X = .175; Y = -.462; Z = .47
        def part(name, f): e = empty(name, (0, 0, 0), s.head); one(f(), name, e); E[name] = e
        part("dot", lambda: [orb(1, (q * X, Y, Z), dark, scale=(.058, .03, .082)) for q in (-1, 1)] + [orb(.019, (q * X + .02, Y - .027, Z + .035), "white", sub=2) for q in (-1, 1)])
        part("wide", lambda: [orb(1, (q * (X + .01), Y + .035, Z + .02), "white", scale=(.135, .06, .16)) for q in (-1, 1)] + [orb(1, (q * (X + .01), Y - .020, Z + .01), dark, scale=(.050, .022, .062)) for q in (-1, 1)])
        arc = lambda q, bend: tube([(q * X - .075, Y - .005, Z - bend * .5), (q * X, Y - .018, Z + bend * .5), (q * X + .075, Y - .005, Z - bend * .5)], .022, seg=8, n=5, mat=mat(dark))
        part("happy", lambda: [arc(q, .075) for q in (-1, 1)]); part("shut", lambda: [arc(q, -.05) for q in (-1, 1)])
        s.brows = [empty("brow", (q * X, Y - .012, Z + .20), s.head) for q in (-1, 1)]; [tube([(-.085, 0, 0), (0, -.012, .012), (.085, 0, 0)], [.022, .032, .022], seg=8, n=4, mat=mat(hair if hair else "white"), name="browm", parent=e) for e in s.brows]; my = .145
        if moust: my = .12
        part("line", lambda: [tube([(-.07, -.462, my), (0, -.474, my), (.07, -.462, my)], .018, seg=8, n=4, mat=mat(dark))]); part("smile", lambda: [tube([(-.11, -.447, my + .035), (0, -.474, my - .025), (.11, -.447, my + .035)], .020, seg=8, n=6, mat=mat(dark))]); part("frown", lambda: [tube([(-.09, -.448, my - .035), (0, -.474, my + .02), (.09, -.448, my - .035)], .020, seg=8, n=6, mat=mat(dark))])
        part("oh", lambda: [orb(1, (0, -.448, my), "#5a1f22", scale=(.062, .035, .075))]); part("yell", lambda: [orb(1, (0, -.430, my - .01), "#5a1f22", scale=(.125, .050, .125)), orb(1, (0, -.452, my - .075), "#e8685f", scale=(.075, .035, .045))])
        def laugh():
            o = orb(1, (0, 0, 0), "#5a1f22", scale=(.155, .05, .15), sub=4)
            for v in o.data.vertices: v.co.z = min(v.co.z, .012)
            o.location = (0, -.434, my + .05); return [o, orb(1, (0, -.452, my - .045), "#e8685f", scale=(.09, .035, .045))]
        part("laugh", laugh); s.pose()
    def make_hat(s, kind, plume, trim):
        if kind == "bicorne":
            b = ball(1, sub=5)
            for v in b.data.vertices:
                x, y, z = v.co; X, Y = x * .86, y * .43 * (1 - .22 * x * x); up = z > 0; Z = (abs(z) ** .85 * .56 if up else z * .16) - .20 * abs(x) ** 2.3
                if up: Z -= .13 * math.exp(-(Y / .10) ** 2) * (1 - abs(x) ** 3)
                v.co = X, Y * (1 + .10 * cl(Z / .5)), Z
            b.data.update(); b.data.polygons.foreach_set("use_smooth", [True] * len(b.data.polygons)); b.data.materials.append(mat("black", .8, .2)); H = [b]
            H += [orb(1, (-.30, -.415, .20), c, scale=(r, .03, r)) for c, r in (("navy", .115), ("white", .080), ("red", .044))]; [setattr(o, "location", (0, -.018 * i, 0)) for i, o in enumerate(H[1:])]
            if trim: H.append(tube([(math.cos(a) * .80, -.12, math.sin(a) * .50 - .20 * abs(math.cos(a) * .93) ** 2.3 + .04) for a in np.linspace(.12, math.pi - .12, 26)], .035, seg=8, n=3, mat=mat(trim)))
            if plume: H += [tube([(-.30, -.30, .30), (-.36, -.26, .72), (-.24, -.18, .98)], [.06, .115, .03], seg=12, n=6, mat=mat(plume))]
        elif kind == "straw": H = [lathe([(.80, -.02), (.82, .02), (.44, .07), (.40, .24), (.30, .36), (.10, .40)], "straw"), tube([(math.cos(a) * .435, math.sin(a) * .435, .10) for a in np.linspace(0, 2 * math.pi, 30)], .035, seg=8, n=2, mat=mat("red"))]
        else: return
        one(H, "hatm", s.hat)
    def pose(s, M=None, leg=(0, 0), arm=((0, 8), (0, 8)), lean=0, tilt=0, bob=0, head=(0, 0, 0), eyes="dot", brow=(0, 0), mouth="line", squash=0, hat=0, hatturn=0, lie=0, show=True):
        """leg, arm: degrees forward (left, right); arm = (forward, out to the side)"""
        if M is not None: s.root.matrix_world = M @ Matrix.Translation((0, 0, bob)) @ Matrix.Rotation(rad(lie), 4, "X") @ Matrix.Diagonal((s.size * (1 + squash * .5), s.size * (1 + squash * .5), s.size * (1 - squash), 1))
        s.hip.rotation_euler = (rad(lean), rad(tilt), 0); s.head.rotation_euler = (rad(head[1]), rad(head[2]), rad(head[0]))
        for e, a in zip(s.legs, leg): e.rotation_euler = (rad(-a), 0, 0)
        for e, q, (f, o) in zip(s.arms, (1, -1), arm): e.rotation_euler = (rad(-f), rad(q * o), 0)
        for n, e in s.parts.items(): vis(e, show and n in (eyes, mouth))
        for e, q in zip(s.brows, (1, -1)): e.location.z = .67 + .07 * brow[0]; e.rotation_euler = (0, rad(q * brow[1]), 0)
        s.hat.location.z = .74 + hat; s.hat.rotation_euler = (rad(-6), rad(hatturn), 0)
def vis(e, on):
    for o in e.children_recursive:
        if o.type == "MESH": o.hide_render = not on
def tree(e, on): vis(e, on)
def runlegs(g, a=52): q = math.sin(g * 2 * math.pi); return (a * q, -a * q)
def walk(g, a=30): q = math.sin(g * 2 * math.pi); return dict(leg=(a * q, -a * q), arm=((-a * q, 8), (a * q, 8)), bob=.05 * abs(math.cos(g * 2 * math.pi)))

# ---------- rabbits ----------
class Herd:
    COL = ("#fffaf2", "#f3dcb8", "#d9a873", "#96623f", "#b3afb3", "#fffaf2", "#e9c795")
    def __init__(s, n=300, size=.60, seed=3):
        s.n, s.size = n, size; r = random.Random(seed); s.M = []
        for i, c in enumerate(s.COL):
            lite = "#fffaf2"; pink = "#f3a7a0"; body = [orb(1, (0, .10, .36), c, scale=(.33, .42, .34), rot=(-.25, 0, 0), sub=3), orb(1, (0, -.16, .34), lite if i % 7 != 0 else c, scale=(.22, .20, .25), sub=3), orb(.13, (0, .52, .28), lite, sub=2)] + [orb(1, (q * .22, .16, .20), c, scale=(.17, .27, .20), sub=2) for q in (-1, 1)] + [orb(1, (q * .20, -.02, .055), c, scale=(.09, .21, .06), sub=2) for q in (-1, 1)] + [orb(1, (q * .11, -.27, .10), c, scale=(.065, .10, .11), sub=2) for q in (-1, 1)]
            sit = one(body, "sit"); run = one([orb(1, (0, .05, .34), c, scale=(.27, .52, .25), rot=(.05, 0, 0), sub=3), orb(.13, (0, .60, .40), lite, sub=2)] + [orb(1, (q * .16, .46, .20), c, scale=(.085, .30, .085), rot=(-.45, 0, 0), sub=2) for q in (-1, 1)] + [orb(1, (q * .13, -.42, .20), c, scale=(.065, .26, .065), rot=(.45, 0, 0), sub=2) for q in (-1, 1)], "run"); H = []
            for tip in (.10, 1.05):
                E = []
                for q in (-1, 1): d = Vector((q * (.10 + .05 * (tip < .5)), math.sin(tip) * .62, math.cos(tip) * .62)); a = Vector((q * .10, .03, .17)); E += [tube([a, a + d * .5, a + d], [.07, .105, .05], seg=10, n=5, flat=.5, up=(0, 1, 0), mat=mat(c)), tube([a + d * .15 + Vector((0, -.045, .02)), a + d * .5 + Vector((0, -.052, .02)), a + d * .85 + Vector((0, -.040, .02))], [.03, .06, .02], seg=8, n=4, flat=.4, up=(0, 1, 0), mat=mat(pink))]
                H.append(one([orb(1, (0, 0, 0), c, scale=(.255, .27, .235), sub=3), orb(1, (0, -.21, -.055), lite, scale=(.15, .10, .10), sub=2), orb(.038, (0, -.305, -.015), pink, sub=2)] + [orb(1, (q * .125, -.215, .055), "black", scale=(.040, .028, .052), sub=2) for q in (-1, 1)] + [orb(.013, (q * .125 + .012, -.240, .075), "white", sub=1) for q in (-1, 1)] + E, "rhead"))
            s.M.append((sit.data, run.data, H[0].data, H[1].data)); [bpy.data.objects.remove(o) for o in (sit, run, *H)]
        s.r = [dict(c=(i * 5 + i // 7) % 7, a=r.random(), z=r.random(), ph=r.random(), sp=.85 + .3 * r.random(), sc=.85 + .3 * r.random()) for i in range(n)]; s.b = [link(bpy.data.objects.new("rb", s.M[q["c"]][0])) for q in s.r]; s.h = [link(bpy.data.objects.new("rh", s.M[q["c"]][2])) for q in s.r]; s.used = set()
    def start(s): s.used = set()
    def end(s):
        for i in range(s.n): s.b[i].hide_render = s.h[i].hide_render = i not in s.used
    def put(s, i, M, run=False, ears=0, pitch=0, yaw=0, nod=0, sq=0, scale=1.):
        if i >= s.n: return
        r = s.r[i]; k = s.size * r["sc"] * scale; s.used.add(i); d = s.M[r["c"]]; b, h = s.b[i], s.h[i]; b.data = d[1 if run else 0]; h.data = d[3 if ears else 2]; M = M @ Matrix.Diagonal((k * (1 + sq * .4), k * (1 + sq * .4), k * (1 - sq), 1)) @ Matrix.Translation((0, 0, .3)) @ Matrix.Rotation(rad(pitch), 4, "X") @ Matrix.Translation((0, 0, -.3)); b.matrix_world = M
        h.matrix_world = M @ Matrix.Translation((0, -.50 if run else -.27, .56 if run else .70)) @ Matrix.Rotation(rad(yaw), 4, "Z") @ Matrix.Rotation(rad(nod - (.6 * pitch if run else 0)), 4, "X")
    def hop(s, i, M, t, high=.55, every=.36, **k):
        """one jump after the other: M is where it is on the ground"""
        r = s.r[i]; p = (t / every + r["ph"]) % 1; a = .74
        if p < a: q = p / a; s.put(i, M @ Matrix.Translation((0, 0, high * 4 * q * (1 - q))), run=True, ears=1, pitch=24 * (2 * q - 1), **k)
        else: q = (p - a) / (1 - a); s.put(i, M, sq=.22 * math.sin(q * math.pi), ears=1, **k)

# ---------- things ----------
def treeball(h=1.0, m="leaf"): return one([rod((0, 0, -.1), (0, 0, .5 * h), .075, "trunk", r2=.055), orb(.42 * h, (0, 0, .82 * h), m, scale=(1, 1, .92)), orb(.28 * h, (.24 * h, -.05, .66 * h), m), orb(.25 * h, (-.24 * h, .02, .70 * h), m)], "tree")
def fir(h=1.0, m="leaf3"): return one([rod((0, 0, -.1), (0, 0, .3 * h), .07, "trunk")] + [rod((0, 0, (.22 + .32 * k) * h), (0, 0, (.75 + .32 * k) * h), (.42 - .10 * k) * h, m, r2=.03, bevel=.02) for k in range(3)], "fir")
def flower(c): return one([rod((0, 0, -.05), (0, 0, .13), .012, "leaf2", n=6)] + [orb(.036, (math.cos(a) * .048, math.sin(a) * .048, .14), c, scale=(1, 1, .5), sub=1) for a in np.linspace(0, 2 * math.pi, 6)[:-1]] + [orb(.028, (0, 0, .15), "gold", sub=1)], "flower")
def tuft(m="grass2"): return one([rod((x, y, -.04), (x * 2.2, y * 2.2, .17 + .05 * k), .026, m, r2=.004, n=6) for k, (x, y) in enumerate(((0, 0), (.05, .01), (-.045, .02), (.01, -.05)))], "tuft")
def stone(s_=1.): o = orb(.16 * s_, (0, 0, .03), "grey", scale=(1.2, 1, .7), sub=2); return o
def meadow():
    """three greens with clean edges, painted on the ball itself"""
    m = bpy.data.materials.new("meadow"); m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .9; b.inputs["Specular IOR Level"].default_value = .12; tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .62; no.inputs["Detail"].default_value = 1.2; no.inputs["Roughness"].default_value = .42; cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (*rgb(P["grass2"]), 1); e[1].position = 1; e[1].color = (*rgb(P["grass3"]), 1)
    for x, c in ((.435, "grass2"), (.441, "grass"), (.585, "grass"), (.591, "grass3")): q = e.new(x); q.color = (*rgb(P[c]), 1)
    K.new(tc.outputs["Object"], no.inputs["Vector"]); K.new(no.outputs["Fac"], cr.inputs[0]); K.new(cr.outputs[0], b.inputs["Base Color"]); return m
def lettuce(r=.3, parent=None, tight=1.0):
    """a head of lettuce with wavy leaves"""
    L = [orb(r * .62, (0, 0, r * .60), "lettuce2", scale=(1, 1, .95))]
    for ring, (n, open_, h, m) in enumerate(((5, .28 * tight, 1.18, "lettuce2"), (7, .62 * tight, 1.12, "lettuce"), (8, 1.05 * tight, 1.0, "#7cc84a"))):
        for j in range(n):
            a = 2 * math.pi * (j + .5 * (ring % 2)) / n; V = []; F = []; U, W = 7, 9
            for i in range(U):
                b = i / (U - 1); out = open_ * (.35 + .75 * b ** 1.4); d = .30 + .55 * math.sin(min(1.57, b * 1.9)) * (.55 + open_ * .55); wide = (.34 + .42 * math.sin(b * 2.3)) * (1 + .1 * ring)
                for k in range(W): c = k / (W - 1) * 2 - 1; wv = .075 * math.sin(c * 9 + j) * b ** 2; V.append((c * wide * r, (-d - out * .35 * b + .20 * c * c + wv) * r, (h * b ** .85 * (1 - .10 * open_ * b) - .12 * c * c * b + wv) * r))
            F = [(i * W + k, i * W + k + 1, (i + 1) * W + k + 1, (i + 1) * W + k) for i in range(U - 1) for k in range(W - 1)]; o = obj("leaf", V, F, mat(m, .55)); o.matrix_basis = Matrix.Rotation(a, 4, "Z"); o.data.transform(o.matrix_basis); o.matrix_basis = Matrix(); L.append(o)
    return one(L, "lettuce", parent)
def leafbit(r=.22, parent=None):
    V = [(c * r * .7 * math.sin(.35 + b * 2.5), -b * r * 1.6, .10 * r * math.sin(c * 6 + b * 5) + .25 * r * b * b) for b in np.linspace(0, 1, 8) for c in np.linspace(-1, 1, 7)]; return obj("leafbit", V, [(i * 7 + k, i * 7 + k + 1, i * 7 + k + 8, i * 7 + k + 7) for i in range(7) for k in range(6)], mat("lettuce", .55), True, parent)
def flag(parent, cols, h=1.7, w=.72, dn=.46):
    """a flag that can wave"""
    e = empty("flag", (0, 0, 0), parent); one([rod((0, 0, 0), (0, 0, h), .028, "wood2", n=12), orb(.05, (0, 0, h + .02), "gold", sub=2)], "pole", e); c = empty("cloth", (0, 0, h - .04), e); W = 18; V = [(w * i / W, 0, -dn * j / 4) for i in range(W + 1) for j in range(5)]; F = [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(W) for j in range(4)]; o = obj("cloth", V, F, mat(cols[0], .8, .1), True, c)
    for x in cols[1:]: o.data.materials.append(mat(x, .8, .1))
    for q, p in enumerate(o.data.polygons): p.material_index = min(len(cols) - 1, (q // 4) * len(cols) // W)
    e["w"] = w; return e, o
def wave(o, t, amp=.09, w=.72):
    for v in o.data.vertices: v.co.y = amp * v.co.x / w * math.sin(v.co.x * 9 - t * 9)
    o.data.update()
def tent(a, b, r=.62, h=1.15):
    n = 16; V = [(math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r, 0) for k in range(n)] + [(math.cos(2 * math.pi * k / n) * r * .92, math.sin(2 * math.pi * k / n) * r * .92, h * .42) for k in range(n)] + [(0, 0, h)]; F = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]; o = obj("tent", V, F, mat(a, .8), False); o.data.materials.append(mat(b, .8)); [setattr(p, "material_index", (q % n) // 2 % 2) for q, p in enumerate(o.data.polygons)]
    return one([o, geo(lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=3, radius1=.22, radius2=.0, depth=.62, matrix=Matrix.Translation((0, -r * .93, .28)) @ Matrix.Diagonal((1, .25, 1, 1))), "black", smooth=False), rod((0, 0, h - .03), (0, 0, h + .22), .02, "wood2", n=8), orb(.05, (0, 0, h + .24), "gold", sub=2)], "tent")

class Bear:
    """Russia"""
    def __init__(s):
        s.root = empty("bear"); s.lean = empty("lean", (0, 0, 0), s.root); c = "bear"; one([orb(1, (0, 0, .72), c, scale=(.62, .54, .68), sub=4), orb(1, (0, -.20, .66), "#c99a6b", scale=(.42, .40, .50), sub=4)] + [orb(1, (q * .30, -.10, .10), c, scale=(.22, .30, .16)) for q in (-1, 1)], "bbody", s.lean); s.head = empty("bh", (0, -.05, 1.30), s.lean)
        one([orb(1, (0, 0, .30), c, scale=(.50, .45, .43), sub=4), orb(1, (0, -.38, .20), "#e0b98c", scale=(.20, .16, .14)), orb(.065, (0, -.53, .25), "black", scale=(1.2, .8, .8))] + [orb(.15, (q * .40, .0, .60), c, scale=(1, .6, 1)) for q in (-1, 1)] + [rod((0, 0, .52), (0, 0, .92), .36, "#5b4a86", r2=.42, bevel=.06), orb(.09, (0, -.41, .74), "gold", scale=(1, .4, 1))], "bheadm", s.head); s.eyes = one([orb(1, (q * .17, -.415, .36), "black", scale=(.05, .03, .065), sub=2) for q in (-1, 1)], "beyes", s.head)
        s.sad = one([tube([(q * .17 - .06, -.43, .37 - q * .02), (q * .17, -.445, .335), (q * .17 + .06, -.43, .37 + q * .02)], .02, seg=8, n=4, mat=mat("black")) for q in (-1, 1)], "bsad", s.head); s.arms = [empty("ba", (q * .52, -.06, 1.02), s.lean) for q in (-1, 1)]; [one([tube([(0, 0, 0), (q * .10, -.06, -.26), (q * .10, -.10, -.50)], [.17, .165, .15], seg=14, n=4, mat=mat(c))], "bam", e) for e, q in zip(s.arms, (-1, 1))]; s.flag, s.cloth = flag(None, ["white"], 2.35, .85, .60)

class Horse:
    def __init__(s, parent):
        s.root = empty("horse", (0, 0, 0), parent); c = "#fff6ea"; m = "#e0b060"; s.body = empty("hb", (0, 0, 0), s.root); one([orb(1, (0, 0, 1.0), c, scale=(.62, .34, .36), sub=4), tube([(.42, 0, 1.12), (.70, 0, 1.45), (.78, 0, 1.66)], [.26, .20, .17], seg=16, n=5, mat=mat(c)), orb(1, (.94, 0, 1.66), c, scale=(.30, .165, .165), rot=(0, .45, 0)), orb(1, (1.14, 0, 1.55), "#f0c4ae", scale=(.11, .125, .11))] + [orb(1, (.76, q * .09, 1.90), c, scale=(.045, .04, .10)) for q in (-1, 1)] + [orb(.032, (.95, q * .150, 1.76), "black", sub=2) for q in (-1, 1)] + [orb(.11, (.42 + .07 * k, 0, 1.38 + .13 * k), m, scale=(1, .55, 1)) for k in range(5)] + [tube([(-.60, 0, 1.12), (-.86, 0, 1.0), (-.90, 0, .60)], [.08, .12, .03], seg=10, n=5, mat=mat(m)), tube([(.30, math.cos(a) * .37, 1.02 + math.sin(a) * .39) for a in np.linspace(0, 2 * math.pi, 18)], .04, seg=8, n=2, mat=mat("red"))], "horse", s.body); s.legs = [empty("hl", (x, q * .17, .88), s.root) for x in (.36, -.38) for q in (-1, 1)]
        for e in s.legs: one([rod((0, 0, .05), (0, 0, -.74), .095, c, r2=.075), rod((0, 0, -.70), (0, 0, -.88), .085, "#6b4a35", r2=.10, bevel=.02)], "hleg", e)
    def gait(s, g, a=34):
        for i, e in enumerate(s.legs): e.rotation_euler = (0, rad(a * math.sin(2 * math.pi * (g + (0, .5, .5, 0)[i]))), 0)
        s.body.location.z = .05 * abs(math.sin(2 * math.pi * g))
class Coach:
    """the emperor's carriage, seen from its side; the door is open"""
    def __init__(s, parent):
        s.root = empty("coach", (0, 0, 0), parent); s.box = empty("cbox", (0, 0, 0), s.root); g = "#2f8a6d"; g2 = "#23715a"
        def shell(bm):   # a round-cornered body with a doorway and two windows
            P_ = [(-.98, .62), (-.70, .45), (.70, .45), (.98, .62), (1.02, 1.95), (-1.02, 1.95)]; f = [bm.verts.new((x, -.52, z)) for x, z in P_]; b = [bm.verts.new((x, .52, z)) for x, z in P_]; bm.faces.new(f); bm.faces.new(b[::-1]); [bm.faces.new((f[(i + 1) % 6], f[i], b[i], b[(i + 1) % 6])) for i in range(6)]
        o = geo(shell, g, "shell", None, 0); cutters = [box((-.36, -.9, .52), (.36, .30, 1.78), "black", bevel=0)] + [box((x, -.9, 1.20), (x + .36, .9, 1.72), "black", bevel=0) for x in (-.88, .52)]
        for c in cutters: m = o.modifiers.new("c", "BOOLEAN"); m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.object = c
        bpy.context.view_layer.update(); bake(o); [bpy.data.objects.remove(c) for c in cutters]; o.data.materials.clear(); o.data.materials.append(mat(g)); o.data.materials.append(mat("#3a2330", .9)); [setattr(p, "use_smooth", False) for p in o.data.polygons]; [setattr(p, "material_index", 1) for p in o.data.polygons if abs(p.center.y) < .515 and abs(p.center.x) < .97 and .47 < p.center.z < 1.93]
        gold = lambda P_, r=.032: tube(P_, r, seg=8, n=1, mat=mat("gold"), cap=False); one([o, box((-1.14, -.62, 1.93), (1.14, .62, 2.06), g2, bevel=.05), orb(1, (0, 0, 2.06), g2, scale=(1.0, .55, .16)), gold([(-.36, -.54, .50), (-.36, -.54, 1.80), (.36, -.54, 1.80), (.36, -.54, .50), (-.36, -.54, .50)])] + [gold([(x, -.54, 1.20), (x, -.54, 1.72), (x + .36, -.54, 1.72), (x + .36, -.54, 1.20), (x, -.54, 1.20)]) for x in (-.88, .52)] + [orb(.09, (q * 1.02, -.50, 2.16), "gold") for q in (-1, 1)] + [box((-.95, -.36, .36), (.95, .36, .46), "wood2", bevel=.03), box((1.02, -.40, .80), (1.42, .40, .92), "wood2", bevel=.03)], "coachm", s.box)
        s.door = empty("door", (.36, -.54, 0), s.box); one([box((0, -.05, .52), (.70, 0, 1.78), g, bevel=.02), box((.10, -.065, 1.20), (.60, -.02, 1.66), "#a8dcea", bevel=.01), orb(.045, (.60, -.09, 1.02), "gold", sub=2)], "doorm", s.door); s.wheels = []
        for x, r in ((-.78, .52), (.86, .40)):
            for y in (-.60, .60): e = empty("wheel", (x, y, r), s.root); one([tube([(math.cos(a) * r, 0, math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 33)], .055, seg=10, n=1, mat=mat("gold"), cap=False)] + [rod((-math.cos(a) * r, 0, -math.sin(a) * r), (math.cos(a) * r, 0, math.sin(a) * r), .028, "gold", n=8) for a in np.linspace(0, math.pi, 5)[:-1]] + [rod((0, -.08, 0), (0, .08, 0), .10, "red", bevel=.02)], "wheelm", e); s.wheels.append((e, r))
        one([rod((1.0, 0, .45), (2.55, 0, .80), .035, "wood2", n=10)], "shaft", s.root); s.horse = Horse(s.root); s.horse.root.location = (2.45, 0, 0)
    def roll(s, d):
        for e, r in s.wheels: e.rotation_euler = (0, d / r, 0)
        s.horse.gait(d / 1.5)

def crate(parent):
    """a rabbit cage made of boards, with a door of bars that swings up"""
    e = empty("crate", (0, 0, 0), parent); W, D, H = .52, .40, .82; a, b = "wood", "wood2"; q = .035; B = [box((-W, -D, 0), (W, D, .06), b, bevel=.012), box((-W, -D, H - .06), (W, D, H), a, bevel=.012)] + [box((-W, D - .05, .07 + k * .23), (W, D, .28 + k * .23), a, bevel=.012) for k in range(3)] + [box((x - q, -D, .07 + k * .23), (x + q, D, .28 + k * .23), a, bevel=.012) for k in range(3) for x in (-W + q, W - q)] + [box((x - .05, -D - .03, 0), (x + .05, -D + .05, H), b, bevel=.012) for x in (-W + .05, W - .05)]; one(B, "cratem", e)
    d = empty("cdoor", (0, -D - .035, H - .05), e); one([rod((x, 0, -.02), (x, 0, -.70), .026, "straw", n=10) for x in np.linspace(-W + .16, W - .16, 5)] + [box((-W + .08, -.03, z - .035), (W - .08, .03, z + .035), "straw", bevel=.01) for z in (-.03, -.70)], "cdoorm", d); return e, d

def barn():
    prof = [(-.95, 0), (.95, 0), (.95, .92), (.62, 1.40), (0, 1.72), (-.62, 1.40), (-.95, .92)]; V = [(x, -.7, z) for x, z in prof] + [(x, .7, z) for x, z in prof]; n = len(prof); o = obj("barnw", V, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat("barn"), False); roof = []
    for (x0, z0), (x1, z1) in zip([(1.08, .82), (.66, 1.50), (0, 1.86), (-.66, 1.50)], [(.66, 1.50), (0, 1.86), (-.66, 1.50), (-1.08, .82)]): a = math.atan2(z1 - z0, x1 - x0); L = math.hypot(x1 - x0, z1 - z0); roof.append(box((-L / 2 - .03, -.84, -.045), (L / 2 + .03, .84, .045), "#7a4a4e", bevel=.015)); roof[-1].data.transform(Matrix.Translation(((x0 + x1) / 2, 0, (z0 + z1) / 2)) @ Matrix.Rotation(-a, 4, "Y"))
    W = "cream"; return one([o, *roof, box((-.36, -.745, 0), (.36, -.70, .82), W, bevel=.01), box((-.30, -.76, .05), (.30, -.72, .76), "#b53a31", bevel=.01), box((-.03, -.775, .05), (.03, -.73, .76), W, bevel=.005), box((-.17, -.74, 1.06), (.17, -.70, 1.36), W, bevel=.01), box((-.12, -.755, 1.11), (.12, -.71, 1.31), "black", bevel=.005)], "barn")
class Mill:
    def __init__(s, parent): s.root = empty("mill", (0, 0, 0), parent); one([rod((0, 0, 0), (0, 0, 1.55), .50, "cream", r2=.34, bevel=.02), lathe([(.40, 1.52), (.30, 1.74), (.05, 1.95)], "#7a4a4e"), box((-.13, -.50, 0), (.13, -.42, .42), "wood2", bevel=.01)], "millm", s.root); s.sails = empty("sails", (0, -.42, 1.50), s.root); one([box((-.028, -.03, 0), (.028, .01, 1.05), "wood2", bevel=0, rot=None)] + [box((.03, -.02, .22), (.27, 0, 1.03), "white", bevel=.005)], "s0", s.sails); m = s.sails.children[0].data; [setattr(link(bpy.data.objects.new("s", m), s.sails), "rotation_euler", (0, k * math.pi / 2, 0)) for k in (1, 2, 3)]
def fence(n=9, gap=.42):
    """posts and rails that follow the ground"""
    P_ = []; f = lambda i: (i - (n - 1) / 2) * gap / R; pt = lambda a, z: ((R + z) * math.sin(a), 0, (R + z) * math.cos(a) - R); P_ += [rod(pt(f(i), -.05), pt(f(i), .46), .045, "white", bevel=.01, n=10) for i in range(n)]; P_ += [tube([pt(f(i), z) for i in range(n)], .03, seg=8, n=2, mat=mat("white")) for z in (.18, .36)]; return one(P_, "fence")
def basket(parent): return one([lathe([(.20, 0), (.27, .22), (.29, .26), (.25, .26), (.18, .06)], "straw"), *[orb(.10, (math.cos(a) * .13, math.sin(a) * .13, .28), "lettuce") for a in np.linspace(0, 2 * math.pi, 6)[:-1]], orb(.12, (0, 0, .33), "lettuce2")], "basket", parent)
def arrow3(parent, m): o = obj("arrow", [(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 2)], m, True, parent); return o
def bend_arrow(o, C, p, w=.34, lift=(.35, 1.3), gone=0):
    """an arrow on the ground along the points C, drawn up to the part p"""
    me = o.data; L = max(2, int(len(C) * p)); Q = C[min(L - 2, int(L * gone)):L]; L = len(Q); V = []; F = []; tip = 1.25; base = lift
    ln = [0]; [ln.append(ln[-1] + (Q[i] - Q[i - 1]).length) for i in range(1, L)]; T = ln[-1]
    for i, c in enumerate(Q):
        d = (Q[min(i + 1, L - 1)] - Q[max(0, i - 1)]).normalized(); n = c.normalized(); s_ = d.cross(n).normalized(); left = T - ln[i]; ww = w if left > tip else w * 2.5 * max(.0, left / tip); lift = base[0] + (base[1] - base[0]) * soft((ln[i] + gone * 9) / 4.5); up = n * (R + lift); V += [up - s_ * ww, up + s_ * ww, n * (R + lift - .09) - s_ * ww, n * (R + lift - .09) + s_ * ww]
    for i in range(L - 1): a = 4 * i; b = a + 4; F += [(a, a + 1, b + 1, b), (a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1)]
    m = me.materials[0]; me.clear_geometry(); me.from_pydata([tuple(v) for v in V], [], F); me.update(); me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))


class Hero:
    """one farm rabbit, close enough to see it think"""
    def __init__(s, size=1.0):
        c, lite, pink = "#e9c795", "#fffaf2", "#f3a7a0"; s.size = size; s.root = empty("hero"); one([orb(1, (0, .10, .36), c, scale=(.33, .42, .34), rot=(-.25, 0, 0), sub=5), orb(1, (0, -.16, .34), lite, scale=(.22, .20, .25), sub=4), orb(.13, (0, .52, .28), lite, sub=4)] + [orb(1, (q * .22, .16, .20), c, scale=(.17, .27, .20), sub=4) for q in (-1, 1)] + [orb(1, (q * .20, -.02, .055), c, scale=(.09, .21, .06), sub=4) for q in (-1, 1)] + [orb(1, (q * .11, -.27, .10), c, scale=(.065, .10, .11), sub=4) for q in (-1, 1)], "hbody", s.root)
        s.head = empty("hh", (0, -.27, .70), s.root); one([orb(1, (0, 0, 0), c, scale=(.265, .27, .235), sub=5), orb(1, (0, -.205, -.055), lite, scale=(.155, .11, .10), sub=4), orb(.040, (0, -.312, -.010), pink, sub=3)], "hhead", s.head); s.ears = []
        for q in (-1, 1): e = empty("he", (q * .10, .03, .17), s.head); one([tube([(0, 0, 0), (q * .03, .02, .31), (q * .06, .03, .62)], [.07, .108, .045], seg=20, n=8, flat=.5, up=(0, 1, 0), mat=mat(c)), tube([(q * .012, -.045, .10), (q * .035, -.034, .32), (q * .055, -.012, .54)], [.03, .062, .02], seg=14, n=8, flat=.4, up=(0, 1, 0), mat=mat(pink))], "hear", e); s.ears.append(e)
        s.parts = {}
        def part(n, L): e = empty(n, (0, 0, 0), s.head); one(L, n, e); s.parts[n] = e
        part("dot", [orb(1, (q * .128, -.218, .058), "black", scale=(.043, .028, .056), sub=4) for q in (-1, 1)] + [orb(.015, (q * .128 + .014, -.245, .080), "white", sub=3) for q in (-1, 1)]); part("wide", [orb(1, (q * .130, -.215, .064), "black", scale=(.064, .034, .080), sub=4) for q in (-1, 1)] + [orb(.026, (q * .130 + .020, -.247, .094), "white", sub=3) for q in (-1, 1)] + [orb(.012, (q * .130 - .018, -.250, .036), "white", sub=2) for q in (-1, 1)])
        part("blink", [tube([(q * .128 - .045, -.236, .055), (q * .128, -.250, .035), (q * .128 + .045, -.236, .055)], .013, seg=8, n=6, mat=mat("black")) for q in (-1, 1)]); part("shut", [tube([(q * .055, -.300, -.072), (q * .028, -.312, -.085), (0, -.316, -.062)], .009, seg=8, n=5, mat=mat("black")) for q in (-1, 1)])
        part("open", [orb(1, (0, -.268, -.108), "#7a2a2c", scale=(.075, .045, .070), sub=4), orb(1, (0, -.292, -.140), "#f0807a", scale=(.045, .026, .030), sub=3), box((-.030, -.322, -.085), (.030, -.295, -.040), "white", bevel=.006)])
    def pose(s, M, yaw=0, nod=0, tip=0, ears=(6, 6), eyes="dot", mouth="shut", sq=0, bob=0):
        s.root.matrix_world = M @ Matrix.Translation((0, 0, bob)) @ Matrix.Diagonal((s.size * (1 + sq * .5), s.size * (1 + sq * .5), s.size * (1 - sq), 1)); s.head.rotation_euler = (rad(nod), rad(tip), rad(yaw))
        for e, q, a in zip(s.ears, (-1, 1), ears): e.rotation_euler = (rad(-abs(a) * .5), rad(q * a), 0)
        for n, e in s.parts.items(): vis(e, n in (eyes, mouth))

# ---------- the story ----------
D110 = rad(110)
class Film:
    def __init__(s, w, spp):
        from film3d import Clock
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; C = s.C = Clock(os.path.join(HERE, "../pilots/work/dionysus_four.json")); om = 1.12; T0 = 5.88; L1 = om * T0; s.om, s.T0 = om, T0
        s.lam = dict(camp=L1 + D110); [s.lam.__setitem__(b, s.lam[a] + D110) for a, b in (("camp", "cages"), ("cages", "field"), ("field", "coach"), ("coach", "farm"), ("farm", "last"))]; l = s.lam; s.gen = rad(56)
        s.turns = [(0, 0, om), (T0, L1, om), (6.62, l["camp"], 0), (14.42, l["camp"], 0), (15.10, l["cages"], 0), (17.18, l["cages"], 0), (17.86, l["field"], 0), (22.06, l["field"], 0), (22.56, l["field"] + s.gen, 0), (24.02, l["field"] + s.gen, 0), (24.52, l["field"], 0), (36.40, l["field"], 0), (37.12, l["coach"], 0), (40.62, l["coach"], 0), (41.40, l["farm"], 0), (51.02, l["farm"], 0), (51.86, l["last"], 0), (56.4, l["last"], 0), (62.0, l["last"] + .9, .28)]
        k = C; # (seconds, where we look: right, up; how many units fit in the width; round, up in degrees; sky above, sky below)
        A = ("#ffb489", "#ffe3bf"); B = ("#8fd9ea", "#e2f7f3"); Y = ("#ffd27a", "#fff1cc"); F = ("#86cff2", "#dff5fb"); O = ("#ffa98a", "#ffe0c6"); S_ = ("#ffd873", "#fff4cb"); E_ = ("#c3b0f0", "#ffd3c4")
        s.cams = [(0, .10, 5.70, 4.1, 62, 8, A), (4.45, .10, 5.70, 3.8, 58, 8, A), (5.05, -.5, 4.15, 9.6, 24, 17, A), (5.80, -.5, 4.10, 9.9, 20, 17, A), (6.62, .35, 5.6, 6.0, 0, 9, B), (9.6, .40, 5.6, 5.7, 0, 9, B), (11.4, .45, 5.6, 5.8, 0, 8, B), (12.2, -.10, 5.65, 5.9, 0, 8, B), (14.42, -.18, 5.7, 5.8, 0, 8, B), (15.10, 0, 5.35, 6.4, 0, 13, Y), (16.4, 0, 5.35, 6.0, 0, 13, Y), (17.18, 0, 5.1, 6.9, 0, 16, Y), (17.86, 0, 4.0, 10.6, 0, 33, F), (20.40, 0, 4.1, 9.8, 0, 33, F), (21.20, 0, 5.55, 5.0, 0, 13, F), (22.06, 0, 5.6, 4.7, 0, 12, F), (22.56, 0, 5.55, 4.9, 0, 9, F), (24.02, 0, 5.6, 4.6, 0, 9, F), (24.52, 0, 5.35, 4.8, 0, 12, F), (26.2, 0, 5.4, 4.5, 0, 11, F), (28.2, 0, 5.85, 4.5, 0, 11, F), (28.95, 0, 5.85, 4.6, 0, 11, F), (29.6, 0, 5.4, 7.0, 0, 20, F),
                  (30.5, 0, 5.3, 7.4, 0, 24, F), (31.5, 0, 4.2, 10.4, 0, 52, F), (34.3, 0, 4.2, 10.0, 0, 52, F), (35.0, 0, 4.15, 10.9, 0, 52, F), (36.3, 0, 4.15, 10.8, 0, 52, F), (37.12, .45, 5.65, 6.6, 0, 11, O), (38.3, .45, 5.7, 5.6, 0, 11, O), (39.1, .40, 5.7, 5.5, 0, 11, O), (39.8, .35, 5.6, 6.8, 0, 12, O), (40.62, .45, 5.6, 6.8, 0, 12, O), (41.40, 0, 5.35, 6.9, 0, 15, S_), (44.6, 0, 5.4, 6.4, 0, 14, S_), (45.30, .02, 5.28, 4.5, 0, 6, S_), (50.05, .05, 5.30, 4.2, 0, 6, S_), (50.5, -.62, 5.12, 2.9, 0, 7, S_), (51.02, -.62, 5.12, 2.75, 0, 7, S_), (51.86, .1, 5.5, 5.4, 0, 14, E_), (55.9, .1, 5.5, 5.0, 0, 14, E_), (58.3, 0, 1.6, 14.6, 0, 14, E_), (62, 0, 1.5, 15.2, 0, 14, E_)]
        s.build(); sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = spp; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; sc.render.resolution_x = w; sc.render.resolution_y = int(round(w * 16 / 9)); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.render.use_persistent_data = True
        wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; N = wd.node_tree.nodes; K = wd.node_tree.links; bg = N["Background"]; sky = N.new("ShaderNodeBackground"); mixs = N.new("ShaderNodeMixShader"); lp = N.new("ShaderNodeLightPath"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); s.ramp = N.new("ShaderNodeMix"); s.ramp.data_type = "RGBA"; mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .25; mr.inputs[2].default_value = 1.0
        K.new(tc.outputs["Window"], sp.inputs[0]); K.new(sp.outputs[1], mr.inputs[0]); K.new(mr.outputs[0], s.ramp.inputs[0]); K.new(s.ramp.outputs[2], sky.inputs[0]); K.new(lp.outputs["Is Camera Ray"], mixs.inputs[0]); K.new(bg.outputs[0], mixs.inputs[1]); K.new(sky.outputs[0], mixs.inputs[2]); K.new(mixs.outputs[0], N["World Output"].inputs[0]); bg.inputs[0].default_value = (.93, .97, 1.0, 1); bg.inputs[1].default_value = .80
        lt = bpy.data.lights.new("sun", "SUN"); lt.energy = 2.7; lt.angle = .22; lt.color = rgb("#fff3dc"); o = link(bpy.data.objects.new("sun", lt)); o.rotation_euler = Vector((.62, .80, -1.05)).to_track_quat("-Z", "Y").to_euler(); cam = bpy.data.cameras.new("c"); s.cam = link(bpy.data.objects.new("c", cam)); cam.lens = 70; cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 36; cam.clip_end = 400; cam.dof.use_dof = True; sc.camera = s.cam
    def total(s): return round(s.C.total * FPS)

    def build(s):
        r = random.Random(11); s.ground = orb(R, (0, 0, 0), meadow(), sub=7, name="ground"); s.herd = Herd(346); s.hero = Hero(1.15); s.nap = Toy(); s.nap2 = Toy(); G = s.G = {}; l = s.lam; end = l["last"] + 2.4
        s.ber = Toy(coat="#3d7f8f", hair="#7a5a3c", hat=None); s.gens = [Toy(hair="#ece8dd", moust="#ece8dd", plume="red", belly=1.15, cuff="gold"), Toy(coat="#2f6f58", hair="#5a3a26", plume="white", belly=1.0), Toy(coat="#7a3550", hair="#c98f4a", moust="#c98f4a", plume="gold", belly=1.25, cuff="gold")]; s.farmer = Toy(coat="#5a9e58", trousers="#5b7fb0", vest=None, cuff=None, hat="straw", moust="#7a4a2c", trim=None, apron="#e9d3a4", belly=1.12)
        cl_ = one([orb(.42, (0, 0, 0), "white", scale=(1.2, .9, .8)), orb(.33, (.48, .05, -.06), "white"), orb(.30, (-.48, .02, -.08), "white"), orb(.24, (.84, 0, -.14), "white"), orb(.22, (-.80, 0, -.15), "white")], "cloud"); s.clouds = []
        for i in range(34): lam = -1.5 + i * (end + 1.5) / 34 + r.uniform(-.1, .1); v = -r.uniform(.30, 1.0); o = link(bpy.data.objects.new("cloud", cl_.data)); s.clouds.append((o, lam, v, r.uniform(2.1, 3.2), r.uniform(.55, .95)))
        cl_.hide_render = True
        def place(g, o, u, v, head=0, z=0, k=1.): o.parent = G[g]; o.matrix_basis = at(u, v, head, z) @ Matrix.Diagonal((k, k, k, 1)); return o
        for g in l: G[g] = empty("place_" + g)
        for u, v, a, b in ((-2.75, -1.5, "white", "navy"), (-1.35, -2.7, "white", "red"), (2.9, -2.0, "white", "navy"), (1.5, -3.2, "white", "navy")): place("camp", tent(a, b), u, v, r.uniform(-20, 20), k=1.15)
        s.flags = [flag(G["camp"], ["navy", "white", "red"], 2.1, .80, .52), flag(G["camp"], ["navy", "white", "red"], 1.9, .80, .52)]; place("camp", s.flags[0][0], -1.55, -1.15); place("camp", s.flags[1][0], 2.35, -1.35); place("camp", one([rod((0, 0, 0), (0, 0, .30), .60, "red", bevel=.03, n=48), rod((0, 0, -.01), (0, 0, .05), .625, "gold", bevel=.015, n=48), rod((0, 0, .26), (0, 0, .315), .625, "gold", bevel=.015, n=48)], "drum"), -.35, 0)
        s.bear = Bear(); s.sign = empty("sign"); one([rod((0, 0, -.55), (0, 0, .75), .030, "wood2", n=12), rod((0, -.03, 1.10), (0, .03, 1.10), .46, "gold", n=56, bevel=.02), rod((0, -.055, 1.10), (0, .0, 1.10), .40, "cream", n=56, bevel=.01), orb(1, (0, -.06, .98), "#7a4a2c", scale=(.17, .03, .145)), *[orb(1, (q * .075, -.06, 1.24), "#7a4a2c", scale=(.045, .025, .155), rot=(0, q * .22, 0)) for q in (-1, 1)], *[orb(1, (q * .06, -.088, 1.01), "white", scale=(.022, .012, .03), sub=2) for q in (-1, 1)]], "signm", s.sign)
        cols = ["red", "gold", "white", "#4b7be0", "#ff9fb0"]; s.conf = [(box((-.04, -.004, -.026), (.04, .004, .026), cols[i % 5], bevel=0), r.uniform(-3, 3), r.uniform(-1.6, .8), r.random(), r.uniform(2, 6)) for i in range(64)]
        em, dm = crate(None); em.location = (0, 0, -900); em_, dm_ = [[o for o in e.children if o.type == "MESH"][0].data for e in (em, dm)]; s.crates = []; rows = [(-.30, 9, z, 0) for z in (0, .84, 1.68)] + [(-2.4, 8, z, 0) for z in (.84, 1.68)]
        for v, n, z, sh in rows:
            for i in range(n):
                u = (i - (n - 1) / 2) * 1.16; e = empty("crate"); d = empty("cdoor", dm.location, e); link(bpy.data.objects.new("cm", em_), e); link(bpy.data.objects.new("dm", dm_), d); place("cages", e, u, v, r.uniform(-3, 3), z); s.crates.append((u, v, z, d))
        s.whip = obj("whip", [(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 2)], mat("#4a2415"), True); s.arrows = [arrow3(None, mat("red", .5)) for _ in (0, 1)]; s.coach = Coach(None); s.shaft = [c for c in s.coach.root.children if c.name.startswith("shaft")][0]; bpy.data.objects.remove(s.shaft)
        place("farm", barn(), -1.95, -1.75, 14, k=1.15); s.mill = Mill(G["farm"]); place("farm", s.mill.root, 2.15, -2.1, -8, k=1.1); place("farm", fence(8), -2.35, -.55); place("farm", fence(7), 2.35, -.75); le = lettuce(.30); s.beds = []
        for v in (1.55, 2.45):
            for i in range(7): o = link(bpy.data.objects.new("lt", le.data)); place("farm", o, (i - 3) * .82, v + .12 * math.sin(i * 2), r.uniform(0, 360), k=r.uniform(.85, 1.1)); s.beds.append(o)
        le.hide_render = True; s.basket = basket(None); s.big = empty("walkinglettuce"); b = lettuce(.86, s.big, .42); b.location = (0, 0, .34); s.biglegs = []
        for q in (-1, 1): e = empty("bl", (q * .20, 0, .55), s.big); one([rod((0, 0, 0), (0, 0, -.32), .125, "white"), rod((0, 0, -.24), (0, 0, -.50), .145, "black", bevel=.02), orb(1, (0, -.07, -.49), "black", scale=(.15, .225, .10))], "blm", e); s.biglegs.append(e)
        s.bighat = empty("bighat", (0, 0, 1.30), s.big); link(bpy.data.objects.new("bh", s.nap.hat.children[0].data), s.bighat); s.bighat.scale = (1.15,) * 3; lf = leafbit(.24); s.leaves = [link(bpy.data.objects.new("lf", lf.data)) for _ in range(46)]; lf.hide_render = True; place("last", box((-.42, -.36, 0), (.42, .36, .52), "wood", bevel=.03), 0, -.15, 8); s.lastbasket = place("last", basket(None), 1.05, .1, k=1.5); s.moon = orb(.8, (4.6, 14, 11.3), mat("#fff3c4", .9, 0, .9), sub=4)
        # flowers, trees and stones, all around the way the story takes
        kinds = [flower("white"), flower("#ffd84d"), flower("#ff9fb0"), tuft("grass2"), tuft("grass3"), stone(1), stone(.7), treeball(1.25, "leaf"), treeball(1.0, "leaf2"), fir(1.2, "leaf3"), fir(1.45, "leaf")]; meshes = [k.data for k in kinds]; [bpy.data.objects.remove(k) for k in kinds]; s.strips = {}; clear = [(l["camp"], .80), (l["cages"], .85), (l["field"], .75), (l["field"] + s.gen, .45), (l["coach"], .85), (l["farm"], .95), (l["last"], .75)]
        for i in range(2100):
            lam = r.uniform(-1.9, end); v = math.asin(r.uniform(-.95, .95)); q = r.random(); k = r.choice((0, 0, 1, 2)) if q < .36 else r.choice((3, 4)) if q < .72 else r.choice((5, 6)) if q < .78 else r.choice((7, 8, 9, 10)) if q < .90 else r.choice((0, 1, 2)); big = 7 <= k <= 10; near = any(math.hypot((lam - a) * math.cos(v), v) < b for a, b in clear)
            if big and (near or v > -.30): continue
            if k in (5, 6) and (near or -.2 < v < .5): continue
            if k < 5 and near and r.random() < .45: continue
            g = round(lam / .4); e = s.strips.get(g) or s.strips.setdefault(g, empty("strip")); o = link(bpy.data.objects.new("flora", meshes[k]), e); z = r.uniform(.8, 1.25) * (1 if k < 7 or k > 10 else r.uniform(.8, 1.15)); o.matrix_basis = Matrix.Rotation(lam - g * .4, 4, "Y") @ Matrix.Rotation(v, 4, "X") @ Matrix.Translation((0, 0, R)) @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z") @ Matrix.Diagonal((z, z, z, 1))

    # ----- one moment -----
    def theta(s, t):
        K = s.turns; i = max(0, min(len(K) - 2, next((j for j in range(len(K) - 1) if t < K[j + 1][0]), len(K) - 2))); (a, p, u), (b, q, v) = K[i], K[i + 1]; h = b - a; x = cl((t - a) / h); return (2 * x ** 3 - 3 * x ** 2 + 1) * p + (x ** 3 - 2 * x ** 2 + x) * h * u + (-2 * x ** 3 + 3 * x ** 2) * q + (x ** 3 - x ** 2) * h * v
    def look(s, t):
        K = s.cams; i = max(0, min(len(K) - 2, next((j for j in range(len(K) - 1) if t < K[j + 1][0]), len(K) - 2))); a, b = K[i], K[i + 1]; p = seg(t, a[0], b[0] - a[0]); p = soft(p); x, z, w, az, el = [a[j] + (b[j] - a[j]) * p for j in range(1, 6)]; tgt = Vector((x, 0, z)); d = w * s.cam.data.lens / 36; o = Vector((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))); s.cam.data.dof.focus_distance = d - .2; s.cam.data.dof.aperture_fstop = (1.6 if w < 5 else 2.4) if not 44.8 < t < 51.6 else 5; s.cam.location = tgt + o * d; s.cam.rotation_euler = (-o).to_track_quat("-Z", "Y").to_euler()
        for n, (c1, c2) in ((7, (a[6][0], b[6][0])), (6, (a[6][1], b[6][1]))): s.ramp.inputs[n].default_value = (*mix(rgb(c1), rgb(c2), p), 1)
    def pose(s, n):
        t = n / FPS; C = s.C; th = s.theta(t); s.look(t); s.t = t; W = lambda k: C(k); H = s.herd; H.start()
        S = {g: a - th for g, a in s.lam.items()}; on = lambda g: abs(S[g]) < 1.80
        for g, e in s.G.items(): e.matrix_world = Matrix.Rotation(S[g], 4, "Y"); vis(e, on(g))
        s.ground.rotation_euler = (0, -th % (2 * math.pi), 0)
        for g, e in s.strips.items(): a = g * .4 - th; e.matrix_world = Matrix.Rotation(a, 4, "Y"); [setattr(o, "hide_render", abs(a) > 2.2) for o in e.children]
        for o, lam, v, h, k in s.clouds: a = lam - th + .03 * t; o.hide_render = abs(a) > 1.8; o.matrix_world = Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(v, 4, "X") @ Matrix.Translation((0, 0, R + h)) @ Matrix.Rotation(-a * .85, 4, "Y") @ Matrix.Rotation(-v * .8, 4, "X") @ Matrix.Diagonal((k, k, k, 1))
        off = lambda e: vis(e, False); [off(x) for x in (s.bear.flag, s.nap.root, s.nap2.root, s.ber.root, s.farmer.root, s.hero.root, s.bear.root, s.sign, s.big, s.coach.root, s.coach.horse.root, *[g.root for g in s.gens])]
        for o in (s.whip, *s.arrows, s.basket, *s.leaves, *[c[0] for c in s.conf]): o.hide_render = True
        s.moon.hide_render = t < 55; s.moon.scale = (ramp(t, 55, .5),) * 3; N = s.nap; at_ = lambda g, u, v, h=0, z=0: at(u, v, h, z, S[g]); blink = "shut" if (t * 24) % 74 < 3 else "dot"
        # 1. running for his life
        if t < 6.7:
            a0 = -max(0, th - s.om * s.T0) if t > s.T0 else 0; g = t * 2.7; back_ = ramp(t, W("0:running") - .1, .25) * (1 - ramp(t, W("0:life") + .25, .2)); wild = .5 + .5 * math.sin(t * 17); vis(s.nap2.root, True); s.nap2.pose(at(0, 0, 90, 0, a0), leg=runlegs(g, 58), arm=((34 * math.sin(g * 6.283), 118 + 16 * math.sin(t * 19)), (-34 * math.sin(g * 6.283), 118 - 16 * math.sin(t * 19))), lean=13, bob=.13 * abs(math.sin(g * 2 * math.pi)), head=(-52 * back_, -4, 4 * math.sin(t * 19)), eyes="wide", mouth="yell", brow=(1, 14), hat=.05 + .06 * abs(math.sin(g * 2 * math.pi)), hatturn=5 * math.sin(t * 13)); t1 = W("1") - .30
            for i, r in enumerate(H.r):
                if i >= 250: break
                far = 1.75 + 8.6 * r["a"] ** .85; u = -(far + max(0, (t1 + .75 - t)) * (6.5 + 5 * r["a"]) * r["sp"]); lat = (r["z"] - .5) * (1.5 + 1.15 * min(6.5, far))
                if u > -8.4: H.hop(i, at(u, 0, 0, 0, a0) @ Matrix.Translation((0, 0, -R)) @ Matrix.Rotation(lat / R, 4, "X") @ Matrix.Rotation(rad(90 + 14 * (r["ph"] - .5)), 4, "Z") @ Matrix.Translation((0, 0, R)), t, .6, .33)
        # 2. Russia is beaten; a party
        if on("camp") and 5.8 < t < 15.2:
            for (e, o), q in zip(s.flags, (0, 1.4)): wave(o, t + q, .10, .80)
            hit = W("2:beaten"); fall = ramp(t, hit + .05, .45, lambda p: soft(p)); vis(N.root, True); seeB = ramp(t, W("2:chief") - .15, .25); nod_ = sum(math.sin(cl((t - W("2:hunt") + .1 - .22 * j) / .22) * math.pi) for j in (0, 1)); N.pose(at_("camp", -.35, 0, 6, .30), arm=((0, 10), (62 + 6 * math.sin(t * 2), -14)), head=(34 * -seeB + 6 * math.sin(t * 1.1) * (1 - seeB) + 20 * ramp(t, hit - .35, .2) * (1 - ramp(t, W("2:To") - .2, .3)), -6 + 14 * nod_, 0), eyes=blink if t < W("2:rabbit") else "happy", mouth="smile" if t < W("2:rabbit") else "laugh", brow=(.4, -8), bob=.02 * math.sin(t * 3), squash=.03 * math.sin(t * 3))
            b = s.bear; vis(b.root, True); lean = -62 * fall + 8 * math.sin(cl((t - hit - .5) / .4) * math.pi); b.root.matrix_world = at_("camp", 1.38, -.05, -20, 0) @ Matrix.Translation((0, .55 * fall, .22 * math.sin(fall * math.pi) - .02)) @ Matrix.Diagonal((1.08, 1.08, 1.08, 1)); b.lean.rotation_euler = (rad(-.36 * lean if False else lean * -.0), 0, 0); b.lean.rotation_euler = (rad(-22 * fall), rad(3 * math.sin(t * 2.2)), 0); b.lean.location = (0, 0, -.16 * fall + .02 * math.sin(t * 2.4)); up = ramp(t, hit + .62, .4, lambda p: back(p)); s.bear.head.rotation_euler = (rad(20 * fall), rad(5 * math.sin(t * 9) * fall * (1 - ramp(t, hit + .9, .6))), 0); b.arms[0].rotation_euler = (rad(-12), rad(14 + 20 * fall), 0); b.arms[1].rotation_euler = (rad(-14 - 60 * up), rad(-14 - 50 * up), 0); b.sad.hide_render = fall < .5; b.eyes.hide_render = fall >= .5; vis(b.flag, up > .02); b.flag.matrix_world = at_("camp", 2.12, .12, 0, -2.0 * (1 - up)) @ Matrix.Rotation(rad(-14 + 5 * math.sin(t * 5)), 4, "Y"); wave(b.cloth, t, .10, .85)
            u = -4.9 + 3.36 * ramp(t, W("2:To") + .05, 1.15, lambda p: p * (2 - p) if p < 1 else 1); go = t < W("2:To") + 1.05
            if t > W("2:To"):
                q = s.ber; vis(q.root, True); pop = ramp(t, W("2:plans") + .15, .32, lambda p: back(p, 2.4)); w_ = walk(t * 2.4, 36) if go else dict(leg=(0, 0), arm=((0, 8), (0, 8)), bob=.05 * abs(math.sin(t * 6)) * pop); w_["arm"] = (w_["arm"][0], (155 * pop, -6 + 5 * math.sin(t * 6) * pop)); M = at_("camp", u, .35, 62 if go else 24); q.pose(M, **w_, head=(20 if not go else 0, -4, 5 * math.sin(t * 6) * pop), eyes="happy" if pop > .1 else blink, mouth="laugh" if pop > .1 else "smile", brow=(.6, 0)); vis(s.sign, pop > .02); s.sign.matrix_world = M @ Matrix.Translation((.42 if not go else .42, -.18, 1.62 + .10 * abs(math.sin(t * 6)))) @ Matrix.Rotation(rad(-8 + 9 * math.sin(t * 6)), 4, "Y") @ Matrix.Diagonal((pop, pop, pop, 1))
            for o, x, y, ph, f in s.conf:
                q = t - W("2:To") - .1 - .5 * ph
                if 0 < q < 3.3: o.hide_render = False; o.matrix_world = at_("camp", x + .2 * math.sin(q * f), y, 0, 0) @ Matrix.Translation((0, 0, 4.4 - 1.75 * q)) @ Euler((q * f * 2, q * f * 1.3, ph * 6)).to_matrix().to_4x4(); o.hide_render = 4.4 - 1.75 * q < .02
        # 3. the cages open
        if on("cages") and 14.3 < t < 18:
            t0 = W("3:cages") + .06
            for i, (u, v, z, d) in enumerate(s.crates):
                j = ((i * 7) % 11) * .035; o_ = ramp(t, t0 + j, .30, lambda p: back(p)); d.rotation_euler = (rad(-118 * o_), 0, 0); q = t - t0 - .16 - j; r = H.r[300 + i]; h = 26 * math.sin(t * 2.4 + i * 1.7)
                if q < 0: H.put(300 + i, at_("cages", u, v - .05, 0, z + .07 + .03 * abs(math.sin(t * 5 + i))), yaw=h, scale=.92)
                else:   # out it jumps, and on it hops
                    side = (u * .35 + 1.1 * (r["a"] - .5)) * q; p = cl(q / .34); zz = z * (1 - p * p) + 1.1 * p * (1 - p) * 2 if q < .34 else 0; M = at_("cages", u + side, v + .3 + 3.4 * q, 12 * (r["a"] - .5), zz); H.put(300 + i, M, run=True, ears=1, pitch=30 * (2 * p - 1), scale=.95) if q < .34 else H.hop(300 + i, M, t, .5, .32)
        # 4-7. the field
        if on("field") and 17 < t < 37.6: s.field(t, S, W, H, N, at_, blink)
        # 8. the carriage
        if 36.42 <= t < 42: s.ride(t, S, W, H, N, at_)
        # 9-11. the farm
        if on("farm") and 40.5 < t < 52: s.farmyard(t, S, W, H, at_, blink)
        # 12. dinner in the evening
        if on("last") and t > 50.9: s.supper(t, S, W, H, N, at_, blink)
        H.end(); bpy.context.view_layer.update()

    def field(s, t, S, W, H, N, at_, blink):
        see = W("4:runs"); run = W("4:run") - .1; boots, legs, coat = W("5:boots"), W("5:legs"), W("5:coat"); crack = W("6:swings") + .06; split = W("6:So") - .05; close = W("6:and") - .15; plan = W("7") - .05; ga = 2.39996; heap = []
        for a, rr, z, ta in [(q * a, .80, 0, boots - .30 + .07 * k) for k, (q, a) in enumerate(((1, 62), (-1, 70), (1, 118), (-1, 125), (1, 178)))] + [(a, .98, 0, boots + .45 + .06 * k) for k, a in enumerate((-26, 24, -48, 95, -98, 150, -150))] + [(a, .72, .46, legs - .12 + .06 * k) for k, a in enumerate((78, -84, 128, -132, 178))] + [(a, 1.42, 0, legs - .05 + .05 * k) for k, a in enumerate((0, 35, -38, 72, -75, 108, -112, 145, -148, 180))] + [(a, 1.12, .44, legs + .30 + .05 * k) for k, a in enumerate((48, -52, 100, -104, 155, -158))] + [(a, .74, .92, coat - .15 + .06 * k) for k, a in enumerate((70, -74, 125, -128, 180))] + [(a, 1.92, 0, coat - .30 + .04 * k) for k, a in enumerate(range(-160, 200, 26))] + [(a, .66, 1.36, coat + .16 + .07 * k) for k, a in enumerate((92, -96, 178))] + [(178, .16, 2.02, coat + .42)]: heap.append((rr, z, rad(a), ta))
        for i, r in enumerate(H.r):
            if i >= 285: break
            an = i * ga; d0 = 1.95 + .335 * math.sqrt(i) * .98 + .15 * (r["a"] - .5); u, v = math.sin(an) * d0, math.cos(an) * d0; hd = r["ph"] * 360
            if t < crack and i >= 70 and 2.9 < u < 6.9 and -1.3 < v < 2.6: continue
            if i < len(heap): rr, zz, a2, ta = heap[i]; hu, hv = math.sin(a2) * rr, math.cos(a2) * rr
            if t < run + .3 * r["a"]:   # they sit; then every head turns to him
                q = seg(t, see + .28 * r["a"], .20); w = (face(u, v) - hd + 180) % 360 - 180; b = ramp(t, see + .35 + .3 * r["z"], .28); H.put(i, at_("field", u, v, hd + w * b, .22 * math.sin(b * math.pi)), yaw=max(-85, min(85, w * (1 - b))) * soft(q) + (1 - q) * 22 * math.sin(t * 1.5 + i), nod=(1 - q) * (10 + 12 * math.sin(i + t * 2)))
            elif t < crack + .02:   # at him!
                q = t - run - .3 * r["a"]
                if i < len(heap):
                    wait = 2.05 + .16 * (i % 6); wu, wv = math.sin(an) * wait, math.cos(an) * wait; p1 = cl(q / 1.15); go = .55 + .12 * math.hypot(hu - wu, hv - wv); p = seg(t, ta - go, go); jump = seg(t, ta - .30, .30) if zz else 0; x, y = u + (wu - u) * p1, v + (wv - v) * p1; x, y = x + (hu - x) * p, y + (hv - y) * p
                    if p == 0 and p1 == 1: H.put(i, at_("field", x, y, face(x, y), .09 * abs(math.sin(t * 6 + i))), yaw=12 * math.sin(t * 2 + i))
                    elif p < 1 and not jump: H.hop(i, at_("field", x, y, face(u, v, hu, hv) if p == 0 else face(wu, wv, hu, hv)), t, .45, .34)
                    elif jump and jump < 1: H.put(i, at_("field", x, y, face(hu, hv), zz * jump + .55 * math.sin(jump * math.pi)), run=True, ears=1, pitch=-20 + 40 * jump)
                    else: top = zz > 2; H.put(i, at_("field", hu, hv, 6 if top else face(hu, hv) + 25 * math.sin(i), zz + (.0 if top else .05) * abs(math.sin(t * 7 + i)) + (.03 * math.sin(t * 9) if top else 0)), nod=(4 if top else -14) + 8 * math.sin(t * 6 + i), yaw=14 * math.sin(t * 3 + i))
                else:
                    stop = 2.15 + .27 * math.sqrt(max(0, i - len(heap))) + .3 * r["z"]; d = max(stop, d0 - 1.55 * r["sp"] * q); x, y = math.sin(an) * d, math.cos(an) * d; H.hop(i, at_("field", x, y, face(x, y)), t, .4, .36) if d > stop + .01 else H.put(i, at_("field", x, y, face(x, y), .07 * abs(math.sin(t * 6 + i))), yaw=12 * math.sin(t * 2 + i))
            else:
                side = -1 if i % 2 else 1; ring = 2.7 + .245 * math.sqrt(i) + .4 * r["z"]; ru, rv = math.sin(an) * ring, math.cos(an) * ring; bu, bv = side * (3.5 + 3.3 * r["a"]), (r["z"] - .5) * 5.4; k = (r["a"] * 5.3 + r["z"] * 2.7) % 1; cu, cv = side * (1.05 + 3.5 * r["a"] ** .8), (r["z"] - .5) * (1.3 + 3.2 * r["a"])
                if t < split + .25 * k:   # the whip throws them all off
                    if i < len(heap): a0, b0, z0 = hu, hv, zz
                    else: st = 2.15 + .27 * math.sqrt(i - len(heap)) + .3 * r["z"]; a0, b0, z0 = math.sin(an) * st, math.cos(an) * st, 0
                    q = seg(t, crack + (.0 if i < len(heap) else .15) + .10 * r["a"], .55); x, y = a0 + (ru - a0) * (1 - (1 - q) ** 2), b0 + (rv - b0) * (1 - (1 - q) ** 2); H.put(i, at_("field", x, y, face(x, y), z0 * (1 - q) + (1.5 if i < len(heap) else .5) * math.sin(q * math.pi) * (.6 + .6 * r["z"])), run=0 < q < 1, ears=1 if 0 < q < 1 else 0, pitch=-30 * math.sin(q * math.pi), yaw=0 if q < 1 else 20 * math.sin(t * 5 + i))
                elif t < close + .30 * k: q = seg(t, split + .25 * k, close - split - .1); x, y = ru + (bu - ru) * q, rv + (bv - rv) * q; H.hop(i, at_("field", x, y, face(ru, rv, bu, bv)), t, .45, .32) if q < 1 else H.put(i, at_("field", bu, bv, face(bu, bv)))
                else:
                    q = seg(t, close + .30 * k, 1.75); x, y = bu + (cu - bu) * q, bv + (cv - bv) * q; H.hop(i, at_("field", x, y, face(bu, bv, cu, cv)), t, .45, .32) if q < 1 else H.put(i, at_("field", cu, cv, face(cu, cv), .06 * abs(math.sin(t * 6 + i))), yaw=10 * math.sin(t * 3 + i))
        # the emperor
        if t < 36.42:
            vis(N.root, True); k = dict(eyes=blink, mouth="smile", brow=(.3, -6), arm=((0, 10), (62, -14)), head=(10 * math.sin(t * 1.2), -5, 0))
            if t > W("4:at") - .1: k = dict(eyes="wide", mouth="oh", brow=(1, 12), arm=((20, 34), (20, 34)), head=(0, -6, 0), hat=.10 * math.sin(cl((t - W("4:at") + .1) / .3) * math.pi))
            if t > 24.0:
                up = ramp(t, boots - .4, .3) * 45 + ramp(t, legs - .3, .3) * 45 + ramp(t, coat - .3, .3) * 40; k = dict(eyes="wide", mouth="oh" if t < coat else "yell", brow=(1, 14), arm=((20, 30 + up), (20, 30 + up)), head=(14 * math.sin(t * 5), 22 - 20 * ramp(t, coat - .3, .4), 0), tilt=4 * math.sin(t * 9) * (t > boots), bob=.03 * abs(math.sin(t * 9)))
            if t > crack - .1: tt = t - crack; k = dict(eyes="dot" if t < close else "wide", mouth="yell" if t < split + .4 else "oh", brow=(-.6, -18) if t < split + .4 else (1, 12), arm=((30, 50), (165, 25)) if t < split + .3 else ((40, 60), (40, 60)), head=(0 if t < close else 55 * math.sin((t - close) * 5.2), 0, 0), tilt=6 * math.sin(tt * 10) if t < split + .3 else 0)
            if t > plan: k = dict(eyes="shut" if t > W("7:plan") else "wide", mouth="frown", brow=(.8, 14), arm=((10, 14), (150 * ramp(t, W("7:battle"), .3), 6)), head=(0, 14 * ramp(t, W("7:plan") - .1, .3), 0))
            N.pose(at_("field", 0, 0, 0), **k)
        if crack - .15 < t < split + .35:
            w = (t - crack) * 2 * math.pi * 1.5; k = min(1, seg(t, crack - .15, .3)) * (1 - seg(t, split + .1, .25)); Pt = []; M = at_("field", 0, 0, 0)
            for j in range(14): a = w - .30 * j; q = .30 + .245 * j * k; Pt.append(M @ Vector((-.32 + math.cos(a) * q, -.1 + math.sin(a) * q, 1.95 + .035 * j + .12 * math.sin(j * .9 - w * 1.5))))
            o = tube(Pt, np.linspace(.055, .018, 14), seg=8, n=4, mat=None); old = s.whip.data; o.data.materials.append(mat("#4a2415")); s.whip.data = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(old); s.whip.hide_render = False; s.whip.matrix_world = Matrix()
        if t < 25.2:
            for i, (g, (u, v, h)) in enumerate(zip(s.gens, ((-1.12, -.25, 14), (0, .2, 0), (1.12, -.25, -14)))):
                vis(g.root, True); la = ramp(t, W("5:laugh") - .55, .15) * (1 - ramp(t, W("5:Until") + .05, .1)); q = t * 6.2 + i * .33; j = abs(math.sin(q * math.pi / 2)) * la; g.pose(at(u, v, h, 0, S["field"] + s.gen), arm=((50 * la, -10 * la), (50 * la if i != 1 else 88 * la, -10 * la if i != 1 else 34)), head=(-16 * (1 - la), -20 * j, 6 * math.sin(q) * la), lean=-7 * j, bob=.08 * j, squash=.05 * math.sin(q * math.pi) * la, eyes="happy" if la > .3 else "wide" if t > W("5:Until") else blink, mouth="laugh" if la > .3 else "oh" if t > W("5:Until") else "smile", brow=(.8, 0))
        if t > plan and t < 36.6:
            p = ramp(t, plan, .95)
            for o, q in zip(s.arrows, (-1, 1)):
                C_ = catmull([(q * .55, 4.6, 0), (q * 2.6, 4.2, 0), (q * 4.3, 2.6, 0), (q * 4.6, .8, 0), (q * 3.3, .15, 0), (q * .95, .45, 0)], 14); M = [(at(c.x, c.y, 0, 0, S["field"]) @ Vector((0, 0, 0))).normalized() for c in C_]; M = [((at(c.x, c.y, 0, 0, S["field"])).to_translation()) for c in C_]
                if p > .04: o.hide_render = False; bend_arrow(o, M, max(.1, p), .40, gone=ramp(t, 36.25, .35))

    def ride(s, t, S, W, H, N, at_):
        c = s.coach; dive = W("8:dives") - .02; go = 40.62; K = .92; x = .20; jump = W("8:They") + .05; drive = max(0, t - go); stay = -(S["coach"]) if t > go else 0; far = 0
        ub = x + stay * R + 7.0 * max(0, t - 40.75) ** 2 * 1.6 if t > go else x; bump = 0
        def door(): return ub - .02
        for i, r in enumerate(H.r):
            if i >= 90: break
            t0 = jump + i * .0165; q = (t - t0) / .50; fu, fv = -3.8 - 3.6 * r["a"], .6 + 2.6 * r["z"]; ju, jv = -1.35 - .5 * r["a"], 1.35 + 1.0 * r["z"]; k = seg(t, 37.0 + .3 * r["a"], t0 - 37.0 - .3 * r["a"])
            if i >= 72: # some of them stay behind and run after it
                u = ju - .6 - 2.2 * r["a"] + (0 if t < go else (ub - x) * .82); H.hop(i, at_("coach", u if t > jump else fu + (ju - .6 - 2.2 * r["a"] - fu) * k, jv - .3, 90 if t > go else face(fu, fv, ju, jv)), t, .5, .32); continue
            if q < 0: H.hop(i, at_("coach", fu + (ju - fu) * k, fv + (jv - fv) * k, face(fu, fv, ju, jv)), t, .45, .32)
            elif q < 1: a, b = at_("coach", ju, jv, 0, .1).to_translation(), at_("coach", x - .02 + .15 * (r["z"] - .5), .25, 0, 1.05).to_translation(); p = a.lerp(b, q) + Vector((0, 0, 1.15 * math.sin(q * math.pi))); H.put(i, Matrix.Translation(p) @ Matrix.Rotation(rad(face(ju, jv, x, .2)), 4, "Z"), run=True, ears=1, pitch=-32 + 70 * q)
            else: bump = max(bump, math.exp(-(q - 1) * 3))
        for u, z, i in ((-.62, 1.10, 120), (.75, 1.10, 121), (-.60, 2.14, 122), (.55, 2.14, 123)):   # they look out of the windows
            if t > jump + .75 + .12 * (i - 120): H.put(i, at_("coach", ub + u * K, .12 if z < 2 else 0, 0, z * K) @ Matrix.Translation((0, -.10 if z < 2 else 0, 0)), yaw=26 * math.sin(t * 4 + i), nod=-6, scale=.9)
        wbl = bump * .035 * math.sin(t * 38) + wob(t, dive + .62, .07, 3.2, 4); near = abs(S["coach"]) < 1.8; vis(c.root, near); vis(c.horse.root, near); d = (ub - x); c.roll(d); c.root.matrix_world = at_("coach", ub, 0, 0, 0) @ Matrix.Diagonal((K, K, K, 1)); c.box.rotation_euler = (0, rad(60 * wbl), 0); c.box.location = (0, 0, abs(wbl) * .6 + .03 * abs(math.sin(d * 3))); c.door.rotation_euler = (0, 0, rad(-108 + 100 * ramp(t, go - .25, .25))); c.horse.root.matrix_world = at_("coach", ub + 2.30, 0, 0, 0) @ Matrix.Diagonal((K, K, K, 1))
        if t < dive + 1.8:
            vis(N.root, True); run_ = dict(leg=runlegs(t * 2.8, 58), arm=((30 * math.sin(t * 17.6), 118 + 16 * math.sin(t * 19)), (-30 * math.sin(t * 17.6), 118 - 16 * math.sin(t * 19))), lean=13, bob=.12 * abs(math.sin(t * 2.8 * 2 * math.pi)), eyes="wide", mouth="yell", brow=(1, 14), hat=.06); q = seg(t, dive, .42); u0 = S["coach"]; tx = -.75
            if t < dive: p = soft(seg(t, 36.42, dive - 36.42)); N.pose(at(tx * p, 2.45 * p, 90 + (62 if t > dive - .16 else -14)), **run_)
            else:
                M0 = at_("coach", tx, 2.45, 0, .1).to_translation(); M1 = at_("coach", x - .02, 1.02, 0, .92).to_translation(); p = M0.lerp(M1, soft(q)) + Vector((0, 0, .75 * math.sin(q * math.pi))); inn = ramp(t, dive + 1.45, .28); kick = q >= 1; h = 180 - 24 * (1 - q); p = p + Vector((0, 1.5 * inn, 0)); N.pose(Matrix.Translation(p) @ Matrix.Rotation(rad(h), 4, "Z"), lie=62 + 26 * q, leg=(38 * math.sin(t * 26), -38 * math.sin(t * 26)) if kick else (-20, 15), arm=((170, 10), (170, 10)), eyes="shut", mouth="yell"); vis(N.root, inn < .98)
        s.mill  # (the farm is already coming up behind the horizon)

    def farmyard(s, t, S, W, H, at_, blink):
        s.mill.sails.rotation_euler = (0, t * .9, 0); walk0 = W("10:man") - .35; pop = W("10:only") - .02; din = W("11") - .04; f = s.farmer; un = seg(t, 44.7, .5)
        if t < 46.4:   # the farmer brings a basket, as every evening
            g = max(0, t - 41.6); u = 2.0 - 1.75 * ramp(t, 41.7, 1.5, lambda p: p) + 4.6 * ramp(t, 44.75, 1.3, lambda p: p); going = t < 43.2; vis(f.root, True); thr = math.sin(t * 5.5) if 43.2 < t < 44.8 else -1; w = walk(t * 1.9, 30) if going or t > 44.75 else dict(leg=(0, 0), bob=0); w["arm"] = ((72, -8), (70 + 55 * thr, 6) if thr > -1 else (10, 8)); M = at_("farm", u, .35, -62 if going else (62 if t > 44.75 else 0)); f.pose(M, **w, head=(0, 8, 4 * math.sin(t * 3)), eyes="happy" if not going else blink, mouth="smile", brow=(.5, 0)); s.basket.hide_render = False; s.basket.matrix_world = M @ Matrix.Translation((-.22, -.62, .78)) @ Matrix.Diagonal((.95, .95, .95, 1))
            for j in range(12):
                q = t - 43.35 - j * .12
                if 0 < q < 1.6: o = s.leaves[j]; o.hide_render = False; a = .5 + 2.0 * ((j * 7) % 12) / 12 - 1.1; p = cl(q / .55); o.matrix_world = at_("farm", u + .3 + (a * 1.9) * p, .5 + (.55 + .5 * (j % 3)) * p, j * 50, .85 * (1 - p) + 1.0 * p * (1 - p) * 2 + .03) @ Euler((q * 5 * (p < 1), 0, 0)).to_matrix().to_4x4()
        n = 30
        for i in range(8, 8 + n):   # they know what is coming
            r = H.r[i]; side = -1 if i % 2 else 1; u0 = side * (1.2 + 3.6 * r["a"]); v0 = .75 + 2.1 * r["z"]; q = ramp(t, 42.3 + .5 * r["ph"], 1.1, lambda p: p); u, v = u0 + (side * (.55 + 1.7 * r["a"]) - u0) * q, v0 + (.95 + .9 * r["z"] - v0) * q
            if t > 45.6: continue
            if t > 44.45: g = max(0, t - 44.45 - .15 * r["ph"]); H.hop(i, at_("farm", u + side * 4.4 * g, v, 90 * side), t, .5, .32); continue      # they hop off to both sides
            H.hop(i, at_("farm", u, v, face(u0, v0, .1, .3)), t, .4, .34) if 0 < q < 1 else H.put(i, at_("farm", u, v, face(u, v, .1, .2)), nod=12 * abs(math.sin(t * 7 + i)) if t > 43.7 else -10, yaw=10 * math.sin(t * 2 + i))
        if t > 40.9:
            h = s.hero; vis(h.root, True); alert = ramp(t, walk0 + .1, .18); hot = ramp(t, pop + .10, .16, lambda p: back(p, 2.5)); bl = (t * 24) % 61 < 3 and t < pop; turn = ramp(t, din - .12, .16); sniff = math.sin(t * 22) * 1.2 * (1 - hot); tw = 14 * math.sin(cl((t - 45.6) / .3) * math.pi); M = at_("farm", -.86, 2.0, 126 * (1 - turn) + 6 * turn, 0); chew = din + .20 < t < din + .30 or t < din + .06
            h.pose(M, yaw=(22 * alert) * (1 - turn), nod=-6 * alert + sniff - 8 * hot, ears=(16 - 12 * alert + tw - 6 * hot, 22 - 18 * alert - 6 * hot), eyes="blink" if bl else "wide" if hot > .3 else "dot", mouth="open" if t > din and not chew else "shut", sq=.06 * math.sin(t * 3) * (1 - hot) - .06 * hot, bob=.10 * math.sin(cl((t - pop - .05) / .25) * math.pi) + .10 * abs(math.sin((t - din) * 14)) * (t > din))
            u = max(.60, 2.45 - .80 * (t - walk0)); M = at_("farm", u, -.55, -72 if u > .6 else -40, 0); 
            if walk0 - .9 < t < pop: vis(s.nap2.root, True); s.nap2.pose(M, **walk(t * 1.35, 30), head=(0, -4, 0), eyes="dot", mouth="smile", brow=(.3, -6))
            elif t >= pop:
                q = t - pop; k = back(cl(q / .22), 3.0) if q < .22 else 1; g = t * 1.35 if u > .6 else round((walk0 + 2.3125) * 1.35 * 2) / 2; vis(s.big, True); s.big.matrix_world = M @ Matrix.Translation((0, 0, .06 * abs(math.cos(g * 2 * math.pi)))) @ Matrix.Diagonal((.98 * (.55 + .45 * k),) * 3 + (1,)) @ Matrix.Rotation(rad(5 * math.sin(g * 2 * math.pi)), 4, "Y"); a = 30 * math.sin(g * 2 * math.pi); s.biglegs[0].rotation_euler = (rad(-a), 0, 0); s.biglegs[1].rotation_euler = (rad(a), 0, 0); s.bighat.location.z = 1.30 + .25 * math.sin(cl(q / .35) * math.pi)
                for j in range(14):
                    if q < .7: o = s.leaves[j]; a = 2 * math.pi * j / 14; o.hide_render = False; o.matrix_world = M @ Matrix.Translation((math.cos(a) * 2.6 * q, 0, 1.1 + math.sin(a) * 2.2 * q - 2.5 * q * q)) @ Euler((q * 9 + j, j, q * 6)).to_matrix().to_4x4()
            if t > din:   # and everybody else heard it too
                for i in range(60, 126): r = H.r[i]; e = ramp(t, din + .22 * r["a"], .16, lambda p: back(p, 2.6)); u, v = (r["a"] * 2 - 1) * 3.2, 1.25 - 3.2 * r["z"]; H.put(i, at_("farm", u, v, face(u, v, -.3, 9) * .4, -1.0 + 1.0 * e), nod=-6)

    def supper(s, t, S, W, H, N, at_, blink):
        vis(N.root, True); g = (t * .9) % 1; reach = math.sin(g * math.pi) ** 2; h = 30 * math.sin(int(t * .9) * 2.1); N.pose(at_("last", 0, -.10, 0, .02), leg=(82, 82), arm=((12, 10), (40 + 55 * reach, 10)), head=(h * .6, 14, 5 * math.sin(t * 1.4)), eyes="happy" if t > W("12:just") else blink, mouth="smile" if t > W("12:just") else "line", brow=(.6, 6), bob=.0)
        hand = at_("last", 0, -.10, 0, .02) @ Matrix.Translation((-.32, -.55 - .25 * reach, .85 + .25 * reach)); s.leaves[0].hide_render = False; s.leaves[0].matrix_world = hand @ Matrix.Rotation(rad(-30), 4, "X"); ga = 2.39996
        for i, r in enumerate(H.r):
            if i >= 190: break
            an = i * ga; d = 1.42 + .37 * math.sqrt(i) + .1 * r["a"]; u, v = math.sin(an) * d, math.cos(an) * d
            if d < 1.75 and v < 0: continue
            eat = i % 4 != 0; fc = face(u, v) if not eat else face(u, v) + 50 * (r["ph"] - .5); H.put(i, at_("last", u, v, fc, .10 * abs(math.sin(t * 5 + i)) if (i * 7) % 5 == 0 else 0), nod=(16 + 7 * math.sin(t * 13 + i)) if eat else -8, yaw=8 * math.sin(t * 1.4 + i))
            if eat and i // 2 < 45 and i % 2: o = s.leaves[1 + i // 2]; o.hide_render = False; o.matrix_world = at_("last", u, v, fc, .06 + .03 * math.sin(t * 13 + i)) @ Matrix.Translation((0, -.36, 0)) @ Matrix.Rotation(rad(20), 4, "X")
    def shoot(s, n, path): s.pose(n); s.sc.render.filepath = path; bpy.ops.render.render(write_still=True)

def film(mode, *a):
    if mode == "sheet":
        from PIL import Image, ImageDraw; out, w, spp, *ts = a; t0 = time.time(); F = Film(int(w), int(spp)); print("built", round(time.time() - t0, 1), flush=True); I = []
        for i, t in enumerate(ts): t0 = time.time(); p = f"/tmp/planet_{os.getpid()}_{i}.jpg"; F.shoot(round(float(t) * FPS), p); im = Image.open(p).convert("RGB"); ImageDraw.Draw(im).text((6, 4), t, fill="black"); I.append(im); print(t, round(time.time() - t0, 1), "s", flush=True)
        n = min(int(os.environ.get("COLS", 6)), len(I)); W, H = I[0].size; S = Image.new("RGB", (W * n, H * -(-len(I) // n))); [S.paste(x, (W * (i % n), H * (i // n))) for i, x in enumerate(I)]; S.save(out, quality=90)
    else:
        part, out, w, spp = a; i, n = map(int, part.split("/")); os.makedirs(out, exist_ok=True); F = Film(int(w), int(spp)); N = F.total(); t0 = time.time(); only = os.environ.get("ONLY"); K_ = list(range(N))
        if only: K_ = [k for q in only.split(",") for k in range(round(float(q.split("-")[0]) * FPS), round(float(q.split("-")[1]) * FPS))]
        for k in K_[len(K_) * i // n: len(K_) * (i + 1) // n]: F.shoot(k, f"{out}/f_{k:05d}.jpg"); print(k, round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": film(*sys.argv[1:])
