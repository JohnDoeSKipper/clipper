"""One soundtrack for each of the four stories: the voice in front, music that steps back under it, a few sounds on the words they belong to.
python pilots/mix4.py <channel> <out.wav> [look]                       the soundtrack (48 kHz)
python pilots/mix4.py <channel> <silent.mp4> <out.mp4> [look] [crf]    the finished film
Music: davinci = Mussorgsky, The Old Castle, on a sampled grand piano (engine/piano.py). The others are written here note by note and played by the free FluidR3 orchestra."""
import json, math, os, random, subprocess, sys, tempfile
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SR = 48000
SET = os.environ.get("SET", "four"); ch, *arg = sys.argv[1:]; S = json.load(open(f"{HERE}/work/{ch}_{SET}.json")); L = S["lines"]; total = S["total"]; A = [l["start"] for l in L]; E = [l["end"] for l in L]; M = int(total * SR); r = np.random.default_rng(3); R = random.Random(5); film = arg[0].endswith(".mp4"); look = arg[2] if film and len(arg) > 2 else arg[1] if not film and len(arg) > 1 else ""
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
    if look == "flat": put(A[7] - .15, norm(knock(120, .3)), .22); put(A[7] - .05, swish(1.4, 120, 900), .10)          # the door opens
    [put(w(9, "pocket") + .06 + j * .055, clink(r.uniform(3000, 4600), .22), .05, .15 * (-1) ** j) for j in range(4)]; return m, -13.5
def fanfare(b, t, notes, v=92, inst="tpt"):
    for d, p, l in notes: b.n(inst, t + d, p, l, v)
