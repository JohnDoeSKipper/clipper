"""Napoleon, his generals, a farmer, and as many rabbits as you like."""
from sets import *

BLUE, WHITE, RED, GOLD = "#27459a", "#f4ead6", "#c8352b", "#e6aa35"
def gold(): return clay(GOLD, size=.4, prints=.2, rough=.34, shine=.9)

def coat(p, mat, prof, hem, amin=.42, flat=.80, thick=.13, folds=9, depth=.10, waist=2.0, name="coat", seed=0, voxel=.034, tilt=0.0):
    """a coat that is open in front: prof = [(z, radius)] up to the collar, hem(a) = how low it hangs at angle a (0 = front, pi = back)"""
    seg, nv, z1 = 130, 50, prof[-1][0]; V = []; F = []; W = seg + 1; pz = [q[0] for q in prof]; pr = [q[1] for q in prof]
    for layer in (0, 1):
        for i in range(nv + 1):
            for k in range(W):
                a = amin + (2 * math.pi - 2 * amin) * k / seg; z0 = hem(min(a, 2 * math.pi - a)); z = z0 + (z1 - z0) * i / nv; r = float(np.interp(z, pz, pr)); low = max(0, min(1, (waist - z) / 1.1))
                r *= 1 + depth * low * math.sin(a * folds + .8 * math.sin(3 * a + seed)); r += .10 * low; r -= thick * layer; V.append((math.sin(a) * r, -math.cos(a) * r * flat, z))
    n = (nv + 1) * W
    for i in range(nv):
        for k in range(seg): a = i * W + k; F.append((a, a + 1, a + 1 + W, a + W)); F.append((n + a + 1, n + a, n + a + W, n + a + 1 + W))
        a = i * W; F.append((a, a + W, n + a + W, n + a)); a = i * W + seg; F.append((a + W, a, n + a, n + a + W))
    for k in range(seg): a = k; F.append((a + 1, a, n + a, n + a + 1)); a = nv * W + k; F.append((a, a + 1, n + a + 1, n + a))
    return fuse([obj(name, V, F)], voxel, 2, f"{p.name}_{name}", mat, p.body, .015, .30, seed)

def bicorne(p, mat, w=1.95, h=1.22, d=.86, z=.62, droop=.26, plume=None, trim=None, cockade=True, tip=0.0, name="hat"):
    """the famous black half moon, worn from ear to ear"""
    H = empty(f"{p.name}_{name}", (0, .02, z), p.skull); b = ball(1, sub=5)
    def f(x, y, z_):
        X = x * w; Y = y * d * (1 - .25 * np.abs(x) ** 2); up = z_ > 0; Z = np.where(up, np.abs(z_) ** .82 * h, z_ * .30)
        Z = Z - np.where(up, .40 * np.exp(-(Y / .17) ** 2) * (1 - np.abs(x) ** 3), 0) - droop * np.abs(x) ** 2.2 + .10; Y = Y * (1 + .16 * np.clip(Z / h, 0, 1)); return X, Y, Z
    shape(b, f); hat = fuse([b], .034, 3, f"{p.name}_hatfelt", mat, H, .035, .5, p.seed); bv = surface(hat); H.rotation_euler = (math.radians(-5), math.radians(tip), 0)
    def on(x, z_, out=.02): q = bv.ray_cast(Vector((x, -4, z_)), Vector((0, 1, 0))); return (q[0] + q[1] * out) if q[0] is not None else Vector((x, -d, z_))
    if cockade:
        for r, c, o in ((.27, BLUE, .02), (.185, "#f4ead6", .055), (.10, RED, .085)): e = ball(r, on(-.72, .52, o), (1, .30, 1), sub=3, mat=clay(c, size=.4, prints=.3), name="cockade", parent=H)
        tube([on(-.72, .52, .10), on(-.70, .30, .06), on(-.66, .08, .05)], [.045, .05, .04], mat=gold(), name="loop", parent=H)
    if trim:
        P = []
        for i in range(27): x = (i / 26 * 2 - 1) * w * .95; t = abs(x / w); zt = h * (1 - t * t) ** .41 - droop * t ** 2.2 + .12; P.append(ball(.17, (x, -.20, zt - .02), (1.1, 1.5, .8), sub=3))
        fuse(P, .04, 1, f"{p.name}_trim", trim, H, .05, .16, 3)
    if plume:
        cols = plume if isinstance(plume, (list, tuple)) else [plume]
        for j, c in enumerate(cols): R = [tube([(-.72, -.45 + .12 * k, .8), (-.80 + .10 * k, -.40 + .16 * k, 1.5 + .45 * j), (-1.0 + .22 * k, -.30 + .20 * k, 2.0 + .5 * j)], [.10, .20, .05], seg=10, n=5) for k in range(3)]; fuse(R, .035, 1, f"{p.name}_plume{j}", clay(c, size=.5, prints=.2), H, .03, .14, j)
    p.hat = H; return hat

