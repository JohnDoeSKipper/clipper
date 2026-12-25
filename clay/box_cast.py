"""The people, the boxes and the beetle of the box story (diogenes decode)."""
from sets import *

INK = "#231714"

# ---------- a box with a lid ----------
class Chest:
    """a small painted box. root = the middle of its bottom, lid = turns at the back edge; w, d, h = its size"""
    def __init__(s, name, col, trim="#e6b04a", w=1.25, d=.98, h=.74, parent=None, seed=0):
        s.root = empty(name, (0, 0, 0), parent); m = clay(col, size=.7, prints=.5); t = clay(trim, size=.5, prints=.2, rough=.4, shine=.7); dk = clay("#3a231c", size=.5, prints=.2); g = .10; s.w, s.d, s.h = w, d, h
        W = [box((w, d, g), (0, 0, g / 2), None, "p", r=.03, lumps=0)] + [box((w, g, h), (0, q * (d - g) / 2, h / 2), None, "p", r=.03, lumps=0) for q in (-1, 1)] + [box((g, d, h), (q * (w - g) / 2, 0, h / 2), None, "p", r=.03, lumps=0) for q in (-1, 1)]
        fuse(W, .024, 2, name + "_body", m, s.root, .014, .35, seed); box((w - 2 * g, d - 2 * g, .02), (0, 0, g + .012), dk, name + "_floor", r=.005, lumps=0, parent=s.root)
        for z in (.10, h - .09): tube([(-w / 2 - .02, -d / 2 - .02, z), (w / 2 + .02, -d / 2 - .02, z)], .045, mat=t, name=name + "_band", parent=s.root, seg=10, n=4)
        for q in (-1, 1):
            for z in (.10, h - .09): tube([(q * (w / 2 + .02), -d / 2 - .02, z), (q * (w / 2 + .02), d / 2, z)], .045, mat=t, name=name + "_band", parent=s.root, seg=10, n=4)
        s.lid = empty(name + "_lid", (0, d / 2 + .02, h + .01), s.root); L = fuse([box((w + .12, d + .12, .15), (0, 0, .07), None, "p", r=.05, lumps=0), ball(1, (0, 0, .10), (w * .46, d * .46, .13), sub=4)], .024, 2, name + "_top", m, s.lid, .014, .35, seed + 1); L.location = (0, -d / 2 - .02, 0)
        ball(.105, (0, -d - .10, .03), (1, .8, 1.15), sub=3, mat=t, name=name + "_clasp", parent=s.lid); ball(.09, (0, -d / 2 - .02, .29), sub=3, mat=t, name=name + "_knob", parent=s.lid)
        l = bpy.data.lights.new(name + "_glow", "POINT"); l.energy = 0; l.shadow_soft_size = .22; l.color = rgb("#ffc65a"); s.light = link(bpy.data.objects.new(name + "_glow", l), s.root); s.light.location = (0, 0, h * .62)
    def set(s, open=0.0, glow=0.0): s.lid.rotation_euler = (math.radians(-104 * open), 0, 0); s.light.data.energy = glow * 60

def holds(p, chest, at=(0, -1.22, 1.72), size=1.0):
    """a person who carries a box in front of the body: box = (bx, by, bz) off its place, bturn, btilt, open, glow; palms on its sides, fingers round the front corners; free = "l" or "r" leaves that hand to the story"""
    p.REST = {**getattr(p, "REST", Puppet.REST), "bx": 0, "by": 0, "bz": 0, "bturn": 0, "btilt": 0, "open": 0, "glow": 0, "held": 1, "pull": 0}; p.chest = chest; chest.root.parent = p.body; chest.root.scale = (size,) * 3; act = p.act
    for q in (-1, 1): p.hands[q]["kinds"] = (*p.hands[q]["kinds"], "hold")
    def held(st):
        st = {**p.REST, **st}; x, y, z = at[0] + st["bx"], at[1] + st["by"], at[2] + st["bz"]; R = math.radians; T = Matrix.Rotation(R(st["bturn"]), 3, "Z") @ Matrix.Rotation(R(st["btilt"]), 3, "X"); on = st["held"] > .5; chest.root.location = (x, y, z) if on else (0, 0, -400); chest.root.rotation_euler = T.to_euler(); chest.set(st["open"], st["glow"] if on else 0); hs = p.palm[1]
        G = [(q, k) for q, k in ((-1, "l"), (1, "r")) if on and st.get("free") != k]
        for q, k in G: st[f"h{k}x"], st[f"h{k}y"], st[f"h{k}z"] = Vector((x, y, z)) + T @ Vector((q * (chest.w / 2 * size + .13 * hs), (-chest.d / 2) * size + .28 * hs, .33 * size)); st[f"h{k}k"] = "hold"
        act(st)
        for q, k in ((-1, "l"), (1, "r")):
            w = p.wrist[q]; w.scale = (-1, 1, 1) if (q, k) in G else (1, 1, 1)
            if (q, k) in G: back = T @ Vector((0, .99, -.14)); palm = T @ Vector((-q, 0, 0)); w.rotation_euler = Matrix((palm.cross(back), palm, back)).transposed().to_euler()
    p.act = held; return p

