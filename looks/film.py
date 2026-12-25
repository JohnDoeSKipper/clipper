"""Turns drawn and moving shots into a finished film whose pictures draw themselves.
python looks/film.py <look> <channel> <voice prefix> <clips dir> <out.mp4>            the whole film, with sound
python looks/film.py <look> <channel> <voice prefix> <clips dir> <folder> 1.5 7.2 ...  single moments, to look at
clips dir holds clip_<look>_<n>.mp4, or pic_<look>_<n>.png where a shot has not been filmed yet. Settings: looks/films.json."""
import hashlib, json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hand, medium
from medium import W, H, step
from smooth import Smooth
FPS, SR = 30, 48000
cv2.setNumThreads(1)   # before anything is drawn: the workers are copies of this process, and a copied thread pool hangs
look, ch, vp, clips, out, *moments = sys.argv[1:]
K = json.load(open(f"{HERE}/films.json"))[look]; S = json.load(open(vp + ".json")); total = S["total"]; L = S["lines"]
SHOTS = json.load(open(f"{HERE}/{K.get('shots', 'shots2.json')}")); SHOTS = SHOTS.get(look) or SHOTS[ch]; NAME = json.load(open(f"{HERE}/stories.json"))[ch]["name"]
FONTS = {"cinzel": ("pilots/fonts/Cinzel-var.ttf", 650), "fell": ("pilots/fonts/IMFeENrm28P.ttf", None), "barlow": ("pilots/fonts/Barlow-SemiBold.ttf", None), "barlowc": ("pilots/fonts/BarlowCondensed-SemiBold.ttf", None), "cormorant": ("assets/fonts/Cormorant-600.ttf", None), "playfair": ("assets/fonts/Playfair-700.ttf", None)}
def font(name, sz):
    f, wght = FONTS[name]; F = ImageFont.truetype(f"{HERE}/../{f}", sz)
    if wght: F.set_variation_by_axes([wght])
    return F