def epaulettes(p, mat, x=.95, z=3.42, s=1.0):
    for q in (-1, 1):
        P = [ball(1, (q * x, 0, z), (.38 * s, .36 * s, .13 * s), (0, q * .22, 0), sub=3)]; fuse(P, .03, 2, f"{p.name}_epa", mat, p.body, .008, .2, 1)
        for k in range(9): a = -1.9 + 3.8 * k / 8; X = q * (x + math.cos(a) * .36 * s); Y = math.sin(a) * .34 * s; tube([(X, Y, z - .08), (X + q * .05, Y * 1.08, z - .34 * s)], [.055, .045], seg=8, n=3, mat=mat, name="fringe", parent=p.body)

def buttons(p, mat, pts, r=.055):
    for q in pts: ball(r, q, (1, .55, 1), sub=2, mat=mat, name=p.name + "_btn", parent=p.body)

def front(p, x, z):
    """a point on the body, seen from the front"""
    y = 9
    for o in p.body.children:
        if o.type == "MESH" and not any(w in o.name for w in ("arm", "sleeve", "hand", "cuff")):
            h = surface(o).ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
            if h[0] is not None: y = min(y, h[0].y)
    return Vector((x, y if y < 9 else -.8, z))

def moustache(p, mat, w=.44, drop=.12, r=.085, curl=.10):
    for q in (-1, 1): P = [p.on_skin(q * .02, p.mz + .17, .05), p.on_skin(q * w * .5, p.mz + .15, .08), p.on_skin(q * w, p.mz + .15 - drop, .08) + Vector((q * .05, 0, 0)), p.on_skin(q * w, p.mz + .15 - drop, .06) + Vector((q * .20, 0, curl))]; tube(P, [r * .8, r * 1.15, r, r * .25], mat=mat, name=p.name + "_moust", parent=p.skull)

def napoleon(name="napoleon"):
    p = Puppet(name, skin="#e0a77f", head=(1.03, .96, 1.10, -.02), nose=(.44, .36, .15), eye=.31, eye_x=.36, eye_z=.10, brow="#33241d", brow_r=.085, seed=5, mouth_z=-.60, jowl=.10, chin=.07, neck_z=3.55, shoulders=(.90, 3.08), arm=(.98, .92, .27, .20))
    p.mouth("line", w=.20, bend=-.02).mouth("smile", w=.28, bend=.10).mouth("frown", w=.22, bend=-.10).mouth("oh", w=.13, open=.15).mouth("yell", w=.30, open=.24, bend=-.06, teeth=True).mouth("talk", w=.18, open=.10)
    hm = clay("#3a261c", prints=.4, size=.7, shine=.5); cap(p, hm, front=.52, side=-.05, back=-.62, lift=.09, waves=24, groove=.03); R = []
    for i in range(7): x = -.42 + i * .14; a = p.on_skin(x, .86, .02); b = p.on_skin(x * .9 + .05, .62, .08); c = p.on_skin(x * .9 + .10, .44 - .06 * math.cos(x * 4), .07); R.append(([a, b, c], [.10, .10, .03]))
    R.append(([p.on_skin(.02, .80, .06), p.on_skin(.06, .52, .12), p.on_skin(.02, .30, .11), p.on_skin(-.10, .27, .13), p.on_skin(-.10, .38, .13)], [.07, .075, .065, .055, .02])); p.tufts(R, hm, "fringe", .02, n=6, smooth=1, seed=3)
    white = clay(WHITE, size=.8, prints=.7); blue = clay(BLUE, size=.9, prints=.7); red = clay(RED, size=.7, prints=.5); g = gold(); p.blue = blue
    fuse([ball(1, (0, -.10, 2.05), (.88, .80, .92), sub=5), ball(1, (0, .02, 2.85), (.86, .60, .62), sub=4), ball(1, (0, .05, 1.45), (.78, .62, .52), sub=4)], .034, 4, name + "_waistcoat", white, p.body, .02, .4, 2)
    hem = lambda a: float(np.interp(a, [.3, .95, 1.55, 2.2, 3.15], [1.98, 1.90, 1.05, .62, .55]))
    coat(p, blue, [(.5, 1.02), (1.3, .98), (1.95, .98), (2.6, 1.02), (3.05, .98), (3.35, .72), (3.52, .50)], hem, amin=.52, seed=2)
    for q in (-1, 1):
        tube([(q * .34, -.66, 3.30), (q * .50, -.92, 2.90), (q * .56, -1.0, 2.35), (q * .56, -.96, 1.98)], [.13, .20, .19, .13], flat=.32, mat=white, name=name + "_lapel", up=(0, -1, 0), parent=p.body, seg=16)
        buttons(p, g, [(q * (.52 + .04 * k), -1.02 - .05 * (k in (1, 2)), 2.95 - .30 * k) for k in range(4)], .06)
    buttons(p, g, [(0, front(p, 0, 2.75 - .28 * k).y - .02, 2.75 - .28 * k) for k in range(5)], .05)
    tube([(math.sin(a) * .56, -math.cos(a) * .52 + .02, 3.38 - .10 * math.cos(a)) for a in np.linspace(.35, 2 * math.pi - .35, 24)], .16, flat=.8, mat=red, name=name + "_collar", parent=p.body)
    tube([(-.30, -.52, 3.42), (0, -.62, 3.32), (.30, -.52, 3.42)], [.14, .17, .14], mat=white, name=name + "_cravat", parent=p.body); epaulettes(p, g, 1.0, 3.18)
    st = [(-.46, -1.18, 2.55)]; s0 = Vector((.30, front(p, .30, 2.50).y - .05, 2.50))
    for k in range(5): a = 2 * math.pi * k / 5 + .3; tube([s0, s0 + Vector((math.sin(a) * .17, 0, math.cos(a) * .17))], [.055, .03], mat=clay("#f7f1e2", size=.4), name=name + "_star", parent=p.body, seg=8)
    ball(.065, s0 + Vector((0, -.05, 0)), sub=2, mat=g, name=name + "_starc", parent=p.body)
    bicorne(p, clay("#211f26", size=1.0, prints=.8, rough=.62, shine=.3))
    p.sleeve = [("sleeve", blue, 0, .86, 1.12, .98), ("cuff", red, .72, .95, 1.42, 1.30), ("arm", p.skin, .9, 1, 1.0, 1.0)]; p.give(("rest", "open", "fist", "point", "grip"))
    p.walk(hip=(.36, 1.42), foot=(.36, .32), r=(.36, .25), mat=white, make=lambda q: boot(p, q, "#1f1c20", 1.10, .5), shaft=(clay("#1f1c20", prints=.5, size=.7, shine=.55, rough=.42), .58)); return p

