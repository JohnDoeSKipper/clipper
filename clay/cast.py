"""The people (and rabbits) of the clay films."""
from puppet import *

def lathe(prof, mat=None, name="robe", folds=0, depth=.10, fold_top=.75, top=None, flat=.80, seed=0, voxel=.034, thick=.13, parent=None, seg=160, lean=0, smooth=2, lumps=.015, lining=True, twist=.25):
    """clay cloth round a body. prof = [(z, radius)] from the hem up. top(angle) cuts the upper edge (angle 0 = front, + = its left (x > 0)). folds = how many."""
    z0, z1 = prof[0][0], prof[-1][0]; nv = 46; rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(6)]; V = []; F = []
    for layer in (0, 1):
        for i in range(nv + 1):
            for k in range(seg):
                a = 2 * math.pi * k / seg; zt = top(a) if top else z1; z = z0 + (zt - z0) * i / nv; v = (z - z0) / (z1 - z0); r = float(np.interp(z, [p[0] for p in prof], [p[1] for p in prof]))
                if folds:
                    w = a + twist * math.sin(v * 2.4 + ph[0]) + .12 * math.sin(3 * a + ph[1]); g = abs(math.sin(w * folds / 2 + .9 * math.sin(2 * a + ph[2]))) ** .7 - .55; r *= 1 + depth * g * max(0, 1 - v / fold_top) ** .7
                r -= thick * layer; V.append((math.sin(a) * r, -math.cos(a) * r * flat, z))
    n = (nv + 1) * seg
    for i in range(nv):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg; F.append((a, b, b + seg, a + seg)); F.append((n + b, n + a, n + a + seg, n + b + seg))
    for i, up in ((0, 0), (nv, 1)):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; F.append((b, a, n + a, n + b) if not up else (a, b, n + b, n + a))
    if lining:   # nobody looks up a robe
        q = [(math.sin(2 * math.pi * k / 48) * prof[0][1] * .93, -math.cos(2 * math.pi * k / 48) * prof[0][1] * .93 * flat, z0 + .16) for k in range(48)]; obj(name + "_lining", q + [(0, 0, z0 + .30)], [((k + 1) % 48, k, 48) for k in range(48)], mat, True, parent)
    return fuse([obj(name, V, F)], voxel, smooth, name, mat, parent, lumps, .30, seed)

def sandal(p, q, skin, strap="#5b3a26", s=1.0):
    sole = tube([(0, .20 * s, -.27 * s), (0, -.15 * s, -.27 * s), (q * .02 * s, -.52 * s, -.27 * s)], [.20 * s, .22 * s, .19 * s], flat=.28, mat=clay(strap, size=.6), name="sole", up=(0, 0, 1), seg=18)
    P = [ball(.19 * s, (0, .10 * s, -.10 * s), (1, 1.1, .85), sub=3), ball(.20 * s, (0, -.16 * s, -.14 * s), (1.0, 1.5, .62), sub=3)]
    for k, (x, r) in enumerate(((-.13, .082), (-.045, .070), (.035, .064), (.105, .058), (.165, .052))): P.append(ball(r * s, (-q * x * s, (-.50 + abs(k - .6) * .028) * s, -.15 * s), (1, 1.25, .95), sub=3))
    f = fuse(P, .024 * s, 3, "foot", skin, None, .010, .15, q + 5); b = tube([(-.20 * s, -.20 * s, -.20 * s), (0, -.23 * s, .015 * s), (.20 * s, -.20 * s, -.20 * s)], [.05 * s] * 3, flat=.42, mat=clay(strap, size=.6), name="strap", up=(0, 1, 0)); return [sole, f, b]

