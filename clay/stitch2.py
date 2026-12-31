"""The knot, told for grown-ups (daedalus decode): the same white model as in stitch.py, now in a dark studio with one hard lamp, real macro distances and a cut every one to three seconds. White porcelain, one deep red thread, steel and brass only where they matter.
python stitch2.py sheet <out.jpg> <width> <samples> <seconds ...>      python stitch2.py frames <i/n> <outdir> <width> <samples>   (30 pictures a second; only the seconds that are filmed here, the people are pictures of their own)"""
import stitch as st
from stitch import *
T2 = json.load(open(f"{HERE}/../pilots/work/daedalus_seven.json")); L2 = T2["lines"]; ROOM = "#1d2025"
st.C.update(white="#efece6", steel="#d2d5da", red="#75090a", blue="#d9a441", yellow="#c08a34", green="#8f969e", grey="#d8d6d1", mid="#bdbdbb"); st.PLAN = ROOM
def w2(i, w, n=0, end=False): return [x[2 if end else 1] for x in L2[i]["words"] if x[0].strip(".,!?:;\"'").lower() == w.lower()][n]
def weave(m, period=.105, depth=.034, rough=.95):
    """cloth from very close: round yarns that go over and under each other"""
    nt = m.node_tree; N, K = nt.nodes, nt.links; bs = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord")
    def M(op, *v):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate(v):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: K.new(x, n.inputs[i])
        return n.outputs[0]
    ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = .8 / period; ns.inputs["Detail"].default_value = 1; K.new(tc.outputs["Object"], ns.inputs["Vector"]); wob = N.new("ShaderNodeVectorMath"); wob.operation = "MULTIPLY_ADD"; K.new(ns.outputs["Color"], wob.inputs[0]); wob.inputs[1].default_value = (period * .32,) * 3; K.new(tc.outputs["Object"], wob.inputs[2])       # no yarn is quite straight
    P, Q = N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeSeparateXYZ"); K.new(wob.outputs[0], P.inputs[0]); K.new(tc.outputs["Normal"], Q.inputs[0]); top = M("GREATER_THAN", M("ABSOLUTE", Q.outputs[2]), .6); side = M("GREATER_THAN", M("ABSOLUTE", Q.outputs[0]), .6)
    mix = lambda f, a, b: M("ADD", M("MULTIPLY", M("SUBTRACT", 1., f), a), M("MULTIPLY", f, b)); per = mix(top, period * .36, period); U = M("DIVIDE", mix(side, P.outputs[0], P.outputs[1]), per); V = M("DIVIDE", mix(top, P.outputs[2], P.outputs[1]), per)      # where it is cut, the yarns are seen from their ends: smaller
    mid = lambda x: M("SUBTRACT", M("MULTIPLY", M("FRACT", x), 2.), 1.); a, b = mid(U), mid(V); yarn_ = lambda x: M("SQRT", M("MAXIMUM", M("SUBTRACT", 1., M("MULTIPLY", x, x)), 0.)); dome = lambda x: M("COSINE", M("MULTIPLY", x, math.pi / 2)); over = M("SUBTRACT", M("MULTIPLY", M("FLOORED_MODULO", M("ADD", M("FLOOR", U), M("FLOOR", V)), 2.), 1.), .5)
    h = M("MAXIMUM", M("ADD", M("MULTIPLY", yarn_(a), .5), M("MULTIPLY", over, dome(b))), M("SUBTRACT", M("MULTIPLY", yarn_(b), .5), M("MULTIPLY", over, dome(a))))
    fine = N.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 9 / period; fine.inputs["Detail"].default_value = 3; K.new(tc.outputs["Object"], fine.inputs["Vector"]); u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = 1; K.new(M("MULTIPLY", per, depth / period), u.inputs["Distance"]); K.new(M("ADD", h, M("MULTIPLY", fine.outputs["Fac"], .16)), u.inputs["Height"]); K.new(u.outputs[0], bs.inputs["Normal"])
    q = N.new("ShaderNodeMapRange"); q.inputs[1].default_value = -.05; q.inputs[2].default_value = .85; q.inputs[3].default_value = .30; q.inputs[4].default_value = 1; K.new(h, q.inputs[0]); g = N.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"; g.inputs[0].default_value = 1; g.inputs[6].default_value = bs.inputs["Base Color"].default_value; K.new(q.outputs[0], g.inputs[7]); K.new(g.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough; bs.inputs["Specular IOR Level"].default_value = .2; bs.inputs["Sheen Weight"].default_value = .25