def general(i, name=None):
    skin, hair, nose, head, col = [("#d8986e", "#5a3a28", (.50, .34, .20), (.95, .93, 1.22, .06), "#2f55a8"), ("#c98660", "#b9b2a6", (.40, .28, .23), (1.08, .97, 1.08, -.06), "#3a4f86"), ("#e2ab86", "#b0622e", (.60, .30, .15), (.90, .90, 1.32, .08), "#2f55a8")][i % 3]; n = name or f"general{i}"
    p = Puppet(n, skin=skin, nose=nose, seed=80 + i, head=head, brow=hair, brow_r=.095, neck_z=4.25, shoulders=(.94, 3.75), arm=(1.12, 1.05, .25, .19), mouth_z=-.64, jowl=.06)
    p.mouth("line", w=.24, bend=0).mouth("smile", w=.32, bend=.13).mouth("laugh", w=.36, open=.25, bend=.14, teeth=True).mouth("oh", w=.14, open=.16); hm = clay(hair, prints=.4, size=.6); cap(p, hm, front=.62, side=-.30, back=-.75, lift=.10); moustache(p, hm, *[(.46, .10, .10, .16), (.40, .22, .12, -.02), (.52, .02, .075, .22)][i % 3])
    b = clay(col, size=.9, prints=.7); g = gold(); w = clay(WHITE, size=.8); fuse([ball(1, (0, -.04, 2.7), (.86, .70, 1.15), sub=5), ball(1, (0, .02, 1.75), (.78, .62, .6), sub=4)], .036, 4, n + "_vest", w, p.body, .02, .4, i)
    coat(p, b, [(.7, 1.02), (1.6, .96), (2.4, .94), (3.2, 1.02), (3.72, .98), (4.02, .70), (4.20, .50)], lambda a: float(np.interp(a, [.3, .95, 1.55, 3.15], [2.3, 2.2, 1.2, .8])), amin=.34, seed=i)
    for q in (-1, 1): tube([(q * .30, -.66, 3.96), (q * .40, -.92, 3.50), (q * .40, -.95, 2.4)], [.06, .07, .06], mat=g, name=n + "_braid", parent=p.body); buttons(p, g, [(q * .60, -.86, 3.45 - .32 * k) for k in range(4)], .06)
    tube([(math.sin(a) * .54, -math.cos(a) * .50 + .02, 4.06 - .10 * math.cos(a)) for a in np.linspace(.3, 2 * math.pi - .3, 24)], .16, flat=.8, mat=g, name=n + "_collar", parent=p.body); epaulettes(p, g, 1.02, 3.88)
    tube([(math.sin(a) * .98, -math.cos(a) * .80, 2.12) for a in np.linspace(0, 2 * math.pi, 26)], .20, flat=.45, mat=clay([RED, "#f0b429", RED][i % 3], size=.7), name=n + "_sash", parent=p.body, cap=False, up=(0, 0, 1))
    bicorne(p, clay("#211f26", size=1.0, prints=.8, rough=.62, shine=.3), w=1.85, h=1.10, trim=clay("#f7f0e0", size=.5), plume=[[RED, "#f7f0e0"], [BLUE], [RED]][i % 3], z=.70, tip=(-5, 4, -3)[i % 3])
    p.sleeve = [("sleeve", b, 0, .88, 1.12, 1.0), ("cuff", g, .74, .95, 1.40, 1.28), ("arm", p.skin, .9, 1, 1.0, 1.0)]; p.give(("rest", "open", "fist", "point", "grip")); p.walk(hip=(.38, 1.75), foot=(.38, .32), r=(.33, .23), mat=w, make=lambda q: boot(p, q, "#1f1c20", 1.10, .5), shaft=(clay("#1f1c20", prints=.5, size=.7, shine=.55, rough=.42), .60)); return p