# ---------- the beetle ----------
class Beetle:
    """a small shiny beetle. x, y, z, turn; k = size; pulse = 0..1 swells and turns red"""
    REST = {**Puppet.REST, "k": 1.0, "pulse": 0, "lift": 0}
    def __init__(s, name="beetle", col="#17806a", size=1.0, seed=2):
        s.name = name; s.seed = seed; s.root = empty(name); s.size = size; s.body = empty(name + "_b", (0, 0, 0), s.root); s.moving = []; s.col = col; m = s.m = clay(col, size=.5, prints=.15, rough=.26, shine=1.0, wear=.2); m2 = clay("#0f4f52", size=.5, prints=.15, rough=.3, shine=1.0, wear=.2); g = clay("#f0b83c", size=.4, prints=.1, rough=.4); wh = clay("#f4ecd9", prints=.1, rough=.32, size=.4, wear=.1, shine=.6); bk = plain("#0d0a0a", .25)
        b = ball(1, sub=5)
        def f(x, y, z): d = np.exp(-(x / .045) ** 2) * .10 * (y > -.86) + np.exp(-((np.abs(x) - .40) / .05) ** 2) * .025; r = 1 - d * (z > 0); return x * .86 * r, y * 1.06, np.where(z > 0, z * .72 * r, z * .30)
        shape(b, f); b.data.materials.append(m); b.parent = s.body; b.location = (0, .28, .42); b.name = name + "_shell"
        for q in (-1, 1):
            for x, y, r in ((.40, -.28, .155), (.47, .38, .14)): z = .72 * math.sqrt(max(0, 1 - (x / .86) ** 2 - (y / 1.06) ** 2)); ball(r, (q * x, .28 + y, .42 + z * .94), (1, 1, .62), sub=4, mat=g, name=name + "_dot", parent=s.body)
        ball(1, (0, -.80, .44), (.66, .36, .44), sub=4, mat=m2, name=name + "_neck", parent=s.body); s.head = empty(name + "_h", (0, -1.10, .46), s.body); ball(1, (0, -.12, 0), (.42, .34, .36), sub=4, mat=m2, name=name + "_head", parent=s.head); s.eyes = []; s.feel = {}
        for q in (-1, 1):
            e = empty(f"{name}_e{q}", (q * .25, -.34, .20), s.head); ball(.17, mat=wh, sub=4, name=name + "_eye", parent=e); pu = empty(f"{name}_p{q}", (0, 0, 0), e); ball(.085, (0, -.125, .02), (1, .6, 1), sub=3, mat=bk, name=name + "_pupil", parent=pu); ball(.022, (-.03, -.18, .06), sub=2, mat=plain("#ffffff", .2, emit=.6), name=name + "_glint", parent=pu); s.eyes.append(pu)
            a = empty(f"{name}_a{q}", (q * .16, -.22, .30), s.head); tube([(0, 0, 0), (q * .16, -.22, .36), (q * .44, -.42, .52)], [.035, .03, .026], seg=10, mat=m2, name=name + "_feeler", parent=a); ball(.07, (q * .46, -.44, .53), sub=3, mat=g, name=name + "_tip", parent=a); s.feel[q] = a
        s.legs = []
        for q in (-1, 1):
            for j, (y, a) in enumerate(((-.62, -.55), (.10, .05), (.78, .60))): h = empty(f"{name}_l{q}{j}", (q * .60, y, .34), s.body); tube([(0, 0, 0), (q * .42, a * .35, .26), (q * .66, a * .75, -.18), (q * .84, a * .95, -.34)], [.085, .075, .06, .045], seg=12, n=6, mat=m2, name=name + "_leg", parent=h); s.legs.append((h, q, j))
        l = bpy.data.lights.new(name + "_glow", "POINT"); l.energy = 0; l.shadow_soft_size = .4; l.color = rgb("#ff3a20"); s.light = link(bpy.data.objects.new(name + "_glow", l), s.body); s.light.location = (0, .2, 1.7)
    def act(s, st):
        st = {**s.REST, **st}; R = math.radians; t = st.get("t", 0); p = st["pulse"]; tint(s.m, s.col, "#e8331c", min(1, p * 1.15)); k = st["k"] * s.size * (1 + .10 * p); s.root.location = (st["x"], st["y"], st["z"]); s.root.rotation_euler = (R(st["pitch"]), R(st["roll"]), R(st["turn"])); s.root.scale = (k,) * 3; s.head.rotation_euler = (R(st["nod"]), R(st["tip"]), R(st["yaw"])); s.light.data.energy = 90 * p * (st["k"] * s.size) ** 2; s.body.location = (0, 0, st["bob"])
        for q, a in s.feel.items(): a.rotation_euler = (R(10 * math.sin(t * 2.3 + q) + 14 * st["lift"]), R(q * 6 * math.sin(t * 1.7 + 2 * q)), R(q * 12 * math.sin(t * 1.9 + q * 1.3)))
        for h, q, j in s.legs: h.rotation_euler = (0, 0, R(st.get("steps", 0) * 14 * math.sin(t * 9 + j * 2.1 + q)))
        for pu in s.eyes: pu.rotation_euler = (R(-st["ly"] * 26), 0, R(st["lx"] * 30))