class Fibres:
    """what makes a thread a thread from very close: three strands wound around each other, thousands of fine fibres lying on them, and some that stand off"""
    D, Q = .50, .52             # how far the strands lie from the middle, how thick they are (in radii of the thread)
    def __init__(s, thread, mat, lie=5000, off=1100, seed=3, turns=1.0):
        r = np.random.default_rng(seed); s.t = thread; s.tw = 2.05 * turns; k = lie + off; s.k = k; s.out = np.concatenate([np.zeros(lie), r.uniform(.25, 1, off) ** 1.5]); s.at = r.uniform(.001, .999, k); s.ply = r.integers(0, 3, k) * 2 * np.pi / 3; s.b = r.uniform(-1.9, 1.9, k); s.l = np.where(s.out > 0, r.uniform(.5, 1.9, k), r.uniform(1.0, 3.4, k)); s.kb = r.uniform(.25, .75, k); s.bend = r.uniform(-1, 1, k); s.w = np.where(s.out > 0, .014, .030) * r.uniform(.6, 1.3, k); s.J = 5
        F = [(2 * s.J * i + 2 * j, 2 * s.J * i + 2 * j + 1, 2 * s.J * i + 2 * j + 3, 2 * s.J * i + 2 * j + 2) for i in range(k) for j in range(s.J - 1)]; s.o = obj("fibres", np.zeros((2 * s.J * k, 3)), F, mat, False, thread.o.parent)
    def put(s, c, T, N, B, u, r):
        n = len(c) - 1; step = u[-1] / n; P = []
        for j in range(s.J):
            v = j / (s.J - 1); x = np.clip(s.at * n + s.l * r * v / step, 0, n - 1e-3); i = x.astype(int); f = (x - i)[:, None]; g = lambda A: A[i] * (1 - f) + A[i + 1] * f; C_, T_, N_, B_ = g(c), g(T), g(N), g(B); uu = x * step; a = s.ply + uu / r / s.tw; b = s.b + s.kb * s.l * v * (1 - .5 * (s.out > 0)) + s.bend * .5 * v * v * (s.out > 0)
            e1 = np.cos(a)[:, None] * N_ + np.sin(a)[:, None] * B_; e2 = -np.sin(a)[:, None] * N_ + np.cos(a)[:, None] * B_; o = np.cos(b)[:, None] * e1 + np.sin(b)[:, None] * e2; side = -np.sin(b)[:, None] * e1 + np.cos(b)[:, None] * e2; lift = s.out * v ** 1.5 * 1.25
            q = C_ + r * (s.D * e1 + (s.Q * 1.015 + lift)[:, None] * o) + T_ * (r * s.bend * s.out * v * v * .9)[:, None]; w = (side if j < s.J else side) * (r * s.w * (1 - .55 * v))[:, None]; P += [q - w, q + w]
        s.o.data.vertices.foreach_set("co", np.stack(P, 1).astype(np.float32).ravel()); s.o.data.update()