def berthier(name="berthier"):
    """the chief of staff: a big head on a small body, and hair that never obeyed anyone"""
    p = Puppet(name, skin="#dba27c", nose=(.46, .26, .21), seed=91, head=(1.0, .95, 1.16, .02), eye=.33, brow="#6d6259", brow_r=.08, neck_z=4.0, shoulders=(.84, 3.50), arm=(1.08, 1.02, .24, .18), mouth_z=-.60)
    p.mouth("line", w=.22, bend=0).mouth("smile", w=.34, bend=.14).mouth("grin", w=.36, open=.15, bend=.15, teeth=True, tongue=False).mouth("oh", w=.13, open=.15).mouth("worry", w=.24, bend=-.09); hm = clay("#7d7168", prints=.3, size=.6); rnd = random.Random(7); R = []
    for i in range(230):
        z = 1 - 2 * (i + .5) / 230; a = i * 2.39996; r = math.sqrt(max(0, 1 - z * z)); d = Vector((r * math.cos(a), r * math.sin(a), z))
        if d.y < 0 and z < .56 - .20 * abs(d.x) or z < -.45 or (d.y < .1 and abs(d.x) > .8 and z < .15): continue
        h = p.bvh.ray_cast(d * 3, -d)
        if h[0] is None: continue
        m = h[1]; t = m.cross(Vector((0, 0, 1))); t = t.normalized() if t.length > .1 else Vector((1, 0, 0)); b = m.cross(t); o = h[0]; q = rnd.uniform(0, 6.28); l = rnd.uniform(.22, .52); R.append(([o - m * .03] + [o + m * l * (k / 4) + (t * math.cos(q + k * 1.7) + b * math.sin(q + k * 1.7)) * .085 for k in range(1, 5)], [.12, .11, .10, .085, .04]))
    p.tufts(R, hm, "hair", .024, n=4, smooth=1, seed=2); b = clay("#3f66b8", size=.9, prints=.7); g = gold(); w = clay(WHITE, size=.8)
    fuse([ball(1, (0, 0, 2.6), (.80, .64, 1.05), sub=5), ball(1, (0, .02, 1.7), (.72, .58, .6), sub=4)], .036, 4, name + "_vest", w, p.body, .02, .4, 3); coat(p, b, [(.7, .96), (1.6, .90), (2.4, .86), (3.1, .94), (3.48, .90), (3.78, .66), (3.95, .48)], lambda a: float(np.interp(a, [.3, .95, 1.55, 3.15], [2.1, 2.0, 1.1, .7])), amin=.34, seed=6)
    for q in (-1, 1): tube([(q * .30, -.62, 3.70), (q * .38, -.84, 3.25), (q * .38, -.86, 2.2)], [.07, .08, .07], mat=g, name=name + "_braid", parent=p.body)
    tube([(math.sin(a) * .52, -math.cos(a) * .48 + .02, 3.80 - .10 * math.cos(a)) for a in np.linspace(.3, 2 * math.pi - .3, 24)], .16, flat=.8, mat=clay(RED, size=.6), name=name + "_collar", parent=p.body); epaulettes(p, g, .92, 3.62); tube([(-.72, -.36, 3.52), (-.20, -.86, 2.9), (.45, -.84, 2.2), (.82, -.30, 1.75)], [.17, .20, .20, .16], flat=.35, mat=clay(RED, size=.8), name=name + "_sash", up=(0, -1, 0), parent=p.body)
    p.sleeve = [("sleeve", b, 0, .88, 1.12, 1.0), ("cuff", g, .74, .95, 1.40, 1.28), ("arm", p.skin, .9, 1, 1.0, 1.0)]; p.give(("rest", "open", "point", "grip")); p.walk(hip=(.34, 1.65), foot=(.36, .32), r=(.30, .22), mat=w, make=lambda q: boot(p, q, "#1f1c20", 1.10, .5), shaft=(clay("#1f1c20", prints=.5, size=.7, shine=.55, rough=.42), .60)); return p