# when each shot begins: a hair before its sentence; "word" starts a shot on a word of the line, "part" halves a line
cut = []
for i, s in enumerate(SHOTS):
    l = L[s["line"]]; a = 0 if i == 0 else l["start"] - .22
    if s.get("word"): a = next(w[1] for w in l["words"] if s["word"].lower() in w[0].lower()) - .2
    elif s.get("part"): w = l["words"]; k = next((j for j in range(len(w) // 3, len(w)) if w[j - 1][0][-1] in ".,?!" and w[j][1] - l["start"] > (l["end"] - l["start"]) * .42), len(w) // 2); a = w[k][1] - .16
    cut.append(a)
endcard = L[-1]["end"] + .5; ends = cut[1:] + [total]

HUES = np.interp(np.arange(256), *K["hues"]).astype(np.uint8) if "hues" in K else None   # how much of each hue (0-179) a look keeps, for looks drawn in only a few colours
TINT = np.uint8([[[round(v * q / 255) for q in K["tint"][::-1]] for v in range(256)]]) if "tint" in K else None   # the colour of the paper it is printed on
def few(f):   # every other colour turns to grey, white turns to paper
    if HUES is not None: w = cv2.merge([cv2.LUT(cv2.cvtColor(f, cv2.COLOR_BGR2HSV)[..., 0], HUES)] * 3); f = cv2.add(cv2.multiply(f, w, scale=1 / 255), cv2.multiply(cv2.merge([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)] * 3), 255 - w, scale=1 / 255))
    return f if TINT is None else cv2.LUT(f, TINT)
HAND = K.get("hand", {})   # shots moved by hand.py instead of by a film model
def source(i):   # the clip of a shot, or the best drawing of it
    b = json.load(open(f"{HERE}/newstyles.json"))[look].get("use", {}).get(str(i), i); return [p for p in ([] if str(i) in HAND else [f"{clips}/clip_{look}_{i}.mp4"]) + [f"{clips}/pic_{look}_{b}.png", f"{clips}/pic_{look}_{i}.png"] if os.path.exists(p)][:1]
def big(p):   # a drawing at full phone width, enlarged once
    q = f"{os.environ.get('FILM_CACHE', tempfile.gettempdir())}/big_{os.path.getsize(p)}_{os.path.basename(p)}"
    if not os.path.exists(q): from upscale import up; os.makedirs(os.path.dirname(q), exist_ok=True); cv2.imwrite(f"{q}.{os.getpid()}.png", up(cv2.imread(p))); os.replace(f"{q}.{os.getpid()}.png", q)
    return cv2.imread(q)
def load(i): return [few(f) for f in frames(i)]
def frames(i):   # the shot's frames, all held to the colours of the first
    p, = source(i); f = []
    if p.endswith(".mp4"):
        c = cv2.VideoCapture(p)
        while True:
            ok, x = c.read()
            if not ok: break
            f.append(x)
        f = f[:K.get("keep", {}).get(str(i), len(f))]
        ref = cv2.cvtColor(f[0], cv2.COLOR_BGR2LAB); rm, rs = (q.ravel() for q in cv2.meanStdDev(ref))
        for k in range(1, len(f)):
            q = cv2.cvtColor(f[k], cv2.COLOR_BGR2LAB); m, d = (z.ravel() for z in cv2.meanStdDev(q)); g = np.clip(rs / np.maximum(d, 1), .6, 1.15) * .85 + .15; o = (rm - m) * .85 + m
            f[k] = cv2.cvtColor(cv2.merge([cv2.LUT(q[..., c], np.clip((np.arange(256) - m[c]) * g[c] + o[c], 0, 255).astype(np.uint8)) for c in range(3)]), cv2.COLOR_LAB2BGR)
        if i in K.get("bounce", []): f = f + f[-2:0:-1]   # a short good stretch runs there and back, to fill a long shot
        return f[::-1] if i in K.get("reverse", []) else f   # a clip that ends weaker than it begins can run backwards
    return [big(p)]
class Shot:
    def __init__(s, i): s.i = i; s.f = load(i); s.m = Smooth(s.f); s.D = max(.5, ends[i] - cut[i]); s.focus = K.get("focus", {}).get(str(i)) or SHOTS[i].get("focus", (.5, .36)); s.rate = min(22, max(7.5, (len(s.f) - 1) / (s.D + .35))); s.d = hand.Drawing(s.f[0]) if str(i) in HAND else None; s.at = lambda w: next(q[1] for q in L[SHOTS[i]["line"]]["words"] if q[0].lower().startswith(w))
    def raw(s, t):   # sharp, full size, the camera easing slowly
        u = t - cut[s.i]; x = min(len(s.f) - 1.001, max(0, u) * s.rate) if len(s.f) > 1 else 0; im = getattr(hand, HAND[str(s.i)])(s.d, t, s.at) if s.d else s.m.at(x) if len(s.f) > 1 else s.f[0]
        h, w = im.shape[:2]; p = np.clip(u / (s.D + .8), 0, 1); p = p * p * (3 - 2 * p) * .5 + p * .5; a, b = K.get("zoom", (1.02, 1.10)); z = a + (b - a) * (p if s.i % 2 == 0 else 1 - p); z *= max(W / w, H / h); fx, fy = s.focus; cx = w * (.5 + (fx - .5) * .35 * (z / max(W / w, H / h) - 1) * 4); cy = h * (.5 + (fy - .5) * .35 * (z / max(W / w, H / h) - 1) * 4)
        cx = np.clip(cx, W / 2 / z, w - W / 2 / z); cy = np.clip(cy, H / 2 / z, h - H / 2 / z); M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]]); o = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        k = K.get("sharp", .55); return cv2.addWeighted(o, 1 + k, cv2.GaussianBlur(o, (0, 0), 1.7), -k, 0)

