"""How a sewing machine ties a knot (daedalus decode), as a clean 3D model: everything is white until the voice speaks of it, then that one part gets its colour.
python stitch.py sheet <out.jpg> <width> <samples> <seconds ...>      python stitch.py frames <i/n> <outdir> <width> <samples>   (30 pictures a second)
The stitch set: the needle stands at x = 0; the seam runs along x; the hook turns in the plane x-z around (0, 0, 0); the camera stands at negative y. The cloth, the plate and the bed are cut open at y = -.15."""
import json, os, sys, time
from kit import *
from lock import block, rod, join, cut, done, dup, paint, mix, solid
FPS = 30; PLAN = "#bfe3ee"; HERE = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f"{HERE}/../pilots/work/daedalus_five.json")); L = S["lines"]
C = dict(white="#f4f1ea", grey="#dfe4ea", mid="#c9d2dc", steel="#aeb6c2", red="#ee3f2b", blue="#2f6df6", yellow="#ffbf1f", dark="#232a3d", skin="#f0b48c", green="#23a566", wood="#d9a066")
def W(i, w, n=0, end=False): return [x[2 if end else 1] for x in L[i]["words"] if x[0].strip(".,!?:;\"'").lower() == w.lower()][n]
def clamp(x, a=0., b=1.): return min(b, max(a, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def soft(x): x = clamp(x); return x * x * (3 - 2 * x)
def smooth(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def back(x, k=1.4): x = clamp(x) - 1; return 1 + (k + 1) * x ** 3 + k * x ** 2
def ramp(t, a, d, f=smooth): return f(seg(t, a, a + d))
def keys(t, K, f=soft):
    """a value that goes from key to key: [(second, value), ...]"""
    if t <= K[0][0]: return K[0][1]
    for (a, u), (b, v) in zip(K, K[1:]):
        if t < b: p = f(seg(t, a, b)); return tuple(x + (y - x) * p for x, y in zip(u, v)) if isinstance(u, tuple) else u + (v - u) * p
    return K[-1][1]

def curve(P, n=None):
    """a soft curve through the points; with n: n points, evenly spread, so that two curves can be mixed"""
    P = np.array([p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > 1e-4], float); m = len(P)
    if m > 2:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
        for i in range(1, m):
            p0, p1, p2, p3 = Q[i - 1:i + 3]; k = [0]; [k.append(k[-1] + max(1e-5, np.linalg.norm(b - a)) ** .5) for a, b in ((p0, p1), (p1, p2), (p2, p3))]; u = np.linspace(k[1], k[2], 24, endpoint=False)[:, None]
            A1 = (k[1] - u) / (k[1] - k[0]) * p0 + (u - k[0]) / (k[1] - k[0]) * p1; A2 = (k[2] - u) / (k[2] - k[1]) * p1 + (u - k[1]) / (k[2] - k[1]) * p2; A3 = (k[3] - u) / (k[3] - k[2]) * p2 + (u - k[2]) / (k[3] - k[2]) * p3
            B1 = (k[2] - u) / (k[2] - k[0]) * A1 + (u - k[0]) / (k[2] - k[0]) * A2; B2 = (k[3] - u) / (k[3] - k[1]) * A2 + (u - k[1]) / (k[3] - k[1]) * A3; out.append((k[2] - u) / (k[2] - k[1]) * B1 + (u - k[1]) / (k[2] - k[1]) * B2)
        P = np.vstack(out + [P[-1:]])
    if n is None: return P
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.linspace(0, d[-1], n); return np.stack([np.interp(u, d, P[:, a]) for a in range(3)], 1)
def between(A, B, k, a=61, b=61, eye=True):
    """from one path to another; the first points (a of A, b of B) are the finished stitches and stay as they are, and with eye the last ones, from the needle's eye up, too"""
    if k <= 0 or k >= 1: return A if k <= 0 else B
    z = 8 if eye else 1; m = curve(A[a - 1:len(A) - z + 1], 600) * (1 - k) + curve(B[b - 1:len(B) - z + 1], 600) * k; return np.vstack([curve(B[:b])[:-1], m] + ([curve(B[-z:])[1:]] if eye else []))

class Thread:
    """a twisted thread whose path may be another one in every picture"""
    def __init__(s, mat, r=.058, n=420, seg=12, twist=2.6, parent=None, lay=.10):
        s.r, s.n, s.g, s.tw, s.lay = r, n, seg, twist, lay; F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)] + [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))]; s.o = obj("thread", np.zeros((n * seg, 3)), F, mat, True, parent)
    def put(s, P, r=None, smooth_=True):
        P = curve(P) if smooth_ else np.array(P, float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.linspace(0, d[-1], s.n); c = np.stack([np.interp(u, d, P[:, a]) for a in range(3)], 1); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        N = np.zeros_like(c); v = np.array([.13, .98, .1]); 
        for i in range(s.n): v = v - T[i] * (v @ T[i]); v /= np.linalg.norm(v) + 1e-9; N[i] = v
        B = np.cross(T, N); a = 2 * np.pi * np.arange(s.g) / s.g; R = (r or s.r) * (1 + s.lay * np.cos(2 * (a[None, :] - u[:, None] * s.tw / (r or s.r) * .058)))
        V = c[:, None] + R[..., None] * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None]); s.o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); s.o.data.update()

# ------------------------------------------------------------------ the stitch, cut open
UNDER, TOP = 2.62, 3.06; YN = -.15; RB = 1.30; PITCH = .92; EYE = .66        # cloth, needle plane, bobbin case, stitch length, how high above its tip the needle has its eye
def ringpart(r0, r1, y0, y1, a0, a1, n=48):
    """a piece of a ring in the plane x-z, seen from the front clockwise from the top (degrees)"""
    V = []; F = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); f, g = (r0(i / n), r1(i / n)) if callable(r0) else (r0, r1)
        V += [(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((f, y0), (g, y0), (g, y1), (f, y1))]
    for i in range(n): F += [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for k in range(4)]
    return solid(V, F + [(3, 2, 1, 0), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)])
def bevel(o, w, seg_=3, ang=40): m = o.modifiers.new("b", "BEVEL"); m.width = w; m.segments = seg_; m.limit_method = "ANGLE"; m.angle_limit = math.radians(ang); bake(o); return o
def needle(eye_low=True, long=9.0, r=.135):
    """a machine needle (eye beside the tip) or a hand needle (eye at the far end), tip at the origin"""
    n = 28; prof = [(0, .004), (.10, .035), (.34, .085), (.62, r)] + [(long * .55, r), (long * .60, r * 1.0)] + ([(long * .64, r * 1.75), (long, r * 1.75)] if eye_low else [(long * .9, r * 1.0), (long * .97, r * .85), (long, r * .35)]); V = []; F = []
    for z, q in prof: V += [(math.cos(2 * math.pi * k / n) * q, math.sin(2 * math.pi * k / n) * q, z) for k in range(n)]
    for i in range(len(prof) - 1): F += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    o = solid(V, F + [tuple(range(n))[::-1], tuple((len(prof) - 1) * n + k for k in range(n))]); z = EYE if eye_low else long - .62; h = .155 if eye_low else .30; w = .062 if eye_low else .058
    hole = join([block((-w, -1, z - h + w), (w, 1, z + h - w)), rod(w, (0, -1, z - h + w), (0, 1, z - h + w), 24), rod(w, (0, -1, z + h - w), (0, 1, z + h - w), 24)]) if False else rod(w, (0, -1, 0), (0, 1, 0), 32); 
    if hole: hole.data.transform(Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((1, 1, h / w, 1)))
    cut(o, [hole])
    if eye_low: cut(o, [block((-.045, .055, EYE + .15), (.045, 1, long * .58))])      # the groove in which the thread goes down
    return o