def farmer(name="farmer"):
    p = Puppet(name, skin="#cf8f68", nose=(.52, .36, .24), seed=95, head=(1.04, .96, 1.14, -.04), brow="#d9cbb2", brow_r=.10, neck_z=3.85, shoulders=(.90, 3.35), arm=(1.08, 1.02, .24, .19), mouth_z=-.62, ear=1.2, old=.6, jowl=.06)
    p.mouth("smile", w=.34, bend=.14).mouth("line", w=.22, bend=.02).mouth("talk", w=.18, open=.10); hm = clay("#e3d6bf", prints=.4, size=.6); cap(p, hm, front=.70, side=-.15, back=-.7, lift=.10); c = clay("#5d86b5", size=.9, prints=.7)
    lathe([(1.15, 1.06), (1.8, 1.0), (2.6, .96), (3.2, .94), (3.55, .76), (3.78, .48), (3.9, .38)], c, name + "_smock", folds=13, depth=.18, fold_top=1.0, seed=4, parent=p.body); tube([(-.42, -.52, 3.72), (0, -.68, 3.55), (.42, -.52, 3.72)], [.14, .18, .14], mat=clay(RED, size=.5), name=name + "_scarf", parent=p.body)
    st = clay("#e8c25c", size=.7, prints=.2); H = empty(name + "_hat", (0, .04, .74), p.skull); H.rotation_euler = (math.radians(-8), math.radians(5), 0); b = turned([(1.85, .02), (1.35, .0), (1.02, .06), (.98, .42), (.86, .78), (.45, .92), (.05, .95)], st, name + "_straw", seg=72, thick=.09, lumps=.05, parent=H)
    for k, (r, z) in enumerate(((1.62, .06), (1.30, .07), (1.03, .32), (.97, .55), (.78, .84))): tube([(math.sin(a) * r, math.cos(a) * r, z + .03 * math.sin(3 * a + k)) for a in np.linspace(0, 2 * math.pi, 40)], .045, seg=8, n=2, mat=st, name="weave", parent=H, cap=False)
    tube([(math.sin(a) * 1.05, math.cos(a) * 1.05, .20) for a in np.linspace(0, 2 * math.pi, 36)], .10, seg=10, n=2, mat=clay(RED, size=.5), name="band", parent=H, cap=False)
    p.sleeve = [("sleeve", c, 0, .84, 1.30, 1.05), ("arm", p.skin, .8, 1, 1.0, 1.0)]; p.give(("rest", "open", "grip")); p.walk(hip=(.36, 1.5), foot=(.38, .32), r=(.33, .26), mat=clay("#8a6a48", size=.8), make=lambda q: boot(p, q, "#6b4a30", 1.0, .5)); return p

# ---------- rabbits ----------
FUR = dict(tan=("#cf9d66", "#f2e2c4"), brown=("#8e5f3d", "#d9b98f"), grey=("#a39d95", "#ece6da"), cream=("#f0e0c2", "#fbf3e2"), rust=("#bd6a38", "#f0d3ab"))
NECK = dict(sit=(0, -.62, 2.30), gather=(0, -1.18, 1.72), stretch=(0, -1.62, 1.62), stand=(0, -.42, 3.20))
def rabbit_body(pose, voxel=.058):
    """head radius = 1; faces -Y; returns the fused body (no paint)"""
    P = []
    if pose == "sit":
        P += [ball(1, (0, .42, 1.12), (1.0, 1.15, 1.12), sub=4), ball(1, (0, -.32, 1.45), (.76, .74, .95), sub=4)]
        for q in (-1, 1): P += [ball(1, (q * .78, .42, .74), (.46, .82, .70), sub=3), tube([(q * .74, .55, .16), (q * .72, -.30, .16), (q * .70, -.92, .17)], [.22, .25, .22], seg=12), tube([(q * .34, -.70, 1.25), (q * .33, -.98, .70), (q * .32, -1.10, .16)], [.27, .22, .20], seg=12), ball(.24, (q * .32, -1.18, .16), (1, 1.25, .75), sub=3)]
    elif pose == "gather":
        P += [ball(1, (0, .28, 1.42), (.92, 1.25, 1.02), sub=4), ball(1, (0, -.62, 1.25), (.74, .80, .80), sub=4)]
        for q in (-1, 1): P += [ball(1, (q * .66, .45, 1.0), (.44, .80, .74), sub=3), tube([(q * .68, .40, .55), (q * .68, -.35, .22), (q * .68, -.95, .20)], [.26, .25, .21], seg=12), tube([(q * .32, -.85, .85), (q * .33, -.55, .40), (q * .34, -.35, .18)], [.25, .21, .20], seg=12)]
    elif pose == "stretch":
        P += [tube([(0, 1.35, 1.22), (0, .4, 1.36), (0, -.7, 1.30), (0, -1.30, 1.34)], [.74, .94, .80, .60], seg=24)]
        for q in (-1, 1): P += [ball(1, (q * .56, 1.05, 1.05), (.42, .80, .62), sub=3), tube([(q * .60, 1.35, .90), (q * .64, 2.05, .66), (q * .64, 2.75, .50)], [.33, .25, .20], seg=12), tube([(q * .34, -1.05, 1.0), (q * .38, -1.75, .88), (q * .40, -2.35, .74)], [.29, .22, .20], seg=12)]
    else:
        P += [tube([(0, .52, .55), (0, .34, 1.25), (0, .02, 2.20), (0, -.16, 2.80)], [.86, .98, .76, .58], seg=24)]
        for q in (-1, 1): P += [ball(1, (q * .72, .35, .78), (.44, .72, .72), sub=3), tube([(q * .70, .55, .16), (q * .70, -.70, .17)], [.24, .24], seg=12), tube([(q * .52, -.32, 2.25), (q * .56, -.88, 2.18), (q * .48, -1.30, 2.42)], [.26, .21, .20], seg=12)]
    return fuse(P, voxel, 4, "rb_" + pose, None, None, .035, .5, 7)
TAIL = dict(sit=(0, 1.55, .85), gather=(0, 1.52, 1.45), stretch=(0, 2.0, 1.65), stand=(0, 1.38, .55))

def ear(q, fur, pink, back=0.0, parent=None, n=8):
    """one ear, its root at the origin"""
    a = tube([(0, 0, -.12), (q * .04, .02, .45), (q * .10, .06, 1.15), (q * .12, .04, 1.72)], [.20, .33, .31, .10], flat=.42, mat=fur, name="ear", up=(0, 1, 0), parent=parent, n=n, seg=16); b = tube([(q * .02, -.085, .22), (q * .07, -.10, .75), (q * .11, -.055, 1.35)], [.10, .19, .07], flat=.35, mat=pink, name="earin", up=(0, 1, 0), parent=parent, n=n, seg=12); return [a, b]

