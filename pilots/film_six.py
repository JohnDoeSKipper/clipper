"""Puts the films for grown-ups together from their shots: clips that looks/go.py brought to life, still pictures while a clip is missing, and for daedalus the machine filmed by clay/stitch2.py.
python pilots/film_six.py <channel> frames <folder with clip_*.mp4, pic_*.png, f_*.jpg> <outdir> [shot ids]     every picture of the film without words, 30 a second (outdir/f_00000.jpg ...)
python pilots/film_six.py <channel> join   <outdir> <silent.mp4>                                                 captions, the channel's name, the last card. Then: SET=six pilots/mix4.py
python pilots/film_six.py <channel> look   <outdir> <out.jpg> <seconds ...>                                      a few moments side by side
python pilots/film_six.py <channel> cuts                                                                         where the film cuts, in seconds
How a shot is used can be changed in pilots/six_cut.json: {"g01": {"from": 3, "speed": .9, "zoom": [1.0, 1.06], "at": [.5, .42], "still": true, "light": [78, 0.7], "until": 20, "back": true}}   (until: only the first pictures of the clip, back: it runs backwards, swing: [first, last, times] it goes from the first to the last picture and back again, like a conductor's beat, shapes: [y0, y1, k] a crowd becomes dark shapes, prints: see Prints, plain: a clip moved by code, its surface is left alone; when it holds 30 different pictures for every second it is played with speed 1.25 from picture 0)
"card": {"daedalus": [1440, 1550, .3]}: the name and the line of the last card stand somewhere else in this film, and how much of the light goes away behind them (normally where the captions stand, so that the last picture stays visible)"""
import importlib.util, json, math, os, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["SET"] = "six"; sys.path[:0] = [HERE, os.path.join(HERE, "../looks")]; FPS = 30; W, H = 1080, 1920; cv2.setNumThreads(1)
def module(name, path): sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
SIX = module("six_shots", f"{HERE}/../looks/six.py"); CUT = json.load(open(f"{HERE}/six_cut.json")) if os.path.exists(f"{HERE}/six_cut.json") else {}
LOOK = dict(clay=dict(fps=FPS, font="Caprasimo", size=86, fill="#ffd34d", y=1500, line=1.10, shade=("#120804", .85, 16, 6), brand=("#fff3d6", .62, 122, 31)),
            stone=dict(fps=FPS, font="Barlow-SemiBold", size=80, fill="#f6eddc", y=1500, line=1.12, shade=("#04060a", .90, 16, 5), brand=("#f6eddc", .55, 122, 30)))
LAST = dict(diogenes="A new thought experiment every day", dionysus="A true story from history every day", daedalus="The hidden genius of ordinary things, every day")

def plan(ch):
    """[(shot id, file of the picture, from, to)] and the seconds that Blender filmed"""
    C = [(s[0], SIX.file(s), a, b) for s, a, b in SIX.cuts(ch)]; return C, (C[0][2] if ch == "daedalus" else 0.)
def read(path):
    c = cv2.VideoCapture(path); F = []
    while True:
        ok, f = c.read()
        if not ok: return F
        F.append(f)