def boot(p, q, col="#1d1b1e", s=1.0, high=.62):
    m = clay(col, prints=.5, size=.7, shine=.55, rough=.42); P = [tube([(0, .02, high * s), (0, .02, .2 * s), (0, .03, -.12 * s)], [.25 * s, .21 * s, .20 * s], seg=18), ball(.21 * s, (0, -.02, -.12 * s), (1, 1.15, .8), sub=3), ball(.22 * s, (0, -.27 * s, -.16 * s), (.98, 1.45, .62), sub=3), tube([(0, .02, high * s), (0, .02, (high - .10) * s)], [.29 * s, .29 * s], seg=18)]
    return [fuse(P, .024 * s, 3, "boot", m, None, .012, .18, q + 9), tube([(0, .18 * s, -.28 * s), (0, -.48 * s, -.28 * s)], [.20 * s, .19 * s], flat=.25, mat=clay("#3a2a20", size=.6), name="heel")]

def torso(p, mat, r=.80, flat=.76, z=(1.5, 3.95), belly=0.0, name="torso"):
    P = [ball(1, (0, 0, (z[0] + z[1]) / 2 - .1), (r * .98, r * flat, (z[1] - z[0]) * .55), sub=4), ball(1, (0, .02, z[1] - .55), (r * 1.10, r * flat * .92, .50), sub=4)]
    if belly: P.append(ball(1, (0, -.16, z[0] + .75), (r * .92, r * flat * (.9 + belly), .72), sub=4))
    return fuse(P, .034, 4, f"{p.name}_{name}", mat, p.body, .02, .4, p.seed)

# ---------- Diogenes ----------
def diogenes(name="diogenes"):
    p = Puppet(name, skin="#c07c52", nose=(.50, .42, .19), seed=3, head=(1.0, .95, 1.18, .06), old=1.0, brow="#ece6d8", brow_r=.10, neck_z=3.85, shoulders=(.74, 3.35), arm=(1.08, 1.05, .185, .145), mouth_z=-.60)
    p.mouth("line", w=.22, bend=-.03).mouth("smile", w=.30, bend=.12).mouth("talk", w=.17, open=.10).mouth("oh", w=.12, open=.13).mouth("grump", w=.24, bend=-.10)
    h = clay("#ece5d6", prints=.5, size=.7); rnd = random.Random(4); R = []
    # beard in rolled locks
    for row, (zz, ln, m) in enumerate(((-.98, 1.0, 11), (-.74, .84, 10), (-.50, .58, 9))):
        for i in range(m):
            t = i / (m - 1) * 2 - 1; ang = t * 1.40; x = math.sin(ang) * .90; y = -math.cos(ang) * .84; z = zz + .38 * abs(t) ** 2
            if row == 2 and abs(t) < .55: continue
            a = p.bvh.find_nearest(Vector((x, y, z)))[0]; l = 1.30 * ln * (1 - .52 * abs(t) ** 1.6) * rnd.uniform(.9, 1.1); d = Vector((x * .34, y * .44, 0)); w = .11 * (1 if (i + row) % 2 else -1)
            R.append(([a + Vector((0, 0, .08)), a + d * .42 + Vector((w, 0, -l * .30)), a + d * .52 + Vector((-w, 0, -l * .62)), a + d * .40 + Vector((w * .9 - x * .12, 0, -l * .92)), a + d * .30 + Vector((w * .2 - x * .16, 0, -l * 1.02))], [.13, .165, .145, .085, .03]))
    # a bed of clay under the locks, so that nobody sees through the beard
    B = [ball(1, (0, -.52, -1.12), (.80, .40, .62), sub=4), ball(1, (0, -.60, -1.62), (.60, .34, .58), sub=4), ball(1, (0, -.62, -2.05), (.34, .24, .40), sub=4)] + [ball(1, (q * .66, -.34, -.86), (.34, .44, .50), sub=4) for q in (-1, 1)]; fuse(B, .04, 6, name + "_beardbed", h, p.skull, .02, .3, 5)
    p.tufts(R, h, "beard", .021, n=6, smooth=1, seed=2)
    M = []
    for q in (-1, 1):
        for k in range(2): z = p.mz + .22 - k * .05; M.append(([p.on_skin(q * .03, z - .05, .10), p.on_skin(q * .20, z - .05, .14), p.on_skin(q * .42, z - .17 - k * .06, .13), p.on_skin(q * .62, z - .26 - k * .12, .12) + Vector((q * .06, 0, .06))], [.09, .12, .095, .03]))
    p.tufts(M, h, "moustache", .02, n=6, smooth=1, seed=3); R = []
    for q in (-1, 1):
        for k in range(8):
            a = math.radians(80 + k * 14); x = math.sin(a) * q; y = -math.cos(a)
            for m in range(3):
                z = .38 - .08 * (k % 2) - .045 * k - m * .27; h0 = p.bvh.find_nearest(Vector((x * .95, y * .9, z)))[0]; d = Vector((x, y * .9, .10 - .25 * m)).normalized(); l = rnd.uniform(.30, .46); c = rnd.choice((-1, 1)) * .07
                R.append(([h0 - d * .05, h0 + d * l * .5 + Vector((0, c, .07)), h0 + d * l + Vector((0, -c, -.02)), h0 + d * l * 1.12 + Vector((0, -c * 1.4, .06))], [.15, .14, .085, .03]))
    p.tufts(R, h, "hair", .021, n=6, smooth=1, seed=6)
    torso(p, p.skin, .72, z=(1.4, 3.72)); cl = clay("#5f7f93", size=.9, prints=.7); p.cloth = cl
    ztop = lambda a: 3.10 + .62 * math.sin(a) + .10 * math.cos(a)      # over the left shoulder, under the right arm
    p.robe = lathe([(.42, 1.02), (1.2, .93), (2.0, .84), (2.7, .84), (3.2, .86), (3.5, .78), (3.75, .55)], cl, name + "_robe", folds=15, depth=.27, fold_top=1.15, top=ztop, seed=3, parent=p.body, twist=.6)
    p.belt = tube([(math.sin(a) * .90, -math.cos(a) * .72, 1.92 + .04 * math.sin(3 * a)) for a in np.linspace(0, 2 * math.pi, 22)], .05, seg=10, n=4, mat=clay("#b08a55", size=.5), name=name + "_belt", parent=p.body, cap=False)
    p.sleeve = [("arm", p.skin, 0, 1, 1.0, 1.0)]; p.give(("rest", "open", "point", "grip", "stop"))
    p.walk(hip=(.34, 1.3), foot=(.34, .30), r=(.17, .14), make=lambda q: sandal(p, q, p.skin)); return p