def rabbit_head(voxel=.05):
    P = [ball(1, (0, 0, 0), (.92, 1.0, .90), sub=4), ball(1, (0, -.66, -.20), (.60, .56, .50), sub=4)]
    for q in (-1, 1): P += [ball(1, (q * .48, -.40, -.30), (.42, .45, .42), sub=3), ball(1, (q * .50, -.62, .50), (.30, .24, .16), (0, q * .2, 0), sub=3)]
    return fuse(P, voxel, 4, "rh", None, None, .025, .4, 5)

def bundle(obs, name):
    """one mesh out of many pieces; every piece keeps its colour"""
    bm = bmesh.new(); mats = []
    for o in obs:
        m = o.data.materials[0]; 
        if m not in mats: mats.append(m)
        k = mats.index(m); me = o.data.copy(); me.transform(o.matrix_basis); n = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]: f.material_index = k
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    for m in mats: me.materials.append(m)
    for o in obs: bpy.data.objects.remove(o)
    return me

RB = {}
def rabbit_kit(cols=("tan", "brown", "grey", "cream", "rust"), poses=("sit", "gather", "stretch", "stand")):
    """the replacement pieces every rabbit is made of"""
    if RB: return RB
    white = clay("#f3ead6", prints=.2, rough=.36, size=.6, wear=.2, shine=.5); black = plain("#0b0909", .22, spec=.6); pink = clay("#e79a92", size=.5, prints=.2); tooth = clay("#fbf5e6", size=.4, prints=.1)
    B = {p: rabbit_body(p) for p in poses}; H = rabbit_head(); hb = surface(H); RB["hb"] = hb; RB["mats"] = (white, black, pink, tooth); RB["fur"] = {c: (clay(FUR[c][0], size=.9, prints=.5, wear=.75), clay(FUR[c][1], size=.7, prints=.4, wear=.6)) for c in cols}
    for c in cols:
        fur, lt = RB["fur"][c]
        for p in poses:
            o = copy(B[p], (0, 0, 0)); o.data = B[p].data.copy(); o.data.materials.clear(); o.data.materials.append(fur); t = ball(.40, TAIL[p], (1, .95, 1), sub=3, mat=lt); dent(t, .06, .2, 3); z = NECK[p]; belly = [ball(1, (0, -.52 if p == "sit" else -.42, 1.28 if p == "sit" else 1.7), (.52, .62, .72), sub=3, mat=lt)] if p in ("sit", "stand") else []
            RB[("body", p, c)] = bundle([o, t] + belly, f"rabbit_{p}_{c}")
        for k, back in (("up", -.12), ("back", 1.25)):
            o = copy(H, (0, 0, 0)); o.data = H.data.copy(); o.data.materials.clear(); o.data.materials.append(fur); L = [o]
            for q in (-1, 1):
                for e in ear(q, fur, pink, n=5): e.matrix_basis = Matrix.Translation((q * .36, .12, .72)) @ Euler((-back, q * .16, q * .12)).to_matrix().to_4x4(); L.append(e)
                L += [ball(.31, (q * .50, -.60, .20), sub=3, mat=white), ball(.15, (q * .53, -.86, .21), (1, .5, 1), sub=3, mat=black), ball(1, (q * .20, -1.10, -.30), (.27, .26, .22), sub=3, mat=lt)]
                L.append(box((.13, .08, .24), (q * .075, -1.16, -.56), tooth, "tooth", r=.03, lumps=0))
            L.append(ball(1, (0, -1.24, -.10), (.17, .13, .12), sub=3, mat=pink)); RB[("head", k, c)] = bundle(L, f"rabbithead_{k}_{c}")
    for o in list(B.values()) + [H]: RB.setdefault("src", {})[o.name] = o.data; bpy.data.objects.remove(o)
    return RB

