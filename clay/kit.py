"""Clay puppets, built and moved by code in Blender (bpy). Units: a head is about 2.4 units tall."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion, noise
from mathutils.bvhtree import BVHTree

def ease(p, kind="snap"):
    if kind == "lin": return p
    if kind == "soft": return p * p * (3 - 2 * p)
    q = p - 1; return 1 + 2.2 * q ** 3 + 1.2 * q ** 2

# ---------- colours ----------
def rgb(h):
    """#rrggbb -> linear"""
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

# ---------- materials ----------
_mats = {}
BOIL = []        # mapping nodes that shift a little with every pose

def clay(col, prints=1.0, rough=.55, sss=0.0, size=1.0, wear=.5, shine=.35, name=None):
    """Modelling clay: thumb marks, finger prints, a soft waxy shine. size = how big the object is in head units. sss (light inside the clay) is slow: only for skin."""
    key = (col, prints, rough, sss, size, wear, shine)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(name or "clay" + col); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); L.new(tc.outputs["Object"], mp.inputs[0]); BOIL.append(mp)
    c = Vector(rgb(col))
    def noise_(scale, detail=1, rough_=.55):
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale / size; n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough_; L.new(mp.outputs[0], n.inputs["Vector"]); return n
    def ramp(src, a, b, lo=0., hi=1.):
        r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = a; r.inputs[2].default_value = b; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi
        r.interpolation_type = "SMOOTHSTEP"; L.new(src, r.inputs[0]); return r.outputs[0]
    def math_(op, a, b):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    big = noise_(1.9, 2); f = ramp(big.outputs["Fac"], .3, .7)          # kneaded clay is never quite even
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = (*(c * .80), 1); mix.inputs[7].default_value = (*[min(1, x * 1.14 + .004) for x in c], 1)
    L.new(f, mix.inputs[0]); L.new(mix.outputs[2], bs.inputs["Base Color"])
    if sss: bs.inputs["Subsurface Weight"].default_value = sss; bs.inputs["Subsurface Radius"].default_value = (1.0, .42, .25); bs.inputs["Subsurface Scale"].default_value = .05 * size
    bs.inputs["Specular IOR Level"].default_value = shine; L.new(math_("ADD", math_("MULTIPLY", f, .24), rough - .12), bs.inputs["Roughness"])
    # thumb dents
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "SMOOTH_F1"; vo.inputs["Scale"].default_value = 4.2 / size; vo.inputs["Smoothness"].default_value = .55; vo.inputs["Randomness"].default_value = 1
    mv = N.new("ShaderNodeVectorMath"); mv.operation = "MULTIPLY_ADD"; mv.inputs[1].default_value = (.4 * size,) * 3; L.new(big.outputs["Color"], mv.inputs[0]); L.new(mp.outputs[0], mv.inputs[2]); L.new(mv.outputs[0], vo.inputs["Vector"])
    b1 = N.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = .75 * wear; b1.inputs["Distance"].default_value = .12 * size; L.new(ramp(vo.outputs["Distance"], .08, .55), b1.inputs["Height"])
    # small unevenness, and finger prints: fine rings, only in patches
    n2 = noise_(10, 2, .6); h = math_("MULTIPLY", n2.outputs["Fac"], .030 * size * wear * 2)
    if prints:
        wv = N.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.rings_direction = "SPHERICAL"; wv.inputs["Scale"].default_value = 12 / size; wv.inputs["Distortion"].default_value = 7; wv.inputs["Detail"].default_value = 0; wv.inputs["Detail Scale"].default_value = .55
        L.new(mp.outputs[0], wv.inputs["Vector"]); h = math_("ADD", h, math_("MULTIPLY", math_("MULTIPLY", wv.outputs["Fac"], ramp(big.outputs["Fac"], .52, .60)), .0045 * size * prints))
    b2 = N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = .6; b2.inputs["Distance"].default_value = 1; L.new(h, b2.inputs["Height"]); L.new(b1.outputs[0], b2.inputs["Normal"]); L.new(b2.outputs[0], bs.inputs["Normal"])
    _mats[key] = m; return m

def plain(col, rough=.5, name=None, emit=0, metal=0, spec=.5, coat=0):
    m = bpy.data.materials.new(name or "plain" + col); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rgb(col), 1); bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal; bs.inputs["Specular IOR Level"].default_value = spec; bs.inputs["Coat Weight"].default_value = coat
    if emit: bs.inputs["Emission Color"].default_value = (*rgb(col), 1); bs.inputs["Emission Strength"].default_value = emit
    return m

# ---------- geometry ----------
def link(ob, parent=None):
    if ob.name not in bpy.context.scene.collection.objects and not ob.users_collection: bpy.context.scene.collection.objects.link(ob)
    if parent is not None: ob.parent = parent
    return ob

def obj(name, verts, faces, mat=None, smooth=True, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); me.update()
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me); 
    if mat: me.materials.append(mat)
    return link(ob, parent)

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; return link(e, parent)

def ball(r=1, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), sub=4, mat=None, name="ball", parent=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    M = Matrix.LocRotScale(Vector(loc), Euler(rot), Vector(scale)); bm.transform(M)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if mat: me.materials.append(mat)
    return link(bpy.data.objects.new(name, me), parent)

def catmull(P, n=8):
    P = [Vector(p) for p in P]; out = []
    if len(P) == 2: return [P[0].lerp(P[1], i / n) for i in range(n + 1)]
    Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n):
            t = k / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(Vector(P[-1])); return out