def spin(thread, mat, **k):
    """makes a plain thread a real one"""
    fb = Fibres(thread, mat, **k)
    def put(P, r=None, smooth_=True):
        s = thread; P = curve(P) if smooth_ else np.array(P, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.linspace(0, d[-1], s.n); c = np.stack([np.interp(u, d, P[:, a]) for a in range(3)], 1); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.zeros_like(c); v = np.array([.13, .98, .1])
        for i in range(s.n): v = v - T[i] * (v @ T[i]); v /= np.linalg.norm(v) + 1e-9; N[i] = v
        B = np.cross(T, N); a = 2 * np.pi * np.arange(s.g) / s.g; q = r or s.r; f = (a[None, :] - u[:, None] / q / fb.tw) % (2 * np.pi / 3); f = np.minimum(f, 2 * np.pi / 3 - f); R = q * (fb.D * np.cos(f) + np.sqrt(np.maximum(1e-4, fb.Q ** 2 - (fb.D * np.sin(f)) ** 2)))
        V = c[:, None] + R[..., None] * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None]); s.o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); s.o.data.update(); fb.put(c, T, N, B, u, q)
    thread.put = put; return fb
def yarn(m): b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .85; b.inputs["Specular IOR Level"].default_value = .25; b.inputs["Sheen Weight"].default_value = .35; b.inputs["Sheen Roughness"].default_value = .4

# ------------------------------------------------------------------ the shots: (where it starts, which set, what happens)
old = lambda F, t: (setattr(F.big, "hide_render", True), st.stitch(F, t))          # the long journey under the table, at a second of the first film
def going(K): return lambda u: keys(u, K, soft)
def A1(F, u, d): s = only(F, "stitch"); closed(F, True); s.cycle(.50 + .45 * soft(seg(u, 0, d * .95))); view(F, u, [(0, 24, 24, (0, -.2, 3.45), 2.5), (d, 22, 22, (0, -.2, 3.25), 2.2)])
def A2(F, u, d): s = only(F, "stitch"); closed(F, True); s.cycle(1.04 + .42 * soft(seg(u, 0, d * .95))); view(F, u, [(0, -34, 17, (0, -.2, 3.2), 1.7), (d, -37, 16, (0, -.2, 3.35), 1.65)], side=1)
def A3(F, u, d):
    s = only(F, "stitch"); cut_(F); k = soft(seg(u, .1, d * .72)); s.stand(3.6, 250); s.set(*s.threads(3.6, q=.35 + .65 * k)); view(F, u, [(0, 14, -4, (-.10, -.2, 2.66), 1.55), (d, 6, -2, (-.12, -.2, 2.80), 1.05)])
def B1(F, u, d): s = only(F, "whole"); F.floor.location = (0, 3, 0); s.a.pose(3.2 + u * 1.2); view(F, u, [(0, 34, 9, (-.5, 0, 3.55), 11.6), (d, 31, 9, (-.6, 0, 3.55), 10.9)], rim=1.4, glow=1.3)
def B2(F, u, d): s = only(F, "whole"); F.floor.location = (0, 3, 0); s.a.pose(4.6 + u * 1.2); view(F, u, [(0, 40, 5, (-3.8, -.1, 2.6), 3.5), (d, 43, 5, (-3.8, -.1, 2.35), 3.1)])
def B3(F, u, d):                                    # from below: the closed lid under the needle
    only(F, "whole").a.pose(5.9 + u * 1.2); F.floor.location = (0, 3, -14); view(F, u, [(0, 40, -30, (-3.6, -.5, .15), 4.6), (d, 26, -50, (-3.8, -.05, 0), 3.4)], glow=1.2)
    at = Vector((-3.8, -.2, 0)); o = Vector((-3.6, -6.5, -4.6)); F.fill.location = at + o; F.fill.rotation_euler = (-o).to_track_quat("-Z", "Y").to_euler(); F.fill.data.energy = 330; F.fill.data.size = 2.2; F.fill.data.color = rgb("#cfdcf4")
    o = Vector((-1.9, 4.0, -5.2)); F.card.hide_render = False; F.card.location = at + o; F.card.rotation_euler = (-o).to_track_quat("-Z", "Y").to_euler(); F.card.data.energy = 150; F.card.data.size = 4.2
