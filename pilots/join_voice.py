"""Picks the clearer take of each section, joins them, and writes word timings.
python pilots/join_voice.py <channel> <folder of takes>  -> pilots/work/<channel>_full.json + .flac"""
import difflib, glob, json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../engine"))
import soundfile as sf
import voice as V

ch, folder = sys.argv[1:3]
spec = json.load(open(os.path.join(HERE, os.environ.get("SCRIPT", "full.json"))))[ch]
NAME = os.environ.get("NAME", ch + "_full")                # what the finished voice is called
LEAD, TAIL, GAP = .45, 2.9, .7
BREATH = .16                          # a little more air after every sentence
HOLD = {int(a): b for a, b in (spec.get("holds", {}) if "SCRIPT" in os.environ else json.load(open(os.path.join(HERE, "holds.json")))[ch]).items()}   # line: seconds of silence before it, where the story needs it
force = dict(a.split("=") for a in sys.argv[3:])          # section=take, to overrule the choice


def pitch(x, sr):
    out = []
    for i in range(0, len(x) - int(.04 * sr), int(.05 * sr)):
        s = x[i:i + int(.04 * sr)]; s = s - s.mean(); r = np.correlate(s, s, "full")[len(s) - 1:]; lo, hi = int(sr / 320), int(sr / 60); k = lo + int(np.argmax(r[lo:hi]))
        if r[k] > .5 * r[0] and r[0] > 1e-2: out.append(sr / k)
    return np.array(out or [1.0])


def trim(x, sr):
    q = np.where(np.abs(x) > .02 * np.abs(x).max())[0]; return x[max(0, q[0] - int(.05 * sr)): q[-1] + int(.2 * sr)]


def register():   # how high the picked voice sits, from the pilot recording
    x, sr = sf.read(os.path.join(HERE, "work", ch + ".flac"), dtype="float32"); return np.median(pitch(x, sr))


HOME = register()


