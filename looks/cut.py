"""Cuts a look pilot together: moving shots, words on screen, voice, music and sounds.
python looks/cut.py <look id> <channel> <voice prefix> <clips dir> <out.mp4>"""
import json, os, subprocess, sys, tempfile
import cv2, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
look, ch, vp, clips, out = sys.argv[1:6]; HERE = os.path.dirname(os.path.abspath(__file__)); W, H, FPS, SR = 1080, 1920, 30, 48000
S = json.load(open(vp + ".json")); total = S["total"]; L = S["lines"]; shots = json.load(open(f"{HERE}/shots.json"))[ch]; name = json.load(open(f"{HERE}/stories.json"))[ch]["name"]
KEEP = json.load(open(f"{HERE}/looks.json"))[look].get("keep", {})   # frames worth keeping, where a clip goes astray near its end
FONT = {"davinci": ("IMFeENrm28P.ttf", 88), "diogenes": ("Cinzel-var.ttf", 66), "dionysus": ("Cinzel-var.ttf", 68), "daedalus": ("Barlow-SemiBold.ttf", 76)}[ch]
def font(sz, f=FONT[0]):
    F = ImageFont.truetype(f"{HERE}/../pilots/fonts/{f}", sz)
    if "Cinzel" in f: F.set_variation_by_axes([650])
    return F