def C1(F, u, d): old(F, 17.10 + (1.05 + .55) * soft(seg(u, 0, d))); view(F, u, [(0, 21, 5, (0, -.6, .55), 5.9), (d, 17, 6, (0, -.4, .9), 5.7)])
def D1(F, u, d): st.pair(F, 19.45 + u * .55); s = F.sets["pair"]; [setattr(r, "hide_render", True) for r in (s.r1, s.r2)]; view(F, u, [(0, 10, 4, (-.05, 0, 3.1), 6.1), (d, 5, 4, (-.05, 0, 3.0), 5.6)], card=1., glow=1.5)
def D2(F, u, d): st.pair(F, 21.4 + u * .3); s = F.sets["pair"]; s.r1.hide_render = True; s.r2.hide_render = True; view(F, u, [(0, 20, 5, (1.05, 0, 1.0), 1.75), (d, 26, 5, (1.05, 0, .86), 1.45)], card=1., glow=1.5)
def D3(F, u, d): old(F, 22.50 + 1.42 * soft(seg(u, .05, d * .92))); view(F, u, [(0, 36, 12, (0, -.3, 3.0), 3.5), (d, 41, 11, (0, -.3, 1.75), 3.0)])
def E1(F, u, d): old(F, 25.05 + .80 * soft(seg(u, d * .25, d * .9))); view(F, u, [(0, 50, 9, (.03, -.35, 1.35), 1.65), (d, 52, 9, (.03, -.35, 1.45), 1.55)])
def E2(F, u, d): old(F, 25.85 + 2.95 * soft(seg(u, 0, d * .85))); view(F, u, [(0, 52, 9, (.03, -.35, 1.45), 1.55), (d, 62, 8, (.04, -.55, 1.70), 1.45)])      # goes on where E1 stops: a cut between two views that are nearly the same looks like a fault
def F1(F, u, d): old(F, 28.85); view(F, u, [(0, 103, 3, (.04, -.55, 1.69), 1.26), (d, 90, 1, (.04, -.55, 1.72), 1.02)])          # time stands still: from the other side, in the dark
def F2(F, u, d): old(F, 28.62 + .35 * seg(u, 0, d)); view(F, u, [(0, 34, 9, (0, -.4, 1.6), 2.6), (d, 20, 10, (0, -.4, .95), 6.4)])
def G1(F, u, d): old(F, 29.1 + 2.75 * smooth(seg(u, 0, d))); view(F, u, [(0, 40, 10, (.05, -.5, 1.65), 2.5), (d, 34, 11, (.35, -.5, 1.45), 3.0)])
def G2(F, u, d): old(F, 31.9 + 3.7 * smooth(seg(u, 0, d))); view(F, u, [(0, 24, 11, (.15, -.4, .95), 4.7), (d, 20, 11, (0, -.4, .70), 5.0)])
def G3(F, u, d): old(F, 39.45 + 2.88 * smooth(seg(u, 0, d * .96))); view(F, u, [(0, 62, 8, (0, -.35, .75), 4.4), (d, 56, 9, (0, -.35, .95), 4.6)], side=1, fill=5, glow=1.6)
def H1(F, u, d): old(F, 42.36 + 1.0 * soft(seg(u, 0, d * .95))); view(F, u, [(0, 20, 6, (-.1, -.25, 2.25), 3.0), (d, 14, 5, (-.15, -.2, 2.62), 2.2)])
def H2(F, u, d): old(F, 43.36 + .5 * seg(u, 0, d)); view(F, u, [(0, 14, 5, (-.15, -.2, 2.62), 2.2), (d, -6, 3, (-.60, -.2, 2.84), 1.15)])      # goes on where H1 stops
H3T = [0.]                                     # when the fast part starts
def H3(F, u, d): F.big.hide_render = True; st.factory(F, min(48.9, 45.5 + u * 3.3 / max(d, .1))); view(F, u, [(0, 14, 6, (-.4, -.25, 2.6), 2.8), (d * .55, 21, 10, (0, -.35, 1.45), 5.6), (d, 22, 10, (0, -.35, 1.40), 5.9)])
def closed(F, big=False): s = F.sets["stitch"]; F.big.hide_render = not big; F.floor.location = (0, 3, -3.02); s.front.location = (0, 0, 0); s.front.rotation_euler = (0, 0, 0); [setattr(o, "hide_render", False) for o in s.front.children_recursive]; rest(s)
def cut_(F): s = F.sets["stitch"]; F.big.hide_render = True; F.floor.location = (0, 3, -3.02); [setattr(o, "hide_render", True) for o in s.front.children_recursive]; rest(s)
def rest(s):
    [setattr(x, "location", (0, 0, 0)) or setattr(x, "rotation_euler", (0, 0, 0)) for p in s.cl for x in p]; s.case.location = (0, 0, 0); s.case.rotation_euler = (0, 0, 0); paint(s.m["hook"], C["white"]); paint(s.m["coil"], C["white"]); paint(s.m["blue"], C["white"])