def snore(d=1.5): t = T(d); return norm(band(N(d), 90, 700) * (.35 + .65 * (np.sin(2 * np.pi * np.cumsum(27 + 7 * t / d) / SR) > .2)) * np.sin(np.pi * t / d) ** 1.4)
def whistle(d=1.0, a=880, z=620): t = T(d); return np.sin(2 * np.pi * np.cumsum(a + (z - a) * (t / d) ** .7 + 9 * np.sin(2 * np.pi * 6 * t)) / SR) * np.sin(np.pi * t / d) ** 1.5
def bird(f=3300): t = T(.16); return np.sin(2 * np.pi * np.cumsum(f + 700 * np.sin(np.pi * t / .16)) / SR) * np.sin(np.pi * t / .16) ** 2
def crowd(d, lo=220, hi=1100): t = T(d); return norm(band(N(d), lo, hi) * (1 + .5 * np.sin(2 * np.pi * 2.3 * t) * np.sin(2 * np.pi * 1.1 * t)) * np.sin(np.pi * t / d) ** .5)
def diogenes():
    """a lazy tune in the sun on a plucked lute, a pompous little fanfare for the king; everything stops for the one word that matters"""
    b = Band(); b.ins("lute", 24, 98, 52, 70); b.ins("bouz", 25, 66, 84, 70); b.ins("bass", 32, 92, 60); b.ins("fl", 75, 88, 78, 90); b.ins("tpt", 56, 78, 50, 80); b.ins("tuba", 58, 90, 70, 70); b.ins("str", 48, 66, 64, 100); b.ins("harp", 46, 86, 90, 100); b.ins("bsn", 70, 92, 58, 70); b.ins("cel", 8, 60, 96, 100); b.ins("dr", 0, 78, drum=True); w = word
    scale = [62, 64, 66, 67, 69, 71, 73, 74, 76, 78]; q = .34
    def lazy(a, z, v=74, tune=True):   # D major, two chords, a bass that strolls
        t = a; i = 0; mel = [9, None, 7, 6, 4, None, 6, None, 7, None, 6, 4, 2, None, 0, None]
        while t < z - .1:
            c = [(38, (57, 62, 66)), (43, (59, 62, 67)), (38, (57, 62, 66)), (45, (57, 61, 64))][(i // 8) % 4]
            if i % 8 in (0, 4): b.n("bass", t, c[0] + (7 if i % 8 == 4 and c[0] < 44 else 0), .55, v + 6)
            if i % 8 in (2, 6): b.n("lute", t, c[1], .5, v - 14)
            if i % 8 in (3, 7): b.n("lute", t, c[1][2], .3, v - 22)
            if tune and mel[i % 16] is not None: b.n("fl" if (i // 16) % 2 else "lute", t, scale[mel[i % 16]] + (12 if (i // 16) % 2 else 0), .55, v)
            t += q; i += 1
        return t
    lazy(.35, A[2] - .15); s = A[2] + .5; b.n("str", s, (38, 45, 50), E[2] + .55 - s, 78); b.n("bsn", s + .1, 38, 1.4, 70); b.n("dr", s, 41, .8, 60)                                  # the shadow
    a = A[3]; fanfare(b, a - .05, [(0, 62, .16), (.17, 62, .16), (.34, 62, .16), (.51, 69, .55), (1.10, 66, .16), (1.27, 69, .16), (1.44, 74, .9)], 88); b.n("tuba", a + .5, 38, .5, 88); b.n("tuba", a + 1.44, 38, .9, 88); [b.n("dr", a - .05 + d, 38, .1, 66 + 2 * k) for k, d in enumerate((0, .17, .34, .51, 1.1, 1.27, 1.44))]; b.n("dr", a + 1.44, 49, 1.2, 64)
    t = a + 2.5; i = 0
    while t < w(4, "Only") - .35:   # he struts
        c = [(38, (62, 66, 69)), (45, (61, 64, 69)), (38, (62, 66, 69)), (43, (59, 62, 67))][(i // 8) % 4]
        if i % 2 == 0: b.n("tuba", t, c[0] if i % 4 == 0 else c[0] + (7 if c[0] < 42 else -5), .24, 84); b.n("dr", t, 36, .1, 60)
        else: b.n("bsn", t, [x - 12 for x in c[1][:2]], .16, 66); b.n("dr", t, 38, .1, 44)
        m = [74, None, 74, 78, 76, None, 73, None, 74, 73, 71, None, 69, None, 71, 73][i % 16]
        if m and i >= 4: b.n("tpt", t, m, .2, 62)
        t += .27; i += 1
    b.n("dr", w(4, "Only") - .32, 49, .6, 50); lazy(w(4, "Only") + .05, A[5] - .2, 70, False); b.n("bsn", w(4, "bed") + .2, 45, .3, 80); b.n("bsn", w(4, "bed") + .45, 38, .5, 80)
    for k, p in enumerate((50, 57, 62, 66, 69, 74, 78, 81, 86, 90)): b.n("harp", A[5] + 1.5 + k * .09, p, 2, 66)                          # ask me for anything
    b.n("str", A[5], (50, 57, 62, 66), E[5] - A[5] + .4, 72); b.n("str", A[6] - .15, (55, 59, 62, 67), E[6] - A[6] + .6, 78)
    for k, p in enumerate((79, 83, 86, 91, 86, 83, 86, 91, 95)): b.n("cel", A[6] + .55 + k * .12, p, 1, 66)
    m = w(7, "Move") - .12; b.n("bass", E[7] + .16, 38, .5, 100); b.n("lute", E[7] + .16, (50, 57, 62), .5, 92)                                                                   # silence, then one dry pluck
    a = A[8]; z = w(8, "Alexander") - .25; t = a; i = 0
    while t < z:   # laughter: bassoon, clarinet-like flute and trumpet giggle downwards
        for k, p in enumerate((74, 73, 71, 69)): b.n("bsn", t + k * .11, p - 12, .07, 92); b.n("fl", t + .055 + k * .11, p + 12 - (i % 2) * 2, .06, 82); b.n("tpt", t + k * .11, p, .05, 60)
        b.n("tuba", t, 38 if i % 2 == 0 else 45, .2, 90); b.n("dr", t, 39, .1, 62); t += .54; i += 1
    b.n("str", z + .35, (38, 50, 57, 62), E[8] - z + .5, 58); t = A[9]; i = 0
    for d, c in ((0, (50, 57, 62, 66)), (2.2, (47, 54, 62, 66)), (A[10] - t, (43, 55, 59, 62)), (A[10] - t + 2.2, (45, 52, 61, 64)), (w(10, "Except") - t + .2, (38, 50, 57, 66))): b.n("str", t + d, c, 2.5, 66); b.n("bass", t + d, c[0] - 12 if c[0] > 47 else c[0], 1.6, 70)
    for k, (d, p) in enumerate(((.2, 78), (.9, 76), (1.3, 74), (2.4, 71), (3.1, 74), (3.9, 73))): b.n("fl", t + d, p, .75, 66)
    t = A[10]; [b.n("lute", t + k * .34, p, .6, 62) for k, p in enumerate((67, 71, 74, 71, 67, 71, 74, 71, 66, 69, 74, 69, 78))]
    lazy(A[11] - .1, w(11, "check") - .15, 68); b.n("str", w(11, "check") - .05, (45, 57, 61, 64), 1.5, 62); e = E[11] - .05
    for k, p in enumerate((50, 57, 62, 66, 69, 74)): b.n("lute", e + k * .055, p, 2.4, 84)
    b.n("bass", e, 38, 2.4, 90); b.n("fl", e + .55, 86, 1.6, 62); b.n("cel", e + .9, 90, 1.5, 60); x = b.play()
    put(.05, snore(1.3), .055); put(1.5, whistle(.8, 700, 520), .016); put(2.55, snore(1.3), .045); [put(t_, bird(f), .022, p) for t_, f, p in ((.6, 3300, .5), (.82, 3600, .5), (6.9, 3400, -.5), (7.08, 3200, -.5), (7.26, 3700, -.5), (E[11] + 1.6, 3300, .4), (E[11] + 1.8, 3650, .4))]
    put(A[2] + .45, swish(1.3, 90, 700), .12); [put(A[3] - .5 + k * .24, thud(70, .2, 18), .10, .3 * (-1) ** k) for k in range(3)]; put(w(4, "bow") - .3, swish(.9, 300, 2600), .07); put(A[4] + .2, crowd(2.6), .025); put(w(7, "Move") + .2, swish(.35, 500, 4200), .05); put(w(7, "sun", 0, True) + .15, thud(60, .4, 12), .12); put(w(8, "burst") + .1, crowd(2.0, 300, 2400), .045); put(w(10, "buy") + .1, norm(sum(np.pad(ting(f, .5, 9), (int(k_ * SR), int((1.3 - k_) * SR)))[:int(1.8 * SR)] for k_, f in zip(np.sort(r.uniform(0, 1.2, 14)), r.uniform(2600, 5200, 14)))), .06)
    return x, -15.5
def dionysus():
    """a little army band that takes itself very seriously, and then the rabbits: a galop that runs faster and faster"""
    b = Band(); b.ins("sn", 0, 92, drum=True); b.ins("fife", 72, 84, 80, 80); b.ins("tpt", 56, 84, 48, 80); b.ins("tuba", 58, 94, 64, 70); b.ins("piz", 45, 100, 52, 60); b.ins("clar", 71, 90, 76, 70); b.ins("bsn", 70, 96, 56, 70); b.ins("str", 48, 78, 64, 100); b.ins("tim", 47, 100, 60, 90); b.ins("glo", 9, 56, 92, 90); b.ins("acc", 21, 74, 46, 70); b.ins("cb", 43, 90, 60, 60); w = word
    G = [(43, (62, 67, 71)), (43, (62, 67, 71)), (50, (60, 66, 69)), (43, (62, 67, 71))]; run = [79, 78, 79, 81, 79, 78, 76, 74, 76, 78, 79, 83, 81, 79, 78, 76]
    def galop(a, z, q=.125, v=80, fast=0.):
        t = a; i = 0
        while t < z - .05:
            c = G[(i // 16) % 4]; d = max(.092, q - fast * (t - a))
            if i % 4 == 0: b.n("cb", t, c[0], .12, v + 10); b.n("tuba", t, c[0], .10, v - 6)
            if i % 4 == 2: b.n("piz", t, c[1], .1, v)
            b.n("piz" if i % 2 else "clar", t, run[i % 16] - 12, .09, v + (6 if i % 4 == 0 else -8)); b.n("sn", t, 38, .05, 30 + 14 * (i % 4 == 0)); t += d; i += 1
        return t
    def march(a, z, q=.27, v=76, tune=True):
        t = a; i = 0; m = [67, None, 67, 71, 74, None, 71, None, 72, None, 71, 69, 67, None, 62, None]
        while t < z - .1:
            c = G[(i // 8) % 4]
            if i % 2 == 0: b.n("tuba", t, c[0] if i % 4 == 0 else c[0] - 5, .22, v + 8)
            else: b.n("bsn", t, [x - 12 for x in c[1][:2]], .14, v - 12)
            for k, h in ((0, 0), (.5, 1), (.75, 1)) if i % 2 else ((0, 0),): b.n("sn", t + k * q, 38, .05, (58 if h == 0 else 34))
            if tune and m[i % 16]: b.n("fife", t, m[i % 16] + 12, .22, v); b.n("tpt", t, m[i % 16], .2, v - 12)
            t += q; i += 1
        return t
    galop(.2, w(0, "life") + .1, .135, 82, .004); b.n("tim", w(0, "life") + .25, 43, .5, 96)                                                                                         # running for his life
    b.n("bsn", w(1, "rabbits") + .55, 55, .13, 96); b.n("bsn", w(1, "rabbits") + .72, 50, .13, 92); b.n("bsn", w(1, "rabbits") + .89, 43, .35, 98)
    march(A[2] - .15, E[2] + .1); b.n("piz", A[3] - .05, (55, 62, 67), .3, 80); [b.n("clar", A[3] + k * .16, p, .12, 66) for k, p in enumerate((62, 64, 66, 67, 69, 71, 72, 74))]; b.n("str", w(3, "cages") - .1, (43, 50, 55), 1.2, 66)
    b.n("str", A[4], (43, 55, 58, 62), w(4, "They") - A[4] - .1, 54); [b.n("cb", A[4] + k * .52, 43, .12, 66) for k in range(4)]; galop(w(4, "They") - .05, E[4] + .45, .13, 84, .006)
    t = A[5]; i = 0
    while t < w(5, "Until") - .25:   # the generals laugh
        for k, p in enumerate((79, 78, 76, 74)): b.n("clar", t + k * .10, p, .06, 92); b.n("bsn", t + .05 + k * .10, p - 24, .06, 92); b.n("tpt", t + k * .10, p - 12, .05, 60)
        b.n("tuba", t, 43, .16, 90); t += .47; i += 1
    for a, p in ((w(5, "boots"), 0), (w(5, "legs"), 1), (w(5, "coat"), 2)): b.n("piz", a + .02, [x + p for x in (55, 58, 62)], .25, 90); b.n("cb", a + .02, 43 + p, .3, 94); b.n("tim", a + .02, 43 + p, .4, 70 + 10 * p)          # one step higher each time
    b.n("str", w(5, "Until") - .1, (43, 55, 58), A[6] - w(5, "Until"), 52); b.swell("str", w(5, "Until"), A[6], 60, 118); b.swell("str", A[6], A[6] + .1, 118, 100)
    galop(A[6] - .05, w(6, "split") - .1, .125, 86); t = w(6, "split") - .05
    while t < E[6] + .15: [b.n("sn", t + k * .09, 38, .05, 44 + 22 * (k == 0)) for k in range(3)]; b.n("tim", t, 43, .25, 78); b.n("str", t, (43, 50, 58), .24, 84); t += .29                                       # from both sides
    fanfare(b, A[7] - .02, [(0, 67, .14), (.15, 67, .14), (.30, 67, .14), (.45, 72, .4), (.9, 71, .14), (1.05, 72, .14), (1.2, 74, .75)], 96); b.n("tuba", A[7] + .45, 48, .4, 94); b.n("tuba", A[7] + 1.2, 43, .7, 94); [b.n("sn", A[7] - .02 + d, 38, .05, 74) for d in (0, .15, .3, .45, .9, 1.05, 1.2)]; b.n("sn", A[7] + 1.2, 49, .8, 66)
    galop(A[8] - .05, E[8] + .25, .118, 88, .003); b.n("tim", E[8] + .3, 43, .6, 100); b.n("sn", E[8] + .3, 49, .8, 74)
    t = A[9] - .05; [b.n("clar", t + k * .42, p, .4, 64) for k, p in enumerate((74, 71, 67, 71, 74, 76, 74, 71, 72))]; [b.n("glo", t + .21 + k * .84, p, .8, 56) for k, p in enumerate((79, 83, 86, 83, 79))]; [b.n("piz", t + k * .84, c, .3, 58) for k, c in enumerate(((43, 59, 62), (50, 60, 66), (43, 59, 62), (48, 60, 64), (43, 59, 62)))]        # they are lambs, really
    t = A[10]; [b.n("cb", t + k * .47, 43 if k % 2 == 0 else 50, .2, 62) for k in range(int((E[10] - t) / .47) + 1)]; b.n("str", t, (55, 62, 67), E[10] - t, 52); b.swell("str", t, E[10], 60, 112)
    for k, p in enumerate((67, 71, 74, 79)): b.n("glo", A[11] + .02 + k * .05, p + 12, 1.6, 86)
    b.swell("str", A[12] - .4, A[12] - .3, 100, 88); t = A[12] - .15; i = 0; WZ = [(43, (59, 62, 67)), (43, (59, 62, 67)), (50, (60, 66, 69)), (43, (59, 62, 67))]; M_ = [(0, 74, 2), (2, 71, 1), (3, 74, 2), (5, 79, 1), (6, 78, 2), (8, 76, 1), (9, 74, 3), (12, 71, 1), (13, 74, 1), (14, 79, 2)]; bt = .34
    while t + i * bt < total - 1.7:   # a waltz for dinner
        c = WZ[(i // 3) % 4]; b.n("cb" if i % 3 == 0 else "acc", t + i * bt, c[0] if i % 3 == 0 else c[1], .3 if i % 3 == 0 else .16, 80 if i % 3 == 0 else 58); i += 1
    [b.n("acc", t + a * bt, p, d * bt * .95, 78) for a, p, d in M_]; b.n("acc", total - 1.75, (55, 62, 67, 71, 79), 1.2, 74); b.n("cb", total - 1.75, 43, 1.2, 92); b.n("glo", total - 1.7, (91, 95), 1.2, 60); x = b.play()
    patter = lambda d, n, lo=90, hi=520: norm(sum(np.pad(tap(lo * u, hi * u, .06, 80) * g, (int(k * SR), int(d * SR) - int(k * SR) - int(.06 * SR))) for k, u, g in zip(r.uniform(0, d - .07, n), r.uniform(.7, 1.5, n), r.uniform(.3, 1, n))))
    for a, z, n, g in ((.1, A[1] - .2, 150, .16), (w(4, "They"), E[4] + .5, 90, .17), (w(6, "split"), E[6] + .3, 160, .15), (w(8, "They") - .1, E[8] + .3, 60, .16), (w(12, "He") - 2.0, w(12, "He") - .2, 50, .07)): put(a, patter(z - a, int(n * (z - a) / 2.2)), g)
    whip = lambda: norm(np.concatenate([swish(.26, 500, 6000) * .28, band(N(.16) * np.exp(-T(.16) * 60), 900, 12000)])); put(w(6, "whip") - .15, whip(), .34, .2); put(w(6, "whip") + .42, whip(), .2, -.2)
    put(w(3, "open") - .1, norm(knock(230) + 0), .22, -.3); put(w(3, "open") + .08, knock(260), .20, .1); put(w(3, "open") + .22, knock(240), .2, .35); put(w(8, "carriage", 0, True) + .1, norm(thud(62, .5, 9) + np.pad(tap(200, 1800, .16, 34), (0, int(.5 * SR) - int(.16 * SR)))), .42); [put(E[8] - .75 + k * .21, thud(84, .2, 18), .22, .2 * (-1) ** k) for k in range(5)]
    put(w(5, "generals") + .3, crowd(1.6, 300, 2300), .045); put(A[11] - .02, ting(2093, 2.2, 2), .12); put(w(12, "He") - 2.1, band(N(2.4) * (.6 + .4 * np.sin(2 * np.pi * 7 * T(2.4))), 60, 520) * np.sin(np.pi * T(2.4) / 2.4), .06); [put(w(12, "lettuce") + .25 + k * .15, tap(1400, 6500, .07, 70), .06) for k in range(7)]; put(w(2, "Russia") + .1, thud(44, 1.1, 5), .16)
    return x, -15
MUSIC = dict(davinci=davinci, daedalus=daedalus, diogenes=diogenes, dionysus=dionysus)
if SET != "four": exec(compile(open(f"{HERE}/tunes_{SET}.py").read(), f"tunes_{SET}.py", "exec"))      # other stories, other music: SET=five

DUCK, DUCKFX = [float(x) for x in os.environ.get("DUCK", {"four": ".60,.25", "six": ".76,.55", "seven": ".60,.45"}.get(SET, ".68,.50")).split(",")]      # how far music and sounds step back while somebody speaks
def track():
    v, sr = sf.read(f"{HERE}/work/{ch}_{SET}.flac", dtype="float32"); v = v if v.ndim == 1 else v.mean(1)
    if sr != SR: a, b = tempfile.mktemp(".wav"), tempfile.mktemp(".wav"); sf.write(a, v, sr); subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-ar", str(SR), "-c:a", "pcm_f32le", b]); v, _ = sf.read(b, dtype="float32")
    v = np.pad(v, (0, max(0, M - len(v))))[:M]; loud = lambda x: np.sqrt((x[np.abs(x) > .02] ** 2).mean()); v = v * .125 / loud(v)
    e = np.convolve(np.abs(v), np.ones(4800) / 4800, "same")[::480]; q = np.hanning(61); e = np.convolve(e, q / q.sum(), "same"); e = np.interp(np.arange(M), np.arange(len(e)) * 480, np.clip(e / np.percentile(e, 80), 0, 1))      # where the voice is
    if SET != "four":      # it steps back for whole sentences, not word by word, and comes forward again in every pause
        g = np.convolve(np.abs(v), np.ones(4800) / 4800, "same")[::480]; g = (g > .13 * np.percentile(g, 80)).astype(float); g = np.array([g[max(0, i - 16):i + 17].max() for i in range(len(g))]); q = np.hanning(61); e = np.interp(np.arange(M), np.arange(len(g)) * 480, np.convolve(g, q / q.sum(), "same"))
    m, db = MUSIC[ch](); m = m / np.sqrt((m ** 2).mean()) * .125 * 10 ** (db / 20) * 2.2; 
    if SET == "six":      # the deep strings stay, only what lies where the words are (above 600 Hz) steps far back
        X = np.fft.rfft(m, axis=0); deep = np.fft.irfft(X / np.sqrt(1 + (np.fft.rfftfreq(len(m), 1 / SR) / 600) ** 4)[:, None], len(m), axis=0).astype(np.float32); m = deep * (1 - .25 * e)[:, None] + (m - deep) * (1 - DUCK * e)[:, None]
    else: m = m * (1 - DUCK * e)[:, None]
    wet = hall(np.stack([v, v], 1), .55, 260, 5200)
    x = v[:, None] + .045 * wet + m + fx * (1 - DUCKFX * e)[:, None] + .9 * hall(far, 1.9) * .5 + far * .5; t = np.arange(M) / SR; return np.tanh(x * np.minimum(1, (total - t) / .9)[:, None] * 1.0) * .98
def loudness(w): o = subprocess.run(["ffmpeg", "-hide_banner", "-i", w, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; k = o[o.rindex("Summary:"):]; g = lambda n: float(k[k.index(n) + len(n):].split()[0]); return g("I:"), g("Peak:")
if __name__ == "__main__":
    w = tempfile.mktemp(".wav") if film else arg[0]; raw = tempfile.mktemp(".wav"); sf.write(raw, track(), SR, subtype="FLOAT"); i, _ = loudness(raw); subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"volume={-15 - i:.2f}dB,alimiter=limit=0.80:level=false:attack=3:release=80", "-ar", str(SR), w]); print("loudness %.1f LUFS, peak %.1f dB" % loudness(w), flush=True)
    if film:
        src, out = arg[0], arg[1]; crf = arg[3] if len(arg) > 3 else "18"; tag = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=color_space", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip(); vf = "format=yuv420p" if tag == "bt709" else "scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p"
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", w, "-map", "0:v", "-map", "1:a", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", crf, *(["-x264-params", "aq-mode=3"] if SET == "six" or (SET, ch) == ("seven", "daedalus") else []), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(total), out]); print(out, os.path.getsize(out) // 1000000, "MB")
