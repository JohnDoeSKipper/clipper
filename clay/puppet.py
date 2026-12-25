"""A clay person: egg head, long nose, big ivory eyes with real lids. Faces -Y. Everything that acts is a separate piece, like in stop motion."""
from kit import *

def surface(ob):
    dg = bpy.context.evaluated_depsgraph_get(); return BVHTree.FromObject(ob, dg)

class Puppet:
    """opts: skin, hair colour, head (sx, sy, sz, egg), nose (len, droop, width), brow, beard, ears"""
    def __init__(s, name, skin="#c98a63", hair="#6b6a66", head=(1.0, .95, 1.22, .10), nose=(.46, .30, .17), eye=.31, eye_x=.36, eye_z=.16, brow="#5a4a3e", brow_r=.075, seed=1, mouth_z=-.62, lids=None, ear=1.0, chin=0.0, jowl=0.0):
        s.name = name; s.seed = seed; s.root = empty(name); s.neck = empty(name + "_neck", (0, 0, 0), s.root); s.skin = clay(skin); s.hairm = clay(hair, prints=.6, size=.7); s.o = {}
        s.hd = head; s.eye_r = eye; s.ex = eye_x; s.ez = eye_z
        sx, sy, sz, egg = head
        b = ball(1, sub=5)
        def f(x, y, z):
            k = 1 - egg * z - .10 * np.clip(z, 0, 1) ** 2 + jowl * np.exp(-((z + .55) / .32) ** 2)
            return x * sx * k, y * sy * k - chin * np.exp(-((z + .8) / .3) ** 2) * (y < 0), z * sz
        shape(b, f)
        L, D, W = nose; ny = -sy * .93
        parts = [b, tube([(0, ny + .06, eye_z + .14), (0, ny - L * .42, eye_z - D * .30), (0, ny - L, eye_z - D * .95)], [W * .62, W * .82, W * 1.12], seg=20)]
        parts.append(ball(W * 1.02, (0, ny - L * .93, eye_z - D * 1.02), sub=4))
        for q in (-1, 1): parts.append(ball(W * .52, (q * W * .78, ny - L * .60, eye_z - D * 1.06), sub=3))
        for q in (-1, 1):   # brow ridge + cheek
            parts.append(ball(.20, (q * eye_x * 1.02, -sy * .78, eye_z + eye * .82), (1.35, .8, .62), sub=3)); parts.append(ball(.24, (q * .46, -sy * .70, -.40), (1.1, .7, .9), sub=3))
            if ear: parts.append(ball(.25 * ear, (q * sx * 1.0, .02, .02), (.42, .82, 1.12), (0, 0, q * .35), sub=4))
        s.head = fuse(parts, .028, 5, name + "_head", s.skin, s.neck, .022, .6, seed)
        if ear:    # hollow of the ear
            def g(x, y, z):
                for q in (-1, 1):
                    d = np.exp(-(((x - q * sx * 1.10) / .10) ** 2 + ((y + .06) / .12) ** 2 + ((z - .03) / .17) ** 2)); x = x - q * d * .09
                return x, y, z
            shape(s.head, g)
        s.bvh = surface(s.head)
        # eyes
        white = clay("#efe6d2", prints=.35, rough=.34, sss=.25, size=.6, wear=.18, shine=.5); black = plain("#0c0a0a", .22, spec=.6); lidm = s.skin
        s.eyes = []
        for q in (-1, 1):
            e = empty(f"{name}_eye{q}", (q * eye_x, -sy * .74, eye_z), s.neck); ball(eye, mat=white, name=f"{name}_white{q}", parent=e, sub=5)
            gaze = empty(f"{name}_gaze{q}", (0, 0, 0), e); p = ball(eye * .36, (0, -eye * .925, 0), (1, .34, 1), mat=black, name=f"{name}_pupil{q}", parent=gaze, sub=4)
            up = empty(f"{name}_up{q}", (0, 0, 0), e); lo = empty(f"{name}_lo{q}", (0, 0, 0), e)
            u = cap_shell(eye * 1.035, eye * .17, 96, lidm, f"{name}_lidu{q}", up); d = cap_shell(eye * 1.03, eye * .14, 88, lidm, f"{name}_lidl{q}", lo); d.rotation_euler = (math.pi, 0, 0)
            for o in (u, d): dent(o, .010, .22, seed + q)
            br = tube([(-.27, .03, -.03), (-.10, -.05, .035), (.10, -.05, .03), (.27, .04, -.05)], [brow_r * .8, brow_r * 1.1, brow_r * 1.05, brow_r * .6], mat=clay(brow, prints=.4, size=.6), name=f"{name}_brow{q}", seg=12); dent(br, .014, .13, seed + 5 * q)
            bh = empty(f"{name}_browh{q}", (q * eye_x * 1.04, -sy * .74 - eye * .98, eye_z + eye * 1.42), s.neck); br.parent = bh; br.scale = (q, 1, 1)
            s.eyes.append(dict(q=q, gaze=gaze, up=up, lo=lo, brow=bh, brow0=bh.location.copy()))
        s.mz = mouth_z; s.mouths = {}
        s.face(0)

    def on_face(s, x, z, out=0.0):
        h = s.bvh.ray_cast(Vector((x, -4, z)), Vector((0, 1, 0)))
        return Vector((x, -s.hd[1], z)) if h[0] is None else h[0] + h[1] * out

    def mouth(s, key, w=.26, bend=.0, tilt=0.0, open=0.0, r=.022, teeth=False):
        """bend > 0 smiles. open > 0 makes a hole of that height."""
        if key in s.mouths: return
        h = empty(f"{s.name}_m_{key}", (0, 0, 0), s.neck); dark = clay("#4a1f1a", prints=0, rough=.6, size=.4)
        if open <= 0:
            P = [];
            for i in range(9):
                t = i / 4 - 1; P.append(s.on_face(t * w, s.mz + bend * (t * t - .35) + tilt * t, -.004))
            tube(P, [r * .5, r * .9, r, r, r, r, r, r * .9, r * .5], seg=10, n=4, mat=dark, parent=h, name=f"{s.name}_ml_{key}")
            # soft lower lip
            P = [s.on_face(t * w * .55, s.mz + bend * (t * t - .35) - .062, -.030) for t in (-1, -.5, 0, .5, 1)]
            tube(P, [.02, .042, .05, .042, .02], seg=12, n=6, mat=s.skin, parent=h, name=f"{s.name}_lip_{key}")
        else:
            n = 40; V = []; F = []; rim = []
            for ring, k in enumerate((0, .55, .9, 1.0)):
                for i in range(n):
                    a = 2 * math.pi * i / n; x = math.cos(a) * w * k; z = s.mz + math.sin(a) * open * k + bend * ((x / w) ** 2 - .35) + tilt * x / w
                    p = s.on_face(x, z, .010 if ring < 3 else .006); V.append(p)
                    if ring == 3: rim.append(p)
            for ring in range(3):
                for i in range(n): a = ring * n + i; b = ring * n + (i + 1) % n; F.append((a, a + n, b + n, b))
            obj(f"{s.name}_hole_{key}", V, F, clay("#2a0d0d", prints=0, rough=.8, size=.4), True, h)
            rim2 = [s.on_face(p.x, p.z, .004) for p in rim[::2]]; rim2.append(rim2[0]); tube(rim2, .034, seg=12, n=3, mat=s.skin, parent=h, name=f"{s.name}_rim_{key}", cap=False)
            tz = s.mz - open * .52; tube([s.on_face(-w * .45, tz, .02), s.on_face(0, tz + open * .18, .035), s.on_face(w * .45, tz, .02)], [.03, open * .34, .03], mat=clay("#c45a52", prints=.2, size=.4), parent=h, name=f"{s.name}_tongue_{key}")
            if teeth:
                tz = s.mz + open * .72 - bend * .3; tube([s.on_face(-w * .62, tz, .012), s.on_face(0, tz, .02), s.on_face(w * .62, tz, .012)], [open * .22, open * .26, open * .22], mat=clay("#efe6d2", prints=.1, size=.4), parent=h, name=f"{s.name}_teeth_{key}", flat=.5)
        s.mouths[key] = h

    # ---------- acting ----------
    def key(s, ob, f, **kw):
        for k, v in kw.items(): setattr(ob, k, v); ob.keyframe_insert(k, frame=f)

    def face(s, f, look=(0, 0), lid=.42, low=.16, brow=0.0, angry=0.0, mouth=None, lidr=None, browr=None):
        """look x,y -1..1 · lid 0 wide open .. 1 shut · low = lower lid · brow up/down · angry > 0 frown, < 0 worried"""
        for e in s.eyes:
            q = e["q"]; l = lid if (lidr is None or q < 0) else lidr; b = brow if (browr is None or q < 0) else browr
            s.key(e["gaze"], f, rotation_euler=(math.radians(-look[1] * 30), 0, math.radians(look[0] * 38)))
            # hemisphere opening starts pointing down; turn it back to open
            s.key(e["up"], f, rotation_euler=(math.radians(-62 + 74 * l), math.radians(q * angry * 14), 0)); s.key(e["lo"], f, rotation_euler=(math.radians(58 - 62 * low), 0, 0))
            s.key(e["brow"], f, location=e["brow0"] + Vector((0, 0, b * .16 - max(0, l - .45) * .10 - angry * .04)), rotation_euler=(0, math.radians(q * angry * 24), 0))
        if mouth is not None:
            for k, h in s.mouths.items():
                for c in h.children: c.hide_render = k != mouth; c.hide_viewport = k != mouth; c.keyframe_insert("hide_render", frame=f)