SHOTS = [("0:", "stitch", A1), ("0:The#2", "stitch", A2), ("0:far", "stitch", A3), ("1:", "whole", B1), ("1:never", "whole", B2), ("1:nobody", "whole", B3), ("2:", "stitch", C1), ("3:", "pair", D1), ("3:right", "pair", D2), ("3:So", "stitch", D3), ("4:", "stitch", E1), ("4:The#2", "stitch", E2), ("5:", "stitch", F1), ("5:The", "stitch", F2), ("6:", "stitch", G1), ("6:pulls", "stitch", G2), ("6:throws", "stitch", G3), ("7:", "stitch", H1), ("7:Two", "stitch", H2), ("7:And", "stitch", H3), ("8:", None, None)]
def at_(a): i, w = a.split(":"); w, n = (w.split("#") + ["1"])[:2]; return max(0, (L2[int(i)]["words"][0][1] if not w else w2(int(i), w, int(n) - 1)) - .07) if a != "0:" else 0.
CUT = [at_(a) for a, _, _ in SHOTS]; END = CUT[-1]
def view(F, u, K, side=-1, fill=1., rim=1., dim=1., glow=1., card=0.):
    az, el, x, y, z, wide = keys(u, [(q[0], (q[1], q[2], *q[3], q[4])) for q in K], smooth); at = Vector((x, y, z)); F.look(az, el, at, wide); k = max(2.2, wide) / 6.0; a = math.radians(az)
    turn_ = Matrix.Rotation(-a * .6, 3, "Z")        # the lamps come along with the camera, half way
    for l, off, e, sz, col in ((F.keyl, (6.8 * side, -4.2, 8.5), 1750 * dim, 2.6, "#ffe9d2"), (F.fill, (-8 * side, -11, 2.5), 45 * fill * dim, 9, "#b9cdf0"), (F.rim, (-5.5 * side, 8.5, 6.5), 1500 * rim * dim, 3.2, "#dbe6ff")):
        o = turn_ @ Vector(off); l.location = at + o * k; l.rotation_euler = (-o).to_track_quat("-Z", "Y").to_euler(); l.data.energy = e * k * k; l.data.size = sz * k; l.data.color = rgb(col)
    wall = F.floor.location.y + 15; F.glow.location = at + Vector((-side * wide * .25, max(3., (wall - at.y) * .45), wide * .10)); F.glow.rotation_euler = Vector((0, 1, 0)).to_track_quat("-Z", "Y").to_euler(); g = wall - F.glow.location.y; F.glow.data.energy = 34 * glow * dim * g * g; F.glow.data.size = 2.5       # a soft cold glow on the wall behind, so that dark things stand out
    o = turn_ @ Vector((3.2 * side, -7, 1.0)); F.card.location = at + o * k; F.card.rotation_euler = (-o).to_track_quat("-Z", "Y").to_euler(); F.card.data.energy = 330 * card * dim * k * k; F.card.data.size = 5.5 * k; F.card.hide_render = card <= 0; F.card.data.color = rgb("#f2f4ff")       # a big white card for steel to mirror
    F.cam.data.dof.focus_distance = (at - F.cam.location).length; F.cam.data.dof.aperture_fstop = .60 / wide