class Stitch:
    def __init__(s):
        s.root = empty("stitch"); m = s.m = dict(top=plain("#fbf8f1", .85), low=plain("#cfd9e4", .85), topc=plain("#f1ede3", .9), lowc=plain("#b9c6d5", .9), bed=plain("#e9edf2", .5), bedc=plain("#d3dbe4", .7), plate=plain("#cfd6df", .4), case=plain(C["white"], .4), coil=plain(C["white"], .55), hook=plain(C["white"], .35), needle=plain(C["steel"], .22, metal=.75), red=plain(C["red"], .55), blue=plain(C["white"], .55), dark=plain("#8f9aa8", .7))
        cutface = lambda p: abs(p.normal.y) > .98 and abs(p.center.y - YN) < .004
        def halves(o, name, mats, tools=()):
            if tools: cut(o, list(tools))
            f = dup(o); cut(o, [block((-19, -19, -19), (19, YN, 19))]); cut(f, [block((-19, YN, -19), (19, 19, 19))]); return done(o, name, mats, s.root, cutface), done(f, name + "F", mats, s.front, cutface)
        s.front = empty("front", (0, 0, 0), s.root); hole = lambda r=.19: rod(r, (0, YN, 1.5), (0, YN, 4), 32)
        s.bed, s.bedF = halves(bevel(block((-5.2, -2.6, -3.0), (5.2, 3.4, 2.50)), .22, 4), "bed", [m["bed"], m["bedc"]], [block((-3.5, -2.2, -2.55), (3.5, 1.9, 2.16)), hole(.34)])
        s.plate, s.plateF = halves(bevel(block((-2.6, -1.7, 2.49), (2.6, 1.5, 2.58)), .03, 2), "plate", [m["plate"], m["plate"]], [hole(.24)])
        s.cl = [halves(block((-7.6, -2.1, z0), (7.6, 2.6, z1), .075, 3), n, [m[n], m[n + "c"]]) for n, z0, z1 in (("low", UNDER, 2.84), ("top", 2.842, TOP))]
        # the spool with the second thread, in its cup; it touches nothing
        s.case = empty("case", (0, 0, 0), s.root); cup = rod(RB, (0, -1.0, 0), (0, -.35, 0), 96, .05); cut(cup, [rod(RB - .13, (0, -3, 0), (0, -.47, 0), 96)]); done(cup, "cup", [m["case"]], s.case); done(rod(.36, (0, -1.03, 0), (0, -.45, 0), 48, .04), "core", [m["case"]], s.case); done(rod(.14, (0, -1.045, 0), (0, -.9, 0), 32), "pin", [m["dark"]], s.case)
        P = [(math.sin(a) * r, -.90, math.cos(a) * r) for a, r in ((2 * math.pi * k / 72, .36 + .72 * k / 792) for k in range(804))]; s.coil = Thread(m["coil"], .050, 3200, 14, 0, s.case, 0); s.coil.put(P, None, False); done(rod(1.09, (0, -.86, 0), (0, -.48, 0), 72), "wound", [m["coil"]], s.case)
        # the hook: a claw that runs around the cup, its plate and its axle behind
        s.hook = empty("hook", (0, 0, 0), s.root); body = bevel(ringpart(1.60, 2.02, -.74, -.26, -158, -30), .05); q = lambda u: 1.60 + (1.80 - 1.60) * u ** .8; g = lambda u: 1.90 - (1.90 - 1.815) * u ** 1.3; claw = ringpart(q, g, -.61, -.40, -31, 0, 24); arm = bevel(ringpart(1.62, 2.02, -.30, .40, -158, -112), .05); pl = rod(2.02, (0, .16, 0), (0, .40, 0), 96, .05); ax = rod(.42, (0, .3, 0), (0, 5.5, 0), 64)
        [done(x, "hookpart", [m["hook"]], s.hook) for x in (body, claw, arm, pl, ax)]
        s.needle = done(needle(), "needle", [m["needle"]], s.root); s.red = Thread(m["red"], .060, 1800, 24, 3.4, s.root); s.blue = Thread(m["blue"], .060, 1400, 24, 3.4, s.root); s.back = [s.bed, s.plate, s.cl[0][0], s.cl[1][0]]
    def show(s, on): [setattr(o, "hide_render", not on) for o in s.root.children_recursive]
    # ---- the paths of the two threads. x0 = where the hole that is being sewn lies; q = how far the lock has been pulled up into the cloth (0..1)
    @staticmethod
    def lockz(q): return 1.9 + (2.86 - 1.9) * q
    def seam(s, x0, n=9):
        """the finished stitches on the left: red above, blue below, each lock in the middle of the cloth"""
        R, B = [], []; y = YN - .035
        for k in range(n, 0, -1):
            x = x0 - k * PITCH; R += [(x - .11, y, TOP - .02), (x - .055, y - .035, 2.93), (x, y - .055, 2.785), (x + .055, y + .03, 2.93), (x + .11, y, TOP - .02), (x + .24, y, TOP + .035), (x + PITCH - .24, y, TOP + .035)]
            B += [(x - .11, y, UNDER + .02), (x - .055, y + .03, 2.74), (x, y - .0, 2.90), (x + .055, y - .035, 2.74), (x + .11, y, UNDER + .02), (x + .24, y, UNDER - .035), (x + PITCH - .24, y, UNDER - .035)]
        return R, B
    def threads(s, tip, bulge=0., psi=None, held=1., q=None, feed=0., slack=0., sway=0.):
        """tip = height of the needle's tip; bulge = the loop behind the rising needle; psi = how far round (degrees) the loop has been carried; held = 1 while the hook holds it, 0 when it slides over the cup; q = the lock is pulled up; feed = how far the cloth has moved on"""
        x0 = -PITCH * feed; R, B = s.seam(x0); ez = tip + EYE; yf, yb = YN - .20, YN + .13; up = [(0, yb + .02, ez + .22), (0, yb, ez + .8), (.10, yb + .02, ez + 1.5), (.34, YN, ez + 3.0), (.62, YN, ez + 5.5), (.9, YN, ez + 9)]; eye = [(0, yf - .01, ez - .02), (0, YN, ez), (0, yb, ez + .04)]; over = ez > TOP + .05; yh = YN - .05; turn = s.case.rotation_euler.to_matrix(); exit_ = [tuple(s.case.location + turn @ Vector((math.sin(math.radians(w)) * r, y, math.cos(math.radians(w)) * r))) for w, r, y in ((15, 1.42, -1.00), (21, 1.25, -1.09), (32, 1.12, -1.01), (46, 1.085, -.955), (62, 1.07, -.925), (80, 1.05, -.86), (92, 1.02, -.78))]
        down = [(-.12, yh, TOP + .03), (-.045, yh - .02, TOP - .06), (-.045, yh - .03, UNDER + .02)]                       # into the hole
        if q is not None:                                                                                                                   # pulled tight: a small loop around the blue thread
            z = s.lockz(q); w = .055 + .16 * (1 - q); R += [(x0 - w - .05, yh, TOP - .02), (x0 - w, yh - .04, min(TOP - .1, z + .30)), (x0, yh - .06, z - .08), (x0 + w, yh + .04, min(TOP - .1, z + .30)), (x0 + w * .8 + .03, yh, TOP - .02)]; R += [(x0 * .8 + .10, YN - .08, TOP + .12 + .4 * slack), (x0 * .1 + .03, yf, ez - .12)] + eye + up
            B += [(x0 - .20 * q - .05, yh, UNDER - .03), (x0 - .045, yh + .02, max(UNDER - .1, z - .10) if q > .72 else z - .02), (x0, yh - .005, z + .055), (x0 + .05, yh - .04, z - .14), (x0 * .9 + .10, yh - .10, min(UNDER - .15, z - .2)), (.27, -.62, 1.95)] + exit_
            return R, B
        B += [(x0 - .16, yh - .02, UNDER - .06), (.14, -.46, 2.12)] + exit_
        if psi is None:
            if over: R += [(-.16, yh, TOP + .045), (-.02, yf + .02, TOP + .25 + .3 * slack), (0, yf, (ez + TOP) / 2 + .1)] + eye + up; return R, B
            a = .62 * bulge; mid = lambda u: UNDER + (ez - UNDER) * u; R += down + [(-.02 + sway * .5, yf - .02 - a * .55, mid(.22)), (sway, yf - .03 - a, mid(.50) - .06 * bulge), (sway * .6, yf - .03 - a * .72, mid(.80) - .10 * bulge)] + eye + up; return R, B
        c = math.radians(psi); r = 1.80 * held + (RB + .09) * (1 - held); P = np.array([math.sin(c) * r, math.cos(c) * r]); H = np.array([0, UNDER]); u = P - H; u /= np.linalg.norm(u) + 1e-9; d = .17 * held + .03 * (1 - held); front, rear = -.80 * held - 1.20 * (1 - held), -.24 * held - .22 * (1 - held); at = lambda k, y: (P[0] + u[0] * k, y, P[1] + u[1] * k); lerp = lambda f, y: (P[0] * f, y, UNDER + (P[1] - UNDER) * f); below = ez < UNDER - .20
        T = np.array([0, ez if below else UNDER]); bk = lambda f, y: (P[0] * f, y, T[1] + (P[1] - T[1]) * f); far = min(1., np.linalg.norm(P - T) / 1.2)
        slim = soft(seg(psi, 238, 325)) * (1 - held); slim_ = lambda y: y + (-.60 - y) * .72 * slim; d += .16 * slim      # past the spool the loop is pulled up: it gets narrow and round
        R += down + [lerp(.18, slim_(-.45 - .25 * far)), lerp(.42, slim_(-.75 - .47 * far)), lerp(.74, slim_(-.85 - .36 * far)), at(.02, slim_(front - .05)), at(d, slim_((front + rear) / 2 - .05)), at(.02, slim_(rear + .05))] + ([bk(.70, slim_(-.20 + .08 * far)), bk(.35, slim_(-.26 + .10 * far))] if far > .3 else [])
        R += eye + up if below else [(0, -.12, UNDER - .10), (.045, yh + .06, UNDER + .05), (.045, yh + .05, TOP - .04), (.07, yh, TOP + .10)] + ([(.02, yf, min(ez - .1, TOP + .4))] + eye if over else []) + up
        return R, B
    # ---- one state for every moment
    def set(s, R, B): s.red.put(R, smooth_=isinstance(R, list)); s.blue.put(B, smooth_=isinstance(B, list))
    def stand(s, tip, hook): s.needle.location = (0, YN, tip); s.hook.rotation_euler = (0, math.radians(hook), 0)
    def cycle(s, a):
        """a = stitches so far; the machine at its normal work"""
        p = a % 1; tip = .5 + 3.4 * (1 - math.cos(2 * math.pi * p)) / 2; hook = 720 * (p - .085); g = lambda x, y: soft(seg(p, x, y)); s.stand(tip, hook); f = g(.56, .73)
        if p < .10: R, B = s.threads(tip, g(.02, .085))
        elif p < .13: X, Y = s.threads(tip, 1.), s.threads(tip, psi=max(0, hook - 27)); k = seg(p, .10, .13); R, B = between(X[0], Y[0], k), Y[1]
        elif p < .47: ps = hook - 27 if hook < 215 else 188 + 160 * soft(seg(p, .385, .47)); R, B = s.threads(tip, psi=ps, held=1 - g(.36, .41))
        elif p < .52: X, Y = s.threads(tip, psi=348, held=0), s.threads(tip, q=0); k = seg(p, .47, .52); R, B = between(X[0], Y[0], k), between(X[1], Y[1], k, eye=False)
        elif p < .76: R, B = s.threads(tip, q=g(.52, .60), feed=f)
        elif p < .80: X, Y = s.threads(tip, q=1., feed=1.), s.threads(tip); k = seg(p, .76, .80); R, B = between(X[0], Y[0], k, 68), between(X[1], Y[1], k, 68, eye=False)
        else:
            R, B = s.threads(tip)
        s.set(R, B)