# ---------- Alexander ----------
def alexander(name="alexander"):
    p = Puppet(name, skin="#d59a70", nose=(.34, .20, .135), seed=8, head=(.92, .90, 1.10, .02), eye=.30, eye_x=.34, eye_z=.12, brow="#a8702c", brow_r=.070, neck_z=4.55, shoulders=(.92, 4.10), arm=(1.15, 1.08, .21, .16), mouth_z=-.56, chin=.06, jowl=.05)
    p.mouth("line", w=.22, bend=.01).mouth("smile", w=.32, bend=.12).mouth("grin", w=.32, open=.12, bend=.12, teeth=True, tongue=False).mouth("talk", w=.17, open=.10).mouth("oh", w=.11, open=.12).mouth("frown", w=.20, bend=-.05)
    gold = clay("#e0a43c", prints=.5, size=.6); rnd = random.Random(5); R = []
    for i in range(250):       # curls over the skull, a raised lock above the forehead
        z = 1 - 2 * (i + .5) / 250; a = i * 2.39996; r = math.sqrt(max(0, 1 - z * z)); d = Vector((r * math.cos(a), r * math.sin(a), z)); front = d.y < 0
        if front and z < .46 - .10 * abs(d.x): continue
        if not front and z < -.50: continue
        if front and abs(d.x) < .80 and z < .52: continue
        h = p.bvh.ray_cast(d * 3, -d); 
        if h[0] is None: continue
        n = h[1]; t = n.cross(Vector((0, 0, 1))); t = t.normalized() if t.length > .1 else Vector((1, 0, 0)); b = n.cross(t); q = rnd.uniform(0, 6.28); cr = rnd.uniform(.085, .120); o = h[0] + n * .06; P = [o + (t * math.cos(q + k * 1.15) + b * math.sin(q + k * 1.15)) * cr * (1.25 - k * .17) + n * (k * .024) for k in range(6)]
        R.append((P, [.066, .080, .080, .072, .062, .035]))
    p.tufts(R, gold, "hair", .021, n=4, smooth=1, seed=2); p.attach(ball(1, (0, .16, .17), (.955, .85, 1.055), sub=5, mat=gold, name=name + "_hairbed")); p.attach(ball(1, (0, .22, -.10), (.935, .80, .62), sub=5, mat=gold, name=name + "_hairbed2"))   # gold under the curls, so that no dark holes show between them
    for q in (-1, 1): p.attach(tube([p.on_face(q * .93, .1, .02) + Vector((0, .12, 0)), p.on_face(q * .90, -.12, .02) + Vector((q * .02, .10, 0)), p.on_face(q * .86, -.30, .01) + Vector((0, .08, 0))], [.07, .06, .02], mat=gold, name=name + "_side"))
    br = clay("#c08a35", prints=.4, size=.8, rough=.36, shine=.8); p.bronze = br; red = clay("#b5302a", prints=.6, size=.9); p.red = red; lea = clay("#7b4a2a", size=.6)
    P = [ball(1, (0, 0, 3.15), (.86, .66, 1.0), sub=5), ball(1, (0, .0, 3.75), (.98, .64, .46), sub=4)]
    for q in (-1, 1): P.append(ball(.40, (q * .36, -.44, 3.62), (1.05, .62, .82), sub=4)); P.append(ball(.17, (q * .20, -.62, 2.92), (1.1, .5, .8), sub=3)); P.append(ball(.16, (q * .20, -.62, 2.60), (1.1, .5, .8), sub=3))
    P.append(tube([(math.sin(a) * .84, -math.cos(a) * .66, 2.28) for a in np.linspace(0, 2 * math.pi, 26)], .075, seg=10, n=3, cap=False)); fuse(P, .030, 3, name + "_armour", br, p.body, .012, .3, 4)
    for q in (-1, 1): p.attach(tube([(q * .66, -.40, 4.02), (q * .74, 0, 4.22), (q * .66, .40, 4.02)], [.15, .19, .15], flat=.45, mat=br, name=name + "_strap", up=(q, 0, 0)), "body")
    lathe([(1.45, 1.0), (1.9, .92), (2.35, .78)], clay("#efe7d6", size=.8), name + "_tunic", folds=16, depth=.12, fold_top=1.3, seed=2, parent=p.body)
    for i in range(17):
        a = 2 * math.pi * i / 17; r0, r1 = .82, 1.00; d = Vector((math.sin(a), -math.cos(a) * .82, 0)); p.attach(tube([d * r0 + Vector((0, 0, 2.32)), d * (r0 + .10) + Vector((0, 0, 1.95)), d * r1 + Vector((0, 0, 1.58))], [.12, .135, .13], flat=.32, mat=lea, name=name + "_strip", up=(0, 0, 1) if False else (-math.cos(a), -math.sin(a), 0)), "body")
        p.attach(ball(.05, d * (r1 + .04) + Vector((0, 0, 1.62)), mat=br, sub=2, name=name + "_stud"), "body")
    p.body_neck = tube([(0, 0, 3.9), (0, -.02, 4.6)], [.40, .34], mat=p.skin, name=name + "_throat", parent=p.body, seg=20)
    # cloak: a sheet from the shoulders, moved a little for every picture
    nu, nv = 40, 34; V = []; F = []
    for j in range(nv + 1):
        for i in range(nu + 1): V.append((0, 0, 0))
    for j in range(nv):
        for i in range(nu): a = j * (nu + 1) + i; F.append((a, a + 1, a + nu + 2, a + nu + 1))
    ck = obj(name + "_cloak", V, F, red, True, p.body); so = ck.modifiers.new("s", "SOLIDIFY"); so.thickness = .09; so.offset = 0; sb = ck.modifiers.new("b", "SUBSURF"); sb.levels = 1; sb.render_levels = 1
    def flow(st):
        t = st.get("t", 0); wind = st.get("wind", .35); dr = st.get("drape", 0); W = []
        for j in range(nv + 1):
            v = j / nv
            for i in range(nu + 1):
                u = i / nu * 2 - 1; wd = .92 + .50 * v - .12 * dr * (1 - v); fold = math.sin(u * 9 + 1.3 + v * 1.2 + t * 1.6 * wind) * .13 * v ** .6 * (1 + dr) + math.sin(u * 4 - t * 2.1 * wind + v * 3) * .16 * v * wind + dr * .07 * math.sin(u * 14 + .8 + v * .8) * v ** .3
                W.append((u * wd + math.sin(t * 1.3) * .10 * v * v * wind, .74 + .22 * v + .95 * v * v * wind + fold - .30 * abs(u) ** 3 * (1 - v * .6), 4.22 - v * 3.55 - .20 * u * u * (1 - v) + dr * (.24 * (1 - u * u) - .22 * u ** 6) * (1 - v) ** 2 + .10 * math.sin(u * 7 + t) * v * wind))
        ck.data.vertices.foreach_set("co", np.array(W, np.float32).ravel()); ck.data.update()
    p.moving.append(flow); tube([(-.80, -.26, 4.02), (-.40, -.62, 4.02), (0, -.70, 3.96), (.40, -.62, 4.02), (.80, -.26, 4.02)], [.14, .10, .08, .10, .14], mat=red, name=name + "_collar", parent=p.body); p.attach(ball(.13, (0, -.80, 3.95), (1, .5, 1), mat=br, name=name + "_clasp"), "body")
    cr = tube([(math.sin(a) * .93, -math.cos(a) * .90 + .02, .62 + .10 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 28)], .055, seg=10, n=3, mat=br, name=name + "_crown", cap=False); p.attach(cr)
    p.sleeve = [("sleeve", clay("#efe7d6", size=.8), 0, .30, 1.35, 1.05), ("arm", p.skin, .15, 1, 1.0, 1.0)]; p.give(("rest", "open", "fist", "point", "stop"))
    p.walk(hip=(.40, 1.75), foot=(.40, .32), r=(.24, .165), make=lambda q: sandal(p, q, p.skin, "#6b3f22", 1.08)); return p