class Herd:
    """many rabbits: each is a body and a head, put in place by hand for every picture"""
    def __init__(s, n, name="herd", seed=0, cols=("tan", "brown", "grey", "cream", "rust"), size=.36):
        K = rabbit_kit(); s.K = K; s.n = n; r = random.Random(seed); s.r = []; s.size = size
        for i in range(n):
            c = r.choice(cols); b = bpy.data.objects.new(f"{name}_b", K[("body", "sit", c)]); h = bpy.data.objects.new(f"{name}_h", K[("head", "up", c)]); link(b); link(h); s.r.append(dict(b=b, h=h, c=c, ph=r.random(), sp=r.uniform(.88, 1.14), k=r.uniform(.86, 1.14), a=r.random(), z=r.random()))
    def put(s, i, x, y, z=0, turn=0, pose="sit", yaw=0, nod=0, tip=0, pitch=0, roll=0, ears="up", scale=1.0):
        q = s.r[i]; R = math.radians; k = s.size * q["k"] * scale; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(R(turn), 4, "Z") @ Matrix.Rotation(R(pitch), 4, "X") @ Matrix.Rotation(R(roll), 4, "Y") @ Matrix.Scale(k, 4)
        q["b"].data = s.K[("body", pose, q["c"])]; q["b"].matrix_basis = M; q["h"].data = s.K[("head", ears, q["c"])]; q["h"].matrix_basis = M @ Matrix.Translation(NECK[pose]) @ Matrix.Rotation(R(yaw), 4, "Z") @ Matrix.Rotation(R(nod - pitch * .6), 4, "X") @ Matrix.Rotation(R(tip), 4, "Y")
    def away(s, i): q = s.r[i]; q["b"].location = q["h"].location = (0, 0, -300)
    def hop(s, i, x, y, turn, t, high=.55, beat=.42, pitch=1.0, ears=None, **k):
        """one picture of a running rabbit: pushes off, flies, lands"""
        q = s.r[i]; p = (t / beat * q["sp"] + q["ph"]) % 1.0; air = max(0, min(1, (p - .28) / .72)); z = math.sin(air * math.pi) * high; pose = "gather" if p < .28 or p > .86 else "stretch"; s.put(i, x, y, z, turn, pose, pitch=pitch * (-18 if .28 <= p < .55 else 14 if p >= .62 else 0), ears=ears or ("back" if pose == "stretch" else "up"), **k)

class Rabbit:
    """a rabbit that can act: ears, eyes, nose, mouth"""
    REST = {**Puppet.REST, "pose": "sit", "earl": 6, "earr": 6, "earo": 0, "twitch": 0, "mouth": "shut", "lid": .12, "low": .05, "pupil": 1.0}
    def __init__(s, name, col="tan", size=.36, seed=3):
        K = rabbit_kit(); s.name = name; s.seed = seed; s.K = K; s.col = col; s.root = empty(name); s.root.scale = (size,) * 3; s.body = bpy.data.objects.new(name + "_body", K[("body", "sit", col)]); link(s.body, s.root); fur, lt = K["fur"][col]; white, black, pink, tooth = K["mats"]; s.moving = []
        s.neck = empty(name + "_neck", NECK["sit"], s.root); s.skull = empty(name + "_skull", (0, 0, 0), s.neck); h = bpy.data.objects.new(name + "_head", K["src"]["rh"].copy()); h.data.materials.clear(); h.data.materials.append(fur); link(h, s.skull); s.eyes = []; s.ears = {}; s.lt = lt
        for q in (-1, 1):
            e = empty(f"{name}_ear{q}", (q * .36, .12, .72), s.skull); ear(q, fur, pink, parent=e); s.ears[q] = e; e = empty(f"{name}_eye{q}", (q * .50, -.60, .20), s.skull); ball(.31, mat=white, parent=e, name=name + "_white"); gz = empty(f"{name}_gz{q}", (0, 0, 0), e); pu = empty(f"{name}_pu{q}", (0, -.285, 0), gz); ball(.15, (0, 0, 0), (1, .4, 1), mat=black, parent=pu, name=name + "_pupil"); ball(.035, (-.05, -.055, .055), mat=plain("#ffffff", .2, emit=.6), parent=pu, sub=2, name=name + "_glint")
            up = empty(f"{name}_up{q}", (0, 0, 0), e); lo = empty(f"{name}_lo{q}", (0, 0, 0), e); u = cap_shell(.322, .050, 96, fur, f"{name}_lidu{q}", up); d = cap_shell(.320, .042, 88, fur, f"{name}_lidl{q}", lo); d.rotation_euler = (math.pi, 0, 0); s.eyes.append(dict(q=q, gz=gz, pu=pu, up=up, lo=lo)); c = ball(1, (q * .20, -1.10, -.30), (.27, .26, .22), sub=4, mat=lt, parent=s.skull, name=name + "_cheek"); c["q"] = q
            for k in range(3): tube([(q * .36, -1.20, -.28 + .06 * k), (q * .80, -1.18, -.32 + .13 * k), (q * 1.15, -1.05, -.40 + .20 * k)], [.014, .012, .006], seg=6, n=5, mat=clay("#fbf5e6", size=.4, prints=0), parent=s.skull, name=name + "_whisker")
        s.nose = ball(1, (0, -1.24, -.10), (.17, .13, .12), sub=4, mat=pink, parent=s.skull, name=name + "_nose"); s.mouths = {}
        m = empty(name + "_m_shut", (0, 0, 0), s.skull); [box((.13, .08, .24), (q * .075, -1.16, -.56), tooth, name + "_tooth", r=.03, lumps=0, parent=m) for q in (-1, 1)]; s.mouths["shut"] = m
        m = empty(name + "_m_open", (0, 0, 0), s.skull); ball(1, (0, -.98, -.66), (.30, .22, .30), sub=4, mat=clay("#5a1d1c", size=.4, prints=0), parent=m, name=name + "_hole"); ball(1, (0, -1.08, -.80), (.20, .16, .12), sub=3, mat=clay("#e0766e", size=.4), parent=m, name=name + "_tongue"); ball(1, (0, -.92, -.92), (.36, .30, .15), sub=4, mat=lt, parent=m, name=name + "_jaw"); [box((.14, .08, .26), (q * .08, -1.20, -.54), tooth, name + "_tooth", r=.03, lumps=0, parent=m) for q in (-1, 1)]; s.mouths["open"] = m
    def act(s, st, jitter=None):
        j = jitter or (lambda a: 0); R = math.radians; s.root.location = (st["x"], st["y"], st["z"]); s.root.rotation_euler = (Matrix.Rotation(R(st["turn"]), 3, "Z") @ Matrix.Rotation(R(st["pitch"]), 3, "X") @ Matrix.Rotation(R(st["roll"]), 3, "Y")).to_euler(); s.body.data = s.K[("body", st["pose"], s.col)]; s.body.scale = (1 + st["sq"] * .5, 1 + st["sq"] * .5, 1 - st["sq"]); n = NECK[st["pose"]]; s.neck.location = (n[0], n[1], n[2] * (1 - st["sq"]) + st["bob"]); s.neck.rotation_euler = (R(st["nod"]) + j(.5), R(st["tip"]) + j(.5), R(st["yaw"]) + j(.4))
        for q in (-1, 1): a = st["earl" if q < 0 else "earr"]; s.ears[q].rotation_euler = (R(-a) + j(1.2), R(q * (9 + st["earo"])), R(q * 7))
        for e in s.eyes: q = e["q"]; l = st["lid"]; e["gz"].rotation_euler = (R(-st["ly"] * 28), 0, R(st["lx"] * 34 + q * 6)); e["pu"].scale = (st["pupil"],) * 3; e["up"].rotation_euler = (R(-62 + 78 * l + 112 * max(0, l - .75)), R(q * st["angry"] * 14), 0); e["lo"].rotation_euler = (R(58 - 62 * st["low"]), 0, 0)
        w = st["twitch"]; s.nose.location = (0, -1.24, -.10 + .05 * w); s.nose.scale = (.17 * (1 - .12 * w), .13, .12 * (1 + .25 * w))
        for k, h in s.mouths.items():
            for c in h.children: c.hide_render = k != (st["mouth"] if st["mouth"] in s.mouths else "shut")
        for fn in s.moving: fn(st)