def soft(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def tone(im, want, least):
    """night pictures that can still be seen on a phone in daylight: the curve that brings the middle of the picture up to the wanted light, black stays black"""
    g = cv2.cvtColor(cv2.resize(im, (216, 384), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; k = next((k for k in np.linspace(1, least, 40) if (g ** k).mean() * 255 >= want), least); y = (np.arange(256) / 255) ** k; return np.clip((y - .10 * (1 - k) * np.sin(2 * np.pi * y)) * 255, 0, 255).astype(np.uint8)
class Prints:
    """somebody nobody can see walks away from us: one foot print after the other. {"prints": {"file": "g19_prints.png", "feet": [[x, y, rx, ry] ...], "first": .10, "step": .32}}   (the file holds light and dark of the prints, 110 = unchanged)"""
    def __init__(s, o, shape):
        h, w = shape[:2]; r = cv2.imread(f"{HERE}/../looks/{o['file']}").astype(np.float32) / 110 - 1; k = w / r.shape[1]; s.t = [o["first"] + i * o["step"] for i in range(len(o["feet"]))]; s.p = []
        for x, y, rx, ry in o["feet"]:
            x0, x1, y0, y1 = [int(q) for q in (max(0, x - rx - 8), min(r.shape[1], x + rx + 8), max(0, y - ry - 8), min(r.shape[0], y + ry + 8))]; m = np.zeros(r.shape[:2], np.float32); cv2.ellipse(m, (x, y), (rx + 4, ry + 4), 0, 0, 360, 1, -1)
            X0, X1, Y0, Y1 = [int(q * k) for q in (x0, x1, y0, y1)]; s.p.append((X0, X1, Y0, Y1, cv2.resize((r * m[:, :, None])[y0:y1, x0:x1], (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_CUBIC)))
    def at(s, f, u):
        f = f.copy()
        for t, (a, b, c, d, q) in zip(s.t, s.p):
            if u >= t: f[c:d, a:b] = np.clip(f[c:d, a:b] * (1 + q * soft((u - t) / .10 + .34)), 0, 255).astype(np.uint8)
        return f
def shapes(f, y0, y1, k):
    """people at the lower edge who look like dolls become dark shapes: from y0 to y1 (parts of the height) light and colour go away, k of the light stays"""
    h = f.shape[0]; g = np.clip((np.arange(h, dtype=np.float32) / h - y0) / (y1 - y0), 0, 1); g = (g * g * (3 - 2 * g))[:, None, None]; d = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)[:, :, None] * np.float32([.80, .95, 1.08]) * k; return (f * (1 - g) + (.88 * d + .12 * k * f) * g).clip(0, 255).astype(np.uint8)
def black(f):
    """how light the darkest places of a picture are"""
    return float(np.percentile(cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32).reshape(120, 4, 90, 3, 3).mean((1, 3)), 3))
def still_dark(F):
    """night stays night. The film model lets the dark turn grey after a while: it is kept as dark as in the first picture. And where a picture is dark and nothing happens it keeps exactly the same light all the time: the film model, and every small film file, lets such places jump by a step of light now and then, and on a phone in a dark room that looks like a flickering lamp"""
    h, w = F[0].shape[:2]; a, b = w // 8, h // 8; g = np.exp(-.5 * (np.arange(-8, 9) / 2.6) ** 2); b0 = black(F[0]); hz = np.convolve(np.pad(np.clip([black(f) - b0 for f in F], 0, 16), 8, mode="edge"), g / g.sum(), "valid"); clear = lambda f, z: (f.astype(np.float32) - z) * (255 / (255 - z))
    S = np.array([cv2.GaussianBlur(clear(cv2.resize(f, (a, b), interpolation=cv2.INTER_AREA), z), (0, 0), 1.6) for f, z in zip(F, hz)]); m = S.max(3); top, move = m.max(0), m.max(0) - m.min(0)
    k = np.clip((34 - top) / 12, 0, 1) * np.clip((13 - move) / 5, 0, 1); k = cv2.GaussianBlur(cv2.erode(k, np.ones((3, 3), np.uint8)), (0, 0), 2)[:, :, None]; big = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR)
    if k.mean() < .02 and hz.max() < .5: return F
    mean = S.mean(0); mean = np.maximum(mean - ((mean - S[0]) * k).sum((0, 1)) / max(k.sum(), 1e-3), 0); grain = np.random.default_rng(1).uniform(-.5, .5, (h, w)).astype(np.float32) * big(k)
    return [np.rint(clear(f, z) + big((mean - q) * k) + grain[:, :, None]).clip(0, 255).astype(np.uint8) for f, q, z in zip(F, S, hz)]
def shot(job):
    """one shot, from its first to its last picture"""
    from smooth import Smooth; from crisp import Crisp, settle
    k, sid, pic, a, b, folder, out = job; o = CUT.get(sid, {}); n0, n1 = math.ceil(a * FPS - 1e-6), math.ceil(b * FPS - 1e-6); clip = f"{folder}/clip_six_{sid}.mp4"; F = settle(read(clip))[:o.get("until")] if os.path.exists(clip) and not o.get("still") else []; d = (n1 - n0) / FPS
    p = f"{folder}/{pic}"; im = cv2.imread(p) if os.path.exists(p) else None
    if F and im is not None and not o.get("plain"): c = Crisp(im, F, amount=o.get("surface", 1.)); F = [c.at(q)[0] for q in range(len(F))]
    if F and o.get("shapes"): F = [shapes(f, *o["shapes"]) for f in F]
    if len(F) > 1: F = still_dark(F)
    if not F:
        im = im if im is not None else np.full((1280, 704, 3), 40, np.uint8); F = [cv2.resize(im, (W, round(W * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_CUBIC)]
    N = len(F); lut = tone(F[0], *o.get("light", (78, .70))); first = F[0]; F = F[::-1] if o.get("back") else F; v = o.get("speed", min(1., (N - 1) / 24 / max(d, .01)) if N > 1 else 0); free = max(0, N - 1 - (n1 - n0 - 1) / FPS * 24 * v); x0 = o.get("from", min(free, 4 + free * .35) if N > 1 else 0); z0, z1 = o.get("zoom", [1.012, 1.012 + min(.075, .026 * d + .012)]); cx, cy = o.get("at", [.5, .42]); S = Smooth(F) if N > 1 else None; sw = o.get("swing"); h, w = F[0].shape[:2]; base = max(W / w, H / h)
    walk = Prints(o["prints"], F[0].shape) if o.get("prints") else None
    for n in range(n0, n1):
        u = (n - n0) / FPS; pos = 0 if not S else x0 + u * 24 * v if not sw else sw[0] + (sw[1] - sw[0]) * (.5 - .5 * math.cos(2 * math.pi * sw[2] * u / d)); f = S.at(pos) if S else F[0]; f = walk.at(f, u) if walk else f; z = base * (z0 + (z1 - z0) * u / max(d, .01)); vw, vh = W / z, H / z; x = min(max(cx * w - vw / 2, 0), w - vw); y = min(max(cy * h - vh / 2, 0), h - vh)
        im = cv2.warpAffine(f, np.float32([[z, 0, -x * z + (z - 1) / 2], [0, z, -y * z + (z - 1) / 2]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); im = cv2.LUT(im, lut); cv2.imwrite(f"{out}/f_{n:05d}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 96])
    return sid, n1 - n0, N, round(v, 2)
def frames(ch, folder, out, *only):
    os.makedirs(out, exist_ok=True); C, first = plan(ch); J = [(k, *c, folder, out) for k, c in enumerate(C) if not only or c[0] in only]
    if first and not only:
        for n in range(math.ceil(first * FPS - 1e-6)):
            p = f"{folder}/f_{n:05d}.jpg"
            if os.path.exists(p) and not os.path.exists(f"{out}/f_{n:05d}.jpg"): os.link(p, f"{out}/f_{n:05d}.jpg")
    with Pool(4) as P:
        for r in P.imap_unordered(shot, sorted(J, key=lambda j: j[3] - j[4])): print(*r, flush=True)
class Film:
    def __init__(s, ch, folder):
        import join4 as J; s.J = J; s.ch = ch; s.dir = folder; s.look = "stone" if ch == "daedalus" else "clay"; J.LOOKS[s.look] = LOOK[s.look]; s.tx = J.Text(s.look); s.k = LOOK[s.look]; s.caps, s.total = J.captions(ch); s.end = s.caps[-1][1] + .10; s.last = None; s.small = J.Text(s.look)
        y = np.arange(H, dtype=np.float32); y = np.clip((y - 1130) / 430, 0, 1); s.dusk = ((1 - (.52 if s.look == "stone" else .36) * y * y * (3 - 2 * y)) * 256).astype(np.uint16)[:, None, None]       # every picture gets darker towards the bottom, so that the words can be read (white cloth, a yellow sweater)
    def at(s, n):
        p = f"{s.dir}/f_{n:05d}.jpg"; s.last = p if os.path.exists(p) else s.last; im = cv2.imread(s.last) if s.last else np.zeros((H, W, 3), np.uint8); im = im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); im = im[:, :, ::-1].copy(); im = (im * s.dusk >> 8).astype(np.uint8); t = n / FPS; k = s.k; c, a, y, q = k["brand"]; name = [f"{s.ch} decode"]; lay = s.J.lay
        if t < s.end:
            lay(im, s.tx.draw(name, 1, a, q, y, c, False))
            for t0, t1, lines in s.caps:
                if t0 <= t < t1: p = min(1, (t - t0 + 1 / FPS) / .10); e = 1 - (1 - p) ** 3; lay(im, s.tx.draw(lines, .94 + .06 * e, min(1, .4 + .6 * p), y=k["y"]))
        else:      # the last card: it gets dark, the name comes
            y0, y1, dim = CUT.get("card", {}).get(s.ch, [1440, 1550, .3 if s.look == "stone" else .5]); p = soft((t - s.end) / .55); im = (im.astype(np.float32) * (1 - dim * p)).astype(np.uint8); lay(im, s.tx.draw(name, .97 + .03 * p, p, k["size"] * 1.18, y=y0)); q = soft((t - s.end - .25) / .5)
            if q > 0: lay(im, s.small.draw([LAST[s.ch]], 1, .85 * q, 42, y=y1, fill="#fff6e6"))
        return im
def join(ch, folder, out):
    F = Film(ch, folder); N = round(F.total * FPS); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
    for n in range(N): ff.stdin.write(F.at(n).tobytes())
    ff.stdin.close(); ff.wait(); print(out, N, "pictures")
def look(ch, folder, out, *ts):
    F = Film(ch, folder); I = [cv2.resize(F.at(round(float(t) * FPS)), (W // 3, H // 3) if len(ts) > 1 else (W, H), interpolation=cv2.INTER_AREA) for t in ts]; c = min(6, len(I)); I += [np.zeros_like(I[0])] * (-len(I) % c); cv2.imwrite(out, np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)])[:, :, ::-1], [1, 90])
if __name__ == "__main__":
    ch, what, *a = sys.argv[1:]
    if what == "cuts": print(",".join(f"{c[2]:.3f}" for c in plan(ch)[0]) + f",{SIX.words(ch)['total']}")
    else: dict(frames=frames, join=join, look=look)[what](ch, *a)