# ---------- the others ----------
def cap(p, mat, front=.52, side=.10, back=-.75, lift=.10, waves=20, groove=.03, name="hair", seed=1, voxel=.026):
    """a combed cap of hair; front/side/back = how low it comes"""
    sy = p.hd[1]
    def w(x, y, z):
        a = np.arctan2(np.abs(x), -y); lim = np.interp(a, [0, .9, 1.5, 2.2, 3.15], [front, front - .06, side, back * .6, back]); ear = np.exp(-(((np.abs(x) - 1.02) / .16) ** 2 + ((y - .0) / .16) ** 2 + ((z - .02) / .24) ** 2)); return (z - lim) - ear * 2
    return p.grow(w, lift=lift, groove=groove, waves=waves, mat=mat, name=name, seed=seed, voxel=voxel)

def sash(p, prof, depth, fold_top, mat, name, low=1.95, width=.21, thick=.055):
    """a band of cloth that runs all the way round: over one shoulder, across the chest, under the other arm and up the back. prof, depth, fold_top: those of the robe it lies on"""
    z0, z1 = prof[0][0], prof[-1][0] - .05; mid, amp = (z1 - .10 + z1 - low) / 2, (low - .10) / 2; seg, n = 16, 96; C = []; U = []; V = []
    for k in range(n):
        a = 2 * math.pi * k / n; z = mid - amp * math.cos(a - math.radians(95)); r = float(np.interp(z, [q[0] for q in prof], [q[1] for q in prof])) * (1 + depth * .42 * max(0, 1 - (z - z0) / (z1 + .05 - z0) / fold_top) ** .7) + .03; u = min(1, max(0, (z - z1 + .62) / .42)); u = u * u * (3 - 2 * u); r = r * (1 - u) + max(r, .60) * u
        C.append(Vector((math.sin(a) * r, -math.cos(a) * r * .80, z))); U.append(Vector((math.sin(a) * .8, -math.cos(a), 0)).normalized().lerp(Vector((0, 0, 1)), u * .85).normalized())
    for k in range(n):
        t = (C[(k + 1) % n] - C[k - 1]).normalized(); u = (U[k] - t * U[k].dot(t)).normalized(); b = t.cross(u)
        for j in range(seg): w = 2 * math.pi * j / seg; V.append(C[k] + b * math.copysign(abs(math.cos(w)) ** .7, math.cos(w)) * width + u * math.sin(w) * thick)
    o = obj(name, V, [(k * seg + j, k * seg + (j + 1) % seg, (k + 1) % n * seg + (j + 1) % seg, (k + 1) % n * seg + j) for k in range(n) for j in range(seg)], mat, True, p.body); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); dent(o, .03, .5, 3); return o

