"""One soundtrack for each of the four stories: the voice in front, music that steps back under it, a few sounds on the words they belong to.
python pilots/mix4.py <channel> <out.wav> [look]                       the soundtrack (48 kHz)
python pilots/mix4.py <channel> <silent.mp4> <out.mp4> [look] [crf]    the finished film
Music: davinci = Mussorgsky, The Old Castle, on a sampled grand piano (engine/piano.py). The others are written here note by note and played by the free FluidR3 orchestra."""
import json, math, os, random, subprocess, sys, tempfile
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SR = 48000
ch, *arg = sys.argv[1:]; S = json.load(open(f"{HERE}/work/{ch}_four.json")); L = S["lines"]; total = S["total"]; A = [l["start"] for l in L]; E = [l["end"] for l in L]; M = int(total * SR); r = np.random.default_rng(3); R = random.Random(5); film = arg[0].endswith(".mp4"); look = arg[2] if film and len(arg) > 2 else arg[1] if not film and len(arg) > 1 else ""
def word(i, w, n=0, end=False): return [x[2 if end else 1] for x in L[i]["words"] if x[0].strip(".,!?\"'").lower() == w.lower()][n]

# ---------- sounds ----------
T = lambda d: np.arange(int(d * SR)) / SR
N = lambda d: r.normal(0, 1, int(d * SR))
norm = lambda x: x / (np.abs(x).max() + 1e-9)
def band(x, lo, hi): f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x); return norm(np.fft.irfft(X / (1 + (f / hi) ** 6) * (1 - 1 / (1 + (f / lo) ** 6)), len(x)))
def swish(d, lo, hi): return band(N(d), lo, hi) * np.sin(np.pi * T(d) / d) ** 2
def ting(f, d=1.6, dull=3): return norm(sum(np.sin(2 * np.pi * f * k * T(d)) * np.exp(-T(d) * (dull + 2 * j)) / (j + 1) for j, k in enumerate((1, 2.76, 5.4))))
def thud(f=50, d=.9, k=6): return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * np.exp(-T(d) * 34))) / SR) * np.exp(-T(d) * k))
def tap(lo=300, hi=2400, d=.09, k=70): return band(N(d) * np.exp(-T(d) * k), lo, hi)
def knock(f=190, d=.16): return norm(np.sin(2 * np.pi * f * T(d)) * np.exp(-T(d) * 38) + .5 * tap(500, 3000, d, 90))
fx = np.zeros((M, 2), np.float32); far = np.zeros((M, 2), np.float32)
def put(a, x, g, pan=0., to=None):
    b = fx if to is None else to; a = int(max(0, a) * SR); x = x[:max(0, M - a)]; b[a:a + len(x)] += (np.stack([x * min(1, 1 - pan), x * min(1, 1 + pan)], 1) * g).astype(np.float32)
def hall(x, d=1.6, lo=180, hi=4200): h = np.stack([band(N(d) * np.exp(-T(d) * 5.5 / d), lo, hi) for _ in "lr"], 1); h /= np.sqrt((h ** 2).sum(0)); n = len(x) + len(h); return np.fft.irfft(np.fft.rfft(x, n, axis=0) * np.fft.rfft(h, n, axis=0), n, axis=0)[:len(x)]

