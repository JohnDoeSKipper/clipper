"""A clay person: egg head, long nose, big ivory eyes with real lids. Faces -Y, stands on z = 0. Everything that acts is a separate piece, like in stop motion.
The film sets a pose for every picture with Puppet.act(state): everything flows, nothing is swapped, nothing trembles."""
from kit import *

def surface(ob):
    me = ob.data; return BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])

# how far each finger curls, how wide they stand apart, where the thumb goes
HANDS = dict(open=((.05, .05, .05, .05), .30, (-.42, .02, -.30)), rest=((.55, .62, .68, .72), .08, (-.22, .14, -.36)), fist=((1.9, 1.9, 1.9, 1.9), .08, (-.12, .24, -.30)),
             point=((.02, 1.8, 1.9, 1.9), .08, (-.10, .24, -.30)), grip=((1.25, 1.25, 1.25, 1.25), .08, (-.16, .28, -.28)), stop=((-.12, -.12, -.12, -.12), .34, (-.44, .0, -.26)),
             hold=((.92, .98, 1.02, 1.08), .10, (-.27, .05, -.30)))
def between(a, b, p):
    """part of the way from one set of numbers to another"""
    return tuple(between(x, y, p) for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * p

def hand(kind, mat, name, side=1, s=1.0, parent=None):
    """fingers point -Z, palm faces +Y (towards the body side turns with side). kind = a name, or (one, the next, how far between them)"""
    curl, spread, t = HANDS[kind] if isinstance(kind, str) else between(HANDS[kind[0]], HANDS[kind[1]], kind[2]); P = []
    P.append(ball(.21 * s, (0, 0, -.16 * s), (1.0, .62, 1.12), sub=3)); P.append(ball(.13 * s, (0, 0, .02 * s), (1, .85, 1.3), sub=3))
    fx = [-.135, -.045, .045, .135]; ln = [.20, .25, .25, .19]
    for k in range(4):
        a = curl[k]; x = fx[k] * s; z = -.32 * s; sx = (k - 1.5) * spread * .42
        l = ln[k] * s; p0 = Vector((x, 0, z + .06 * s)); d1 = Vector((sx, math.sin(a * .5), -math.cos(a * .5))); p1 = p0 + d1 * l * .62; d2 = Vector((sx, math.sin(a * 1.35), -math.cos(a * 1.35))); p2 = p1 + d2 * l * .62
        P.append(tube([p0, p1, p2], [.074 * s, .073 * s, .064 * s], seg=12, n=5))
    P.append(tube([(-.13 * s, .02 * s, -.10 * s), ((-.13 + t[0]) * .55 * s, t[1] * .6 * s, -.22 * s), (t[0] * s, t[1] * s, t[2] * s)], [.085 * s, .080 * s, .066 * s], seg=12, n=5))
    o = fuse(P, .022 * s, 3, name, mat, parent, .010 * s, .16, side + 3)
    if side > 0: shape(o, lambda x, y, z: (-x, y, z)); o.data.flip_normals()
    return o

def swap(ob, new):
    """gives an object the shape of another one, which disappears"""
    old = ob.data; ob.data = new.data; bpy.data.objects.remove(new)
    if old.users == 0: bpy.data.meshes.remove(old)

class Puppet:
    def __init__(s, name, skin="#c98a63", head=(1.0, .95, 1.22, .10), nose=(.46, .30, .17), eye=.31, eye_x=.36, eye_z=.16, brow="#5a4a3e", brow_r=.075, seed=1, mouth_z=-.62, ear=1.0, chin=0.0, jowl=0.0, neck_z=4.0, shoulders=(.78, 3.45), arm=(1.05, 1.0, .20, .155), size=1.0, lid_col=None, old=0.0):
        s.name = name; s.seed = seed; s.root = empty(name); s.body = empty(name + "_body", (0, 0, 0), s.root); s.neck = empty(name + "_neck", (0, 0, neck_z), s.body); s.skull = empty(name + "_skull", (0, -.06, .95), s.neck)
        s.skin = clay(skin, sss=.12); s.hd = head; s.eye_r = eye; s.ex = eye_x; s.ez = eye_z; s.sh = shoulders; s.arm = arm; s.old = old; s.parts = []
        s.root.scale = (size,) * 3
        sx, sy, sz, egg = head
        b = ball(1, sub=5)
        def f(x, y, z):
            k = 1 - egg * z - .08 * np.clip(z, 0, 1) ** 2 + jowl * np.exp(-((z + .55) / .32) ** 2)
            return x * sx * k, y * sy * k - chin * np.exp(-((z + .8) / .3) ** 2) * (y < 0), z * sz
        shape(b, f)
        L, D, W = nose; ny = -sy * .93
        s.nosed = (W, eye_z - D * 1.02 - W * 1.02, (sx, sy, sz, egg), chin, jowl)
        parts = [b, tube([(0, ny + .06, eye_z + .14), (0, ny - L * .42, eye_z - D * .30), (0, ny - L, eye_z - D * .95)], [W * .62, W * .82, W * 1.12], seg=20)]
        parts.append(ball(W * 1.02, (0, ny - L * .93, eye_z - D * 1.02), sub=4))
        for q in (-1, 1): parts.append(ball(W * .52, (q * W * .78, ny - L * .60, eye_z - D * 1.06), sub=3))
        for q in (-1, 1):
            parts.append(ball(.20, (q * eye_x * 1.02, -sy * .78, eye_z + eye * .82), (1.35, .8, .62), sub=3)); parts.append(ball(.24, (q * .46, -sy * .70, -.40), (1.1, .7, .9), sub=3))
            if ear: parts.append(ball(.25 * ear, (q * sx * 1.0, .02, .02), (.42, .82, 1.12), (0, 0, q * .35), sub=4))
        parts.append(tube([(0, .05, -.75), (0, .06, -1.25), (0, .04, -1.7)], [.42, .36, .42], seg=20))
        s.head = fuse(parts, .026, 4, name + "_head", s.skin, s.skull, .026, .5, seed)
        if ear:
            def g(x, y, z):
                for q in (-1, 1):
                    d = np.exp(-(((x - q * sx * 1.10) / .10) ** 2 + ((y + .06) / .12) ** 2 + ((z - .03) / .17) ** 2)); x = x - q * d * .09
                return x, y, z
            shape(s.head, g)
        if old:   # wrinkles on the forehead and beside the eyes
            def g(x, y, z):
                for k, zz in enumerate((.62, .76, .90)):
                    w = np.exp(-((z - zz - .03 * np.sin(x * 5 + k)) / .022) ** 2) * np.exp(-(x / .5) ** 4) * (y < 0); y = y + w * .030 * old
                return x, y, z
            shape(s.head, g)
        s.bvh = surface(s.head)
        white = clay("#f1e8d4", prints=.35, rough=.36, size=.6, wear=.16, shine=.5); black = plain("#0b0909", .25, spec=.6); lidm = clay(lid_col, sss=.12) if lid_col else s.skin
        s.eyes = []
        for q in (-1, 1):
            e = empty(f"{name}_eye{q}", (q * eye_x, -sy * .74, eye_z), s.skull); ball(eye, mat=white, name=f"{name}_white{q}", parent=e, sub=5)
            gaze = empty(f"{name}_gaze{q}", (0, 0, 0), e); pu = empty(f"{name}_pu{q}", (0, -eye * .925, 0), gaze); ball(eye * .36, (0, 0, 0), (1, .34, 1), mat=black, name=f"{name}_pupil{q}", parent=pu, sub=4)
            up = empty(f"{name}_up{q}", (0, 0, 0), e); lo = empty(f"{name}_lo{q}", (0, 0, 0), e)
            u = cap_shell(eye * 1.035, eye * .17, 96, lidm, f"{name}_lidu{q}", up); d = cap_shell(eye * 1.03, eye * .14, 88, lidm, f"{name}_lidl{q}", lo); d.rotation_euler = (math.pi, 0, 0)
            for o in (u, d): dent(o, .012, .20, seed + q)
            br = tube([(-.27, .03, -.03), (-.10, -.05, .035), (.10, -.05, .03), (.27, .04, -.05)], [brow_r * .8, brow_r * 1.1, brow_r * 1.05, brow_r * .6], mat=clay(brow, prints=.4, size=.6), name=f"{name}_brow{q}", seg=12); dent(br, .016, .11, seed + 5 * q)
            bh = empty(f"{name}_browh{q}", (q * eye_x * 1.04, -sy * .74 - eye * .98, eye_z + eye * 1.42), s.skull); br.parent = bh; br.scale = (q, 1, 1)
            s.eyes.append(dict(q=q, gaze=gaze, pu=pu, up=up, lo=lo, brow=bh, brow0=bh.location.copy()))
        s.mz = mouth_z; s.mouths = {}; s.lips = {}; s.said = None; s.dark = None; s.palms = {}; s.hands = {-1: {}, 1: {}}; s.wrist = {q: empty(f"{name}_wrist{q}", (0, 0, 0), s.body) for q in (-1, 1)}; s.sleeve = None; s.arms = {}; s.legs = None; s.moving = []
        s.held = {}

    # ---------- making ----------
    def on_face(s, x, z, out=0.0):
        h = s.bvh.ray_cast(Vector((x, -4, z)), Vector((0, 1, 0)))
        return Vector((x, -s.hd[1], z)) if h[0] is None else h[0] + h[1] * out

    def on_skin(s, x, z, out=0.0):
        """like on_face, but the nose does not count"""
        p = s.on_face(x, z, out); a, b, c, _ = s.hd; q = 1 - min(.96, (x / a) ** 2 + (z / c) ** 2); y = -b * math.sqrt(q) - out; return Vector((p.x, max(p.y, y - .05), p.z))

    def on_lip(s, x, z, out=0.0):
        """like on_face, but behind the nose: a mouth that opens wide goes up behind a big nose, never over its tip"""
        p = s.on_face(x, z, out); W, low, (sx, sy, sz, egg), chin, jowl = s.nosed
        if abs(x) > W * 1.7 or z < low - .05: return p
        q = z / sz; k = 1 - egg * q - .08 * max(0, q) ** 2 + jowl * math.exp(-((q + .55) / .32) ** 2); y = -sy * k * math.sqrt(max(.04, 1 - (x / (sx * k)) ** 2 - q * q)) - chin * math.exp(-((q + .8) / .3) ** 2) - .02 - out
        u = max(0, min(1, (y - p.y - .03) / .06)); u = u * u * (3 - 2 * u); return Vector((p.x + (x - p.x) * u, p.y + (y - p.y) * u, p.z + (z - p.z) * u))

    def mouth(s, key, w=.26, bend=.0, tilt=0.0, open=0.0, r=.022, teeth=False, tongue=True, dark="#4a1f1a"):
        """learns a mouth. Mouths are numbers, so one can flow into the next: speak() builds what is between them"""
        s.mouths.setdefault(key, (w, bend, tilt, max(0.0, open), r, float(bool(teeth and open > 0)), float(bool(tongue and open > 0)))); s.dark = dark; return s

    def speak(s, a, b=None, p=0.0):
        """the mouth on the face: a, or p of the way from a to b"""
        first = next(iter(s.mouths), None)
        if first is None: return
        a = s.mouths.get(a, s.mouths[first]); m = tuple(round(v, 4) for v in (a if b is None else between(a, s.mouths.get(b, s.mouths[first]), p)))
        if m == s.said: return
        s.said = m; w, bend, tilt, open, r, teeth, tongue = m; dark = clay(s.dark, prints=0, rough=.6, size=.4); new = {}
        if open < .034:                                  # closed: a dark line, and the lower lip
            P = [s.on_face(t * w, s.mz + bend * (t * t - .35) + tilt * t, -.004) for t in np.linspace(-1, 1, 9)]; r = max(r, open)
            new["line"] = tube(P, [r * .5, r * .9, r, r, r, r, r, r * .9, r * .5], seg=10, n=4, mat=dark, name=f"{s.name}_ml"); k = 1 - open / .034 * .6
            new["lip"] = tube([s.on_face(t * w * .55, s.mz + bend * (t * t - .35) - .062, -.030) for t in (-1, -.5, 0, .5, 1)], [.02 * k, .042 * k, .05 * k, .042 * k, .02 * k], seg=12, n=6, mat=s.skin, name=f"{s.name}_lip")
        else:
            n = 40; V = []; F = []; rim = []
            for ring, k in enumerate((0, .55, .9, 1.0)):
                for i in range(n):
                    a = 2 * math.pi * i / n; x = math.cos(a) * w * k; z = s.mz + math.sin(a) * open * k + bend * ((x / w) ** 2 - .35) + tilt * x / w; q = s.on_lip(x, z, .010 if ring < 3 else .006); V.append(q)
                    if ring == 3: rim.append(q)
            for ring in range(3):
                for i in range(n): a = ring * n + i; b = ring * n + (i + 1) % n; F.append((a, a + n, b + n, b))
            new["hole"] = obj(f"{s.name}_hole", V, F, clay("#2a0d0d", prints=0, rough=.8, size=.4), True); rim2 = [s.on_lip(q.x, q.z, .004) for q in rim[::2]]; rim2.append(rim2[0]); new["rim"] = tube(rim2, .034, seg=12, n=3, mat=s.skin, name=f"{s.name}_rim", cap=False)
            if tongue > .3 and open > .06: tz = s.mz - open * .52; new["tongue"] = tube([s.on_face(-w * .45, tz, .02), s.on_face(0, tz + open * .18, .035), s.on_face(w * .45, tz, .02)], [.03 * tongue, open * .34 * tongue, .03 * tongue], mat=clay("#c45a52", prints=.2, size=.4), name=f"{s.name}_tongue")
            if teeth > .3:      # a row that follows the upper lip. It lies on the dark hole itself, so no part of it can sink in, not even where the lip reaches the nose
                KS = (0, .55, .9, 1.0); TV = []; TF = []; X = np.linspace(-.90, .90, 25); m = 7
                def inside(x, u):       # x along the mouth, u above its middle line, both -1..1: the place on the hole
                    k = min(.999, math.hypot(x, u)); a = (math.atan2(u, x) % (2 * math.pi)) / (2 * math.pi) * n; i = int(a) % n; f = a - int(a); g = max(j for j in range(3) if KS[j] <= k); h = (k - KS[g]) / (KS[g + 1] - KS[g]); e = (i + 1) % n
                    return (V[g * n + i].lerp(V[g * n + e], f)).lerp(V[(g + 1) * n + i].lerp(V[(g + 1) * n + e], f), h)
                for x in X:
                    top = math.sqrt(.985 ** 2 - x * x); tall = .40 * teeth * (1 - .62 * abs(x / .9) ** 3)
                    for j in range(m): q = inside(x, top - tall * j / (m - 1)); TV.append(q + Vector((0, -(.006 + .030 * math.sin(math.pi * min(1, .12 + j / (m - 1))) ** .5 * (1 - abs(x / .9) ** 6)), 0)))
                for c in range(len(X) - 1):
                    for j in range(m - 1): i = c * m + j; TF.append((i, i + 1, i + m + 1, i + m))
                new["teeth"] = obj(f"{s.name}_teeth", TV, TF, clay("#efe6d2", prints=.1, size=.4), True)
        for k in ("line", "lip", "hole", "rim", "tongue", "teeth"):
            ob = s.lips.get(k)
            if k not in new:
                if ob: ob.hide_render = True
            elif ob is None: new[k].parent = s.skull; s.lips[k] = new[k]
            else: swap(ob, new[k]); ob.hide_render = False

    def grow(s, where, lift=.06, groove=.03, waves=16, mat=None, name="hair", voxel=.024, along="z", seed=0):
        """a cap of clay pressed on the skull wherever where(x,y,z) > 0, with combed grooves"""
        me = s.head.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); no = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("normal", no); no = no.reshape(-1, 3)
        w = where(co[:, 0], co[:, 1], co[:, 2]); keep = w > 0; idx = -np.ones(len(co), int); idx[keep] = np.arange(keep.sum())
        a = np.arctan2(co[:, 0], co[:, 1] if along == "z" else -co[:, 2]); g = np.sin(a * waves + 3 * np.sin(co[:, 2] * 2.3 + seed)) * groove
        t = np.clip(w * 6, .25, 1) * lift + g * np.clip(w * 5, 0, 1)
        V = np.concatenate([(co + no * t[:, None])[keep], (co - no * .05)[keep]]); n = int(keep.sum()); F = []; edge = {}
        for p in me.polygons:
            v = [int(idx[i]) for i in p.vertices]
            if min(v) < 0: continue
            F.append(tuple(v)); F.append(tuple(i + n for i in reversed(v)))
            for i in range(len(v)): e = (v[i], v[(i + 1) % len(v)]); edge[e] = 1
        for a_, b_ in list(edge):
            if (b_, a_) not in edge: F.append((b_, a_, a_ + n, b_ + n))
        o = obj(name, V, F); return fuse([o], voxel, 2, f"{s.name}_{name}", mat, s.skull, .012, .2, seed)

    def tufts(s, roots, mat, name="tufts", voxel=.022, n=5, smooth=2, seed=0, parent=None):
        """rolled strands: roots = [(points, radii)], pressed together"""
        return fuse([tube(P, R, seg=12, n=n) for P, R in roots], voxel, smooth, f"{s.name}_{name}", mat, parent or s.skull, .012, .18, seed)

    def beard(s, mat, length=1.2, width=.95, clumps=17, wave=.10, seed=2, top=-.42, gap=.20, r=.15):
        """locks hanging from the jaw, a moustache on top"""
        rnd = random.Random(seed); R = []
        for row, (zz, ln) in enumerate(((-.95, 1.0), (-.72, .80), (-.52, .52))):
            m = clumps - row * 4
            for i in range(m):
                t = i / (m - 1) * 2 - 1; ang = t * 1.42; x = math.sin(ang) * width * .92; y = -math.cos(ang) * s.hd[1] * .86; z = zz + .34 * abs(t) ** 2.2 + rnd.uniform(-.03, .03)
                if row == 2 and abs(t) < gap * 2.4: continue
                h = s.bvh.find_nearest(Vector((x, y, z)))[0]; l = length * ln * (1 - .50 * abs(t) ** 1.7) * rnd.uniform(.88, 1.1); d = Vector((x * .30, y * .42, 0)); w = rnd.uniform(-1, 1) * wave
                P = [h + Vector((0, 0, .06)), h + d * .34 + Vector((w, 0, -l * .34)), h + d * .46 + Vector((-w, 0, -l * .70)), h + d * .36 + Vector((w * .8 - x * .16, 0, -l))]
                rr = r * rnd.uniform(.85, 1.12); R.append((P, [rr * .8, rr, rr * .78, rr * .22]))
        s.tufts(R, mat, "beard", .024, seed=seed)
        M = []
        for q in (-1, 1):
            for k in range(3):
                z = s.mz + .19 - k * .03; P = [s.on_face(q * .03, z + .02, .05 - k * .01), s.on_face(q * .22, z + .01, .07 - k * .01), s.on_face(q * .42, z - .13 - k * .05, .06), s.on_face(q * .56, z - .30 - k * .08, .04) + Vector((q * .04, 0, 0))]
                M.append((P, [.05, .085, .07, .02]))
        s.tufts(M, mat, "moustache", .02, seed=seed + 1); return s

    def give(s, kinds=("rest", "open"), skin=None, size=1.0):
        """two hands that can take these shapes"""
        s.palm = (skin or s.skin, size)
        for q in (-1, 1): s.hands[q] = dict(kinds=kinds, ob=hand(kinds[0], s.palm[0], f"{s.name}_hand{q}", q, size, s.wrist[q])); s.palms[(q, kinds[0], None, 0)] = s.hands[q]["ob"].data
        return s

    def hold(s, q, a, b=None, p=0.0):
        """the hand on side q: shape a, or p of the way from a to b (in tenths, every tenth is made once)"""
        K = s.hands[q]["kinds"]; a = a if a in K else K[0]; b = b if b in K else None; p = round(p, 1); key = (q, a, None, 0) if b is None or p <= 0 or a == b else (q, b, None, 0) if p >= 1 else (q, a, b, p)
        if key not in s.palms:
            o = hand(key[1] if key[2] is None else key[1:], s.palm[0], f"{s.name}_h", q, s.palm[1]); s.palms[key] = o.data; bpy.data.objects.remove(o)
        s.hands[q]["ob"].data = s.palms[key]

    def attach(s, ob, to="skull"):
        ob.parent = dict(skull=s.skull, body=s.body, root=s.root, neck=s.neck)[to]; return ob

    # ---------- acting ----------
    REST = dict(hlout=0, hrout=0, x=0, y=0, z=0, turn=0, pitch=0, roll=0, lean=0, bow=0, bob=0, nod=0, yaw=0, tip=0, lx=0, ly=0, lid=.38, lidr=None, low=.14, brow=0, browr=None, angry=0, mouth="line", pupil=1.0,
                hlx=-1.05, hly=-.30, hlz=1.75, hlk="rest", hl=(0, 0, 0), hrx=1.05, hry=-.30, hrz=1.75, hrk="rest", hr=(0, 0, 0), sq=0, neck=0, flx=0, fly=0, flz=0, flp=0, frx=0, fry=0, frz=0, frp=0)

    def act(s, st):
        st = {**s.REST, **st}; R = math.radians
        if st.get("gait") is not None:      # walking or running: gait = how many double steps so far
            g, A, up, arm = st["gait"] * 2 * math.pi, st.get("stride", .8), st.get("lift", .55), st.get("pump", .55)
            for q, k in ((0, "l"), (math.pi, "r")): a = g + q; st[f"f{k}y"] += -math.cos(a) * A; st[f"f{k}z"] += max(0, -math.sin(a)) ** 1.4 * up; st[f"f{k}p"] += math.sin(a) * 34 * min(1, A); st[f"h{k}y"] += math.cos(a) * arm; st[f"h{k}z"] += math.cos(a) ** 2 * arm * .35
            st["bob"] += math.sin(g) ** 2 * .22 * min(1, up * 2) - .06; st["lean"] += math.sin(g) * 3; st["tip"] -= math.sin(g - .5) * 4 * min(1, A); st["nod"] += math.cos(2 * g - .6) * 1.6 * min(1, A)
        s.root.location = (st["x"], st["y"], st["z"]); s.root.rotation_euler = (Matrix.Rotation(R(st["turn"]), 3, "Z") @ Matrix.Rotation(R(st["pitch"]), 3, "X") @ Matrix.Rotation(R(st["roll"]), 3, "Y")).to_euler(); s.body.rotation_euler = (R(st["bow"]), R(st["lean"]), 0); s.body.location = (0, 0, st["bob"]); s.body.scale = (1 + st["sq"] * .5, 1 + st["sq"] * .5, 1 - st["sq"])
        s.neck.rotation_euler = (R(st["nod"]), R(st["tip"]), R(st["yaw"])); s.skull.location = (0, -.06, .95 + st["neck"])
        for e in s.eyes:
            q = e["q"]; l = st["lid"] if st["lidr"] is None or q < 0 else st["lidr"]; b = st["brow"] if st["browr"] is None or q < 0 else st["browr"]; a = st["angry"]
            e["gaze"].rotation_euler = (R(-st["ly"] * 30), 0, R(st["lx"] * 38)); e["pu"].scale = (st["pupil"],) * 3
            e["up"].rotation_euler = (R(-62 + 78 * l + 112 * max(0, l - .75)), R(q * a * 14 * min(1, max(0, (.95 - l) / .25))), 0); e["lo"].rotation_euler = (R(58 - 62 * st["low"]), 0, 0)
            e["brow"].location = e["brow0"] + Vector((0, 0, b * .17 - max(0, l - .45) * .12 - a * .04)); e["brow"].rotation_euler = (0, R(q * a * 24), 0)
        s.speak(*(st["mouth"] if isinstance(st["mouth"], tuple) else (st["mouth"],)))
        for q, L in ((-1, "l"), (1, "r")):
            if not s.hands[q]: continue
            H = Vector((st[f"h{L}x"], st[f"h{L}y"], st[f"h{L}z"])); S = Vector((q * s.sh[0], 0, s.sh[1])); l1, l2, r1, r2 = s.arm; d = (H - S).length; mx = (l1 + l2) * .995
            if d > mx: H = S + (H - S) * (mx / d); d = mx
            a = (l1 * l1 - l2 * l2 + d * d) / (2 * d); hh = math.sqrt(max(0, l1 * l1 - a * a)); dr = (H - S).normalized(); pole = Vector((q * .75, .55, -.6)).lerp(Vector((q, .10, .10)), st[f"h{L}out"]); pole = (pole - dr * pole.dot(dr)).normalized(); E = S + dr * a + pole * hh   # out = 1: the elbow stands out to the side
            for key, mat, k0, k1, grow_, cut in (s.sleeve or [("arm", s.skin, 0, 1, 1.0, 1.0)]):   # which part of the arm each piece covers
                P = catmull([S, S.lerp(E, .55) + pole * .03, E, E.lerp(H, .5) - pole * .02, H], 12); P = P[int(k0 * (len(P) - 1)):max(int(k0 * (len(P) - 1)) + 2, int(k1 * (len(P) - 1)) + 1)]
                t = np.linspace(k0, k1, len(P)); rad = np.interp(t, [0, .5, 1], [r1, (r1 + r2) / 2, r2]) * grow_ * np.interp(np.linspace(0, 1, len(P)), [0, 1], [1, cut])
                ob = s.arms.get((q, key)); tmp = tube(P, list(rad), seg=28, n=2, mat=mat, name=f"{s.name}_{key}{q}")
                if ob is None: s.arms[(q, key)] = tmp; tmp.parent = s.body
                else: old = ob.data; ob.data = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(old)
            w = s.wrist[q]; w.location = H; f = (H - E).normalized(); rot = f.to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Euler([R(v) for v in st[f"h{L}"]]).to_matrix().to_4x4(); w.rotation_euler = rot.to_euler()
            k = st[f"h{L}k"]; s.hold(q, *(k if isinstance(k, tuple) else (k,)))
        if s.legs: s.step(st)
        for fn in s.moving: fn(st)

    def walk(s, hip=(.30, 1.55), foot=(.30, .32), r=(.24, .17), mat=None, make=None, knee=1.0, shaft=None):
        """legs that bend: make(q) builds a foot whose ankle is at its origin and whose toes point to -Y; shaft = (clay, how much of the leg) for high boots"""
        s.legs = dict(hip=hip, foot=foot, r=r, mat=mat or s.skin, ob={}, knee=knee, shaft=shaft, ankle={q: empty(f"{s.name}_ankle{q}", (q * foot[0], 0, foot[1]), s.root) for q in (-1, 1)})
        for q in (-1, 1):
            for o in make(q): o.parent = s.legs["ankle"][q]
        return s

    def step(s, st):
        g = s.legs; hz = g["hip"][1] + st["bob"]; L = g["hip"][1] - g["foot"][1]
        for q, k in ((-1, "l"), (1, "r")):
            H = Vector((q * g["hip"][0], 0, hz)); A = Vector((q * g["foot"][0] + st[f"f{k}x"], st[f"f{k}y"], g["foot"][1] + st[f"f{k}z"])); d = max(.05, (A - H).length); half = max(L * .53, d * .5001); dr = (A - H).normalized(); pole = Vector((q * .12, -1, .15)); pole = (pole - dr * pole.dot(dr)).normalized(); E = (H + A) / 2 + pole * math.sqrt(max(0, half * half - d * d / 4)) * g["knee"]
            tmp = tube([H + Vector((0, 0, .15)), E, A], [g["r"][0], (g["r"][0] + g["r"][1]) / 2, g["r"][1]], seg=26, n=10, mat=g["mat"], name=f"{s.name}_leg{q}"); ob = g["ob"].get(q)
            if ob is None: g["ob"][q] = tmp; tmp.parent = s.root
            else: old = ob.data; ob.data = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(old)
            if g["shaft"]:
                sm, part = g["shaft"]; C = catmull([H + Vector((0, 0, .15)), E, A], 6); n = max(2, int(len(C) * part)); C = C[-n:]; r1 = g["r"][1] * 1.16; tmp = tube([C[0], C[0].lerp(C[-1], .12), C[len(C) // 2], C[-1]], [r1 * 1.42, r1 * 1.22, r1 * 1.10, r1], seg=28, n=8, mat=sm, name=f"{s.name}_shaft{q}"); ob = g["ob"].get((q, "s"))
                if ob is None: g["ob"][(q, "s")] = tmp; tmp.parent = s.root
                else: old = ob.data; ob.data = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(old)
            an = g["ankle"][q]; an.location = A; an.rotation_euler = (math.radians(st[f"f{k}p"]), 0, math.radians(q * 8))