class Film2(st.Film):
    def __init__(s, w, spp, only_=None):
        super().__init__(w, spp, only_); bg = s.sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*rgb("#8fa0b8"), 1); bg.inputs[1].default_value = .035; b = s.floor.data.materials[0].node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb(ROOM), 1); b.inputs["Emission Strength"].default_value = .0; b.inputs["Roughness"].default_value = .9
        s.rim, s.glow, s.card = [link(bpy.data.objects.new(n, bpy.data.lights.new(n, "AREA"))) for n in ("rim", "glow", "card")]; s.glow.data.color = rgb("#9db4d8"); s.glow.visible_glossy = False; v = s.sc.view_settings; v.view_transform = "AgX"; v.look = "AgX - Medium High Contrast"; v.exposure = .85; s.cam.data.dof.use_dof = True; s.sc.cycles.glossy_bounces = 4
        if "stitch" in s.sets:
            q = s.sets["stitch"]; [weave(q.m[n]) for n in ("top", "low", "topc", "lowc")]; spin(q.red, q.m["red"]); spin(q.blue, q.m["blue"], seed=5); yarn(q.m["red"]); yarn(q.m["blue"])
            s.big = obj("bigcloth", [(-9, -14, TOP + .0006), (9, -14, TOP + .0006), (9, -1.95, TOP + .0006), (-9, -1.95, TOP + .0006)], [(0, 1, 2, 3)], q.m["top"], False)
            for n in ("needle",): b = q.m[n].node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = .20
            b = q.m["hook"].node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = .0; b.inputs["Roughness"].default_value = .30; s.hookm = b
        if "pair" in s.sets:
            q = s.sets["pair"]; spin(q.t1, q.m["red"], lie=1800, off=400); spin(q.t2, q.m["red"], lie=2600, off=600, seed=5); yarn(q.m["red"]); b = q.m["steel"].node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = .20
        if "whole" in s.sets:
            a = s.sets["whole"].a; weave(a.m["cloth"], .085, .026); b = a.m["metal"].node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = .85; b.inputs["Roughness"].default_value = .46; b.inputs["Base Color"].default_value = (*rgb("#c4c8cf"), 1); a.m["red"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb(C["red"]), 1); bpy.data.objects.remove(a.thread.o); a.thread = st.Thread(a.m["red"], .040, 2600, 18, 2.6, a.root); spin(a.thread, a.m["red"], lie=5200, off=1100); yarn(a.m["red"])
            x = -3.8; brass = st.plain(C["yellow"], .30); lid = st.rod(.80, (x, 0, -.10), (x, 0, .03), 96, .03); st.cut(lid, [st.block((x - .34, -.05, -.2), (x + .34, .05, -.055))]); st.done(lid, "lid", [a.m["body"] if "body" in a.m else a.m["metal"]], a.root); st.done(st.rod(.97, (x, 0, -.055), (x, 0, .03), 96, .02), "lidring", [brass], a.root); brass.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
            for q in ((x - 1.05, -1.55), (x + 1.75, -1.55), (x - 1.05, 1.55), (x + 1.75, 1.55)): o = st.rod(.17, (*q, -.05), (*q, .03), 32, .02); st.cut(o, [st.block((q[0] - .3, q[1] - .02, -.2), (q[0] + .3, q[1] + .02, -.025))]); st.done(o, "screw", [a.m["metal"]], a.root)
    def total(s): return math.ceil(END * FPS)
    def pose(s, n):
        t = n / FPS; q = max(i for i in range(len(CUT) - 1) if CUT[i] <= t + 1e-6); SHOTS[q][2](s, t - CUT[q], CUT[q + 1] - CUT[q])
        if hasattr(s, "hookm"): [paint(s.sets["stitch"].m[k], C["yellow"]) for k in ("hook", "coil", "blue")]; s.hookm.inputs["Metallic"].default_value = 1      # the hook is brass and the second thread is gold from the first picture to the last
        return SHOTS[q][1]
    def shoot(s, n, path):
        """one picture; when the machine runs very fast it is a mean of several moments, as in a real camera"""
        t = n / FPS; a, b = CUT[-2], CUT[-1]; m = lambda t: st.turns(min(48.9, 45.5 + (t - a) * 3.3 / (b - a))); v = m(min(b, t + 1 / FPS)) - m(t) if t >= a else 0; k = 1 if v < .036 else min(36, max(10, math.ceil(v * 200))); s.sc.render.filepath = path; spp = s.sc.cycles.samples
        if k == 1: s.pose(n); bpy.ops.render.render(write_still=True); return
        from PIL import Image; s.sc.cycles.samples = max(2, round(spp * 3 / k)); T = 0
        for j in range(k): s.pose(min(n + (j + (j * 7919 % 97) / 97) / k * .9, b * FPS - .01)); bpy.ops.render.render(write_still=True); T = T + np.asarray(Image.open(path).convert("RGB"), np.float32) ** 2.2
        Image.fromarray(np.clip((T / k) ** (1 / 2.2), 0, 255).astype(np.uint8)).save(path, quality=96); s.sc.cycles.samples = spp