def phrases():   # three or four words at a time, lit as they are spoken
    o = []
    for l in L:
        part = []
        for w in l["words"]:
            part.append(w)
            if w[0].strip('"”')[-1:] in ".,?!:" or w is l["words"][-1]: n = -(-len(part) // 4); q = [round(k * len(part) / n) for k in range(n + 1)]; o += [part[x:y] for x, y in zip(q, q[1:])]; part = []
    return [dict(a=c[0][1] - .05, b=(o[k + 1][0][1] - .05 if k + 1 < len(o) and o[k + 1][0][1] - c[-1][2] < .5 else c[-1][2] + .3), w=c) for k, c in enumerate(o)]
CH = phrases(); FN, FS = K["font"], K.get("size", 80)
def nice(x):
    x = x.replace("...", "…").replace("'", "’"); x = "“" + x[1:] if x[0] == '"' else x; return x.replace('"', "”")
HALO = tuple(K.get('halo', (0, 0, 0)))[::-1]; INK = tuple(K.get('ink', (255, 255, 255)))   # light paper takes dark ink on a pale glow, dark pictures take white on shadow
def plate(lines, y0, h, shade=1., halo=None):   # text drawn once: a soft shadow and the letters
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); sh = Image.new("L", (W, h), 0); d, s = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for x, y, tx, F, col in lines: s.text((x, y + 3), tx, font=F, fill=255, anchor="ls", stroke_width=3); d.text((x, y), tx, font=F, fill=col, anchor="ls")
    a = np.clip(np.asarray(sh.filter(ImageFilter.GaussianBlur(20)), np.float32) * 1.7 + np.asarray(sh.filter(ImageFilter.GaussianBlur(5)), np.float32), 0, 225) / 255 * shade; f = np.asarray(im, np.float32); return y0, a[..., None], f[..., :3][..., ::-1], f[..., 3:] / 255, np.float32(HALO if halo is None else halo)
def lay(f, pl, k=1.):
    y, a, c, m, g = pl; h = a.shape[0]; b = f[y:y + h].astype(np.float32); f[y:y + h] = np.clip((b * (1 - a * k) + g * a * k) * (1 - m * k) + c * m * k, 0, 255).astype(np.uint8)
def row(tx, F, y, col, gap=0):   # one centred line, letter-spaced if asked
    if gap: w = sum(F.getlength(q) + gap for q in tx) - gap; x = (W - w) / 2; o = []; [(o.append((x + sum(F.getlength(q) + gap for q in tx[:k]), y, q, F, col))) for k, q in enumerate(tx)]; return o
    return [((W - F.getlength(tx)) / 2, y, tx, F, col)]
seen = {}
def caption(t):
    c = next((c for c in CH if c["a"] <= t < c["b"]), None)
    if not c or t > endcard: return None
    lit = sum(w[1] - .05 <= t for w in c["w"]); key = (c["a"], lit)
    if key not in seen:
        tx = [nice(w[0]) for w in c["w"]]; sz = FS; F = font(FN, sz); sp = F.getlength(" ")
        while sum(F.getlength(x) for x in tx) + sp * (len(tx) - 1) > 930: sz -= 2; F = font(FN, sz); sp = F.getlength(" ")
        x = (W - sum(F.getlength(q) for q in tx) - sp * (len(tx) - 1)) / 2; o = []
        for k, q in enumerate(tx): o.append((x, 130, q, F, (*INK, 255 if k < lit else 135))); x += F.getlength(q) + sp
        seen.clear(); seen[key] = plate(o, 1385, 260)
    return seen[key]
ACC = tuple(K.get("accent", (246, 220, 152)))
MARK = plate(row(NAME.upper(), font(FN, 28), 60, (*ACC, 225), 8), 150, 90, .8)
HOOK = None
if K.get("hook"):
    a, b = K["hook"]; sz = 150; F = font(FN, sz)
    while F.getlength(b) + 4 * len(b) > K.get("hook_w", 960): sz -= 2; F = font(FN, sz)
    HOOK = plate(row(a, font(FN, 70), 90, (*INK, 255), 6) + row(b, F, 110 + sz * .82, (*ACC, 255), 4), K.get("hook_y", 262), int(200 + sz * .9))
DONE = plate(row("decoded.", font("cormorant", 104), 130, (255, 255, 255, 255)), 1640, 200, 1., (0, 0, 0))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = 1 - K.get("vig", .34) * np.clip(((xx / W - .5) * 1.55) ** 2 + ((yy / H - .46) * 1.35) ** 2, 0, 1) - (0 if 'halo' in K else .16) * np.clip((yy - 1230) / 500, 0, 1); VIG = cv2.merge([VIG.astype(np.float32)] * 3); TOP = cv2.merge([(1 - (.0 if 'halo' in K else .55) * np.clip(1 - yy / 620, 0, 1)).astype(np.float32)] * 3)