def leafy(r=1.0, seed=1, n=17, mats=("#5f9e3d", "#86bf4c", "#b4d968"), parent=None, wide=1.0):
    """a head of lettuce: ruffled leaves round a pale heart"""
    rnd = random.Random(seed); H = empty("lettuce", (0, 0, 0), parent); ball(r * (.72 + .22 * (1 - wide)), (0, 0, r * .62), (1, 1, .95 + .25 * (1 - wide)), sub=4, mat=clay("#cfe38c" if wide > .5 else "#9cc552", size=.6), name="heart", parent=H)
    for i in range(n):
        ring = i / n; a0 = i * 2.39996; size = r * (1.18 - .35 * ring); tilt = (.20 + .62 * (1 - ring)) * wide; V = []; F = []; nu, nv = 16, 12
        for b in range(nv + 1):
            v = b / nv
            for k in range(nu + 1):
                u = k / nu * 2 - 1; w = size * .95 * math.sin(min(1, v * 1.25 + .16) * math.pi * .58) ; edge = max(abs(u), v) ** 4; ruf = .13 * size * edge * math.sin(u * 13 + v * 9 + i); rad = r * (.30 + .42 * (1 - wide) + .52 * math.sin(v * 2.1)) + tilt * v * v * r * .75 + ruf; z = size * 1.28 * v - tilt * v ** 3 * r * .55 + .06 * r * math.sin(u * 9 + i) * edge; an = a0 + u * w / max(.4 * r, rad) * .80; V.append((math.sin(an) * rad, -math.cos(an) * rad, z))
        for b in range(nv):
            for k in range(nu): q = b * (nu + 1) + k; F.append((q, q + 1, q + nu + 2, q + nu + 1))
        o = obj("leaf", V, F, clay(mats[min(2, int(ring * 3))], size=.8 * r, prints=.3), True, H); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .045 * r; so.offset = 0
    return H
def leaf(size=1.0, col="#86bf4c", parent=None, seed=2):
    """one lettuce leaf to hold: stalk at the origin, leaf up"""
    V = []; F = []; nu, nv = 18, 16
    for b in range(nv + 1):
        v = b / nv
        for k in range(nu + 1): u = k / nu * 2 - 1; w = size * .52 * math.sin(min(1, v * 1.1 + .12) * math.pi * .62); e = max(abs(u), v) ** 4; V.append((u * w, .10 * size * math.sin(u * 14 + v * 8 + seed) * e - .20 * size * v * v, size * (1.35 * v) + .05 * size * math.sin(u * 10) * e))
    for b in range(nv):
        for k in range(nu): q = b * (nu + 1) + k; F.append((q, q + 1, q + nu + 2, q + nu + 1))
    H = empty("leafhold", (0, 0, 0), parent); o = obj("oneleaf", V, F, clay(col, size=.7 * size, prints=.3), True, H); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .05 * size; so.offset = 0; tube([(0, .02, -.30 * size), (0, -.01, .3 * size), (0, -.10 * size, .85 * size)], [.075 * size, .06 * size, .02 * size], mat=clay("#e3efb8", size=.5), name="stalk", parent=H); return H