def citizen(i, name=None):
    """one of the townspeople; i picks face, hair and clothes"""
    skin, hair, cloth, nose, head = [("#b87450", "#2c2320", "#c9572f", (.52, .30, .16), (.92, .92, 1.25, .08)), ("#d8a27a", "#8a8178", "#3f8f86", (.40, .34, .20), (1.05, .95, 1.10, -.04)), ("#8f5a3c", "#1f1b1a", "#e2b13c", (.36, .24, .19), (.95, .93, 1.20, .02)), ("#cf8f68", "#7a3e22", "#7a5a9a", (.60, .44, .15), (.90, .90, 1.32, .12)), ("#c88460", "#d9d2c4", "#c98f8a", (.44, .40, .21), (1.0, .95, 1.15, .05))][i % 5]
    n = name or f"citizen{i}"; p = Puppet(n, skin=skin, nose=nose, seed=20 + i, head=head, brow=hair, brow_r=.075, neck_z=3.75 + .18 * (i % 3), shoulders=(.74, 3.28 + .18 * (i % 3)), arm=(1.05, 1.0, .20, .15), mouth_z=-.62, ear=1.1)
    p.mouth("line", w=.22, bend=.0).mouth("smile", w=.30, bend=.12).mouth("oh", w=.11, open=.13).mouth("laugh", w=.30, open=.20, bend=.10, teeth=True); hm = clay(hair, prints=.4, size=.7); z1 = 3.75 + .18 * (i % 3)
    if i % 5 == 1: cap(p, hm, front=1.4, side=-.1, back=-.7, lift=.10)
    elif i % 5 == 3:
        cap(p, hm, front=.50, side=-.25, back=-.95, lift=.12); p.attach(ball(.40, (0, .55, 1.12), (1, 1, .9), mat=hm, name=n + "_bun"))
    else: cap(p, hm, front=.56, side=.05, back=-.7, lift=.10)
    if i % 5 in (0, 4): p.beard(hm, length=.62 if i % 5 == 0 else .95, clumps=13, r=.13)
    c = clay(cloth, size=.9, prints=.7); lathe([(.40, 1.02), (1.3, .92), (2.2, .84), (z1 - .75, .88), (z1 - .32, .80), (z1 - .08, .52), (z1 + .05, .36)], c, n + "_robe", folds=14 + i % 4, depth=.24, fold_top=1.05, seed=i, parent=p.body, twist=.5)
    sash(p, [(.40, 1.02), (1.3, .92), (2.2, .84), (z1 - .75, .88), (z1 - .32, .80), (z1 - .08, .52), (z1 + .05, .36)], .24, 1.05, clay("#efe6d2" if i % 2 else "#3a4a5c", size=.8), n + "_sash")
    p.sleeve = [("sleeve", c, 0, .62, 1.45, 1.05), ("arm", p.skin, .4, 1, 1.0, 1.0)]; p.give(("rest", "open", "grip")); p.walk(hip=(.34, 1.3), foot=(.34, .30), r=(.17, .14), make=lambda q: sandal(p, q, p.skin)); return p

