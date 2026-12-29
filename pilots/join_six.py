"""Puts the best take of every part together, at the pace of a man who talks to grown-ups: about 200 words a minute, almost no pause longer than a third of a second.
python pilots/join_six.py <channel> <folder with vox_<channel>_<take>_<part>.wav> [part=take ...]   -> pilots/work/<channel>_six.json (when every word is said) + .flac
SET=seven writes <channel>_seven instead, with the holds of seven_how.json. judged.json in that folder (pilots/voice_judge.py) helps to choose. Pitch of the narrator, holds and speed: HOW below."""
import difflib, glob, json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../engine")); import voice as V
ch, folder, *force = sys.argv[1:]; force = dict(a.split("=") for a in force); SET = os.environ.get("SET", "six"); P = json.load(open(f"{HERE}/six.json"))[ch]; J = json.load(open(f"{folder}/judged.json")) if os.path.exists(f"{folder}/judged.json") else {}
LEAD, TAIL, GAP, LONG = .06, 2.5, .36, .30
HOW = json.load(open(f"{HERE}/{SET}_how.json")).get(ch, {}); HOLD = {int(a): b for a, b in HOW.get("holds", {}).items()}; HOME = HOW.get("pitch", 112); PACE = HOW.get("pace", 205); LONG = HOW.get("long", LONG); GAP = HOW.get("gap", GAP)
def pitch(x, sr):
    o = []; n = int(.04 * sr)
    for i in range(0, len(x) - n, int(.03 * sr)):
        s = x[i:i + n]; s = s - s.mean(); f = np.fft.irfft(np.abs(np.fft.rfft(s, 2 * n)) ** 2); lo, hi = int(sr / 320), int(sr / 60); k = lo + int(np.argmax(f[lo:hi]))
        if f[k] > .5 * f[0] and f[0] > 1e-2: o.append(sr / k)
    return np.array(o or [1.])
def quiet(x, sr, h): n = len(x) // h; e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); return e < .045 * np.percentile(e, 95)
def shorter(x, sr):
    """every silence keeps its place but not its length: .16 s stay as they are, longer ones shrink, none is longer than LONG"""
    h = int(.01 * sr); q = quiet(x, sr, h); out = []; i = 0; first = int(np.argmax(~q)); last = len(q) - int(np.argmax(~q[::-1])); i = max(0, first - 3)
    while i < min(len(q), last + 6):
        j = i
        while j < len(q) and q[j] == q[i]: j += 1
        n = j - i
        if q[i] and n > 16: keep = min(int(LONG * 100), 16 + int((n - 16) * .33)); a = keep // 2; b = keep - a; y = np.concatenate([x[i * h:(i + a) * h], x[(j - b) * h:j * h]]); out.append(y)
        else: out.append(x[i * h:j * h])
        i = j
    return np.concatenate(out)
def tempo(x, sr, k):
    with tempfile.TemporaryDirectory() as d: sf.write(d + "/a.wav", x, sr); subprocess.run(["ffmpeg", "-v", "error", "-i", d + "/a.wav", "-af", f"rubberband=tempo={k:.3f}:formant=preserved" if "rubberband" in FILTERS else f"atempo={k:.3f}", d + "/b.wav"], check=True); return sf.read(d + "/b.wav", dtype="float32")[0]
FILTERS = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
def hear(x, sr, li):
    a = [(i, w) for i in li for w in P["lines"][i].split()]; heard = V.heard_words(x, sr); st = [None] * len(a)
    for m in difflib.SequenceMatcher(None, [V._norm(w) for _, w in a], [V._norm(w) for w, _ in heard], autojunk=False).get_matching_blocks():
        for j in range(m.size): st[m.a + j] = heard[m.b + j][1]
    return a, st
best = {}
for s, (a, b) in enumerate(P["sections"]):
    for f in sorted(glob.glob(f"{folder}/vox_{ch}_*_{s}.wav")):
        k = f.split("_")[-2]; x, sr = sf.read(f, dtype="float32"); x = x if x.ndim == 1 else x.mean(1); x = shorter(x, sr); w, st = hear(x, sr, range(a, b)); ok = sum(v is not None for v in st); p = pitch(x, sr); med = np.median(p); wpm = len(w) / (len(x) / sr) * 60; j = J.get(os.path.basename(f)[:-4], {}); mos = j.get("mos", 3.5); score = 12 * ok / len(w) + 2.2 * mos - .9 * abs(12 * np.log2(med / HOME)) - .012 * abs(wpm - PACE) + (100 if force.get(str(s)) == k else 0)
        print(f"  part {s} take {k}: {len(x) / sr:5.1f} s {wpm:3.0f} wpm, words {ok}/{len(w)}, pitch {med:3.0f}, natural {mos:.2f}, score {score:5.2f} | {' '.join(q for (_, q), v in zip(w, st) if v is None)}")
        if s not in best or score > best[s][0]: best[s] = (score, x, sr, k, wpm)