def tube(P, R, seg=14, n=8, mat=None, name="tube", parent=None, flat=1.0, up=(0, 0, 1), cap=True, twist=0):
    """A rolled piece of clay along the points P with radii R (one per point). flat < 1 squashes it."""
    C = catmull(P, n); m = len(C); R = np.interp(np.linspace(0, len(P) - 1, m), range(len(P)), R) if hasattr(R, "__len__") else np.full(m, R)
    V = []; F = []; up = Vector(up); prev = None
    for i, c in enumerate(C):
        t = (C[min(i + 1, m - 1)] - C[max(i - 1, 0)]).normalized()
        if prev is None:
            s = t.cross(up); s = s if s.length > 1e-3 else t.cross(Vector((1, 0, 0))); s.normalize()
        else:
            s = (prev - t * prev.dot(t)).normalized()
        prev = s; u = s.cross(t).normalized()
        for k in range(seg):
            a = 2 * math.pi * k / seg + twist * i / m; V.append(c + s * math.cos(a) * R[i] + u * math.sin(a) * R[i] * flat)
    for i in range(m - 1):
        for k in range(seg):
            a = i * seg + k; b = i * seg + (k + 1) % seg; F.append((a, b, b + seg, a + seg))
    if cap:   # rounded ends
        for end, i in ((-1, 0), (1, m - 1)):
            t = (C[1] - C[0]).normalized() if end < 0 else (C[-1] - C[-2]).normalized(); base = i * seg; ring = [base + k for k in range(seg)]
            for q, (sc, off) in enumerate(((.86, .5), (.5, .85))):
                new = []
                for k in range(seg):
                    V.append(C[i] + (V[base + k] - C[i]) * sc + t * end * R[i] * off); new.append(len(V) - 1)
                for k in range(seg):
                    a, b, c_, d = ring[k], ring[(k + 1) % seg], new[(k + 1) % seg], new[k]; F.append((a, b, c_, d) if end > 0 else (d, c_, b, a))
                ring = new
            V.append(C[i] + t * end * R[i] * .98); tip = len(V) - 1
            for k in range(seg): F.append((ring[k], ring[(k + 1) % seg], tip) if end > 0 else (ring[(k + 1) % seg], ring[k], tip))
    return obj(name, V, F, mat, True, parent)

def activate(ob):
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)

def bake(ob):
    """apply every modifier"""
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    old = ob.data; ob.modifiers.clear(); ob.data = me; bpy.data.meshes.remove(old); return ob

def fuse(obs, voxel=.03, smooth=6, name="clay", mat=None, parent=None, lumps=.02, lump_size=.55, seed=0, factor=.6):
    """Press pieces of clay together into one piece, smooth the joins with a thumb, leave the surface a little uneven."""
    bm = bmesh.new()
    for o in obs:
        me = o.data; tmp = bmesh.new(); tmp.from_mesh(me); tmp.transform(o.matrix_basis); t2 = bpy.data.meshes.new("t"); tmp.to_mesh(t2); tmp.free(); bm.from_mesh(t2); bpy.data.meshes.remove(t2)
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); link(ob)
    r = ob.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True
    s = ob.modifiers.new("s", "SMOOTH"); s.factor = factor; s.iterations = smooth
    bake(ob)
    if lumps: dent(ob, lumps, lump_size, seed)
    ob.data.materials.clear()
    if mat: ob.data.materials.append(mat)
    if parent is not None: ob.parent = parent
    return ob

def dent(ob, amount=.02, size=.55, seed=0):
    me = ob.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); no = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); me.vertices.foreach_get("normal", no)
    co = co.reshape(-1, 3); no = no.reshape(-1, 3); off = Vector((seed * 7.3, seed * 3.1, seed * 5.7))
    d = np.array([noise.noise(Vector(c) / size + off) + .5 * noise.noise(Vector(c) / (size * .42) + off * 2) for c in co], np.float32)
    co += no * (d * amount)[:, None]; me.vertices.foreach_set("co", co.ravel()); me.update()

def shape(ob, fn):
    """move every point of a mesh: fn(x,y,z arrays) -> x,y,z"""
    me = ob.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    x, y, z = fn(co[:, 0].copy(), co[:, 1].copy(), co[:, 2].copy()); co[:, 0], co[:, 1], co[:, 2] = x, y, z; me.vertices.foreach_set("co", co.ravel()); me.update(); return ob

def cap_shell(r, thick, angle=90, mat=None, name="lid", parent=None, seg=40, rings=16, lip=.35):
    """a cup cut from a ball: eyelids. Opening looks down -Z before turning; angle = how much of the ball it covers."""
    V = []; F = []; A = math.radians(angle); prof = []
    for i in range(rings + 1): a = A * i / rings; prof.append((r + thick, a))
    for i in range(1, 6): a = math.pi * i / 6; prof.append((r + thick / 2 + math.cos(a) * thick / 2 * (1 + lip * math.sin(a)), A + math.sin(a) * thick * (.5 + lip) / r))
    for i in range(rings, -1, -1): a = A * i / rings; prof.append((r, a))
    m = len(prof)
    for rr, a in prof:
        for k in range(seg): b = 2 * math.pi * k / seg; V.append((rr * math.sin(a) * math.cos(b), rr * math.sin(a) * math.sin(b), rr * math.cos(a)))
    for i in range(m - 1):
        for k in range(seg): a = i * seg + k; b = i * seg + (k + 1) % seg; F.append((a, a + seg, b + seg, b))
    return obj(name, V, F, mat, True, parent)