def tighten(x, sr, longest):   # a pause never runs longer than this
    h = int(.02 * sr); e = np.abs(x[:len(x) // h * h]).reshape(-1, h).max(1) < .02 * np.abs(x).max(); out = []; run = 0
    for i, q in enumerate(e):
        run = run + 1 if q else 0
        if run * .02 <= longest: out.append(x[i * h:(i + 1) * h])
    return np.concatenate(out)


def slower(x, sr, k):          # same pitch, k times the speed
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + "/a.wav", x, sr); subprocess.run(["ffmpeg", "-v", "error", "-i", d + "/a.wav", "-af", f"atempo={k:.3f}", d + "/b.wav"], check=True); return sf.read(d + "/b.wav", dtype="float32")[0]


def heard_as(x, sr, li):
    a = [(i, w) for i in li for w in spec["lines"][i].split()]; heard = V.heard_words(x, sr); st = [None] * len(a)
    for m in difflib.SequenceMatcher(None, [V._norm(w) for _, w in a], [V._norm(w) for w, _ in heard], autojunk=False).get_matching_blocks():
        for j in range(m.size): st[m.a + j] = heard[m.b + j][1]
    return a, st, " ".join(w for w, _ in heard)


parts, words, t = [], [], LEAD
for s, (a, b) in enumerate(spec["sections"]):
    best = None
    for f in sorted(glob.glob(os.path.join(folder, f"full_{ch}_*_{s}.wav"))):
        x, sr = sf.read(f, dtype="float32"); x = tighten(trim(x if x.ndim == 1 else x.mean(1), sr), sr, .75); k = f.split("_")[-2]
        sc, st, said = heard_as(x, sr, range(a, b)); ok = sum(v is not None for v in st); p = pitch(x, sr); wpm = len(sc) / (len(x) / sr) * 60
        spread = 12 * np.log2(np.percentile(p, 90) / np.percentile(p, 10)); score = ok / len(sc) * 100 + min(spread, 16) * .4 - abs(wpm - 135) * .06 - 1.6 * abs(12 * np.log2(np.median(p) / HOME)) + (100 if force.get(str(s)) == k else 0)
        print(f"  section {s} take {k}: {len(x) / sr:5.1f}s {wpm:3.0f} wpm, words {ok}/{len(sc)}, pitch {np.median(p):3.0f} Hz, range {spread:4.1f} | missed: {' '.join(w for (_, w), v in zip(sc, st) if v is None)}")
        if best is None or score > best[0]: best = (score, x, sr, sc, st, k)
    _, x, sr, sc, st, k = best
    if (wpm := len(sc) / (len(x) / sr) * 60) > 172: x = slower(x, sr, max(.86, 172 / wpm)); sc, st, _ = heard_as(x, sr, range(a, b))
    x = x * (.1 / np.sqrt((x[np.abs(x) > .02] ** 2).mean())); dur = len(x) / sr
    known = [i for i, v in enumerate(st) if v is not None]
    for i in range(len(st)):                                # words the recogniser missed sit between their neighbours
        if st[i] is None:
            p = max([q for q in known if q < i], default=None); q = min([q for q in known if q > i], default=None); lo, hi = (0, st[q]) if p is None else (st[p], st[q] if q is not None else dur); n0 = -1 if p is None else p; n1 = len(st) if q is None else q
            st[i] = lo + (hi - lo) * (i - n0) / (n1 - n0)
    h = int(.02 * sr); e = np.abs(x[:len(x) // h * h]).reshape(-1, h).max(1); quiet = e < .035 * e.max(); ends = []
    for i, (li, w) in enumerate(sc):
        nx = st[i + 1] if i + 1 < len(st) else dur; end = nx
        for q in range(int((st[i] + .12) / .02), min(int(nx / .02), len(quiet) - 3)):
            if quiet[q:q + 4].all(): end = q * .02; break
        ends.append(max(end, st[i] + .08))
    air, cutsAt = 0, []                                   # open the pauses between lines
    for i, (li, w) in enumerate(sc):
        if i and li != sc[i - 1][0]:
            gap = max(BREATH, HOLD.get(li, 0) - (st[i] - ends[i - 1])); m = int((ends[i - 1] * .5 + st[i] * .5) * sr); w0 = int(.02 * sr); lo = max(0, int(ends[i - 1] * sr)); c = np.arange(lo, max(lo + 1, int(st[i] * sr) - w0), w0 // 2); m = int(c[np.argmin([np.abs(x[q:q + w0]).max() for q in c])]) + w0 // 2; cutsAt.append((m, int(gap * sr))); air += gap
        words.append((li, w, round(t + air + st[i], 3), round(t + air + ends[i], 3)))
    y = []; z = 0
    for m, n in cutsAt: f = np.linspace(1, 0, 96); q = x[z:m].copy(); q[-96:] *= f; y += [q, np.zeros(n, np.float32)]; x[m:m + 96] *= f[::-1]; z = m
    x = np.concatenate([*y, x[z:]]).astype(np.float32); hold = HOLD.get(spec["sections"][s + 1][0], 0) if s + 1 < len(spec["sections"]) else 0; gap = max(GAP, hold)
    print(f"section {s}: take {k}"); parts += [x, np.zeros(int(gap * sr), np.float32)]; t += len(x) / sr + int(gap * sr) / sr
y = np.concatenate([np.zeros(int(LEAD * sr), np.float32), *parts[:-1], np.zeros(int(TAIL * sr), np.float32)])
L = []
for i in range(len(spec["lines"])):
    ws = [[w, a, b] for li, w, a, b in words if li == i]; L.append(dict(words=ws, start=ws[0][1], end=ws[-1][2]))
total = round(len(y) / sr, 2); json.dump(dict(total=total, hook=spec["hook"], lines=L), open(os.path.join(HERE, "work", NAME + ".json"), "w")); sf.write(os.path.join(HERE, "work", NAME + ".flac"), y, sr)
bad = [i for i in range(len(words) - 1) if words[i + 1][2] <= words[i][2]]
print(f"{ch}: {total}s in all, {len(words) / (total - LEAD - TAIL) * 60:.0f} wpm, words out of order: {bad}")