secs = sum(len(v[1]) / v[2] for v in best.values()); words = sum(len(l.split()) for l in P["lines"]); kk = float(np.clip(PACE / (words / (secs + GAP * len(best)) * 60), HOW.get("slow", .97), HOW.get("fast", 1.08))); print("takes", {s: v[3] for s, v in best.items()}, "speed", round(kk, 3))
parts = [np.zeros(int(LEAD * sr), np.float32)]; t = LEAD; W = []
for s, (a, b) in enumerate(P["sections"]):
    _, x, sr, k, _ = best[s]; x = tempo(x, sr, kk) if abs(kk - 1) > .01 else x; w, st = hear(x, sr, range(a, b)); dur = len(x) / sr; known = [i for i, v in enumerate(st) if v is not None]
    for i in range(len(st)):
        if st[i] is None:
            p = max([q for q in known if q < i], default=None); q = min([q for q in known if q > i], default=None); lo, hi = (0, st[q]) if p is None else (st[p], st[q] if q is not None else dur); n0 = -1 if p is None else p; n1 = len(st) if q is None else q; st[i] = lo + (hi - lo) * (i - n0) / (n1 - n0)
    h = int(.01 * sr); q = quiet(x, sr, h); cuts = []; air = 0
    for i, (li, word) in enumerate(w):
        if i and li != w[i - 1][0] and HOLD.get(li):      # a longer breath, where the story needs it
            c = int(st[i] * 100); lo = max(0, c - 34); m = [n for n in range(lo, min(len(q), c + 6)) if q[n]]; m = m[len(m) // 2] if m else c; cuts.append((m * h, int(HOLD[li] * sr))); air += int(HOLD[li] * sr) / sr
        nx = st[i + 1] if i + 1 < len(st) else dur; e = nx
        for n in range(int((st[i] + .10) * 100), min(int(nx * 100), len(q) - 4)):
            if q[n:n + 4].all(): e = n / 100; break
        W.append((li, word, round(t + air + st[i], 3), round(t + air + max(e, st[i] + .08), 3)))
    y = []; z = 0
    for m, n in cuts: y += [x[z:m], np.zeros(n, np.float32)]; z = m
    x = np.concatenate([*y, x[z:]]); x = x * (.1 / np.sqrt((x[np.abs(x) > .02] ** 2).mean())); nxt = P["sections"][s + 1][0] if s + 1 < len(P["sections"]) else None; g = GAP + (HOLD.get(nxt, 0) if nxt is not None else 0) if nxt is not None else 0; parts += [x.astype(np.float32), np.zeros(int(g * sr), np.float32)]; t += len(x) / sr + int(g * sr) / sr
y = np.concatenate([*parts, np.zeros(int(TAIL * sr), np.float32)])
# close and warm, the same loudness from word to word
with tempfile.TemporaryDirectory() as d: sf.write(d + "/a.wav", y, sr); subprocess.run(["ffmpeg", "-v", "error", "-i", d + "/a.wav", "-af", "highpass=f=55,equalizer=f=130:t=q:w=.9:g=2.2,equalizer=f=320:t=q:w=1.1:g=-1.5,equalizer=f=3600:t=q:w=1.1:g=1.6,acompressor=threshold=-22dB:ratio=2.4:attack=6:release=140:makeup=1.6", "-ar", str(sr), "-c:a", "pcm_f32le", d + "/b.wav"], check=True); y = sf.read(d + "/b.wav", dtype="float32")[0]
y *= .9 / np.abs(y).max(); L = [dict(words=[[w, a, b] for li, w, a, b in W if li == i]) for i in range(len(P["lines"]))]; [l.update(start=l["words"][0][1], end=l["words"][-1][2]) for l in L]; total = round(len(y) / sr, 2)
json.dump(dict(total=total, hook=P["hook"], lines=L), open(f"{HERE}/work/{ch}_{SET}.json", "w")); sf.write(f"{HERE}/work/{ch}_{SET}.flac", y, sr); e = quiet(y[:int(t * sr)], sr, int(.01 * sr)); n = 0; long_ = 0
for v in list(e) + [False]:
    if v: n += 1
    else: long_ += n >= 35; n = 0
print(f"{ch}: {total} s in all, {len(W) / (t - LEAD) * 60:.0f} words a minute, speaking {100 * (1 - e.mean()):.0f} % of the time, {long_} pauses over a third of a second, out of order {[i for i in range(len(W) - 1) if W[i + 1][2] <= W[i][2]]}")