FRAME = None
if K.get("frame"):   # a drawn border that stays put while the scenes change inside it, with the channel's name on its plate
    q = cv2.imread(f"{HERE}/frame_{K['frame']}.jpg"); al = cv2.imread(f"{HERE}/frame_{K['frame']}_mask.png", 0); im = Image.fromarray(q[..., ::-1]); d = ImageDraw.Draw(im); y, a, b = K["plate"]; one, two = NAME.upper().split(); NC = tuple(K.get("plate_ink", ACC))
    for tx, sz, yy_, gap in ((one, a, y, 2), (two, b, y + int(a * .92), 9)) if b else ((NAME.upper(), a, y, 9),): [d.text((x, yy_), c, font=F, fill=col, anchor="ls") for x, yy_, c, F, col in row(tx, font(FN, sz), yy_, NC, gap)]
    q = np.asarray(im)[..., ::-1].copy(); h3 = cv2.cvtColor(q, cv2.COLOR_BGR2HSV); FRAME = q, cv2.merge([al] * 3), 255 - cv2.convertScaleAbs(cv2.merge([cv2.GaussianBlur(al, (0, 0), 15)] * 3), alpha=K.get('frame_shadow', .42)), (cv2.GaussianBlur(cv2.inRange(h3, (12, 90, 140), (30, 255, 255)), (0, 0), 1) / 255.).astype(np.float32), np.mgrid[0:H, 0:W].astype(np.float32).sum(0) / 1500
def border(f, t):   # its soft shadow falls on the picture, and light slides over its gold
    q, al, sh, gold, lane = FRAME; k = gold * np.exp(-(((lane - t * .34) % 1.5 - .75) / .07) ** 2); q = cv2.add(q, cv2.merge([cv2.convertScaleAbs(k, alpha=v) for v in (70, 110, 120)])); f = cv2.multiply(f, sh, scale=1 / 255); return cv2.add(cv2.multiply(f, 255 - al, scale=1 / 255), cv2.multiply(q, al, scale=1 / 255))

