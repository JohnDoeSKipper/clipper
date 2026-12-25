"""A quiet museum wall with two paintings in gold frames, seen straight on. python wall.py <out.png> <pixels per metre> <samples> <painting.jpg> <other.jpg> [light]
light = white cards instead of the paintings, to measure the light that falls on them. Sizes in metres; the wall stands at y = 0, the floor is z = 0."""
import sys, math, random
import bpy
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kit import *
WALL = (-1.9, 3.7, 0.0, 3.3)                                                                              # x from, x to, z from, z to
PICS = [((0.0, 1.62), (1.12, 1.12 * 8000 / 12265)), ((2.05, 1.62), (.98 * 2362 / 2554, .98))]             # centre and size
PROFILE = [(-.004, .012), (.004, .030), (.012, .030), (.018, .022), (.030, .024), (.050, .050), (.072, .062), (.088, .058), (.094, .046), (.102, .046), (.112, .064), (.122, .066), (.130, .050), (.134, .0)]

def frame(c, size, mat):
    (cx, cz), (w, h) = c, size; V = []; F = []; n = 90; m = len(PROFILE); ring = []
    C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for s in range(4):
        a, b = C[s], C[(s + 1) % 4]
        for k in range(n): t = k / n; ring.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, s, t))
    for i, (u, v, s, t) in enumerate(ring):
        for j, (o, d) in enumerate(PROFILE):
            x, z = u * (w / 2 + o), v * (h / 2 + o); wob = .0012 * noise.noise(Vector((x * 9, z * 9, j))); V.append((cx + x, -d - wob, cz + z))
    N = len(ring)
    for i in range(N):
        for j in range(m - 1): a = i * m + j; b = ((i + 1) % N) * m + j; F.append((a, b, b + 1, a + 1))
    obj("frame", V, F, mat); bead = ball(1, sub=2, mat=mat, name="bead"); leaf = ball(1, sub=2, mat=mat, name="leaf")
    def along(o, step):
        for (x0, z0), (x1, z1), (nx, nz) in (((-1, -1), (1, -1), (0, -1)), ((1, -1), (1, 1), (1, 0)), ((1, 1), (-1, 1), (0, 1)), ((-1, 1), (-1, -1), (-1, 0))):
            p, q = Vector((cx + x0 * (w / 2 + o), 0, cz + z0 * (h / 2 + o))), Vector((cx + x1 * (w / 2 + o), 0, cz + z1 * (h / 2 + o))); k = max(2, round((q - p).length / step))
            for i in range(k): yield p.lerp(q, (i + .5) / k), Vector((nx, 0, nz)), i
    for p, n_, i in along(.024, .0135): o = bpy.data.objects.new("b", bead.data); o.location = p + Vector((0, -.026, 0)); o.scale = (.0052,) * 3; link(o)
    for p, n_, i in along(.064, .046):   # a row of leaves
        t = Vector((-n_.z, 0, n_.x))
        for q in (-1, 1): o = bpy.data.objects.new("l", leaf.data); o.location = p + Vector((0, -.060, 0)) + t * q * .010; o.scale = (.0065, .0055, .0195); d = (n_ + t * q * .8).normalized(); o.rotation_euler = (0, math.atan2(d.x, d.z), 0); link(o)
        o = bpy.data.objects.new("l", leaf.data); o.location = p + Vector((0, -.062, 0)); o.scale = (.006, .006, .017); o.rotation_euler = (0, math.atan2(n_.x, n_.z), 0); link(o)
    bead.location = leaf.location = (0, 0, -40)

def goldleaf():
    m = bpy.data.materials.new("gold"); m.use_nodes = True; nt = m.node_tree; N, L_ = nt.nodes, nt.links; b = N["Principled BSDF"]; b.inputs["Metallic"].default_value = .92; n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 14; n.inputs["Detail"].default_value = 5; r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = (*rgb("#7d4c1c"), 1); r.color_ramp.elements[1].position = .62; r.color_ramp.elements[1].color = (*rgb("#e2ad55"), 1); g = N.new("ShaderNodeNewGeometry"); L_.new(g.outputs["Position"], n.inputs["Vector"]); L_.new(n.outputs["Fac"], r.inputs[0]); ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .018; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*rgb("#2c170b"), 1); L_.new(r.outputs[0], mx.inputs[7]); L_.new(ao.outputs["AO"], mx.inputs[0]); L_.new(mx.outputs[2], b.inputs["Base Color"]); mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = .52; mr.inputs[4].default_value = .30; L_.new(n.outputs["Fac"], mr.inputs[0]); L_.new(mr.outputs[0], b.inputs["Roughness"]); return m