# ---------- people ----------
def shoe(col="#f3ead8", sole="#c9572f", s=.92):
    def make(q): m = clay(col, size=.6, prints=.3); P = [ball(.21 * s, (0, .06, -.08 * s), (1, 1.2, .95), sub=3), ball(.23 * s, (0, -.24 * s, -.13 * s), (1.0, 1.35, .72), sub=3), tube([(0, .04, .16 * s), (0, .04, -.05 * s)], [.21 * s, .20 * s], seg=16)]; return [fuse(P, .024 * s, 3, "shoe", m, None, .010, .18, q + 9), tube([(0, .20 * s, -.27 * s), (0, -.50 * s, -.27 * s)], [.21 * s, .21 * s], flat=.28, mat=clay(sole, size=.5), name="sole")]
    return make

MOUTHS = dict(talk=dict(w=.18, open=.11), say=dict(w=.22, open=.09, bend=.03), ouch=dict(w=.24, open=.10, bend=-.10, teeth=True), cry=dict(w=.34, open=.24, bend=-.13), sad=dict(w=.24, bend=-.11), grin=dict(w=.32, open=.12, bend=.14, teeth=True, tongue=False))
def lad(name="you", size=1.0):
    """you: the same person as in the first clay film, now with legs"""
    p = modern(name); cap(p, clay("#4e2d1f", prints=.4, size=.7), front=.60, side=.18, back=-.42, lift=.05, name="underhair")
    for k, v in MOUTHS.items(): p.mouth(k, **v)
    wet = clay("#86cfec", size=.3, prints=0, rough=.12, shine=1.0, wear=.1); drops = [(q, j, ball(.085, (0, 0, 0), (1, .7, 1.3), sub=3, mat=wet, name=name + "_tear", parent=p.skull)) for q in (-1, 1) for j in (0, 1)]; p.REST = {**Puppet.REST, "tears": 0}
    def weep(st):
        for q, j, o in drops: u = (st.get("t", 0) * .8 + j * .5 + .23 * (q > 0)) % 1; k = st["tears"] * min(1, u * 5) * min(1, (1 - u) * 6); o.hide_render = k < .02; o.scale = (k, .7 * k, 1.3 * k); o.location = p.on_skin(q * (.44 + .07 * u), -.10 - .62 * u, .03)
    p.moving.append(weep)
    p.walk(hip=(.36, 1.30), foot=(.36, .30), r=(.29, .24), mat=clay("#2f6d7a", size=.8, prints=.5), make=shoe()); p.root.scale = (size,) * 3; return p