def film(mode, *a):
    from PIL import Image; st.cam = lambda *q, **k: None; need = lambda t: SHOTS[max(i for i in range(len(CUT) - 1) if CUT[i] <= t + 1e-6)][1]
    if mode == "sheet":
        out, w, spp, *ts = a; ts = [float(t) if ":" not in t else CUT[[f.__name__ for _, _, f in SHOTS[:-1]].index(t.split(":")[0])] + float(t.split(":")[1]) * (lambda i: CUT[i + 1] - CUT[i])([f.__name__ for _, _, f in SHOTS[:-1]].index(t.split(":")[0])) for t in ts]; F = Film2(int(w), int(spp), {need(t) for t in ts}); I = []
        for i, t in enumerate(ts): t0 = time.time(); p = f"/tmp/stitch2_{os.getpid()}_{i}.jpg"; F.shoot(round(t * FPS), p); I.append(Image.open(p).convert("RGB")); print(round(t, 2), round(time.time() - t0, 1), "s", flush=True)
        n = min(6, len(I)); W_, H_ = I[0].size; X = Image.new("RGB", (W_ * n, H_ * -(-len(I) // n))); [X.paste(x, (W_ * (i % n), H_ * (i // n))) for i, x in enumerate(I)]; X.save(out, quality=90)
    else:
        part, out, w, spp = a; i, n = map(int, part.split("/")); os.makedirs(out, exist_ok=True); some = [x for x in os.environ.get("ONLY", "").split(",") if x]; name = lambda k: SHOTS[max(j for j in range(len(CUT) - 1) if CUT[j] <= k / FPS + 1e-6)][2].__name__; N = [k for k in range(math.ceil(END * FPS)) if not some or name(k) in some or str(k) in some]; c = np.cumsum([4.5 if name(k) == "H3" else 1 for k in N]); N = [k for k, x in zip(N, c) if i <= (x - .5) / c[-1] * n < i + 1]; F = None; have = None; t0 = time.time()      # pictures in a row, the same amount of work for every machine (a fast picture is many pictures)
        for k in N:
            if need(k / FPS) != have: have = need(k / FPS); F = Film2(int(w), int(spp), {have})
            F.shoot(k, f"{out}/f_{k:05d}.jpg"); print(k, round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": film(*sys.argv[1:])