# ------------------------------------------------------------------ the other places
def slab(P, y0, y1, bev=.3, segs=5):
    """a flat shape in the plane x-z with some thickness and round edges"""
    n = len(P); o = solid([(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return bevel(o, bev, segs, 40)
def round_(P, n=8): return [(p.x, p.z) for p in catmull([Vector((x, 0, z)) for x, z in P], n)]
def turnedbar(prof, n=48, axis="z"):
    """a round body from (radius, height) pairs"""
    V = [(math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r, z) for r, z in prof for k in range(n)]; m = len(prof); F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + k for k in range(n))]; return solid(V, F)
def pills(P, D, r=.035, l=.15, name="stitches", mat=None, parent=None):
    """many short stitches: one little capsule at each place P, lying along D"""
    V = []; F = []; seg_, rings = 8, 6; prof = [(math.sin(math.pi * j / rings) * r, -math.cos(math.pi * j / rings) * r) for j in range(rings + 1)]
    for p, d in zip(P, D):
        d = Vector(d).normalized(); q = d.to_track_quat("Z", "Y"); b = len(V)
        for j, (rr, h) in enumerate(prof):
            h += (l / 2 - r) * (1 if j > rings / 2 else -1 if j < rings / 2 else 0)
            for k in range(seg_): a = 2 * math.pi * k / seg_; V.append(tuple(Vector(p) + q @ Vector((math.cos(a) * rr, math.sin(a) * rr, h))))
        F += [(b + j * seg_ + k, b + j * seg_ + (k + 1) % seg_, b + (j + 1) * seg_ + (k + 1) % seg_, b + (j + 1) * seg_ + k) for j in range(rings) for k in range(seg_)]
    return obj(name, V, F, mat, True, parent)

class Machine:
    """a whole sewing machine, 10 units wide"""
    def __init__(s, spool=C["red"], parent=None, low=False):
        s.root = empty("machine", (0, 0, 0), parent); m = s.m = dict(body=plain(C["white"], .38, coat=.3), metal=plain(C["steel"], .25, metal=.75), clamp=plain(C["steel"], .3, metal=.5), red=plain(spool, .55), cloth=plain("#cfd9e4", .85), dark=plain("#8f9aa8", .5), wheel=plain(C["white"], .4)); sg = 3 if low else 6
        shape_ = [(4.75, .5), (4.75, 4.2), (4.72, 5.6), (4.45, 6.55), (3.6, 6.95), (1.0, 6.95), (-2.6, 6.9), (-3.9, 6.75), (-4.55, 6.2), (-4.7, 5.4), (-4.68, 4.4), (-4.55, 3.85), (-3.9, 3.72), (-3.2, 3.80), (-3.0, 4.3), (-2.75, 4.85), (-2.1, 5.15), (.4, 5.15), (1.5, 4.95), (2.15, 4.3), (2.3, 3.2), (2.3, .5)]; body = slab(round_(shape_, 4), -.95, .95, .42, sg); base = bevel(block((-5.1, -2.1, 0), (5.1, 2.1, 1.0)), .3, sg)
        done(body, "arm", [m["body"]], s.root); done(base, "base", [m["body"]], s.root); done(bevel(block((-4.6, -1.0, .98), (-3.0, 1.0, 1.03)), .02, 2), "plate", [m["metal"]], s.root)
        s.wheel = empty("wheel", (4.75, 0, 5.75), s.root); w = [rod(1.18, (.0, 0, 0), (.42, 0, 0), 72, .12), rod(.42, (.3, 0, 0), (.72, 0, 0), 48, .08)]; cut(w[0], [rod(.86, (-1, 0, 0), (.0 + .14, 0, 0), 48), rod(.86, (.28, 0, 0), (2, 0, 0), 48)] + [rod(.17, (-1, math.cos(a) * .62, math.sin(a) * .62), (2, math.cos(a) * .62, math.sin(a) * .62), 24) for a in [2 * math.pi * k / 6 for k in range(6)]]); done(join(w), "handwheel", [m["wheel"]], s.wheel)
        s.bar = empty("bar", (-3.8, 0, 0), s.root); done(rod(.13, (0, 0, 2.55), (0, 0, 5.6), 32), "needlebar", [m["metal"]], s.bar); done(join([rod(.24, (0, 0, 2.42), (0, 0, 2.86), 40, .04), rod(.10, (.2, 0, 2.62), (.48, 0, 2.62), 24, .03)]), "clamp", [m["clamp"]], s.bar); nd = needle(True, 1.9, .06); done(nd, "needle", [m["metal"]], s.bar).location = (0, 0, .75)
        done(join([rod(.10, (-3.8, .34, 1.35), (-3.8, .34, 4.2), 24), block((-4.12, -.42, 1.13), (-3.90, .30, 1.24)), block((-3.70, -.42, 1.13), (-3.48, .30, 1.24)), block((-4.12, .30, 1.13), (-3.48, .55, 1.40))]), "foot", [m["metal"]], s.root)
        s.lever = empty("lever", (-3.8, -.93, 5.6), s.root); done(join([rod(.07, (0, -.02, 0), (0, -.34, 0), 20, .02), rod(.11, (0, -.34, 0), (0, -.44, 0), 20, .02)]), "lever", [m["metal"]], s.lever)
        s.spool = empty("spool", (1.2, 0, 6.95), s.root); done(join([rod(.62, (0, 0, .02), (0, 0, .16), 48, .04), rod(.62, (0, 0, 1.30), (0, 0, 1.44), 48, .04), rod(.12, (0, 0, 1.4), (0, 0, 1.75), 24, .04)]), "spoolends", [m["body"]], s.spool); wd = Thread(m["red"], .052, 700 if low else 1500, 7, 0, s.spool); wd.put([(math.cos(a) * .5, math.sin(a) * .5, z) for a, z in ((2 * math.pi * k / 24, .20 + 1.06 * k / 300) for k in range(301))], None, False)
        s.thread = Thread(m["red"], .036, 260, 8, 2.6, s.root); s.seam = None
        if not low:
            s.cloth = done(bevel(block((-6.6, -3.2, 1.04), (-1.4, 3.4, 1.13)), .035, 2), "cloth", [m["cloth"]], s.root); s.st = pills([(-3.8, -3.0 + i * .24, 1.145) for i in range(80)], [(0, 1, 0)] * 80, .034, .17, "seam", m["red"], s.root)
    def pose(s, a, feed=None):
        """a = how many stitches so far (one turn of the wheel each)"""
        u = 2 * math.pi * a; dz = .62 * math.cos(u); s.wheel.rotation_euler = (u, 0, 0); s.bar.location.z = dz; lz = 5.55 + .42 * math.cos(u + .9); s.lever.location.z = lz; tz = .75 + dz + EYE
        s.thread.put([(1.65, -.10, 7.6), (1.3, -.55, 7.45), (-.5, -.55, 7.12), (-2.9, -.7, 6.98), (-3.35, -1.02, 6.5), (-3.55, -1.06, 4.9), (-3.68, -1.10, 4.45), (-3.78, -1.14, 4.9), (-3.8, -1.36, lz), (-3.86, -1.10, 4.8), (-3.95, -.72, 3.75), (-3.88, -.32, 2.75 + dz), (-3.8, -.12, tz + .8), (-3.8, -.10, tz + .05), (-3.8, .0, tz - .02), (-3.8, .12, min(tz, 1.25)), (-3.8, .24, 1.17)])
        if hasattr(s, "st"): f = (feed if feed is not None else a) * .24; s.st.location.y = f % .24 + (0 if f > .24 else 0); s.st.location.x = 0
    def show(s, on): [setattr(o, "hide_render", not on) for o in s.root.children_recursive]

class Whole:
    """the machine at work"""
    def __init__(s): s.root = empty("whole"); s.a = Machine(parent=s.root)
    def show(s, on): s.a.show(on)

class Pair:
    """a needle for the hand beside a needle for the machine"""
    def __init__(s):
        s.root = empty("pair"); m = s.m = dict(steel=plain(C["steel"], .22, metal=.75), red=plain(C["red"], .55), ring=plain(C["yellow"], .4), ring2=plain(C["yellow"], .4)); s.a = empty("hand", (-1.25, 0, 0), s.root); s.b = empty("machine", (1.05, 0, 0), s.root); done(needle(False, 6.2, .115), "handneedle", [m["steel"]], s.a); done(needle(True, 10.5, .15), "machineneedle", [m["steel"]], s.b)
        s.t1 = Thread(m["red"], .055, 400, 12, 2.6, s.a); s.t2 = Thread(m["red"], .055, 500, 12, 2.6, s.b); torus = lambda r: tube([(math.cos(a) * r, 0, math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 40)], .045, 12, 2, cap=False)
        s.r1, s.r2 = torus(.52), torus(.52)
        for o, p, mt, z in ((s.r1, s.a, m["ring"], 6.2 - .62), (s.r2, s.b, m["ring2"], EYE)): o.data.materials.clear(); o.data.materials.append(mt); link(o, p); o.location = (0, -.32, z)
    def show(s, on): [setattr(o, "hide_render", not on) for o in s.root.children_recursive]

class Sleeve:
    """an arm in a white sleeve; the stitches wait on it, white, until somebody speaks of them"""
    G = 22
    def __init__(s):
        s.root = empty("sleeveset"); m = s.m = dict(skin=plain(C["skin"], .5), cloth=plain("#f7f4ec", .9), cuff=plain("#fbf8f2", .85), inn=plain("#d9dee6", .9), button=plain(C["white"], .3)); from puppet import hand
        s.arm = empty("arm", (0, 0, 0), s.root); h = hand("open", m["skin"], "h", 1, 3.3, s.arm); h.data.materials.clear(); h.data.materials.append(m["skin"]); h.rotation_euler = (math.radians(180), 0, 0); h.location = (0, 0, 3.0); tube([(0, 0, 3.3), (0, 0, 2.2), (0, .02, .8), (.03, .05, -1.6), (0, 0, -8)], [.44, .58, .66, .74, .86], 32, 10, m["skin"], "arm_", s.arm)
        def cone(prof, wob=0., seed=0):
            n = 120; V = [((1 + wob * math.sin(3 * a + z * 1.7 + seed) * math.sin(z * 2.3 + a)) * r * math.cos(a), (1 + wob * math.sin(3 * a + z * 1.7 + seed) * math.sin(z * 2.3 + a)) * r * .92 * math.sin(a), z) for r, z in prof for a in [2 * math.pi * k / n for k in range(n)]]; return solid(V, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)])
        z1, z0 = 1.35, -.65; s.R = R = 1.18; done(cone([(R - .07, z1 - 1.6), (R - .07, z1 - .03), (R - .045, z1), (R + .02, z1 + .012), (R + .055, z1 - .02), (R + .06, z1 - .08), (R + .07, z0 + .08), (R + .06, z0 + .02), (R, z0), (R - .06, z0 + .02)]), "cuff", [m["cuff"]], s.root)
        done(cone([(R - .02, z0 + .10), (R + .03, z0 - .02), (R + .16, z0 - .22), (R + .26, z0 - .6)] + [(R + .26 + .035 * i, z0 - .6 - .35 * i) for i in range(1, 30)], .018, 1), "sleeve", [m["cloth"]], s.root)
        at = lambda a, z, r: (r * math.cos(a), r * .92 * math.sin(a), z); tg = lambda a: (-math.sin(a), .92 * math.cos(a), 0); s.groups = [plain("#f7f4ec", .6) for _ in range(s.G)]; A = [-math.pi / 2 + x for x in np.arange(-math.pi, math.pi, .158)]; s.P = []
        for z, dr in ((z1 - .20, .064), (z0 + .20, .074)):
            for g in range(s.G):
                q = [a for a in A if int((a + math.pi / 2 + math.pi) / (2 * math.pi) * s.G) == g]
                if q: pills([at(a, z, R + dr) for a in q], [tg(a) for a in q], .030, .125, "stitch", s.groups[g], s.root)
        s.long = plain("#f7f4ec", .6); pills([at(-math.pi / 2 + .62, z0 - .75 - .17 * i, R + .30 + .017 * i) for i in range(52)], [(0, -.09, -1)] * 52, .030, .125, "longseam", s.long, s.root)
        b = empty("button", at(-math.pi / 2 - .55, .35, R + .10), s.root); b.rotation_euler = (math.radians(90), 0, -.55 + math.radians(0)); bt = rod(.26, (0, 0, 0), (0, 0, .07), 48, .025); cut(bt, [rod(.035, (x * .075, y * .075, -1), (x * .075, y * .075, 1), 16) for x in (-1, 1) for y in (-1, 1)]); done(bt, "button_", [m["button"]], b); s.bt = plain("#f7f4ec", .6); pills([(-.075, 0, .078), (.075, 0, .078)], [(0, 1, 0)] * 2, .026, .19, "buttonthread", s.bt, b)
    def show(s, on): [setattr(o, "hide_render", not on) for o in s.root.children_recursive]
    def lit(s, f, base="#f7f4ec"):
        """f(group 0..1) = how red the stitches there are"""
        for g, m in enumerate(s.groups): paint(m, base, C["red"], clamp(f(g / (s.G - 1))))
        paint(s.long, base, C["red"], clamp(f(1.05))); paint(s.bt, base, C["red"], clamp(f(.40)))