def folk(i, name):
    p = citizen(i, name)
    for k, v in MOUTHS.items(): p.mouth(k, **v)
    return p

def mother(name="mother"):
    """somebody who comes running"""
    p = Puppet(name, skin="#c98a63", nose=(.40, .30, .16), head=(.98, .95, 1.16, .02), brow="#3a2620", brow_r=.07, seed=83, neck_z=3.95, shoulders=(.80, 3.42), arm=(1.12, 1.08, .23, .17), mouth_z=-.60, ear=0)
    p.mouth("line", w=.22, bend=0).mouth("smile", w=.30, bend=.12).mouth("oh", w=.12, open=.13)
    for k, v in MOUTHS.items(): p.mouth(k, **v)
    sc = clay("#f1e4c8", size=.8, prints=.5)
    def w(x, y, z): a = np.arctan2(np.abs(x), -y); return z - np.interp(a, [0, .55, .95, 1.3, 1.7, 3.15], [.70, .66, .30, -.86, -.98, -1.02])
    p.grow(w, lift=.11, groove=.016, waves=13, mat=sc, name="scarf", seed=2, voxel=.028); ball(.17, (0, -.52, 2.86 - 3.95 + .10), (1.2, .8, .9), sub=3, mat=sc, name=name + "_knot", parent=p.neck)
    c = clay("#cf4a34", size=.9, prints=.6); lathe([(.42, 1.16), (1.2, 1.02), (2.1, .84), (2.9, .88), (3.45, .80), (3.82, .50), (3.94, .38)], c, name + "_dress", folds=15, depth=.20, fold_top=.95, seed=4, parent=p.body, twist=.4)
    a_ = clay("#f1e4c8", size=.8, prints=.5); p.attach(lathe([(.75, 1.12), (1.5, 1.02), (2.35, .90)], a_, name + "_apron", folds=9, depth=.10, fold_top=1.1, seed=7, parent=None, lining=False, seg=120, flat=.86), "body"); p.sleeve = [("sleeve", c, 0, .66, 1.4, 1.05), ("arm", p.skin, .5, 1, 1.0, 1.0)]; p.give(("rest", "open", "grip")); p.walk(hip=(.34, 1.3), foot=(.34, .30), r=(.17, .14), make=lambda q: boot(p, q, "#5b3a26", .85, .30)); return p

def wittgenstein(name="witt"):
    """lean, sharp, wavy hair combed up, tweed jacket, open collar, no tie"""
    p = Puppet(name, skin="#dba982", nose=(.52, .40, .15), head=(.88, .91, 1.30, .05), eye=.29, eye_x=.34, brow="#6b5140", brow_r=.075, seed=91, neck_z=4.45, shoulders=(1.0, 3.92), arm=(1.22, 1.15, .27, .20), mouth_z=-.68, old=.7, chin=.05)
    p.mouth("line", w=.22, bend=-.01).mouth("smile", w=.27, bend=.08).mouth("oh", w=.10, open=.10)
    for k, v in MOUTHS.items(): p.mouth(k, **v)
    hm = clay("#6b5140", prints=.4, size=.7); cap(p, hm, front=.78, side=.16, back=-.62, lift=.10, waves=17, groove=.035); rnd = random.Random(8); R = []
    for i in range(46):
        x = rnd.uniform(-.62, .62); y = rnd.uniform(-.62, .55); h = p.bvh.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))
        if h[0] is None: continue
        o = h[0]; l = rnd.uniform(.8, 1.15) * (1.0 if y < -.2 else .75); sw = Vector((x * .35 + .12 * rnd.choice((-1, 1)), .55, .0)); R.append(([o - Vector((0, 0, .04)), o + Vector((x * .06, .02, .22 * l)), o + sw * .45 * l + Vector((0, 0, .34 * l)), o + sw * .95 * l + Vector((0, 0, .26 * l))], [.13, .145, .12, .035]))
    p.tufts(R, hm, "waves", .024, n=6, smooth=1, seed=4)
    c = clay("#8b6a45", size=.9, prints=.7); lathe([(.9, 1.02), (1.8, .98), (2.8, 1.0), (3.65, 1.06), (4.02, .92), (4.32, .54), (4.44, .40)], c, name + "_coat", folds=6, depth=.05, seed=2, parent=p.body)
    sh = clay("#efe6d0", size=.6); p.attach(tube([(0, -.46, 4.32), (0, -.82, 3.82), (0, -.90, 3.0)], [.24, .24, .08], flat=.35, mat=sh, name=name + "_shirt", up=(0, -1, 0)), "body")
    for q in (-1, 1): p.attach(tube([(q * .16, -.52, 4.44), (q * .36, -.70, 4.18), (q * .30, -.86, 3.92)], [.10, .15, .05], flat=.4, mat=sh, name=name + "_collar", up=(0, -1, 0)), "body"); p.attach(tube([(q * .42, -.40, 4.38), (q * .47, -.84, 3.86), (q * .12, -.98, 2.9)], [.12, .20, .06], flat=.35, mat=c, name=name + "_lapel", up=(0, -1, 0)), "body")
    p.sleeve = [("sleeve", c, 0, .93, 1.3, 1.02), ("arm", p.skin, .88, 1, 1.0, 1.0)]; p.give(("rest", "open", "grip", "point")); return p

