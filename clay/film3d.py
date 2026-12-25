"""Films a clay story. python film3d.py <story> sheet <out.jpg> [width] [samples] [shots 0,3,5 or all] [moments per shot]
python film3d.py <story> frames <i/n> <outdir> [width] [samples]   one machine's share of the pictures, 30 a second
A story is a python file with TIMES, build() -> dict of actors, and SHOTS."""
import importlib, json, math, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sets import *
FPS = 30

class Clock:
    """when words are spoken: at("3") = start of line 3, at("3:Twenty") = that word, at("3:Twenty+.2"), at("3.end")"""
    def __init__(s, path): s.d = json.load(open(path)); s.total = s.d["total"]
    def __call__(s, k):
        if isinstance(k, (int, float)): return float(k)
        off = 0.0
        for sign in "+-":
            if sign in k: k, o = k.split(sign); off = float(o) * (1 if sign == "+" else -1); break
        if k.endswith(".end"): return s.d["lines"][int(k[:-4])]["end"] + off
        li, _, w = k.partition(":"); L = s.d["lines"][int(li)]
        if not w: return L["start"] + off
        n = 0
        if "#" in w: w, n = w.split("#"); n = int(n)
        hits = [x[1] for x in L["words"] if x[0].strip(".,!?\"'").lower() == w.lower()]
        return hits[n] + off

SHAPES = {"mouth": .10, "hlk": .18, "hrk": .18, "pose": .26}      # what flows from one shape into the next, and how long that takes
SOFT = .055                                                       # every movement is rounded off by this much (seconds)
LATE = dict(hlx=.05, hly=.05, hlz=.05, hrx=.05, hry=.05, hrz=.05, hl=.09, hr=.09, tip=.05, earl=.08, earr=.08, earo=.08, lean=-.02, bow=-.03, lx=-.05, ly=-.05)      # nothing moves all at once: eyes first, hands and ears a little later

def flow(p):
    """starts softly, arrives softly, goes a hair too far and settles"""
    p = min(1, max(0, p)); return p * p * p * (p * (6 * p - 15) + 10) + .035 * math.sin(min(1, max(0, (p - .55) / .45)) * math.pi)

def raw(keys, t, at0, clock, rest):
    """the numbers at one moment, corners and all"""
    cur = {**rest, **keys[0]}
    for k in keys[1:]:
        if k[0] == "blink": continue
        tk, dur, ch, *kind = k; tk = clock(tk) - at0 if isinstance(tk, str) else tk; steady = kind == ["lin"] and tk <= 0      # already moving when the shot begins
        if dur > 0 and not kind: more = .06 + .4 * dur; tk -= .35 * more; dur += more                                            # nobody snaps from one pose into the next
        if t < tk - 1e-6 and not steady: continue
        p = 1.0 if dur <= 0 else min(1.0, (t - tk) / dur); e = ease(p, *kind) if kind else flow(p)
        for a, v in ch.items():
            o = cur.get(a)
            if isinstance(v, tuple): cur[a] = tuple(x + (y - x) * e for x, y in zip(o or (0,) * len(v), v))
            elif isinstance(v, (int, float)) and isinstance(o, (int, float)): cur[a] = o + (v - o) * e
            else: cur[a] = v
    if cur.get("lidr") is None: cur["lidr"] = cur["lid"]
    if cur.get("browr") is None: cur["browr"] = cur["brow"]
    return cur

def state(keys, t, at0, clock, rest=None):
    """keys: [dict(start values), (when, how long, {changes}[, ease]) ...]; when may be a word. Every number is an average over a short moment, so that nothing jerks; shapes (mouth, hands, pose) come out as (one, the next, how far)"""
    rest = rest or Puppet.REST; h = .03; S = {i: raw(keys, t + i * h, at0, clock, rest) for i in range(-8, 9)}; cur = dict(S[0])
    for a, v in S[0].items():
        if a in SHAPES or not isinstance(v, (int, float, tuple)) or isinstance(v, bool): continue
        c = -LATE.get(a, 0) / h; W = {i: math.exp(-.5 * ((i - c) * h / SOFT) ** 2) for i in S if abs(i - c) * h < 2.6 * SOFT}; n = sum(W.values()); cur[a] = tuple(sum(w * S[i][a][q] for i, w in W.items()) / n for q in range(len(v))) if isinstance(v, tuple) else sum(w * S[i][a] for i, w in W.items()) / n
    for a, long in SHAPES.items():
        if a not in cur: continue
        T = [(-9, keys[0].get(a, rest.get(a)))] + sorted(((clock(k[0]) - at0 if isinstance(k[0], str) else k[0]), k[2][a]) for k in keys[1:] if k[0] != "blink" and a in k[2]); T = [x for q, x in enumerate(T) if q == 0 or x[1] != T[q - 1][1]]; n = max(q for q in range(len(T)) if T[q][0] <= t + .4 * long or q == 0)
        if n: d = min(long, (T[n + 1][0] - T[n][0]) * .95 if n + 1 < len(T) else long); p = (t - T[n][0] + .4 * d) / d; cur[a] = (T[n - 1][1], T[n][1], ease(min(1, max(0, p)), "soft")) if p < 1 else T[n][1]
    for k in keys[1:]:
        if k[0] != "blink": continue
        for b in k[1:]:
            q = t - (clock(b) - at0 if isinstance(b, str) else b); c = ease(min(1, max(0, (q + .02) / .09)), "soft") * (1 - ease(min(1, max(0, (q - .13) / .17)), "soft"))
            for a in ("lid", "lidr"): cur[a] = max(cur[a], cur[a] + (1.02 - cur[a]) * c)
    return cur

