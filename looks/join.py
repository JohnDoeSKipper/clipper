"""Picks the best take of every line, spaces them like a storyteller and times every word.
python looks/join.py <channel> <voice> <takes dir> <out prefix> [line=take ...]"""
import difflib, glob, json, os, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../engine")); import voice as V
ch, v, d, out = sys.argv[1:5]; force = dict(a.split("=") for a in sys.argv[5:]); C = json.load(open(f"{HERE}/stories.json"))[ch]; SR = 48000
norm = lambda w: V._norm(w).replace("fifteen", "15"); nums = {"1715": ["seventeen", "fifteen"], "1854": ["eighteen", "fifty", "four"]}
def load(f): x, sr = sf.read(f, dtype="float32"); return x if x.ndim == 1 else x.mean(1)
def trim(x): q = np.where(np.abs(x) > .015 * np.abs(x).max())[0]; return x[max(0, q[0] - 1500):q[-1] + 9000]
def pitch(x):
    o = []; n = 1920
    for i in range(0, len(x) - n, 2400):
        s = x[i:i + n]; s = s - s.mean(); f = np.fft.irfft(np.abs(np.fft.rfft(s, 2 * n)) ** 2); k = 150 + int(np.argmax(f[150:850]))
        if f[k] > .5 * f[0] and f[0] > 1e-2: o.append(SR / k)
    return np.array(o or [1.])
def heard(x): n = int(len(x) / 3); return V.heard_words(np.interp(np.arange(n) * 3, np.arange(len(x)), x).astype("float32"), 16000)
def align(line, h, dur):
    ws = line.split(); a = [norm(w) for w in ws]; b = [norm(w) for w, *_ in h]; t = [None] * len(ws); m = 0
    for q in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for j in range(q.size): t[q.a + j] = h[q.b + j][1]; m += 1
    k = [i for i in range(len(ws)) if t[i] is not None]; t = list(np.interp(range(len(ws)), [-1] + k + [len(ws)], [0] + [t[i] for i in k] + [dur])); return t, m / len(ws)
takes = {}; home = []
for i, (line, _) in enumerate(C["lines"]):
    for f in sorted(glob.glob(f"{d}/{ch}_{v}_{i}_*.wav")): x = trim(load(f)); h = heard(x); t, ok = align(line, h, len(x) / SR); p = pitch(x); takes.setdefault(i, []).append(dict(f=f, x=x, t=t, ok=ok, p=np.median(p), r=12 * np.log2(np.percentile(p, 90) / np.percentile(p, 10)), wpm=len(line.split()) / len(x) * SR * 60)); home.append(np.median(p))
H = np.median(home); bits = [np.zeros(int(.5 * SR), np.float32)]; pos = .5; L = []
for i, (line, how) in enumerate(C["lines"]):
    s = lambda q: (1 - q["ok"]) * 8 + abs(np.log2(q["p"] / H)) * 2 + max(0, q["wpm"] - 185) / 40 + max(0, 90 - q["wpm"]) / 30 - min(q["r"], 10) / 14
    q = takes[i][int(force[str(i)])] if str(i) in force else min(takes[i], key=s); x = q["x"] / max(1e-6, np.sqrt((q["x"][np.abs(q["x"]) > .02] ** 2).mean())) * (.10 if any(k in how for k in ("whisper", "hushed", "soft", "quiet")) else .125)
    f = int(.01 * SR); x[:f] *= np.linspace(0, 1, f); x[-3 * f:] *= np.linspace(1, 0, 3 * f); d_ = len(x) / SR; w = line.split(); t = q["t"] + [d_ - .15]
    print(i, os.path.basename(q["f"]), f"{d_:.1f}s {q['wpm']:.0f}wpm pitch {q['p']:.0f} range {q['r']:.1f} words {q['ok']:.2f}"); L.append(dict(start=pos + t[0], end=pos + d_ - .15, words=[[w[k], round(pos + t[k], 3), round(pos + t[k + 1], 3)] for k in range(len(w))]))
    gap = .75 if i == len(C["lines"]) - 2 else .42; bits += [x, np.zeros(int(gap * SR), np.float32)]; pos += d_ + gap
y = np.concatenate(bits + [np.zeros(int(1.6 * SR), np.float32)]); y = np.tanh(y * 1.1) / 1.1; sf.write(out + ".flac", y, SR); json.dump(dict(total=round(len(y) / SR, 3), lines=L), open(out + ".json", "w"), indent=1); print("total", round(len(y) / SR, 1), "home pitch", round(H))