def openhead(name="mind"):
    """you, whose head opens like a box. lidup 0..1; inside sits a small beetle"""
    p = lad(name); Z = .74; top = empty(name + "_hinge", (0, .72, Z), p.skull); p.lidtop = top
    for o in [c for c in p.skull.children if c.type == "MESH" and (c.name.startswith(name + "_head") or "hair" in c.name)]:
        up = bpy.data.objects.new(o.name + "_up", o.data.copy()); link(up, top); up.location = (-top.location.x, -top.location.y, -top.location.z)
        for ob, lower in ((o, True), (up, False)):
            bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, Z), plane_no=(0, 0, 1), clear_outer=lower, clear_inner=not lower)
            if lower and ob is not None and "hair" in o.name: bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.x / .74) ** 2 + (v.co.y / .70) ** 2 < 1], context="VERTS")      # no curls inside the head: the cut lies under the rim
            bm.to_mesh(ob.data); bm.free()
    rim = clay("#e2a67e", sss=.12); red = clay("#9c3b34", size=.6, prints=.3); V = []; F = []; seg = 48; a_, b_ = .70, .66
    for j in range(9):
        r = math.cos(j / 8 * math.pi / 2); z = Z - .62 * math.sin(j / 8 * math.pi / 2)
        for k in range(seg): w = 2 * math.pi * k / seg; V.append((math.cos(w) * a_ * r, math.sin(w) * b_ * r, z))
    for j in range(8):
        for k in range(seg): x, y = j * seg + k, j * seg + (k + 1) % seg; F.append((x, y, y + seg, x + seg))
    obj(name + "_bowl", V, F, red, True, p.skull); [tube([(math.cos(w) * (a_ + g), math.sin(w) * (b_ + g), Z + .008) for w in np.linspace(0, 2 * math.pi, 40)], .062, mat=rim, name=name + "_rimline", parent=p.skull, seg=12, n=2, cap=False) for g in (.02, .10, .18)]
    disc = obj(name + "_under", [(0, 0, 0)] + [(math.cos(2 * math.pi * k / seg) * .93, math.sin(2 * math.pi * k / seg) * .89, 0) for k in range(seg)], [(0, (k + 1) % seg + 1, k + 1) for k in range(seg)], red, True, top); disc.location = (0, -.72, -.03)
    p.bug = Beetle(name + "_bug", size=.36); p.bug.root.parent = p.skull; p.REST = {**p.REST, "lidup": 0, "pulse": 0, "bugz": 0, "cheek": 0}
    def inside(st): top.rotation_euler = (math.radians(-108 * st["lidup"]), 0, 0); p.bug.act(dict(x=0, y=.10, z=Z - .36 + st["bugz"], pulse=st["pulse"], t=st.get("t", 0), lift=st["pulse"], pitch=-8, nod=0))
    def cheek(st):
        """the right hand lies flat on the cheek, fingers up"""
        if st["cheek"] < .5: return
        up = Vector((-.26, .10, .96)).normalized(); palm = Vector((-.74, .66, .10)); palm = (palm - up * palm.dot(up)).normalized(); p.wrist[1].rotation_euler = Matrix((palm.cross(-up), palm, -up)).transposed().to_euler()
    p.moving += [inside, cheek]; return p