class Person:
    """a figure from an architect's model: no face, one gesture"""
    def __init__(s, kind="man", col=C["white"], parent=None, h=1.0, skin="#f3e3d3", hair=None, low=False):
        s.root = empty("person", (0, 0, 0), parent); s.up = empty("personup", (0, 0, 0), s.root); s.root.scale = (h,) * 3; s.mat = m = plain(C["white"], .6); s.col = col; s.skin = plain(skin, .6); hm = plain(hair if hair and hair != "hat" else "#d3dbe4", .7)
        prof = dict(man=[(.50, .02), (.53, .06), (.52, .5), (.50, 1.3), (.56, 2.2), (.60, 2.75), (.52, 3.10), (.26, 3.28), (.18, 3.36)], woman=[(1.02, .02), (1.05, .07), (.98, .4), (.72, 1.2), (.46, 1.85), (.50, 2.35), (.52, 2.62), (.42, 2.92), (.20, 3.08), (.16, 3.16)], girl=[(.86, .02), (.88, .07), (.80, .35), (.58, .95), (.42, 1.45), (.45, 1.85), (.42, 2.10), (.20, 2.28), (.15, 2.34)])[kind]
        s.kind = kind; done(turnedbar([(p.x, p.z) for p in catmull([Vector((r, 0, z)) for r, z in prof], 4)], 28 if low else 48), "body", [m], s.up); top = prof[-1][1]; s.head = empty("head", (0, 0, top + .42), s.up); ball(.46, (0, 0, 0), (.95, .98, 1.08), sub=3 if low else 5, mat=s.skin, name="head_", parent=s.head)
        if kind == "man": done(join([rod(.44, (0, 0, .30), (0, 0, .92), 40, .05), rod(.70, (0, 0, .25), (0, 0, .33), 48, .03)]), "hat", [s.hat] if hasattr(s, "hat") else [m], s.head) if hair == "hat" else ball(.49, (0, .05, .10), (.98, .98, 1.0), sub=3 if low else 5, mat=hm, name="hair", parent=s.head)
        else: ball(.485, (0, .07, .07), (1.0, .98, 1.04), sub=3 if low else 5, mat=hm, name="hair", parent=s.head); ball(.22, (0, .30, .46) if kind == "woman" else (0, .52, .05), sub=3, mat=hm, name="bun", parent=s.head)
        s.sh = top - (.55 if kind != "girl" else .42); s.w = dict(man=.60, woman=.50, girl=.42)[kind]; s.arms = {}
        for q, k in ((-1, "l"), (1, "r")): s.arms[k] = [None, None]
        s.low = low; s.hands(dict(l=(-.75, -.12, s.sh - 1.25), r=(.75, -.12, s.sh - 1.25)))
    def hands(s, to):
        """puts the hands where they are wanted (in the figure's own space)"""
        for q, k in ((-1, "l"), (1, "r")):
            if k not in to: continue
            a = Vector((q * (s.w - .06), 0, s.sh)); b = Vector(to[k]); mid = (a + b) / 2 + Vector((q * .22, .10, -.10)); 
            if s.arms[k][0] is None: s.arms[k] = [Thread(s.mat, .135, 24, 12, 0, s.up), ball(.15, sub=3, mat=s.skin, name="fist", parent=s.up)]
            s.arms[k][0].put([a, mid, b]); s.arms[k][1].location = b
    def colour(s, k): paint(s.mat, C["white"], s.col, k)
    def walk(s, u, x, y, turn): """small steps, as if a hand moved the figure"""; s.root.location = (x, y, 0); s.root.rotation_euler = (0, 0, math.radians(turn)); s.up.location = (0, 0, abs(math.sin(u * math.pi)) * .16); s.up.rotation_euler = (0, math.radians(5 * math.sin(u * math.pi * 1.0)), 0)
    def show(s, on): [setattr(o, "hide_render", not on) for o in s.root.children_recursive]