# when each shot begins: a hair before its sentence; a line with two shots is split where the words split
cut = []
for i, s in enumerate(shots):
    n = [q for q in shots if q["line"] == s["line"]]; l = L[s["line"]]; a = 0 if i == 0 else l["start"] - .18
    if s.get("part"): w = l["words"]; k = next((j for j in range(len(w) // 3, len(w)) if w[j - 1][0][-1] in ".," and w[j][1] - l["start"] > (l["end"] - l["start"]) * .42), len(w) // 2); a = w[k][1] - .12
    cut.append(a)
ends = cut[1:] + [total]
def frames(i):
    c = cv2.VideoCapture(f"{clips}/{look}_{i}.mp4"); f = []
    while True:
        ok, x = c.read()
        if not ok: break
        f.append(x)
    f = f[:KEEP.get(str(i), len(f))]
    ref = cv2.cvtColor(f[0], cv2.COLOR_BGR2LAB); rm, rs = (q.ravel() for q in cv2.meanStdDev(ref))   # the model drifts brighter and harsher; pull each frame back to the drawing's colours
    for k in range(1, len(f)):
        q = cv2.cvtColor(f[k], cv2.COLOR_BGR2LAB); m, d = (z.ravel() for z in cv2.meanStdDev(q)); g = np.clip(rs / np.maximum(d, 1), .6, 1.15) * .85 + .15; o = (rm - m) * .85 + m
        f[k] = cv2.cvtColor(cv2.merge([cv2.LUT(q[..., c], np.clip((np.arange(256) - m[c]) * g[c] + o[c], 0, 255).astype(np.uint8)) for c in range(3)]), cv2.COLOR_LAB2BGR)
    return f
def words():   # three or four words at a time, lit as they are spoken
    out = []
    for l in L:
        part = []
        for w in l["words"]:
            part.append(w)
            if w[0][-1] in ".,?!:" or w is l["words"][-1]:   # a phrase is cut into even pieces, so that no word is left alone
                n = -(-len(part) // 4); q = [round(k * len(part) / n) for k in range(n + 1)]; out += [part[x:y] for x, y in zip(q, q[1:])]; part = []
    return [dict(a=c[0][1] - .05, b=(out[k + 1][0][1] - .05 if k + 1 < len(out) and out[k + 1][0][1] - c[-1][2] < .5 else c[-1][2] + .25), w=c) for k, c in enumerate(out)]
CH = words(); cache = {}
def caption(t):
    c = next((c for c in CH if c["a"] <= t < c["b"]), None)
    if not c: return None
    lit = sum(w[1] - .05 <= t for w in c["w"]); key = (id(c), lit)
    if key not in cache:
        tx = [w[0].replace("...", "…").replace("'", "’") for w in c["w"]]; sz = FONT[1]; F = font(sz); sp = F.getlength(" ")
        while sum(F.getlength(x) for x in tx) + sp * (len(tx) - 1) > 940: sz -= 3; F = font(sz); sp = F.getlength(" ")
        im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); sh = Image.new("L", (W, 260), 0); x = (W - sum(F.getlength(q) for q in tx) - sp * (len(tx) - 1)) / 2; d = ImageDraw.Draw(im); s = ImageDraw.Draw(sh)
        for k, q in enumerate(tx): s.text((x, 132), q, font=F, fill=255, anchor="ls", stroke_width=3); d.text((x, 130), q, font=F, fill=(255, 255, 255, 255 if k < lit else 130), anchor="ls"); x += F.getlength(q) + sp
        a = np.clip(np.asarray(sh.filter(ImageFilter.GaussianBlur(16)), np.float32) * 1.5 + np.asarray(sh.filter(ImageFilter.GaussianBlur(4)), np.float32) * .9, 0, 215) / 255; f = np.asarray(im, np.float32); ta = f[..., 3:] / 255
        cache.clear(); cache[key] = (a[..., None], ta)
    return cache[key]
mk = Image.new("L", (W, 90), 0); F = font(30, FONT[0]); g = 7; tw = sum(F.getlength(q) + g for q in name.upper()) - g; x = (W - tw) / 2; d = ImageDraw.Draw(mk)
for q in name.upper(): d.text((x, 60), q, font=F, fill=235, anchor="ls"); x += F.getlength(q) + g
mark = np.asarray(mk, np.float32)[..., None] / 255 * .85; ms = np.asarray(mk.filter(ImageFilter.GaussianBlur(7)), np.float32)[..., None] / 255 * .8
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vig = (1 - .22 * np.clip((((xx / W - .5) * 1.5) ** 2 + ((yy / H - .5) * 1.25) ** 2), 0, 1))[..., None]; low = np.clip((yy - 1250) / 520, 0, 1)[..., None] * .14; vig = vig * (1 - low)
silent = tempfile.mktemp(".mp4"); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "18M", "-bufsize", "36M", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
cur = -1; N = int(total * FPS); base = None; hold = -1
for n in range(N):
    t = n / FPS; i = max(k for k in range(len(cut)) if cut[k] <= t)
    if i != cur: fr = frames(i); cur = i; hold = -1
    D = ends[i] - cut[i]; rate = min(16, max(8, (len(fr) - 1) / D)); k = min(len(fr) - 1, int((t - cut[i]) * rate))
    if k != hold:
        h, w = fr[k].shape[:2]; s = max(W / w, H / h) * 1.05; big = cv2.resize(fr[k], None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); bl = cv2.GaussianBlur(big, (0, 0), 1.6); big = cv2.addWeighted(big, 1.15, bl, -.15, 0); hold = k
    p = (t - cut[i]) / D; z = 1 + .045 * (p if i % 2 == 0 else 1 - p); h, w = big.shape[:2]; M = np.float32([[z, 0, W / 2 - z * w / 2], [0, z, H / 2 - z * h / 2]]); f = cv2.warpAffine(big, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    f *= vig; f[150:240] = f[150:240] * (1 - ms * .55) + 0; f[150:240] = f[150:240] * (1 - mark) + 250 * mark; c = caption(t)
    if c: f[1390:1650] = f[1390:1650] * (1 - c[0]); f[1390:1650] = f[1390:1650] * (1 - c[1]) + 255 * c[1]
    if t > total - .5: f *= max(0, (total - t) / .5)
    ff.stdin.write(np.clip(f + np.random.normal(0, 1.6, (H, W, 1)).astype(np.float32), 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
# sound: the voice in front, music that ducks under it, a soft sound on the cuts
mus = tempfile.mktemp(".wav"); subprocess.check_call([sys.executable, f"{HERE}/music.py", ch, vp + ".json", mus], stdout=subprocess.DEVNULL); m, _ = sf.read(mus, dtype="float32"); M = int(total * SR); m = np.pad(m, ((0, max(0, M - len(m))), (0, 0)))[:M]
v, _ = sf.read(vp + ".flac", dtype="float32"); v = np.pad(v, (0, max(0, M - len(v))))[:M]; e = np.convolve(np.abs(v), np.ones(4800) / 4800, "same")[::480]; q = np.hanning(51); e = np.convolve(e, q / q.sum(), "same"); e = np.interp(np.arange(M), np.arange(len(e)) * 480, np.clip(e / np.percentile(e, 80), 0, 1))
m = m / np.sqrt((m ** 2).mean()) * .125 * 10 ** (-8 / 20); m *= (1 - .55 * e)[:, None]; r = np.random.default_rng(2); fx = np.zeros((M, 2), np.float32)
def put(a, x, g, pan=0.): a = int(max(0, a) * SR); x = x[:max(0, M - a)]; fx[a:a + len(x)] += (np.stack([x * min(1, 1 - pan), x * min(1, 1 + pan)], 1) * g).astype(np.float32)
def band(x, lo, hi): f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x); y = np.fft.irfft(X / (1 + (f / hi) ** 6) * (1 - 1 / (1 + (f / lo) ** 6)), len(x)); return y / np.abs(y).max()
T = lambda d: np.arange(int(d * SR)) / SR
for i, a in enumerate(cut[1:]): d = .5; put(a - .22, band(r.normal(0, 1, int(d * SR)), 300, 2600) * np.sin(np.pi * T(d) / d) ** 2, .05, (-.3, .3)[i % 2])
ir = r.normal(0, 1, (int(1.1 * SR))) * np.exp(-T(1.1) / .2); ir = band(ir, 250, 5000); ir /= np.sqrt((ir ** 2).sum()); wet = np.fft.irfft(np.fft.rfft(v, M + len(ir)) * np.fft.rfft(ir, M + len(ir)))[:M]
mix = v[:, None] + m + fx + .05 * wet[:, None]; mix *= np.minimum(1, (total - np.arange(M) / SR) / .8)[:, None]; w = tempfile.mktemp(".wav"); sf.write(w, np.tanh(mix) * .98, SR)
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-2:LRA=11,alimiter=limit=0.82:level=false", "-ar", str(SR), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out]); print(out, total, "s")