def soldier(i, name=None):
    skin, nose, head = [("#c98a63", (.44, .36, .22), (.98, .95, 1.15, .02)), ("#b87450", (.58, .30, .15), (.90, .90, 1.28, .06)), ("#d8a27a", (.36, .22, .20), (1.08, .98, 1.08, -.06))][i % 3]; n = name or f"soldier{i}"
    p = Puppet(n, skin=skin, nose=nose, seed=40 + i, head=head, brow="#3a2a20", brow_r=.085, neck_z=4.05, shoulders=(.88, 3.62), arm=(1.1, 1.02, .22, .165), mouth_z=-.60)
    p.mouth("line", w=.24, bend=-.02).mouth("laugh", w=.36, open=.24, bend=.14, teeth=True).mouth("smile", w=.32, bend=.13); br = clay("#b98a3e", prints=.4, size=.8, rough=.36, shine=.8); dark = clay("#7c5a28", prints=.3, size=.6)
    def w(x, y, z):
        a = np.arctan2(np.abs(x), -y); lim = np.interp(a, [0, .55, .80, 1.15, 1.6, 3.15], [.60, .60, .30, -.62, -.66, -.78]); return z - lim
    p.grow(w, lift=.13, groove=0, waves=1, mat=br, name="helmet", voxel=.030); red = clay(["#b5302a", "#2f6f9a", "#d9a32e"][i % 3], prints=.3, size=.6)
    C = [((0, math.sin(a) * -1.02 + .02, math.cos(a) * 1.30), .0) for a in np.linspace(-2.1, 1.0, 9)]; p.attach(tube([c for c, _ in C], [.10] * 9, mat=br, name=n + "_ridge")); R = []
    for k in range(30):
        a = -2.15 + 3.2 * k / 29; d = Vector((0, -math.sin(a), math.cos(a) * 1.1)); o = Vector((0, -math.sin(a) * 1.05, math.cos(a) * 1.32)); R.append(([o, o + d * .30 + Vector((.05 * (-1) ** k, 0, 0)), o + d * .56 + Vector((0, .10, 0))], [.085, .080, .045]))
    p.tufts(R, red, "crest", .024, n=4, seed=i); torso(p, p.skin, .78, z=(1.7, 3.95))
    P = [ball(1, (0, 0, 2.85), (.84, .66, .98), sub=4), ball(1, (0, 0, 3.35), (.94, .64, .42), sub=4)]; fuse(P, .032, 3, n + "_armour", br, p.body, .014, .3, i + 60)
    lathe([(1.35, 1.0), (1.75, .92), (2.2, .80)], clay(["#b5302a", "#2f6f9a", "#d9a32e"][i % 3], size=.8), n + "_kilt", folds=15, depth=.2, fold_top=1.3, seed=i, parent=p.body)
    p.sleeve = [("sleeve", br, 0, .22, 1.5, 1.15), ("arm", p.skin, .1, 1, 1.0, 1.0)]; p.give(("rest", "fist", "grip", "point")); p.walk(hip=(.38, 1.6), foot=(.40, .32), r=(.22, .16), make=lambda q: sandal(p, q, p.skin, "#6b3f22", 1.05)); return p