def rowhouse(w, h, floors, mat, dark, parent, x, y, seed=0):
    e = empty("house", (x, y, 0), parent); done(bevel(block((0, 0, -9), (w, 3.0, h)), .06, 2), "house", [mat], e); done(bevel(block((-.08, -.16, h - .28), (w + .08, .1, h + .04)), .05, 2), "cornice", [mat], e); n = 3; q = []
    for f in range(floors):
        for k in range(n):
            cx = w * (k + .5) / n; z = .85 + f * (h - 1.0) / floors
            if f == 0 and k == seed % 3: q.append(block((cx - .34, -.03, .05), (cx + .34, .02, 1.75))); continue
            q.append(block((cx - .27, -.03, z), (cx + .27, .02, z + 1.0)))
    done(join(q), "windows", [dark], e); done(join([block((w * (seed % 3 + .5) / n - .5, -.3 * (3 - j), -9), (w * (seed % 3 + .5) / n + .5, 0, .05 - .0 + .16 * j - .16)) for j in range(3)]), "stoop", [mat], e); return e

class Town:
    """New York as a white model; the inventor at his bench, his daughter, and all who sew by hand"""
    def __init__(s):
        s.root = empty("town"); m = s.m = dict(w=plain(C["white"], .6), g=plain("#e3e9f0", .6), d=plain("#b9c8d8", .5), wood=plain("#e9e4d8", .6), red=plain(C["red"], .55), cloth=plain("#fbf8f1", .85), gold=plain(C["yellow"], .3, metal=.35), sheet=plain("#f7f4ec", .85)); s.street = empty("street", (0, 0, 0), s.root); s.houses = []
        x = -13.0
        for i, (w, h, f) in enumerate(((3.6, 7.2, 3), (3.2, 8.4, 4), (3.8, 7.6, 3), (3.4, 9.0, 4), (3.6, 7.8, 3), (3.2, 8.6, 4), (3.8, 7.4, 3))): s.houses.append((rowhouse(w, h, f, m["w"] if i % 2 else m["g"], m["d"], s.street, x, 5.6, i), h)); x += w + .05
        s.bench = empty("bench", (0, 0, 0), s.root); done(bevel(block((-2.0, -.95, 1.62), (2.0, .95, 1.82)), .05, 2), "top", [m["wood"]], s.bench); [done(rod(.11, (sx * 1.7, sy * .7, 0), (sx * 1.7, sy * .7, 1.64), 20), "leg", [m["wood"]], s.bench) for sx in (-1, 1) for sy in (-1, 1)]; s.mach = Machine(parent=s.bench, low=True); s.mach.root.scale = (.27,) * 3; s.mach.root.location = (.1, 0, 1.82)
        s.hunt = Person("man", C["yellow"], s.root, 1.0, hair="#8b7a6b"); s.girl = Person("girl", C["green"], s.root, 1.0, hair="#a9825f"); s.sheet = None
    def show(s, on): [setattr(o, "hide_render", not on) for o in s.root.children_recursive]

class Women:
    """those who sew by hand, row after row"""
    def __init__(s):
        s.root = empty("women"); m = s.m = dict(red=plain(C["red"], .55), cloth=plain("#fbf8f1", .85), st=plain(C["steel"], .3, metal=.6)); s.P = []
        for r in range(7):
            for c in range(5 + r % 2):
                x = (c - (4 + r % 2) / 2) * 2.75; y = r * 3.0; p = Person("woman", C["white"], s.root, 1.0, hair=("#b98a63", "#8b7a6b", "#c9b8a2", "#6f5a4c", "#d3c2ae")[(r * 3 + c) % 5], low=r > 3); p.root.location = (x, y, 0); cl = done(bevel(block((-.62, -.42, -.05), (.62, .42, .05)), .04, 2), "work", [m["cloth"]], p.up); cl.location = (-.18, -.86, 1.72); cl.rotation_euler = (math.radians(24), 0, .15); st = pills([(-.40 + i * .15, -.02, .058) for i in range(5)], [(1, 0, 0)] * 5, .022, .10, "worked", m["red"], cl); th = Thread(m["red"], .024, 60, 8, 0, p.up); s.P.append((p, th, r * 7 + c * 3)); p.hands(dict(l=(-.62, -.78, 1.62)))
    def show(s, on): [setattr(o, "hide_render", not on) for o in s.root.children_recursive]
    def pose(s, t):
        for p, th, k in s.P:
            u = (t * .55 + k * .173) % 1; up = soft(seg(u, .10, .55)) * (1 - soft(seg(u, .68, .98))); h = Vector((.22 + .62 * up, -1.02 - .10 * up, 1.90 + 1.05 * up)); p.hands(dict(r=tuple(h))); a = Vector((.22, -.92, 1.80)); th.put([a, (a + h) / 2 + Vector((.05, -.03, -.10 * (1 - up))), h + Vector((-.05, -.10, .02))]); p.head.rotation_euler = (math.radians(20 - 6 * up), 0, math.radians(6 * up))

