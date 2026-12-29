"""Puts the three films of round seven together (SET=seven).
Clay (diogenes, dionysus): stop-motion, 12 poses a second in a film of 24 pictures a second. A shot is a finished clip (looks/in/clip_<picture>.mp4) or a puppet in a few poses (looks/poses.py). The camera stands still.
daedalus: the machine filmed by clay/stitch2.py (f_00000.jpg ... 30 a second) and statues through which the camera glides (looks/glide.py).
python pilots/film_seven.py <channel> frames <outdir> [shots]        every picture of the film without words (outdir/f_00000.jpg ...)
python pilots/film_seven.py <channel> join <outdir> <silent.mp4>     captions, the channel's name, the last card. Then: SET=seven pilots/mix4.py
python pilots/film_seven.py <channel> look <outdir> <out.jpg> <seconds ...>      python pilots/film_seven.py <channel> cuts
How the puppets move: looks/moves.py. What is different in this film: pilots/seven_cut.json: {"r01": {"pic": "r01_2", "plan": "-:6 off:30", "again": {"5:": "side:4 -:30"}, "zoom": 1.1, "at": [.5, .4]}}"""
import importlib.util, json, math, os, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); os.environ["SET"] = "seven"; sys.path[:0] = [HERE, f"{ROOT}/looks"]; W, H = 1080, 1920; cv2.setNumThreads(1); IN = f"{ROOT}/looks/in"
import bright, plaster
CUT = json.load(open(f"{HERE}/seven_cut.json")) if os.path.exists(f"{HERE}/seven_cut.json") else {}
FILMS = dict(diogenes=(bright.RING_FILM, bright.AGAIN), dionysus=(bright.BEETHOVEN_FILM, bright.AGAIN_B), daedalus=(plaster.SHOTS, []))
fps = lambda ch: 30 if ch == "daedalus" else 24
LOOK = dict(clay=dict(fps=24, font="Caprasimo", size=88, fill="#ffd34d", y=1490, line=1.08, ring=13, tight=.90, shade=("#1c0d06", .90, 13, 6), brand=("#fff8ea", .80, 122, 31)),
            stone=dict(fps=30, font="Barlow-SemiBold", size=80, fill="#f6eddc", y=1500, line=1.12, shade=("#04060a", .90, 16, 5), brand=("#f6eddc", .55, 122, 30)))
LAST = dict(diogenes="A new thought experiment every day", dionysus="A true story from history every day", daedalus="The hidden genius of ordinary things, every day")

def words(ch): return json.load(open(f"{HERE}/work/{ch}_seven.json"))
def start(L, a):
    """the second at which a shot starts: "3:turns#2" = the second time that line 3 says turns"""
    i, w = a.split(":"); l = L[int(i)]
    if not w: return l["words"][0][1]
    w, n = (w.split("#") + ["1"])[:2]; c = [x for x in l["words"] if x[0].strip(".,!?:;\"'“”").lower() == w.lower()]; assert len(c) >= int(n), (a, [x[0] for x in l["words"]]); return c[int(n) - 1][1]
AT = {}      # where a closer view looks to: the place in the script -> (x, y), 0 to 1
def cuts(ch):
    """[(shot, second in it, closer, from, to, place in the script)]; the last one only for a shot that comes back"""
    d = words(ch); shots, again = FILMS[ch]; T = [(max(0., start(d["lines"], s[1]) - .06), s[0], 0., 1., "") for s in shots]
    for a, x in again: i, _, r = x[1:].partition("@"); r, _, z = r.partition("+"); z, _, at = z.partition("^"); AT.update({a: [float(v) for v in at.split(",")]} if at else {}); T.append((max(0., start(d["lines"], a) - .06), i, float(r), float(z or 1), a))
    T.sort(); T[0] = (0., *T[0][1:]) if ch != "daedalus" else T[0]; return [(i, u, z, a, b, k) for (a, i, u, z, k), b in zip(T, [t[0] for t in T[1:]] + [d["total"]])]
def pic(i): return CUT.get(i, {}).get("pic", f"{i}_1")
def poses(i): import moves; return {**{**moves.RING, **moves.BEETHOVEN}.get(i, ({}, ""))[0], **CUT.get(i, {}).get("poses", {})}