class Film:
    def __init__(s): s.med = getattr(medium, K["medium"])(**K.get("args", {})); s.sh = {}; s.cur = None; s.wall = None
    def shot(s, i):
        if i not in s.sh:
            for k in [k for k in s.sh if k < i - 1 or k > i]: del s.sh[k]
            s.sh[i] = Shot(i)
        return s.sh[i]
    def pic(s, i, t): return s.shot(i).raw(t)
    def frame(s, t):
        i = max(k for k in range(len(cut)) if cut[k] <= t); u = (t - cut[i]) / min(s.med.time, .55 * (ends[i] - cut[i]))   # a short shot appears faster, so that it can be seen
        eng = K["medium"] == "Engraving"
        if i != s.cur:
            s.old = s.look = None
            if eng and i and u < 1: s.med.shot(i - 1, s.shot(i - 1).focus, s.pic(i - 1, cut[i])); s.prev = s.med.touch(s.pic(i - 1, cut[i]), t)
            s.med.shot(i, s.shot(i).focus, s.pic(i, cut[i])) if eng else s.med.shot(i, s.shot(i).focus); s.cur = i
        f = s.med.touch(s.pic(i, t), t)
        if u < 1 and (i or K.get("open")): f = s.med.enter((s.prev if eng else s.med.touch(s.pic(i - 1, t), t)) if i else np.full_like(f, K.get("blank", 12)), f, u if i else .3 + .7 * u)
        f = cv2.multiply(f, VIG, dtype=cv2.CV_8U)
        k = 0
        if HOOK: h = K.get("hook_until", L[1]["start"]); k = 1 - float(step(np.float32(t), h - .3, h))
        if k > 0: f = cv2.multiply(f, TOP * k + (1 - k), dtype=cv2.CV_8U)   # a little shade behind the hook, on the picture only
        if FRAME: f = border(f, t)
        e = step(np.float32(t), endcard, endcard + .9)
        if e > 0: f = s.hang(f, float(e))
        if k > 0: lay(f, HOOK, k)
        c = caption(t)
        if not FRAME: lay(f, MARK)
        if c: lay(f, c)
        if e > 0: lay(f, DONE, float(e))
        if t > total - .4: f = cv2.convertScaleAbs(f, alpha=max(0., (total - t) / .4))
        return f
    def hang(s, f, e):   # the last picture steps back and becomes a picture on the wall
        if s.wall is None: s.wall = medium.paper(77, K.get("wall", (16, 20, 28)), 2, 2)
        z = 1 - .26 * e; w, h = int(W * z), int(H * z); y = int((H - h) * .36); x = (W - w) // 2; o = s.wall.copy(); r = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA); b = int(16 * e); a = tuple(K.get('gold', ACC))[::-1]
        if b > 1: cv2.rectangle(o, (x - b - 6, y - b - 6), (x + w + b + 6, y + h + b + 6), tuple(int(q * .35) for q in a), -1); cv2.rectangle(o, (x - b, y - b), (x + w + b, y + h + b), tuple(int(q * .9) for q in a), max(2, b // 3), cv2.LINE_AA)
        o[y:y + h, x:x + w] = r; return o

def stretch(a):   # one worker films one shot
    n0, n1, path = a; cv2.setNumThreads(1); F = globals().setdefault("CAMERA", None) or Film(); globals()["CAMERA"] = F; r = np.random.default_rng(n0); g = [r.normal(0, 1.7, (H, W, 1)).astype(np.float32) for _ in range(3)]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "20M", "-bufsize", "40M", "-threads", "2", "-pix_fmt", "yuv420p", path + ".part.mp4"], stdin=subprocess.PIPE)
    for n in range(n0, n1): ff.stdin.write(np.clip(F.frame(n / FPS) + g[n % 3], 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); assert not ff.wait(), path; os.replace(path + ".part.mp4", path); return path
def mark(i):   # changes when anything seen in this shot has changed: its clip, the one before it, the words, the settings or this code
    seen = [i, *([i - 1] if i else [])]; own = {k: v for k, v in K.items() if k not in ("keep", "focus", "sounds", "music", "title")}
    o = [json.dumps([own, [[K.get(k, {}).get(str(q)) for k in ("keep", "focus")] for q in seen], S, [SHOTS[q] for q in seen], cut, i])] + [open(f"{HERE}/{f}.py").read() for f in ("film", "medium", "smooth") + (("hand",) if {str(q) for q in seen} & {*HAND} else ())]
    for q in seen: o += [f"{p} {os.path.getsize(p)} {os.path.getmtime(p)}" for p in source(q)]
    return hashlib.sha1("".join(o).encode()).hexdigest()[:16]
if __name__ == "__main__":
    if moments:
        os.makedirs(out, exist_ok=True); cv2.setNumThreads(4); F = Film()
        for m in sorted(map(float, moments)): cv2.imwrite(f"{out}/{look}_{m:05.2f}.jpg", F.frame(m), [1, 92])
        sys.exit()
    N = int(total * FPS); k = int(os.environ.get("WORKERS", os.cpu_count())); d = tempfile.mkdtemp(); keep = os.environ.get("FILM_CACHE", d); os.makedirs(keep, exist_ok=True)   # FILM_CACHE: shots already filmed are used again
    edges = [0] + [int(np.ceil(c * FPS)) for c in cut[1:]] + [N]; P = [f"{keep}/{look}_{i:02d}_{mark(i)}.mp4" for i in range(len(cut))]; todo = sorted([(a, b, p) for a, b, p in zip(edges, edges[1:], P) if not os.path.exists(p)], key=lambda q: q[0] - q[1])
    with ProcessPoolExecutor(k) as ex: list(ex.map(stretch, todo))
    open(d + "/l.txt", "w").write("".join(f"file '{p}'\n" for p in P)); silent = d + "/silent.mp4"; subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-c", "copy", silent])
    subprocess.check_call([sys.executable, f"{HERE}/mix.py", look, ch, vp, json.dumps(cut), silent, out]); print(out, total, "s")