def picture(path, name):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .55; b.inputs["Specular IOR Level"].default_value = .25
    if path: t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    else: b.inputs["Base Color"].default_value = (.8, .8, .8, 1); b.inputs["Specular IOR Level"].default_value = 0
    return m

def main(out, ppm, spp, a, b, light=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; x0, x1, z0, z1 = WALL
    w = bpy.data.materials.new("wall"); w.use_nodes = True; nt = w.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (*rgb("#54211f"), 1); bs.inputs["Roughness"].default_value = .85; bs.inputs["Specular IOR Level"].default_value = .15; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 260; n.inputs["Detail"].default_value = 3; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .22; bp.inputs["Distance"].default_value = .002; g = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(g.outputs["Position"], n.inputs["Vector"]); nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], bs.inputs["Normal"])
    obj("wall", [(x0 - 3, 0, z0), (x1 + 3, 0, z0), (x1 + 3, 0, z1 + 2), (x0 - 3, 0, z1 + 2)], [(0, 1, 2, 3)], w); sk = plain("#3b1c1a", .45); box = lambda lo, hi, m: obj("box", [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False)
    box((x0 - 3, -.022, 0), (x1 + 3, 0, .13), sk); box((x0 - 3, -.030, .13), (x1 + 3, 0, .145), sk); obj("floor", [(x0 - 3, -8, 0), (x1 + 3, -8, 0), (x1 + 3, 0, 0), (x0 - 3, 0, 0)], [(0, 1, 2, 3)], plain("#8a5a36", .35)); gold = goldleaf()
    for i, ((c, s), p) in enumerate(zip(PICS, (a, b))):
        (cx, cz), (wd, ht) = c, s; o = obj("pic", [(cx - wd / 2, -.012, cz - ht / 2), (cx + wd / 2, -.012, cz - ht / 2), (cx + wd / 2, -.012, cz + ht / 2), (cx - wd / 2, -.012, cz + ht / 2)], [(0, 1, 2, 3)], picture(None if light else p, f"p{i}"), False); uv = o.data.uv_layers.new(); [setattr(uv.data[k], "uv", q) for k, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; frame(c, s, gold)
        l = bpy.data.lights.new("spot", "AREA"); l.shape = "RECTANGLE"; l.size = 1.1; l.size_y = .25; l.energy = 50 if i == 0 else 46; l.color = rgb("#ffe3bd"); q = link(bpy.data.objects.new("spot", l)); q.location = (cx, -1.75, 3.55); q.rotation_euler = (Vector((cx, 0, cz + .02)) - q.location).to_track_quat("-Z", "Y").to_euler(); l.spread = math.radians(74)
        card = plain("#efe9dc", .7); X = cx + wd / 2 + .23; box((X, -.004, cz - ht / 2 + .02), (X + .13, 0, cz - ht / 2 + .10), card)
        for k, lw in enumerate((.085, .10, .06)): box((X + .012, -.0045, cz - ht / 2 + .078 - k * .02), (X + .012 + lw, -.004, cz - ht / 2 + .082 - k * .02), plain("#4a4038", .8))
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*rgb("#d8c8b8"), 1); bg.inputs[1].default_value = .14
    cam = bpy.data.cameras.new("c"); c = link(bpy.data.objects.new("c", cam)); cam.type = "ORTHO"; W_, H_ = x1 - x0, z1 - z0; cam.ortho_scale = max(W_, H_); c.location = ((x0 + x1) / 2, -4, (z0 + z1) / 2); c.rotation_euler = (math.radians(90), 0, 0); sc.camera = c
    sc.render.engine = "CYCLES"; y = sc.cycles; y.device = "CPU"; y.samples = spp; y.use_denoising = True; y.max_bounces = 5; y.sample_clamp_indirect = 3; sc.render.resolution_x = round(W_ * ppm); sc.render.resolution_y = round(H_ * ppm); sc.render.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard" if light else "AgX"; sc.view_settings.look = "None" if light else "AgX - Medium High Contrast"; sc.view_settings.exposure = -3.2 if light else 0; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
if __name__ == "__main__": out, ppm, spp, a, b, *r = sys.argv[1:]; main(out, float(ppm), int(spp), a, b, bool(r))