class Rich:
    """the man who got the patent, and his money"""
    def __init__(s):
        s.root = empty("rich"); s.man = Person("man", C["blue"], s.root, 1.0, hair="hat"); s.gold = plain(C["yellow"], .28, metal=.4); s.coins = []; rnd = __import__("random").Random(4)
        base = join([rod(1.0, (0, 0, 0), (0, 0, .16), 48, .035), rod(.78, (0, 0, .15), (0, 0, .185), 48, .012)]); done(base, "coin", [s.gold], s.root); base.location = (0, 0, -60)
        for k in range(46):
            o = link(base.copy(), s.root); col = 0 if k < 16 else 1 + (k - 16) % 4; lv = k if k < 16 else (k - 16) // 4; x, y = ((0, 0), (-2.2, .5), (2.15, .3), (-1.3, 2.1), (1.4, 2.0))[col]; s.coins.append((o, x + rnd.uniform(-.06, .06), y + rnd.uniform(-.06, .06), lv * .178, k)); o.rotation_euler = (0, 0, rnd.uniform(0, 3))
        s.mach = Machine(parent=s.root, low=True); s.mach.root.scale = (.30,) * 3; s.copies = []
        for r in range(4):
            for c in range(5):
                e = empty("copy", ((c - 2) * 3.6 + (r % 2) * 1.8 - .9, 5.2 + r * 3.4, 0), s.root); s.copies.append((e, r * 5 + c)); 
                for o in [s.mach.root] + list(s.mach.root.children_recursive):
                    if o.type != "MESH": continue
                    d = link(o.copy(), e); bpy.context.view_layer.update(); d.matrix_parent_inverse = Matrix.Identity(4); d.matrix_basis = Matrix.Scale(.30, 4) @ (s.mach.root.matrix_world.inverted() @ o.matrix_world)
    def show(s, on): [setattr(o, "hide_render", not on) for o in s.root.children_recursive]

class Film:
    def __init__(s, w, spp, only=None):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; s.sets = {}; s.only = only
        for n, f in SETS_.items():
            if only is None or n in only: s.sets[n] = f()
        back = plain(PLAN, 1.0, spec=0, emit=.42); paint(back, "#000000", PLAN, .72); s.floor = obj("sweep", *s.sweep(), back)
        sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = spp; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; sc.render.resolution_x = w; sc.render.resolution_y = int(round(w * 16 / 9)); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.render.use_persistent_data = True
        wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*mix("#ffffff", PLAN, .35), 1); bg.inputs[1].default_value = .62
        def area(size, e, col): l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = e; l.color = rgb(col); return link(bpy.data.objects.new("a", l))
        s.keyl, s.fill = area(7, 1280, "#fff6e8"), area(9, 420, "#e8f2ff"); cam = bpy.data.cameras.new("c"); s.cam = link(bpy.data.objects.new("c", cam)); cam.lens = 85; cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 36; cam.clip_end = 600; sc.camera = s.cam
    @staticmethod
    def sweep():   # a floor that bends up into a wall, without an edge
        P = [(-60, 0)] + [(-60 + 66 * i / 6, 0) for i in range(1, 7)] + [(6 + 9 * math.sin(a), 9 * (1 - math.cos(a))) for a in np.linspace(.05, math.pi / 2, 24)] + [(15, 60)]; n = len(P); return [(x, y, z) for x in (-90, 90) for y, z in P], [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)]
    def light(s, at, k=1.0, side=-1):
        """the two lamps follow the place we look at; k = how large the scene is"""
        at = Vector(at)
        for l, off, e in ((s.keyl, (7 * side, -9, 11), 1280), (s.fill, (-9 * side, -11, 4), 420)): l.location = at + Vector(off) * k; l.rotation_euler = (-Vector(off)).to_track_quat("-Z", "Y").to_euler(); l.data.energy = e * k * k; l.data.size = (7 if e > 1000 else 9) * k
    def look(s, az, el, at, wide, shift=-.06):
        """az = degrees to the left of straight ahead, el = degrees up, wide = how many units fit in the width"""
        a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e))); at = Vector(at); s.cam.location = at - d * wide * s.cam.data.lens / 36; s.cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); s.cam.data.shift_y = shift
    def total(s): return round(S["total"] * FPS)
    def pose(s, n): story(s, n / FPS)
    def shoot(s, n, path):
        """one picture. When the machine runs very fast, it is a mean of several moments, as in a real camera"""
        t = n / FPS; v = (turns(t + 1 / FPS) - turns(t)) if CUTS[6] <= t < CUTS[7] else 0; k = 1 if v < .036 else min(16, max(8, math.ceil(v * 110))); s.sc.render.filepath = path; spp = s.sc.cycles.samples
        if k == 1: s.pose(n); bpy.ops.render.render(write_still=True); return
        from PIL import Image; s.sc.cycles.samples = max(2, round(spp * .2)); T = 0
        for j in range(k): s.pose(min(n + j / k * .8, CUTS[7] * FPS - .01)); bpy.ops.render.render(write_still=True); T = T + np.asarray(Image.open(path).convert("RGB"), np.float32) ** 2.2
        Image.fromarray(np.clip((T / k) ** (1 / 2.2), 0, 255).astype(np.uint8)).save(path, quality=96); s.sc.cycles.samples = spp
SETS_ = dict(stitch=Stitch, whole=Whole, pair=Pair, sleeve=Sleeve, town=Town, women=Women, rich=Rich)

# ------------------------------------------------------------------ the story, second by second
CUTS = [0, 5.17, 9.60, 17.02, 18.70, 21.92, 45.50, 49.02, 53.26, 55.62, 58.40, 60.02, 63.20, 99]          # the picture changes here; in between the camera travels
def cam(F, t, K, k=None, shift=-.06):
    """K = [(second, az, el, (x, y, z), wide), ...]"""
    az, el, x, y, z, wide = keys(t, [(q[0], (q[1], q[2], *q[3], q[4])) for q in K], smooth); F.look(az, el, (x, y, z), wide, shift); F.light((x, y, z), (k or max(4.5, wide)) / 6.0)
def only(F, name):
    for n, x in F.sets.items(): x.show(n == name)
    return F.sets[name]

def dressed(F, t):
    s = only(F, "sleeve"); F.floor.location = (0, 4, -14); up = ramp(t, .10, 1.55, lambda x: back(soft(x), .5)); s.arm.location = (0, 0, -5.6 * (1 - up)); s.arm.scale = (.82 + .18 * up,) * 2 + (1,); s.arm.rotation_euler = (0, 0, math.radians(26 * (1 - soft(seg(t, .5, 2.0))) + 5 * math.sin(t * 1.3))); s.lit(lambda g: ramp(t, W(0, "thousands") - .45 + abs(g - .5) * 2.4, .40, soft))
    cam(F, t, [(0, -5, 9, (0, 0, 1.75), 6.2), (1.9, 0, 10, (0, 0, 1.75), 5.9), (4.5, 17, 15, (.12, -1.1, 1.10), 1.75), (5.2, 19, 15, (.20, -1.1, 1.10), 1.65)], 5)
def tied(F, t):
    s = only(F, "whole"); F.floor.location = (0, 3, 0); a = W(1, "never") - .25; b = a + 1.3; v0, v1 = 2.2, .75; u = t - 5.17; n = v0 * min(t, a) if t < a else v0 * a + (v0 * (t - a) - (v0 - v1) * (t - a) ** 2 / (2 * (b - a)) if t < b else (v0 + v1) / 2 * (b - a) + v1 * (t - b)); s.a.pose(n - v0 * 5.17); paint(s.a.m["clamp"], C["steel"], C["yellow"], ramp(t, W(1, "needle") - .45, .35))
    cam(F, t, [(5.17, 30, 17, (-.5, 0, 3.7), 13.2), (6.7, 27, 15, (-.6, 0, 3.6), 12.4), (8.3, 36, 7, (-3.8, -.1, 2.55), 4.3), (9.6, 38, 7, (-3.8, -.1, 2.55), 4.1)])
