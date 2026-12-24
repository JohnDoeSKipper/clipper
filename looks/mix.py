"""The sound of a look film: the voice in front, music that ducks under it, and the sound of the medium at every new picture.
python looks/mix.py <look> <channel> <voice prefix> <cuts as json> <silent.mp4> <out.mp4>"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); look, ch, vp, cuts, silent, out = sys.argv[1:7]; cut = json.loads(cuts); SR = 48000
K = json.load(open(f"{HERE}/films.json"))[look]; S = json.load(open(vp + ".json")); total = S["total"]; L = S["lines"]; M = int(total * SR); r = np.random.default_rng(2)
mus = tempfile.mktemp(".wav"); subprocess.check_call([sys.executable, f"{HERE}/music.py", ch, vp + ".json", mus], stdout=subprocess.DEVNULL); m, _ = sf.read(mus, dtype="float32"); m = np.pad(m, ((0, max(0, M - len(m))), (0, 0)))[:M]
v, sr = sf.read(vp + ".flac", dtype="float32"); v = v if v.ndim == 1 else v.mean(1)
if sr != SR:   # to 48 kHz through ffmpeg, so that nothing rings
    a, b = tempfile.mktemp(".wav"), tempfile.mktemp(".wav"); sf.write(a, v, sr); subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-ar", str(SR), "-c:a", "pcm_f32le", b]); v, _ = sf.read(b, dtype="float32")
v = np.pad(v, (0, max(0, M - len(v))))[:M]; v *= .1 / np.sqrt((v[np.abs(v) > .02] ** 2).mean()) * 1.25
e = np.convolve(np.abs(v), np.ones(4800) / 4800, "same")[::480]; q = np.hanning(51); e = np.convolve(e, q / q.sum(), "same"); e = np.interp(np.arange(M), np.arange(len(e)) * 480, np.clip(e / np.percentile(e, 80), 0, 1))
m = m / np.sqrt((m ** 2).mean()) * .125 * 10 ** (K.get("music", -8) / 20); m *= (1 - .55 * e)[:, None]; fx = np.zeros((M, 2), np.float32)
T = lambda d: np.arange(int(d * SR)) / SR; N = lambda d: r.normal(0, 1, int(d * SR)); norm = lambda x: x / np.abs(x).max()
def put(a, x, g, pan=0.): a = int(max(0, a) * SR); x = x[:max(0, M - a)]; fx[a:a + len(x)] += (np.stack([x * min(1, 1 - pan), x * min(1, 1 + pan)], 1) * g).astype(np.float32)
def band(x, lo, hi): f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x); return norm(np.fft.irfft(X / (1 + (f / hi) ** 6) * (1 - 1 / (1 + (f / lo) ** 6)), len(x)))
swish = lambda d, lo, hi: band(N(d), lo, hi) * np.sin(np.pi * T(d) / d) ** 2
ting = lambda f, d=1.2: norm(sum(np.sin(2 * np.pi * f * k * T(d)) * np.exp(-T(d) * (3 + 2 * j)) / (j + 1) for j, k in enumerate((1, 2.76, 5.4))))
def drop(f=900, d=.35): t = T(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.exp(-t * 40))) / SR) * np.exp(-t * 16)
def crackle(d, n): x = np.zeros(int(d * SR)); [x.__setitem__(slice(i, i + 200), x[i:i + 200] + (N(200 / SR) * np.exp(-np.arange(200) / 30) * r.uniform(.3, 1))[:len(x[i:i + 200])]) for i in r.integers(0, len(x) - 200, n)]; return band(x, 700, 9000)
scratch = lambda d, k: band(N(d) * (np.sin(np.pi * k * T(d)) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 1.7 * T(d)))), 2200, 8200) * np.minimum(1, np.minimum(T(d), d - T(d)) / .06)
med = K["medium"]
for i, a in enumerate([0] + cut[1:]):
    p = (-.3, .3)[i % 2]
    if med == "Ink": put(a, swish(1.1, 180, 1400), .05, p); [put(a + r.uniform(0, .7), drop(r.uniform(600, 1300)), .035, r.uniform(-.5, .5)) for _ in range(4)]
    elif med == "Gold": put(a - .05, swish(1.0, 2500, 9000), .028, p); [put(a + r.uniform(0, .95), ting(r.choice([2093, 2349, 2794, 3136, 3520]), .8), .010, r.uniform(-.7, .7)) for _ in range(9)]
    elif med == "Engraving": put(a, scratch(.95, 8.5), .035, p)
    elif med == "Lines": put(a, scratch(.75, 11), .030, p); put(a + .5, swish(.7, 250, 2000), .045, -p)
    elif med == "Brush": put(a - .05, swish(.45, 300, 2600), .05, p); put(a + .3, swish(.5, 260, 2000), .04, -p)
    elif med == "Splash": t = T(.5); put(a, band(N(.5) * np.exp(-t * 14), 120, 2600), .13, p); [put(a + r.uniform(.03, .35), drop(r.uniform(300, 800), .2), .05, r.uniform(-.6, .6)) for _ in range(5)]
    elif med == "Ember": put(a, swish(1.2, 90, 700), .07, p); put(a, crackle(1.3, 60), .05, -p)
    elif med == "Lantern": put(a + .05, swish(1.3, 120, 900), .075, p); put(a + .25, crackle(.7, 16), .03, -p)
    elif med == "Poster": put(a, scratch(.7, 11), .028, p); put(a + .45, swish(.7, 250, 2000), .04, -p); [put(a + .5 + r.uniform(0, .7), ting(r.choice([2093, 2349, 2794, 3136]), .8), .008, r.uniform(-.7, .7)) for _ in range(5)]
    elif med == "Glass": put(a, swish(.9, 1800, 9000), .03, p); [put(a + .12 * k + r.uniform(0, .03), ting(r.choice([1760, 2093, 2637, 3136, 3520]), 1.1), .013, r.uniform(-.7, .7)) for k in range(6)]
if med in ("Ember", "Lantern"): x = crackle(6, 90 if med == "Ember" else 30) * .8; [put(k * 6, x, .012, .2) for k in range(int(total / 6) + 1)]
for c in K.get("sounds", []):   # {"line", "word", "kind", "gain"}: a sound on a word of the story
    w = next(w for w in L[c["line"]]["words"] if c["word"].lower() in w[0].lower()); d = {"thud": lambda: norm(np.sin(2 * np.pi * np.cumsum(46 * (1 + 1.2 * np.exp(-T(1.1) * 30))) / SR) * np.exp(-T(1.1) * 5)), "clang": lambda: ting(430, 1.6), "snap": lambda: band(N(.12) * np.exp(-T(.12) * 60), 600, 8000), "wind": lambda: swish(2.4, 150, 900), "coins": lambda: norm(sum(np.pad(ting(f, .5), (int(q * SR), int((1.1 - q) * SR)))[:int(1.5 * SR)] for q, f in zip(np.sort(r.uniform(0, 1.0, 12)), r.uniform(2600, 4800, 12)))), "thunder": lambda: band(N(3.2) * np.exp(-T(3.2) * 1.3) * (1 + .8 * np.sin(2 * np.pi * 3.1 * T(3.2)) * np.sin(2 * np.pi * 1.7 * T(3.2))), 35, 260), "laugh": lambda: swish(.1, 200, 400)}[c["kind"]](); put(w[1] + c.get("at", 0), d, c.get("gain", .2))
ir = N(1.1) * np.exp(-T(1.1) / .2); ir = band(ir, 250, 5000); ir /= np.sqrt((ir ** 2).sum()); wet = np.fft.irfft(np.fft.rfft(v, M + len(ir)) * np.fft.rfft(ir, M + len(ir)))[:M]
mix = v[:, None] + m + fx + .05 * wet[:, None]; mix *= np.minimum(1, (total - np.arange(M) / SR) / .8)[:, None]; w = tempfile.mktemp(".wav"); sf.write(w, np.tanh(mix) * .98, SR)
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-2:LRA=11,alimiter=limit=0.82:level=false", "-ar", str(SR), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out])