def modern(name="you"):
    p = Puppet(name, skin="#d79a72", nose=(.42, .28, .16), seed=61, head=(.96, .93, 1.16, .02), brow="#4a2f20", brow_r=.075, neck_z=3.55, shoulders=(.80, 3.05), arm=(1.05, 1.0, .24, .19), mouth_z=-.60)
    p.mouth("line", w=.22, bend=-.01).mouth("smile", w=.30, bend=.12).mouth("oh", w=.10, open=.11).mouth("frown", w=.20, bend=-.07); hm = clay("#5b3524", prints=.4, size=.7); rnd = random.Random(9); R = []
    for i in range(150):
        z = 1 - 2 * (i + .5) / 150; a = i * 2.39996; r = math.sqrt(max(0, 1 - z * z)); d = Vector((r * math.cos(a), r * math.sin(a), z))
        if (d.y < 0 and (z < .50 or (abs(d.x) < .7 and z < .56))) or z < -.35: continue
        h = p.bvh.ray_cast(d * 3, -d)
        if h[0] is None: continue
        n = h[1]; t = Vector((-d.y, d.x, .15)).normalized(); s = rnd.choice((-1, 1)); R.append(([h[0] - n * .04, h[0] + n * .13 + t * .10 * s, h[0] + n * .17 + t * .26 * s + Vector((0, 0, -.03)), h[0] + n * .12 + t * .38 * s + Vector((0, 0, -.10))], [.14, .135, .10, .03]))
    p.tufts(R, hm, "hair", .023, n=5, smooth=1, seed=3); c = clay("#f0b429", size=.8, prints=.6); p.cloth = c
    lathe([(1.0, .92), (1.25, .98), (2.2, .92), (2.85, .92), (3.2, .80), (3.48, .50), (3.60, .40)], c, name + "_hoodie", folds=9, depth=.10, fold_top=.8, seed=5, parent=p.body); p.attach(tube([(math.sin(a) * .52, -math.cos(a) * .46 + .10, 3.50 + .12 * math.cos(a) * -1) for a in np.linspace(0, 2 * math.pi, 20)], .17, mat=c, name=name + "_hood", cap=False), "body")
    for q in (-1, 1): p.attach(tube([(q * .14, -.62, 3.36), (q * .17, -.86, 3.05), (q * .15, -.90, 2.70)], [.035, .035, .045], mat=clay("#f3ead8", size=.4), name=name + "_cord"), "body")
    p.sleeve = [("sleeve", c, 0, .93, 1.25, 1.05), ("arm", p.skin, .85, 1, 1.0, 1.0)]; p.give(("rest", "open", "grip", "point")); return p