def stitch(F, t):
    """the long journey under the table: one single stitch, very slowly"""
    s = only(F, "stitch"); F.floor.location = (0, 3, -3.02); w = W; m = s.m
    paint(m["hook"], C["white"], C["yellow"], ramp(t, w(6, "hook") - .10, .4)); b = ramp(t, w(6, "second") - .10, .45); paint(m["coil"], C["white"], C["blue"], b); paint(m["blue"], C["white"], C["blue"], b); [setattr(x.location, "x", 0) or setattr(x.location, "y", 0) or setattr(x.location, "z", 0) for p in s.cl for x in p]; [setattr(x, "rotation_euler", (0, 0, 0)) for p in s.cl for x in p]; s.case.location = (0, 0, 0); s.case.rotation_euler = (0, 0, 0)
    fr = 1.0 if t >= 18.7 else ramp(t, 17.18, .95, lambda x: x * x * (1.6 - .6 * x)) if t >= 17.02 else 0.; s.front.location = (-.8 * fr, -6.5 * fr, -9.0 * fr * fr); s.front.rotation_euler = (math.radians(-34 * fr), 0, 0); [setattr(o, "hide_render", fr > .97) for o in s.front.children_recursive]
    if t < 17.02:      # what everybody would expect: the thread comes out again, and nothing holds
        tip = 3.9 - 3.4 * ramp(t, w(2, "goes") - .35, 1.05) + 3.4 * ramp(t, w(2, "comes") + .05, 1.25); down = t < w(2, "comes") + .7; s.stand(tip, -70); pull = seg(t, w(2, "thread") - .15, w(2, "with") + .05); n = 9 - 7.0 * soft(pull)
        if pull <= 0:
            R, B = s.threads(tip); s.set(R, B)
        else:          # the seam opens, stitch after stitch
            R, B = s.seam(0, 9); m = 7 * n - 2.001; k = int(m); f = m - k; R = R[:k + 1] + [tuple(u + (v - u) * f for u, v in zip(R[k], R[k + 1]))]; e = tip + EYE; last = R[-1]; y = YN - .03; far = clamp(pull * 6); lift = [(last[0] * .72, y - .06 * far, TOP + .05 + .10 * far), (last[0] * .34, y - .12, TOP + .10 + .16 * far), (-.10 - .04 * far, YN - .22, (e + TOP) / 2 - .05)]
            s.set(R + lift + [(0, YN - .21, e - .02), (0, YN, e), (0, YN + .13, e + .04), (0, YN + .15, e + .22), (0, YN + .13, e + .8), (.10, YN + .15, e + 1.5), (.34, YN, e + 3.0), (.62, YN, e + 5.5), (.9, YN, e + 9)], B)
        g = ramp(t, w(2, "come") + .05, 1.15, soft)
        for i, d in ((1, 1), (0, -1)):
            for x in s.cl[i]: x.location = (-1.1 * g * d, -.9 * g * (d > 0), .16 * g * (d > 0)); x.rotation_euler = (0, 0, math.radians(7 * g * d))
        cam(F, t, [(9.6, 30, 19, (0, -.2, 3.35), 5.4), (11.3, 27, 17, (0, -.2, 3.25), 4.9), (17.02, 22, 19, (-.25, -.2, 3.25), 5.2)]); return
    if t < 18.7:
        s.stand(3.9, -70); s.set(*s.threads(3.9)); cam(F, t, [(17.02, 26, 17, (0, -.2, 3.1), 5.2), (18.35, 20, 5, (0, -.3, .85), 6.4), (18.7, 19, 5, (0, -.3, .8), 6.3)]); return
    # the needle goes down with the thread, rises a little, the thread stays behind and makes a loop
    tip = 3.9 - 3.4 * ramp(t, w(4, "goes") - .45, 1.35) + .34 * ramp(t, w(5, "needle") + .15, .85) + 3.06 * ramp(t, w(6, "loop") + .1, 2.4); bul = .30 * ramp(t, w(5, "needle") + .25, .9) + .28 * ramp(t, w(5, "goes") - .1, .9) + .42 * ramp(t, w(5, "makes") - .10, .75, lambda x: back(soft(x), .9))
    hk = keys(t, [(28.3, -92.), (29.45, -30.), (30.35, 4.), (31.35, 29.)], soft) if t < 31.35 else keys(t, [(31.35, 29.), (32.75, 104.), (33.10, 110.), (35.55, 214.), (39.40, 216.), (40.9, 244.), (41.9, 262.)], soft); psi = hk - 27 if t < 39.4 else keys(t, [(39.4, 189.), (40.95, 222.), (41.62, 226.), (42.35, 348.)], soft); held = 1 - ramp(t, 39.4, .9, soft); go = seg(t, 45.18, 45.50) ** 2; tip -= .325 * go; s.stand(tip, hk + 108.8 * go)
    fl = ramp(t, w(7, "isn't") - .15, .6) * (1 - ramp(t, w(7, "get") + .4, .9)); s.case.location = (0, -.05 * fl, .07 * fl * math.sin((t - 37.5) * 3.1)); s.case.rotation_euler = (math.radians(5 * fl * math.sin((t - 37.5) * 3.7)), math.radians(5 * fl * math.sin((t - 37.5) * 2.3)), math.radians(7 * fl * math.sin((t - 37.5) * 2.9)))
    if t < 30.95: R, B = s.threads(tip, bul)
    elif t < 31.75: X, Y = s.threads(tip, 1.), s.threads(tip, psi=max(0, psi)); k = soft(seg(t, 30.95, 31.75)); R, B = between(X[0], Y[0], k), Y[1]
    elif t < 42.35: R, B = s.threads(tip, psi=psi, held=held)
    elif t < 42.60: X, Y = s.threads(tip, psi=348, held=0), s.threads(tip, q=0); k = soft(seg(t, 42.35, 42.60)); R, B = between(X[0], Y[0], k), between(X[1], Y[1], k, eye=False)
    else: R, B = s.threads(tip, q=ramp(t, 42.60, .75, soft), feed=soft(seg(.60, .56, .73)) * go)
    s.set(R, B)
    cam(F, t, [(21.92, 36, 13, (0, -.3, 2.75), 4.9), (24.3, 40, 12, (0, -.3, 1.95), 4.1), (26.2, 46, 11, (.05, -.4, 1.95), 2.75), (30.4, 48, 11, (.05, -.4, 1.90), 2.7), (32.8, 40, 13, (.12, -.4, 1.05), 4.9), (35.3, 21, 11, (0, -.4, .75), 5.7), (36.2, 20, 11, (0, -.4, .75), 5.7), (38.0, 63, 9, (0, -.25, .65), 5.2), (41.4, 67, 9, (0, -.25, .7), 5.0), (43.3, 12, 7, (-.55, -.2, 2.83), 2.55), (45.5, 9, 6, (-.62, -.2, 2.83), 2.3)])
def pair(F, t):
    s = only(F, "pair"); F.floor.location = (0, 5, -3.2); dn = 1 - ramp(t, 18.7, .8, lambda x: 1 - (1 - x) ** 3); s.a.location = (-1.25, 0, 3.0 * dn); s.b.location = (1.05, 0, 9.0 * dn * .4); f1, f2 = ramp(t, W(4, "eye") - .35, .4, back), ramp(t, W(4, "wrong") - .12, .4, back)
    for r, f in ((s.r1, f1), (s.r2, f2)): r.scale = (max(.001, f),) * 3; r.hide_render = f < .01
    e = 6.2 - .62; sw = .05 * math.sin(t * 2.1); s.t1.put([(-.62 + sw, -.35, e - 3.6), (-.50 + sw, -.35, e - 1.9), (-.22, -.30, e - .5), (0, -.12, e - .02), (0, .05, e + .03), (.16, .22, e - .35), (.36 + sw, .25, e - 1.6), (.44 + sw, .25, e - 2.9)]); s.t2.put([(.30, .3, 14), (.20, .22, 9.5), (.03, .165, 6.6), (0, .14, 5.6), (0, .13, 3), (0, .13, EYE + .3), (0, .10, EYE + .05), (0, -.10, EYE - .03), (-.10, -.26, EYE + .10), (-.34, -.34, EYE + .45), (-.70 + sw, -.35, EYE + .62), (-1.25 + sw, -.3, EYE + .30), (-1.9, -.2, EYE + .42), (-3.2, -.1, EYE + .9)])
    cam(F, t, [(18.7, 10, 5, (-.05, 0, 3.15), 6.0), (20.45, 8, 5, (-.05, 0, 3.05), 5.8), (21.55, 14, 6, (.95, 0, .95), 2.9), (21.92, 15, 6, (.95, 0, .92), 2.75)])
def turns(t):
    """stitches made in the factory so far: it starts slowly and gets very fast"""
    T0, v0, v1, d = 45.50, 1.1, 90., 1.80; u = clamp(t - T0, 0, d); g = math.log(v1 / v0) / d; return v0 / g * (math.exp(g * u) - 1) + v1 * max(0, t - T0 - d)