class Film:
    def __init__(s, story, w, spp, shots=None):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; s.mod = importlib.import_module(story); s.clock = Clock(os.path.join(HERE, "..", s.mod.TIMES)); U = [s.mod.SHOTS[i] for i in shots] if shots else s.mod.SHOTS   # only what these shots need is made
        s.actors = {n: s.mod.ACTORS[n]() for n in s.mod.ACTORS if any(n in x.get("act", {}) for x in U)}; done = set()
        for n, make in s.mod.PLACES.items():
            if n in done or not any(n in x.get("sets", ["street"]) for x in U): continue
            make(); done |= set(SETS)
        sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = spp; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 4; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.seed = 7; c.use_animated_seed = False; c.denoising_quality = "BALANCED"; c.denoising_prefilter = "FAST"      # the same grain in every picture: what stands still, stands still
        sc.render.resolution_x = w; sc.render.resolution_y = int(round(w * 16 / 9)); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = getattr(s.mod, "LOOK", "AgX - Punchy")
        wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; s.bg = wd.node_tree.nodes["Background"]
        l = bpy.data.lights.new("sun", "SUN"); l.angle = .09; s.sun = link(bpy.data.objects.new("sunlight", l)); f = bpy.data.lights.new("fill", "AREA"); f.size = 5; s.fill = link(bpy.data.objects.new("fill", f)); f2 = bpy.data.lights.new("rim", "AREA"); f2.size = 3; s.rim = link(bpy.data.objects.new("rim", f2))
        cam = bpy.data.cameras.new("c"); s.cam = link(bpy.data.objects.new("c", cam)); cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.dof.use_dof = True; cam.clip_end = 400; sc.camera = s.cam
        s.shots = s.mod.SHOTS; T = [max(0, s.clock(x["at"]) - (.10 if i else 9)) for i, x in enumerate(s.shots)] + [s.clock.total]; s.T = [round(t * FPS) for t in T]
        s.where = {o.name: S.name for S in SETS.values() for o in S.obs}; s.who = {}
        for n, p in s.actors.items():
            for o in s.tree(p.root): s.who[o.name] = n
        s.last = None
    def tree(s, o): out = [o]; [out.extend(s.tree(c)) for c in o.children]; return out
    def total(s): return s.T[-1]
    def pose(s, k):
        """sets up picture number k"""
        i = max(j for j in range(len(s.shots)) if s.T[j] <= k); sh = s.shots[i]; t = (k - s.T[i]) / FPS; at0 = s.at0 = s.T[i] / FPS; D = (s.T[i + 1] - s.T[i]) / FPS; clock = s.clock
        cast = sh.get("act", {}); sets = sh.get("sets", ["street"])
        for n, p in s.actors.items():
            if n in cast:
                st = state(cast[n], t, at0, clock, p.REST); st.setdefault("t", k / FPS); live = cast[n][0].get("alive", 1) * .8; u = k / FPS; st["yaw"] += math.sin(u * 1.1 + p.seed) * live; st["nod"] += math.sin(u * .9 + p.seed * 2) * .8 * live; st["bob"] += math.sin(u * 1.5 + p.seed) * .012 * live; p.act(st)      # breathing, slow enough not to be seen as trembling
        if s.last != i:
            for o in bpy.data.objects:
                if o.type in ("LIGHT", "CAMERA", "EMPTY"): continue
                if o.name in s.where: o.hide_render = s.where[o.name] not in sets
            s.last = i
        for n, p in s.actors.items():     # people who are not in the shot are taken off the set
            on = n in cast; p.root.location = p.root.location if on else (0, 0, -500)
        if "fx" in sh: sh["fx"](s, t, D, k)

        a, b, lens, f, *foc = sh["cam"]; a, b = Vector(a), Vector(b)
        if "to" in sh: a2, b2, *l2 = sh["to"]; e = ease(min(1, t / D), sh.get("ease", "soft" if D > 1.2 else "lin")); a = a.lerp(Vector(a2), e); b = b.lerp(Vector(b2), e); lens = lens + ((l2[0] if l2 else lens) - lens) * e
        if "halo" in sh:      # the clay sun stands right behind somebody's head
            h, sc_, far = sh["halo"]; u = SETS[sh.get("sunset", "sun")].sun; h = Vector(h); u.location = a + (h - a).normalized() * far; u.scale = (sc_,) * 3; u.rotation_euler = (0, 0, 0)
        s.cam.location = a; s.cam.rotation_euler = (b - a).to_track_quat("-Z", "Y").to_euler(); c = s.cam.data; c.lens = lens; c.dof.focus_distance = (foc[0] if foc else (b - a).length - .7); c.dof.aperture_fstop = f
        if "pull" in sh: w0, w1, d0, d1, f0, f1 = sh["pull"]; e = ease(min(1, max(0, (t - w0) / (w1 - w0))), "soft"); c.dof.focus_distance = d0 + (d1 - d0) * e; c.dof.aperture_fstop = f0 + (f1 - f0) * e      # the focus moves from one thing to another
        L = {**dict(sun=(.55, .75, -1.0), sunE=4.6, sunC="#ffecd0", sky="#a9d9d8", skyE=.62, fill=None, rim=None), **getattr(s.mod, "LIGHTS", {}).get(sh.get("light", "day"), {})}
        s.sun.rotation_euler = Vector(L["sun"]).to_track_quat("-Z", "Y").to_euler(); s.sun.data.energy = L["sunE"]; s.sun.data.color = rgb(L["sunC"]); s.bg.inputs[0].default_value = (*rgb(L["sky"]), 1); s.bg.inputs[1].default_value = L["skyE"]
        for ob, v in ((s.fill, L["fill"]), (s.rim, L["rim"])):
            ob.hide_render = v is None
            if v: off, e, col, *sz = v; ob.location = b + Vector(off); ob.rotation_euler = (-Vector(off)).to_track_quat("-Z", "Y").to_euler(); ob.data.energy = e; ob.data.color = rgb(col); ob.data.size = sz[0] if sz else 5
        return i, t
    def shoot(s, k, path): s.pose(k); s.sc.render.filepath = path; bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    story, mode, *a = sys.argv[1:]; t0 = time.time()
    if hasattr(importlib.import_module(story), "film"): importlib.import_module(story).film(mode, *a); sys.exit()   # a story that brings its own camera (lock.py)
    if mode == "sheet":
        from PIL import Image, ImageDraw
        out, w, spp, want, m = a[0], int(a[1]) if len(a) > 1 else 200, int(a[2]) if len(a) > 2 else 6, a[3] if len(a) > 3 else "all", int(a[4]) if len(a) > 4 else 1; P = []; I = range(len(importlib.import_module(story).SHOTS)) if want == "all" else [int(x) for x in want.split(",")]
        part = os.environ.get("PART"); I = [x for j, x in enumerate(I) if part is None or j % int(part.split("/")[1]) == int(part.split("/")[0])]; f = Film(story, w, spp, list(I)); print("built", round(time.time() - t0, 1), "s", f.total() / FPS, "s of film", flush=True)
        for i in I:
            for j in range(m):
                n = f.T[i + 1] - f.T[i]; k = f.T[i] + min(n - 1, int(n * (j + .62) / m)) if m > 1 else f.T[i] + int(n * .62); p = f"/tmp/sheet_{story}_{i}_{j}.jpg"; f.shoot(k, p); P.append((i, j, k / FPS, p))
        cols = max(1, min(len(P), 1800 // w)); W, H = w, int(round(w * 16 / 9)); S = Image.new("RGB", (cols * W, math.ceil(len(P) / cols) * H))
        for q, (i, j, t, p) in enumerate(P): im = Image.open(p); ImageDraw.Draw(im).text((6, 4), f"{i}  {t:.1f}", fill="yellow"); S.paste(im, (q % cols * W, q // cols * H))
        S.save(out, quality=90); print("sheet", S.size, round(time.time() - t0, 1), "s")
    else:
        i, n = map(int, a[0].split("/")); out = a[1]; os.makedirs(out, exist_ok=True); f = Film(story, int(a[2]) if len(a) > 2 else 810, int(a[3]) if len(a) > 3 else 24); only = os.environ.get("ONLY"); K = range(f.total())
        if only: ok = set(int(x) for x in only.split(",")); K = [k for j in sorted(ok) for k in range(f.T[j], f.T[j + 1])]
        for k in list(K)[i::n]: t = time.time(); f.shoot(k, f"{out}/f_{k:05d}.jpg"); print(k, round(time.time() - t, 1), flush=True)
