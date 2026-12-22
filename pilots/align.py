"""Listens to a narration with the speech recogniser and writes word timings for the pilot stage.
python pilots/align.py <channel> <voice.wav> [take name]  -> pilots/work/<channel>.json + .flac"""
import difflib, json, os, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../engine"))
import soundfile as sf
import voice as V

ch, path = sys.argv[1], sys.argv[2]
spec = json.load(open(os.path.join(HERE, "scripts.json")))[ch]
x, sr = sf.read(path, dtype="float32")
if x.ndim > 1:
    x = x.mean(1)
loud = np.where(np.abs(x) > 0.02 * np.abs(x).max())[0]
x = x[max(0, loud[0] - int(.05 * sr)): loud[-1] + int(.25 * sr)]
LEAD, TAIL = (1.35 if ch == "dionysus" else 0.45), 2.9   # the theatre needs room for its three knocks
heard = V.heard_words(x, sr)
script = [(li, w) for li, l in enumerate(spec["lines"]) for w in l.split()]
n = lambda w: V._norm(w)
a, b = [n(w) for _, w in script], [n(w) for w, _ in heard]
st = [None] * len(script)
for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for j in range(m.size):
        st[m.a + j] = heard[m.b + j][1]
known = [i for i, v in enumerate(st) if v is not None]
for i in range(len(st)):
    if st[i] is None:
        p = max([q for q in known if q < i], default=None); q = min([q for q in known if q > i], default=None)
        st[i] = 0.0 if p is None else st[p] + .3 * (i - p) if q is None else st[p] + (st[q] - st[p]) * (i - p) / (q - p)
env = np.abs(x); hop = int(.02 * sr); e = env[:len(env) // hop * hop].reshape(-1, hop).max(1); quiet = e < .035 * e.max()
def end(i):  # a word ends where the voice goes quiet, or where the next one starts
    s, nx = st[i], st[i + 1] if i + 1 < len(st) else len(x) / sr
    for k in range(int((s + .12) / .02), min(int(nx / .02), len(quiet) - 3)):
        if quiet[k:k + 4].all():
            return k * .02
    return nx
lines = []
for li in range(len(spec["lines"])):
    ws = [[script[i][1], round(st[i] + LEAD, 3), round(end(i) + LEAD, 3)] for i in range(len(script)) if script[i][0] == li]
    lines.append(dict(words=ws, start=ws[0][1], end=ws[-1][2]))
y = np.concatenate([np.zeros(int(LEAD * sr), np.float32), x, np.zeros(int(TAIL * sr), np.float32)])
total = round(len(y) / sr, 2)
os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
json.dump(dict(total=total, lines=lines), open(os.path.join(HERE, "work", ch + ".json"), "w"))
sf.write(os.path.join(HERE, "work", ch + ".flac"), y, sr)
# numbers that stand in for listening: words understood, pace, pitch range, loud/quiet contrast
def pitch(seg):
    seg = seg - seg.mean(); r = np.correlate(seg, seg, "full")[len(seg) - 1:]; lo, hi = int(sr / 320), int(sr / 60)
    k = lo + int(np.argmax(r[lo:hi])); return sr / k if r[k] > .5 * r[0] and r[0] > 1e-2 else None
f = [p for p in (pitch(x[i:i + int(.04 * sr)]) for i in range(0, len(x) - int(.04 * sr), int(.05 * sr))) if p]
r = 20 * np.log10(e[~quiet] + 1e-6)
print(f"{os.path.basename(path):18s} {len(x) / sr:5.1f}s  {len(script) / (len(x) / sr) * 60:3.0f} wpm  words matched {len(known)}/{len(script)}  pitch {np.median(f):3.0f} Hz, range {12 * np.log2(np.percentile(f, 90) / np.percentile(f, 10)):4.1f} semitones  loudness spread {np.percentile(r, 95) - np.percentile(r, 10):4.1f} dB  | heard: {' '.join(w for w, _ in heard)}")