def boss(name="boss"):
    p = Puppet(name, skin="#cf8b66", nose=(.50, .34, .20), seed=71, head=(1.0, .95, 1.22, .0), brow="#1f1b1a", brow_r=.09, neck_z=4.55, shoulders=(1.02, 4.02), arm=(1.2, 1.12, .27, .20), mouth_z=-.60, chin=.08, jowl=.09)
    p.mouth("grin", w=.40, open=.17, bend=.16, teeth=True, tongue=False).mouth("smile", w=.34, bend=.13).mouth("line", w=.24, bend=0); cap(p, clay("#1f1b1a", prints=.3, size=.7, shine=.7, rough=.38), front=.62, side=.0, back=-.7, lift=.11, waves=26, groove=.035)
    c = clay("#33415f", size=.9, prints=.6); lathe([(.9, 1.05), (1.8, 1.02), (2.8, 1.02), (3.7, 1.10), (4.10, .96), (4.42, .58), (4.55, .42)], c, name + "_suit", folds=6, depth=.05, seed=2, parent=p.body)
    w_ = clay("#f3ead8", size=.6); p.attach(tube([(0, -.50, 4.38), (0, -.86, 3.85), (0, -.92, 3.2)], [.22, .24, .10], flat=.35, mat=w_, name=name + "_shirt", up=(0, -1, 0)), "body"); p.attach(tube([(0, -.62, 4.30), (0, -.98, 3.90), (0, -1.03, 3.30), (0, -.98, 2.85)], [.10, .11, .16, .06], flat=.35, mat=clay("#d2372f", size=.5), name=name + "_tie", up=(0, -1, 0)), "body")
    for q in (-1, 1): p.attach(tube([(q * .40, -.42, 4.46), (q * .46, -.86, 3.95), (q * .12, -1.0, 3.0)], [.12, .20, .06], flat=.35, mat=c, name=name + "_lapel", up=(0, -1, 0)), "body")
    p.sleeve = [("sleeve", c, 0, .93, 1.3, 1.02), ("cuff", w_, .88, .97, 1.15, 1.0), ("arm", p.skin, .9, 1, 1.0, 1.0)]; p.give(("rest", "open", "grip", "point")); return p