# ---------- an orchestra ----------
class Band:
    def __init__(s): s.ev = []; s.ch = {}
    def ins(s, name, prog, vol=90, pan=64, rev=60, drum=False):
        import mido; c = 9 if drum else [i for i in range(16) if i != 9][sum(v != 9 for v in s.ch.values())]; s.ch[name] = c
        if not drum: s.ev.append((0, 0, mido.Message("program_change", channel=c, program=prog)))
        for cc, v in ((7, vol), (10, pan), (91, rev)): s.ev.append((0, 1, mido.Message("control_change", channel=c, control=cc, value=v)))
    def n(s, name, t, note, d, v=70):
        import mido; t += R.uniform(-.006, .010); v = max(1, min(127, int(v + R.uniform(-5, 5)))); c = s.ch[name]
        if 0 <= t < total - .1:
            for p in (note if isinstance(note, (list, tuple)) else [note]): s.ev.append((t, 3, mido.Message("note_on", channel=c, note=p, velocity=v))); s.ev.append((min(total, t + d), 2, mido.Message("note_off", channel=c, note=p)))
    def swell(s, name, a, b, v0, v1, k=24):
        import mido
        for i in range(k + 1): s.ev.append((a + (b - a) * i / k, 1, mido.Message("control_change", channel=s.ch[name], control=11, value=int(v0 + (v1 - v0) * i / k))))
    def play(s):
        import mido; f = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); f.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=1000000)); now = 0
        for t, _, m in sorted(s.ev, key=lambda e: (e[0], e[1])): k = int(round(t * 1000)); tr.append(m.copy(time=max(0, k - now))); now = max(now, k)
        a, b = tempfile.mktemp(".mid"), tempfile.mktemp(".wav"); f.save(a); subprocess.check_call(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", str(SR), "-F", b, os.environ.get("SF2", "/usr/share/sounds/sf2/FluidR3_GM.sf2"), a], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); x, _ = sf.read(b, dtype="float32"); return np.pad(x, ((0, max(0, M - len(x))), (0, 0)))[:M]

# ---------- the four stories ----------
def davinci():
    sys.path.insert(0, f"{ROOT}/engine"); import fetch, piano; fetch.ensure_piano(); m = next(m for m in json.load(open(f"{ROOT}/catalog/music.json")) if m["id"] == "mussorgsky-old-castle"); p = m["play"]; x = piano.render(fetch.ensure_score(m), total, eighth_bpm=p["bpm"], pickup=p["pickup"], bar=p["bar"]); x = np.pad(x, ((0, max(0, M - len(x))), (0, 0)))[:M]
    if look == "wall":   # a few quiet steps in a hall
        step = lambda: norm(thud(74, .22, 22) * .8 + np.pad(tap(900, 3800, .05, 110), (int(.012 * SR), int(.22 * SR) - int(.05 * SR) - int(.012 * SR))) * .35)
        for a, b, n in ((.15, 3.9, 6), (word(4, "too"), A[5] + .3, 3), (word(5, "Bruegel") - .2, word(5, "this") + .1, 2), (E[14] + .7, A[15] + 1.6, 3)):
            for i in range(n): put(a + (b - a) * i / max(1, n - 1), step(), .10, .25 * (-1) ** i, far)
    return x, -19.5
def daedalus():
    """marimba, plucked bass and small clicks: curious, light, never in the way. It holds its breath when the key is stuck and lands when the lock turns; wooden sounds for the wooden lock."""
    sys.path.insert(0, f"{ROOT}/clay"); import lockstory as K
    b = Band(); b.ins("mar", 12, 96, 46); b.ins("vib", 11, 60, 82, 90); b.ins("bass", 32, 92, 60); b.ins("piz", 45, 84, 76); b.ins("pad", 89, 46, 64, 110); b.ins("kal", 108, 100, 54); b.ins("cel", 8, 70, 86, 90); b.ins("dr", 0, 70, drum=True); q = .30     # an eighth note: 100 beats a minute
    C1 = [(48, (64, 67, 71, 74)), (45, (64, 67, 72, 76)), (41, (65, 69, 72, 76)), (43, (62, 67, 71, 74))]; stuck, turns, old, last = word(4, "Stuck") - .35, word(6, "it"), A[7] + 1.55, A[9]
    i = 0; t = .15
    while t < total - 2.2:
        bass, c = C1[(i // 8) % 4]; k = i % 8; hush = stuck < t < A[5] + .15 or word(3, "Look") - .1 < t < word(3, "Every") - .1 or word(6, "And") - .35 < t < turns; wood = old < t < last; thin = A[2] < t < A[4]
        if not hush:
            if k in (0, 5) or (k == 3 and not thin): b.n("bass" if not wood else "piz", t, bass + (0 if k != 5 else 7), .32, 82)
            pat = [0, None, 2, 1, None, 3, 2, None][k]
            if pat is not None: b.n("kal" if wood else "mar", t, c[pat] + (12 if not wood and (i // 32) % 2 and k == 5 else 0), .4, 72 if k in (0, 5) else 58)
            if not thin and not wood and k in (2, 6): b.n("piz", t, [x for x in c[1:3]], .2, 54)
            b.n("dr", t, 42 if k % 2 else 77 if wood else 37 if k == 4 else 42, .1, 46 if k == 4 else 30)
            if k == 0 and t > A[5]: b.n("pad", t, [bass + 12, c[0], c[1]], q * 8, 56)
        t += q; i += 1
    for j, p in enumerate((67, 71, 74, 79)): b.n("vib", word(5, "line") - .1 + j * .10, p, 1.6, 78)                     # the cuts line up
    for p in (48, 55, 64, 67, 72, 76): b.n("pad", turns + .1, p, 2.0, 84); b.n("mar", turns + .1, p, .9, 92)
    for j, p in enumerate((72, 76, 79, 84)): b.n("cel", turns + .15 + j * .08, p, 1.4, 84)
    e = word(9, "pocket", 0, True) + .15
    for j, p in enumerate((60, 64, 67, 72)): b.n("mar", e + j * .15, p, .8, 80)
    b.n("bass", e + .6, 36, 2, 90); b.n("cel", e + .6, (76, 84), 2, 80); m = b.play()
    clink = lambda f=2600, d=.16: norm(sum(np.sin(2 * np.pi * f * k * T(d)) * np.exp(-T(d) * (30 + 14 * j)) / (j + 1) for j, k in enumerate((1, 1.53, 2.31, 3.7)))); click_ = lambda: norm(.7 * clink(r.uniform(2300, 3100), .10) + .8 * tap(1200, 7000, .10, 120)); scrape = lambda d: band(N(d) * (.6 + .4 * np.sin(2 * np.pi * 31 * T(d))), 2200, 8200) * np.minimum(1, np.minimum(T(d), d - T(d)) / .08); clunk = lambda: norm(thud(105, .35, 16) + .6 * np.pad(tap(500, 4200, .12, 60), (0, int(.35 * SR) - int(.12 * SR))) + .35 * np.pad(clink(1500, .2), (int(.03 * SR), int(.35 * SR) - int(.2 * SR) - int(.03 * SR))))
    last_ = None
    for n in range(int(total * 100)):   # every time a pin drops into the next cut of the key it clicks
        t = n / 100; c, sh = K.key(t); s0 = sh if c is not None else None
        if 2.35 < t < 4.6: c, sh = K.RIGHT, -5.6 + 5.6 * (t - 2.35) / 2.4
        if c is None: last_ = None; continue
        h = K.tips(c, sh)
        if last_: [put(t, click_(), .075, (x / 2) * .45) for x, a, z, y in zip(K.X, last_[1], last_[0], h) if a < z - 1e-4 and y > a - 1e-4 and z - a > 0 and y >= a and a > K.REST + .01]
        last_ = (last_[1] if last_ else h, h)
    put(word(0, "turn") - .05, clunk(), .30); put(word(4, "wrong") - .45, scrape(1.3), .045, -.2); put(E[4] + .05, scrape(.75), .04, -.2); put(A[5] + .05, scrape(1.0), .04, -.2)
    put(word(1, "cut") - .05, swish(.9, 700, 6000), .10); put(word(1, "half") + .1, thud(80, .5, 9), .22)
    for x, g in ((word(2, "to"), .2), (word(2, "turn") + .3, .2), (word(2, "won't"), .22), (word(2, "it") - .12, .2), (word(4, "Stuck") - .5, .24), (word(4, "Stuck") + .02, .34)): put(x, clunk(), g)
    [put(word(3, "cut", 1) + .1 + j * .20, tap(1500, 5000, .07, 90), .10, (j - 2) * .2) for j in range(5)]; put(word(6, "straight") - .1, swish(.7, 900, 7000), .07); put(turns + .10, clunk(), .42); put(turns + .55, clunk(), .22)
    w = K.word; put(w(8, "ones") + .1, norm(knock(260) + 0), .30); put(w(8, "ones") + .62, knock(210), .26); put(w(8, "made") + .15, band(N(.9) * (.5 + .5 * np.sin(2 * np.pi * 19 * T(.9)) ** 2), 160, 1300) * np.sin(np.pi * T(.9) / .9) ** .6, .13); put(w(8, "made") + 1.0, norm(knock(150, .2)), .36); put(A[8] - .4, swish(.8, 200, 1500), .06)
    put(w(8, "Some") + .15, swish(.5, 300, 2400), .06); put(w(9, "Smaller") - .55, swish(.5, 400, 3500), .10); put(w(9, "pocket") + .08, thud(120, .25, 20), .30)
    [put(w(9, "pocket") + .06 + j * .055, clink(r.uniform(3000, 4600), .22), .05, .15 * (-1) ** j) for j in range(4)]; return m, -13.5
MUSIC = dict(davinci=davinci, daedalus=daedalus)

def track():
    v, sr = sf.read(f"{HERE}/work/{ch}_four.flac", dtype="float32"); v = v if v.ndim == 1 else v.mean(1)
    if sr != SR: a, b = tempfile.mktemp(".wav"), tempfile.mktemp(".wav"); sf.write(a, v, sr); subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-ar", str(SR), "-c:a", "pcm_f32le", b]); v, _ = sf.read(b, dtype="float32")
    v = np.pad(v, (0, max(0, M - len(v))))[:M]; loud = lambda x: np.sqrt((x[np.abs(x) > .02] ** 2).mean()); v = v * .125 / loud(v)
    e = np.convolve(np.abs(v), np.ones(4800) / 4800, "same")[::480]; q = np.hanning(61); e = np.convolve(e, q / q.sum(), "same"); e = np.interp(np.arange(M), np.arange(len(e)) * 480, np.clip(e / np.percentile(e, 80), 0, 1))      # where the voice is
    m, db = MUSIC[ch](); m = m / np.sqrt((m ** 2).mean()) * .125 * 10 ** (db / 20) * 2.2; m = m * (1 - .60 * e)[:, None]; wet = hall(np.stack([v, v], 1), .55, 260, 5200)
    x = v[:, None] + .045 * wet + m + fx * (1 - .25 * e)[:, None] + .9 * hall(far, 1.9) * .5 + far * .5; t = np.arange(M) / SR; return np.tanh(x * np.minimum(1, (total - t) / .9)[:, None] * 1.0) * .98
def loudness(w): o = subprocess.run(["ffmpeg", "-hide_banner", "-i", w, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; k = o[o.rindex("Summary:"):]; g = lambda n: float(k[k.index(n) + len(n):].split()[0]); return g("I:"), g("Peak:")
if __name__ == "__main__":
    w = tempfile.mktemp(".wav") if film else arg[0]; raw = tempfile.mktemp(".wav"); sf.write(raw, track(), SR, subtype="FLOAT"); i, _ = loudness(raw); subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"volume={-15 - i:.2f}dB,alimiter=limit=0.80:level=false:attack=3:release=80", "-ar", str(SR), w]); print("loudness %.1f LUFS, peak %.1f dB" % loudness(w), flush=True)
    if film:
        src, out = arg[0], arg[1]; crf = arg[3] if len(arg) > 3 else "18"; tag = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=color_space", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip(); vf = "format=yuv420p" if tag == "bt709" else "scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p"
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", w, "-map", "0:v", "-map", "1:a", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(total), out]); print(out, os.path.getsize(out) // 1000000, "MB")