def factory(F, t):
    s = only(F, "stitch"); F.floor.location = (0, 3, -3.02); [setattr(o, "hide_render", True) for o in s.front.children_recursive]; [setattr(x, "location", (0, 0, 0)) or setattr(x, "rotation_euler", (0, 0, 0)) for p in s.cl for x in p]; s.case.location = (0, 0, 0); s.case.rotation_euler = (0, 0, 0); m = s.m; paint(m["hook"], C["yellow"]); paint(m["coil"], C["blue"]); paint(m["blue"], C["blue"]); s.cycle(.60 + turns(t)); cam(F, t, [(45.5, 9, 6, (-.62, -.2, 2.83), 2.3), (46.7, 20, 10, (0, -.3, 1.55), 6.2), (49.02, 22, 10, (0, -.3, 1.45), 6.5)])
def town(F, t):
    s = only(F, "town"); F.floor.location = (0, 5, 0); w = W; h, g = s.hunt, s.girl; s.mach.pose(max(0, t - 49.0) * 1.1 if t < 58.4 else 10.3); h.colour(ramp(t, w(9, "Walter") + .1, .4)); g.colour(ramp(t, w(9, "daughter") - .35, .4))
    for i, (e, H) in enumerate(s.houses): e.location.z = -(H + .4) * (1 - ramp(t, w(9, "in") - .25 + .13 * abs(i - 3) + .05 * (i % 2), .85, lambda x: back(soft(x), .7)))
    paint(s.mach.m["red"], C["red"], "#dfe4ea", ramp(t, 59.2, .8)); a = max(0, t - 49.0); c = (.62 * math.cos(a * 6.9), .62 * math.sin(a * 6.9))
    if t < 58.4:
        turn_ = 30 * ramp(t, w(9, "daughter") + .2, .6); h.walk(0, -1.78, 1.25, 16); h.head.rotation_euler = (math.radians(16 * (1 - turn_ / 30)), 0, math.radians(turn_ * 1.6)); h.hands(dict(l=(-.62, -1.05, 1.98), r=(.86 + c[0] * .10, -1.12 + c[1] * .10, 2.02 + .06 * c[1]) if t < 54.3 else (.78, -1.05, 2.0)))
        u = seg(t, 53.2, 54.75); g.root.hide_render = False; x = 6.4 - 3.55 * soft(u); g.walk(u * 6, x, -.1, -90 + 62 * soft(seg(t, 54.3, 54.9)) - 38 * 0); ask = ramp(t, w(9, "asked") - .25, .5); g.head.rotation_euler = (math.radians(-16 * ask), 0, math.radians(-24 * ask)); g.hands(dict(l=(-.50 - .1 * ask, -.35 - .45 * ask, 1.0 + .75 * ask), r=(.62, -.12, .85)))
        if t < 53.26: cam(F, t, [(49.02, 16, 11, (.1, 0, 2.55), 6.4), (50.4, 13, 11, (.1, 0, 2.6), 6.6), (52.2, 8, 10, (.1, 1, 3.9), 11.0), (53.26, 7, 10, (.1, 1, 3.9), 11.2)])
        else: cam(F, t, [(53.26, 4, 12, (.95, 0, 2.05), 7.4), (55.62, 0, 12, (1.05, 0, 2.05), 6.9)])
    else:
        u = seg(t, 58.4, 60.4); h.walk(u * 7, -1.78 - 5.2 * soft(min(1, u * .95 + .02)), 1.25 - .4 * u, -86); h.head.rotation_euler = (math.radians(14), 0, 0); h.hands(dict(l=(-.75, -.12, 1.55), r=(.75, -.12, 1.55))); g.walk(0, 2.85, -.1, -52); g.head.rotation_euler = (math.radians(-4), 0, math.radians(-14 * ramp(t, 58.8, .8))); g.hands(dict(l=(-.60, -.12, .85), r=(.62, -.12, .85))); cam(F, t, [(58.4, 0, 12, (.2, 0, 2.05), 7.6), (60.02, 3, 11, (.4, 0, 2.2), 6.4)])
def women(F, t):
    s = only(F, "women"); F.floor.location = (0, 16, 0); s.pose(t); cam(F, t, [(55.62, 20, 11, (0, -.2, 2.15), 4.0), (56.35, 18, 12, (0, 0, 2.15), 4.4), (58.1, 8, 25, (0, 6.2, 1.2), 15.0), (58.4, 8, 25, (0, 6.2, 1.2), 15.2)])
def rich(F, t):
    s = only(F, "rich"); F.floor.location = (0, 14, 0); w = W; s.man.colour(1); H = 16 * .178; top = H * ramp(t, w(10, "got") - .28, 1.05, soft)
    for o, x, y, z, k in s.coins:
        if k < 16: o.location = (x, y, z + top - H if z + top - H > -.17 else -60); continue
        a = w(10, "got") - .24 + .040 * k; f = seg(t, a, a + .34); o.location = (x, y, z + 7.5 * (1 - f) ** 2 if f > 0 else -60)
    hop = abs(math.sin(clamp((t - 60.05) / .30, 0, 3) * math.pi)) * .20 * (t < 60.95); s.man.root.location = (0, 0, top + hop); s.man.root.rotation_euler = (0, 0, math.radians(10 * math.sin(t * 1.2))); up = ramp(t, w(10, "patented") - .1, .4, back) * (1 - ramp(t, w(10, "got") - .2, .4)); s.man.hands(dict(l=(-.75, -.12 - .25 * up, 1.55 + .2 * up), r=(.75 + .10 * up, -.12 - .5 * up, 1.55 + 1.9 * up)))
    s.mach.root.location = (-2.75, -.5, 0) if t < 61.7 else (-3.9 , -.5, 0); s.mach.root.location.x = -2.6 - .9 * ramp(t, 61.4, .5); s.mach.pose((t - 60) * 2)
    for e, k in s.copies: f = ramp(t, w(10, "patented") + .05 + .045 * k, .42, lambda x: back(soft(x), 1.3)); e.scale = (max(.001, f),) * 3; [setattr(o, "hide_render", f < .01) for o in e.children]
    cam(F, t, [(60.02, 10, 11, (-.6, 0, 2.0), 6.6), (61.0, 9, 13, (-.3, 1, 2.3), 9.2), (62.7, 6, 12, (0, 1, 3.3), 10.6), (63.2, 6, 12, (0, 1, 3.35), 10.8)])
def sleeve(F, t):
    s = only(F, "sleeve"); F.floor.location = (0, 4, -14); w = W; r = ramp(t, 63.25, 1.3, lambda x: 1 - (1 - x) ** 3); s.root.location = (0, 0, -6.5 * (1 - r)); s.arm.location = (0, 0, 0); s.root.rotation_euler = (0, 0, math.radians(48 * (1 - ramp(t, 63.3, 2.2)))); s.arm.rotation_euler = (0, 0, 0); a, b = w(11, "stitch") - .35, w(11, "gave") + .3
    s.lit(lambda g: ramp(t, a + (b - a) * clamp((g - .28) / .40), .30, soft)); cam(F, t, [(63.2, 4, 9, (0, 0, 1.55), 6.4), (64.6, 2, 10, (0, 0, 1.45), 6.0), (66.0, -22, 14, (-.42, -.95, 1.12), 2.1), (68.7, 14, 14, (.14, -1.08, 1.12), 1.25), (70.3, 17, 14, (.20, -1.08, 1.13), .82), (73.24, 17, 14, (.20, -1.08, 1.13), .74)], 5)
PLAY = [dressed, tied, stitch, stitch, pair, stitch, factory, town, town, women, town, rich, sleeve]
def story(F, t):
    q = max(i for i in range(len(PLAY)) if CUTS[i] <= t + 1e-6); PLAY[q](F, t); return q

def film(mode, *a):
    from PIL import Image
    if mode == "sheet":
        out, w, spp, *ts = a; F = Film(int(w), int(spp)); print("built", flush=True); I = []
        for i, t in enumerate(ts): t0 = time.time(); p = f"/tmp/stitch_{os.getpid()}_{i}.jpg"; F.shoot(round(float(t) * FPS), p); I.append(Image.open(p).convert("RGB")); print(t, round(time.time() - t0, 1), "s", flush=True)
        n = min(8, len(I)); W_, H_ = I[0].size; X = Image.new("RGB", (W_ * n, H_ * -(-len(I) // n))); [X.paste(x, (W_ * (i % n), H_ * (i // n))) for i, x in enumerate(I)]; X.save(out, quality=90)
    else:
        part, out, w, spp = a; i, n = map(int, part.split("/")); os.makedirs(out, exist_ok=True); F = Film(int(w), int(spp)); t0 = time.time()
        for k in range(F.total())[i::n]: F.shoot(k, f"{out}/f_{k:05d}.jpg"); print(k, round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": film(*sys.argv[1:])