def kept(path, sources, make):
    """a picture that is made once and then read from the disk, as long as nothing it was made from has changed"""
    os.makedirs("/tmp/big", exist_ok=True); p = f"/tmp/big/{path}.png"
    if os.path.exists(p) and all(os.path.getmtime(p) > os.path.getmtime(q) for q in sources if os.path.exists(q)):
        x = cv2.imread(p)
        if x is not None: return x
    x = make(); tmp = f"{p}.{os.getpid()}.png"; cv2.imwrite(tmp, x, [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(tmp, p); return x
class Puppet:
    """a picture and its poses, in full size"""
    def __init__(s, base, shot="", z=1.):      # z = how much closer: the picture is enlarged from the drawing for this size, so a closer view is as sharp as a wide one
        from upscale import up; s.up = up; s.n = base; s.shot = shot; s.small = cv2.imread(f"{IN}/pic_{base}.jpg"); assert s.small is not None, base; s.w, s.h = round(W * z / 2) * 2, round(H * z / 2) * 2; s.size = "" if s.w == W else f"@{s.w}"; s.k = s.w / s.small.shape[1]; s.P = {"-": kept(base + s.size, [f"{IN}/pic_{base}.jpg"], lambda: s.fit(up(s.small, s.w)))}
    def fit(s, x): o = (x.shape[0] - s.h) // 2; return x[o:o + s.h] if o >= 0 else cv2.copyMakeBorder(x, -o, s.h - x.shape[0] + o, 0, 0, cv2.BORDER_REPLICATE)
    def view(s, n, at):
        a, _, b = n.rpartition("+"); e = poses(s.shot).get(b[len(s.n) + 1:]) if b.startswith(s.n + "_") else None; import tricks
        if isinstance(e, dict) and e.get("do") in tricks.FRONT: return tricks.FRONT[e["do"]](s.view(a or "-", at), **{k: v for k, v in e.items() if k != "do"})
        x, y = [round(min(max(a * d - v / 2, 0), d - v)) for a, d, v in ((at[0], s.w, W), (at[1], s.h, H))]; return s.pose(n)[y:y + H, x:x + W]      # what the camera sees
    def pose(s, n):
        if n in s.P: return s.P[n]
        a, _, b = n.partition("/")
        if b: from poses import between; s.P[n] = between(s.pose(a), s.pose(b)); return s.P[n]
        a, _, b = n.rpartition("+"); e = poses(s.shot).get(b[len(s.n) + 1:]) if b.startswith(s.n + "_") else None
        if isinstance(e, dict) and "do" not in e: from eyes import make; s.P[n] = make(s.pose(a) if a else s.P["-"], s.n, s.k, (round(s.small.shape[0] * s.k) - s.h) // 2, **e); return s.P[n]      # only the eyes and the head move, whatever the rest does
        if a: q, r = s.pose(a), s.pose(b); d = (r != s.P["-"]).any(2); s.P[n] = np.where(d[..., None], r, q); return s.P[n]      # two drawn poses at the same time, in different parts of the picture
        s.P[n] = kept(f"{s.n}--{n}{s.size}", [f"{IN}/pic_{s.n}.jpg"] + ([f"{ROOT}/looks/tricks.py", f"{ROOT}/looks/moves.py"] if isinstance(e, dict) else [f"{IN}/pic_{n}.jpg", f"{ROOT}/looks/boxes.json", f"{ROOT}/looks/poses.py"]), lambda: s.lay(n)); return s.P[n]
    def lay(s, n):
        from mend import paste; from moves import box; import tricks; h, w = s.small.shape[:2]; e = poses(s.shot).get(n[len(s.n) + 1:]) if n.startswith(s.n + "_") else None; new = None if isinstance(e, dict) else cv2.imread(f"{IN}/pic_{n}.jpg"); assert new is not None or isinstance(e, dict), n; b = CUT.get(s.shot, {}).get("box", {}).get(n) or (box(s.shot, n[len(s.n) + 1:]) if n.startswith(s.n + "_") else None)
        c, m = tricks.make(s.small, **e) if isinstance(e, dict) else paste(s.small, new, b)      # by code or drawn by the model
        if not isinstance(e, dict): from moves import only; m = m * only(s.shot, n[len(s.n) + 1:], m.shape)
        y, x = np.where(m > .004); out = s.P["-"].copy()
        if len(y):      # only the part that moved is enlarged and laid over the first picture
            x0, x1, y0, y1 = max(0, x.min() - 8), min(w, x.max() + 9), max(0, y.min() - 8), min(h, y.max() + 9); X0, X1, Y0, Y1 = [round(v * s.k) for v in (x0, x1, y0, y1)]; o = (round(h * s.k) - s.h) // 2; big = cv2.resize(s.up(c[y0:y1, x0:x1], X1 - X0), (X1 - X0, Y1 - Y0)); a = cv2.resize(m[y0:y1, x0:x1], (X1 - X0, Y1 - Y0))[..., None]; t0, t1 = max(0, Y0 - o), min(s.h, Y1 - o); r = slice(t0 + o - Y0, t1 + o - Y0); out[t0:t1, X0:X1] = np.rint(out[t0:t1, X0:X1] * (1 - a[r]) + big[r] * a[r]).astype(np.uint8)
        return out
def closer(f, z, at):
    if abs(z - 1) < .003: return f
    vw, vh = W / z, H / z; x = min(max(at[0] * W - vw / 2, 0), W - vw); y = min(max(at[1] * H - vh / 2, 0), H - vh); return cv2.warpAffine(f, np.float32([[z, 0, -x * z], [0, z, -y * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def read(path):
    c = cv2.VideoCapture(path); F = []
    while True:
        ok, f = c.read()
        if not ok: return F
        F.append(f)
def shot(job):
    """one shot, from its first to its last picture"""
    ch, i, u, z, a, b, key, out = job; R = fps(ch); n0, n1 = math.ceil(a * R - 1e-6), math.ceil(b * R - 1e-6); o = CUT.get(i, {}); p = pic(i); z *= o.get("zoom", 1.); at = AT.get(key) or o.get("at", [.5, .40]); fresh = lambda p: (os.path.exists(p) and os.remove(p), p)[1]; save = lambda n, f: cv2.imwrite(fresh(f"{out}/f_{n:05d}.jpg"), f, [cv2.IMWRITE_JPEG_QUALITY, 96])      # held poses are links to one file: never write into an old one
    if ch == "daedalus":
        from glide import Still; mv = next(s[4] for s in plaster.SHOTS if s[0] == i); cam, focus = o.get("cam", dict(zip(("in", "back", "side", "up", "focus"), ((-.8, 0, 0, .8, 0, 5), (.8, 0, 6, -.8, 0, 0), (-1.8, 0, 1, 1.8, 0, 2), (0, 1.6, 0, 0, -1.6, 3), (-1.2, 0, 0, 1.2, 0, 2))))[mv]), o.get("focus", (.95, .5) if mv == "focus" else None); S = Still(f"{IN}/pic_{p}.jpg", f"{IN}/dep_{p}.png", cam=cam, focus=focus, **o.get("more", {}))
        for n in range(n0, n1): save(n, closer(S.frame((n - n0) / max(1, n1 - n0 - 1), (n - n0) / R), z, at))
        return i, n1 - n0, "glide"
    clip = f"{IN}/clip_{p}.mp4"
    if os.path.exists(clip) and o.get("clip"):
        F = read(clip); q = (o.get("from", 0.) + u) * 24; have = len(F)
        for n in range(n0, n1): k = min(have - 1, int(q + (n - n0) // 2 * 2)); f = F[k]; f = f if f.shape[1] == W else cv2.resize(f, (W, round(f.shape[0] * W / f.shape[1])), interpolation=cv2.INTER_LANCZOS4); y = (f.shape[0] - H) // 2; save(n, closer(f[y:y + H] if y > 0 else f, z, at))
        return i, n1 - n0, f"clip {have}"
    import moves; plan = (o.get("again", {}).get(key) or moves.AGAIN[key]) if key else o.get("plan") or {**moves.RING, **moves.BEETHOVEN}[i][1]; name = lambda n: "/".join("+".join(x if x == "-" or "_" in x else f"{p}_{x}" for x in y.split("+")) for y in n.split("/")); spec = poses(i); eye = p in __import__("eyes").known(); home = lambda n: all(x == "-" or ((eye if "do" not in e else "empty" not in e or os.path.exists(f"{IN}/pic_{e['empty']}.jpg")) if isinstance(e, dict) else os.path.exists(f"{IN}/pic_{x}.jpg")) for y in n.split("/") for x in y.split("+") for e in [spec.get(x[len(p) + 1:]) if x.startswith(p + "_") else None])
    P = Puppet(p, i, z); L = [n for n, k in ((name(n), int(k)) for n, k in (x.rsplit(":", 1) for x in plan.split())) for _ in range(k) if home(n)] or ["-"]; q = 0
    last = None
    for n in range(n0, n1):      # a pose that is held is the same file again
        k = L[min(len(L) - 1, q + (n - n0) // 2)]
        if k == last: d = f"{out}/f_{n:05d}.jpg"; os.path.exists(d) and os.remove(d); os.link(f"{out}/f_{n - 1:05d}.jpg", d)
        else: save(n, P.view(k, at)); last = k
    return i, n1 - n0, f"{len(set(L))} poses"
def frames(ch, out, *only):
    os.makedirs(out, exist_ok=True); J = [(ch, *c, out) for c in cuts(ch) if (not only or c[0] in only) and os.path.exists(f"{IN}/pic_{pic(c[0])}.jpg")]
    os.environ["UP_THREADS"] = "1"
    with Pool(4) as P:
        for r in P.imap_unordered(shot, sorted(J, key=lambda j: j[4] - j[5])): print(*r, flush=True)
soft = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))
class Film:
    def __init__(s, ch, folder):
        import join4 as J; s.J = J; s.ch = ch; s.R = fps(ch); s.dir = folder; s.look = "stone" if ch == "daedalus" else "clay"; J.LOOKS[s.look] = LOOK[s.look]; s.tx, s.small = J.Text(s.look), J.Text(s.look); s.k = LOOK[s.look]; s.caps, s.total = J.captions(ch); s.end = s.caps[-1][1] + .10; s.last = None
        y = np.clip((np.arange(H, dtype=np.float32) - 1130) / 430, 0, 1); s.dusk = ((1 - (.52 if s.look == "stone" else .10) * y * y * (3 - 2 * y)) * 256).astype(np.uint16)[:, None, None]
    def at(s, n):
        p = f"{s.dir}/f_{n:05d}.jpg"; s.last = p if os.path.exists(p) else s.last; im = cv2.imread(s.last) if s.last else np.zeros((H, W, 3), np.uint8); im = im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); im = (im[:, :, ::-1] * s.dusk >> 8).astype(np.uint8); t = n / s.R; k = s.k; c, a, y, q = k["brand"]; name = [f"{s.ch} decode"]; lay = s.J.lay
        if t < s.end:
            lay(im, s.tx.draw(name, 1, a, q, y, c, False))
            for t0, t1, lines in s.caps:
                if t0 <= t < t1: p = min(1, (t - t0 + 1 / s.R) / .10); e = 1 - (1 - p) ** 3; lay(im, s.tx.draw(lines, .94 + .06 * e, min(1, .4 + .6 * p), y=k["y"]))
        else:      # the last card: it gets darker, the name comes
            y0, y1, dim = CUT.get("card", {}).get(s.ch, [1440, 1550, .3 if s.look == "stone" else .42]); p = soft((t - s.end) / .55); im = (im.astype(np.float32) * (1 - dim * p)).astype(np.uint8); lay(im, s.tx.draw(name, .97 + .03 * p, p, k["size"] * 1.18, y=y0)); q = soft((t - s.end - .25) / .5)
            if q > 0: lay(im, s.small.draw([LAST[s.ch]], 1, .92 * q, 42, y=y1, fill="#fff6e6"))
        return im
def part(job):
    ch, folder, out, a, b = job; F = Film(ch, folder); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(F.R), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-threads", "1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
    for n in range(a, b): ff.stdin.write(F.at(n).tobytes())
    ff.stdin.close(); assert ff.wait() == 0, out; return out
def join(ch, folder, out):
    N = round(words(ch)["total"] * fps(ch)); c = [round(N * i / 8) for i in range(9)]; J = [(ch, folder, f"{out}.{i}.mp4", c[i], c[i + 1]) for i in range(8)]
    with Pool(4) as P: L = P.map(part, J, 1)
    open(f"{out}.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in L)); subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}.txt", "-c", "copy", out]); [os.remove(p) for p in L + [f"{out}.txt"]]; print(out, N, "pictures")
def look(ch, folder, out, *ts):
    F = Film(ch, folder); I = [cv2.resize(F.at(round(float(t) * F.R)), (W // 3, H // 3) if len(ts) > 1 else (W, H), interpolation=cv2.INTER_AREA) for t in ts]; c = min(6, len(I)); I += [np.zeros_like(I[0])] * (-len(I) % c); cv2.imwrite(out, np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)])[:, :, ::-1], [1, 90])
if __name__ == "__main__":
    ch, what, *a = sys.argv[1:]
    if what == "cuts": C = cuts(ch); print("\n".join(f"{c[3]:6.2f} {c[4] - c[3]:5.2f} s  {c[0]}{' again' if c[5] else ''}" for c in C)); print(len(C), "shots", words(ch)["total"], "s")
    else: dict(frames=frames, join=join, look=look)[what](ch, *a)
