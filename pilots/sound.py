"""Soundtrack of a style pilot: narration, a quiet music bed and the channel's own sounds.
python pilots/sound.py <pilot> <silent.mp4> <out.mp4>"""
import json, os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../engine"))
import soundfile as sf
SR = 48000
rng = np.random.default_rng(4)
pilot, video, out = sys.argv[1:4]
ch, look = pilot.split("_")
src = pilot if look in ("full", "blossom") else ch
S = json.load(open(f"{HERE}/work/{src}.json"))
L = [l["start"] for l in S["lines"]]; E = [l["end"] for l in S["lines"]]; total = S["total"]
word = lambda li, w: next(x[1] for x in S["lines"][li]["words"] if w in x[0].lower())
N = int(total * SR)
fx = np.zeros((N, 2), np.float32); bed = np.zeros((N, 2), np.float32)
T = lambda d: np.arange(int(d * SR)) / SR


def put(buf, t, x, gain=1.0, pan=0.0):
    a = int(max(0, t) * SR); x = x[:max(0, N - a)]
    if x.ndim == 1:
        x = np.stack([x * min(1, 1 - pan), x * min(1, 1 + pan)], 1)
    buf[a:a + len(x)] += x * gain


def band(x, lo, hi):  # smooth band-pass in the frequency domain
    f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x)
    return np.fft.irfft(X * (1 / (1 + (f / hi) ** 6)) * (1 - 1 / (1 + (f / max(lo, 1)) ** 6)), len(x))


norm = lambda x: (x / max(1e-9, np.abs(x).max())).astype(np.float32)
noise = lambda d: rng.normal(0, 1, int(d * SR))


def pluck(f, d=2.4, bright=.5, seed=0):  # plucked string (Karplus-Strong), one period at a time
    p = int(SR / f); r = np.random.default_rng(seed); y = np.zeros(int(d * SR) + p); s = r.uniform(-1, 1, p)
    for _ in range(int(2 + (1 - bright) * 8)):
        s = .5 * (s + np.roll(s, 1))
    y[:p] = s; k = .996 ** (220 / f * .5)
    for a in range(p, len(y) - p, p):
        q = y[a - p:a]; y[a:a + p] = k * .5 * (q + np.concatenate([[y[a - p - 1] if a > p else 0], q[:-1]]))
    t = np.arange(len(y)) / SR
    return norm(y * np.minimum(1, t / .002) * np.minimum(1, (t[-1] - t) / .2))


def cello(f, d, a=.5):
    t = T(d); ph = 2 * np.pi * np.cumsum(f * (1 + .005 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t - .5, 0, 1))) / SR
    x = sum(np.sin(k * ph) / k ** 1.25 for k in range(1, 14)); x = band(x, 60, 1300) + band(noise(d), 300, 1800) * .015
    return norm(x * np.minimum(1, t / a) * np.minimum(1, (d - t) / (d * .4)))


def pad(notes, d):
    t = T(d); x = 0
    for j, f in enumerate(notes):
        for det in (-.4, 0, .5):
            x = x + (.6 + .4 * np.sin(2 * np.pi * (.06 + .013 * j) * t + j * 1.7 + det)) * (np.sin(2 * np.pi * (f + det) * t + j) + .2 * np.sin(4 * np.pi * (f + det) * t))
    return norm(x * np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / 2.0))


swish = lambda d=.5, lo=400, hi=3500: norm(band(noise(d), lo, hi) * np.sin(np.pi * T(d) / d) ** 2)
def thud(f=60, d=.5): t = T(d); return norm(np.sin(2 * np.pi * (f * t + 40 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / .11) + band(noise(d), 80, 900) * np.exp(-t / .02) * .35)
def knock(): t = T(.35); return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / q) for f, a, q in ((148, 1, .06), (311, .6, .035), (620, .35, .02))) + band(noise(.35), 300, 3000) * np.exp(-t / .006) * .5)
def ting(f=3100, d=.7): t = T(d); return norm(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (q * d)) for m, a, q in ((1, 1, .28), (1.51, .6, .2), (2.13, .45, .14), (2.98, .25, .09))))
def click(f=1900): t = T(.08); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t / .006) + noise(.08) * np.exp(-t / .003))
def coins(t0, t1, n, g=.05):
    for q in np.sort(rng.uniform(t0, t1, n)): put(fx, q, ting(rng.uniform(2700, 4800), rng.uniform(.25, .7)), g * rng.uniform(.4, 1), rng.uniform(-.6, .6))
def sea(level):
    t = np.arange(N) / SR; x = norm(band(noise(total + 1)[:N], 90, 900)); y = norm(band(noise(total + 1)[:N], 900, 5000)); sw = .55 + .45 * np.sin(2 * np.pi * t / 4.3) ** 3
    k = np.interp(t, [0, L[2], E[3], L[4], total], [.5, .7, 1.4, .45, .5]); put(fx, 0, (x * .8 + y * .35 * sw) * sw * k, level)
def creak(d=.8, f=210): t = T(d); return norm(band(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * np.sin(2 * np.pi * 1.1 * t)) * .12) / SR)) , 200, 1600) * np.sin(np.pi * t / d))


def loop(t0, t1, x, gain, pan=0.0):  # a steady sound that swells in and dies away
    k = np.resize(x, int(max(.1, t1 - t0) * SR)); t = np.arange(len(k)) / SR; put(fx, t0, k * np.minimum(1, t / .3) * np.minimum(1, (t[-1] - t) / .3), gain, pan)
def bell(f, d=2.2): return ting(f, d)
def rice_boil(d): x = np.zeros(int(d * SR)); [x.__setitem__(slice(a, a + 1200), x[a:a + 1200] + np.sin(2 * np.pi * np.cumsum(np.linspace(f, f * 1.9, 1200)) / SR) * np.hanning(1200) * g) for a, f, g in zip(rng.integers(0, len(x) - 1300, int(d * 26)), rng.uniform(240, 900, int(d * 26)), rng.uniform(.2, 1, int(d * 26)))]; return norm(x)


if look in ("full", "blossom"):
    import full_sound
    full_sound.score(ch if look == "full" else pilot, globals())
elif ch == "davinci":  # solo piano, as on the channel today
    import fetch, piano
    fetch.ensure_piano()
    m = next(m for m in json.load(open(os.path.join(fetch.ROOT, "catalog/music.json"))) if m["id"] == "satie-gymnopedie-1")
    p = m["play"]; bed = piano.render(fetch.ensure_score(m), total, eighth_bpm=p["bpm"] * .92, pickup=p["pickup"], bar=p["bar"])[:N]
    if look == "a":
        w = S["lines"][1]["words"]
        for a in (L[1] - .1, w[1][1] + .45, w[3][1] + .45): put(fx, a, swish(.4, 1500, 6000), .06)
        put(fx, L[2] + .3, swish(E[2] - L[2], 250, 1600), .14); put(fx, L[3] + .1, swish(.9, 700, 3800), .13); put(fx, L[4] + .15, swish(.3, 900, 5000), .13); put(fx, L[4] + .3, ting(2350, 1.6), .09); put(fx, L[5], swish(2.6, 200, 1500), .08); put(fx, word(5, "never") + .2, ting(1760, 2.2), .05)
    else:
        put(fx, .12, click(900), .3); put(fx, .2, norm(np.sin(2 * np.pi * 100 * T(1.2)) * np.exp(-T(1.2) / .4)), .03); put(fx, .6, swish(.9, 200, 1200), .08)
        for a in (word(0, "hook"), word(1, "wire"), word(1, "loop"), L[3], L[4]): put(fx, a, ting(2650, .9), .07); put(fx, a, click(2500), .08)
        put(fx, word(5, "never") + .2, ting(1320, 2), .05)
    put(fx, E[5] + .5, ting(1568, 2.4), .06)
elif ch == "diogenes":
    put(bed, 0, pad([73.4, 110, 146.8, 174.6], total), .8)
    for a, f, d in ((L[0], 73.4, 5), (L[2], 69.3, 5), (L[3], 65.4, 4.5), (L[4], 73.4, 5), (L[5] - .1, 55, 5.4)): put(bed, a, cello(f, min(d, total - a)), .75)
    sea(.055); t = T(1.1); put(fx, 0, norm(band(noise(1.1), 60, 700) * np.exp(-((t - .28) / .16) ** 2)), .34)   # the lantern catches
    for a in (L[1], L[2] + 1, L[4] + .5): put(fx, a, creak(), .025)
    st = (L[5] - L[4]) * .072
    for k in range(10): put(fx, L[4] + .1 + k * st * .8, swish(.16, 500, 2500), .05, (k % 5 - 2) * .2)
    put(fx, L[5] - .05, thud(48, .9), .3)
elif ch == "theseus":  # style tests: a lyre over low strings, the sea, oars, creaking wood, hammers
    put(bed, 0, pad([73.4, 110, 146.8, 220], total), .55); sc = [146.8, 174.6, 196, 220, 261.6, 293.7, 349.2, 392]; b = .34
    for a, f in zip(L, (73.4, 87.3, 98, 65.4, 73.4)): put(bed, a, cello(f, min(4.6, total - a)), .7)
    for i in range(int((L[4] - .8) / b)):
        if i % 8 != 7: put(bed, .3 + i * b, pluck(sc[[0, 3, 5, 4, 2, 5, 6, 3][i % 8] + (1 if (i // 8) % 2 else 0)], 2.0, .5, i % 8), .34 if i % 4 else .5, (i % 5 - 2) * .14)
    sea(.075); q = .3
    while q < total - .6: put(fx, q, swish(.75, 250, 1500), .045, -.2); q += 2.513
    for a in (.5, L[1] + 1.4, L[3] + .4, L[3] + 2.1, L[4] + .6): put(fx, a, creak(.9, 190), .022)
    for i, a in enumerate(np.arange(L[1] + .7, L[2] - .3, .62)): put(fx, a, knock(), .16, .3 * (-1) ** i); put(fx, a + .13, knock(), .1, .3 * (-1) ** i)
    for i, a in enumerate(np.linspace(L[2] + .2, L[3] - .6, 26)): put(fx, a, knock(), .075 + .05 * (i % 3 == 0), rng.uniform(-.6, .6))
    for i, a in enumerate(np.linspace(L[3] + .8, L[4] - .6, 16)): put(fx, a, knock(), .08, rng.uniform(-.5, .5))
    put(fx, L[3] - .1, swish(1.2, 250, 1800), .08); put(fx, L[4] - .1, thud(50, 1.0), .22); put(fx, E[4] + .45, pluck(146.8, 2.4, .6, 2), .16); put(fx, E[4] + .45, pluck(293.7, 2.4, .6, 4), .1)
elif ch == "dionysus":  # a kora-like harp, a low drum, three knocks
    sc = [146.8, 164.8, 196, 220, 246.9, 293.7, 329.6, 392, 440]; b = .31
    for i in range(int((total - 1.6) / b)):
        a = 1.2 + i * b
        if word(4, "fell") - .25 < a < word(4, "fell") + 1.0: continue   # the music stops when the price falls
        n = [0, 3, 5, 4, 2, 5, 7, 4][i % 8] + (1 if (i // 8) % 2 else 0)
        put(bed, a, pluck(sc[n], 1.8, .55, i % 8), .34 if i % 4 else .5, (n - 4) * .1)
        if i % 8 == 0: put(bed, a, pluck(sc[0] / 2, 2.4, .3, 3), .55); put(bed, a, thud(62, .5), .35)
        if i % 8 == 5: put(bed, a, thud(78, .3), .18)
    if look == "a":
        for a in (.1, .42, .74): put(fx, a, knock(), .5)
        put(fx, .95, swish(1.4, 300, 2600), .15); put(fx, L[2] - .1, swish(.6, 200, 1500), .12)
        for a in (word(3, "officials"), word(3, "courtiers"), word(3, "almost")): put(fx, a + .1, knock(), .14)
        put(fx, word(4, "fell") + .4, thud(46, 1.2), .6); coins(word(4, "fell") + .45, word(4, "fell") + 1.3, 26, .07); put(fx, E[5] + .45, swish(1.0, 300, 2600), .13)
        for i in range(12): put(fx, np.interp(i, [0, 11], [word(4, "twelve"), E[4]]), knock(), .1)
        for i in range(9): put(fx, L[1] + .3 + i * .55, creak(.35, 300), .012)
    else:
        for i in range(16): put(fx, .15 + i * .14, swish(.12, 1800, 7000), .035)
        put(fx, word(4, "fell") - .1, swish(E[4] - word(4, "fell") + .2, 1200, 6000), .06)
        for i in range(12): put(fx, np.interp(i, [0, 11], [word(4, "twelve"), E[4]]), pluck(392, .5, .8, i), .06)
    coins(word(2, "gave"), word(2, "gave") + 1.4, 18, .05); coins(word(3, "officials"), E[3], 34, .035); coins(L[5], E[5], 14, .025)
    put(fx, E[5] + .6, pluck(146.8, 2.4, .6, 2), .2); put(fx, E[5] + .6, pluck(293.7, 2.4, .6, 4), .14)
else:
    b = .3; ch_ = [[196, 246.9, 293.7, 392], [174.6, 220, 261.6, 349.2], [164.8, 196, 246.9, 329.6], [146.8, 220, 293.7, 370]]
    for i in range(int((total - 1) / b)):
        c = ch_[(i // 8) % 4]; put(bed, .2 + i * b, pluck(c[[0, 2, 1, 3, 2, 1, 3, 2][i % 8]] * 2, .7, .3 if look == "a" else .15, i % 8), .4 if i % 4 else .6, (i % 3 - 1) * .3)
        if i % 8 == 0: put(bed, .2 + i * b, pluck(c[0] / 2, 2.2, .2, 9), .8)
    sw = word(0, "switch"); put(fx, sw + .1, click(1500), .5); put(fx, sw + .16, click(800), .3)
    if look == "a":
        for i in range(9): put(fx, .15 + i * .17, swish(.15, 2200, 8000), .07)
        put(fx, sw + .2, swish(1.3, 300, 4000), .12)
    else:
        for i in range(7): put(fx, .05 + i * .15, swish(.13, 900, 5000), .1); put(fx, .1 + i * .15, knock(), .035)
    put(fx, L[1] - .05, swish(.8, 300, 2500), .12); put(fx, L[1] + .1, click(1100), .2)
    hum = T(E[5] - word(2, "electricity")); h = norm(np.sin(2 * np.pi * 100 * hum) + .4 * np.sin(2 * np.pi * 200 * hum) + .2 * np.sin(2 * np.pi * 300 * hum)) * np.minimum(1, hum / .5) * np.minimum(1, (hum[-1] - hum) / .6); put(fx, word(2, "electricity"), h, .022)
    put(fx, word(2, "becomes") + .1, thud(80, .6), .3); q = L[3]
    while q < L[5] - .2: put(fx, q, click(1300), .04); q += .21
    for i in range(12): put(fx, L[5] + .2 + i * .22, swish(.2, 200, 900), .05)
    put(fx, E[5] + .46, thud(70, .4), .55); put(fx, E[5] + .46, knock(), .3)

# ---- mix: voice first, music well under it, a breath of the same room on everything
v, vr = sf.read(f"{HERE}/work/{src}.flac", dtype="float32"); v = np.interp(np.linspace(0, len(v) - 1, int(len(v) * SR / vr)), np.arange(len(v)), v)[:N]; v = np.pad(v, (0, N - len(v)))
v = band(v, 60, 15000); rv = np.sqrt((v[np.abs(v) > .02] ** 2).mean()); v = v * (.13 / rv); v = np.tanh(v * 1.1) / 1.1
bed = np.pad(bed, ((0, N - len(bed)), (0, 0))).astype(np.float64); rm = np.sqrt((bed ** 2).mean()); env = np.convolve(np.abs(v), np.ones(int(.05 * SR)) / int(.05 * SR), "same")[::480]; k = np.hanning(61); env = np.convolve(env, k / k.sum(), "same"); env = np.interp(np.arange(N), np.arange(len(env)) * 480, np.clip(env / np.percentile(env, 85), 0, 1))
bed *= .13 * 10 ** (-13 / 20) / rm; bed *= (1 - .45 * env)[:, None]
ir = band(noise(.9), 200, 5000) * np.exp(-T(.9) / .16); ir /= np.sqrt((ir ** 2).sum()); wet = np.fft.irfft(np.fft.rfft(v + fx.mean(1), N + len(ir)) * np.fft.rfft(ir, N + len(ir)))[:N]
mix = v[:, None] + fx * .9 + bed + .045 * wet[:, None]; fade = np.minimum(1, (total - np.arange(N) / SR) / .7)[:, None]; mix = mix * fade
tmp = out + ".wav"; sf.write(tmp, (np.tanh(mix) * .98).astype(np.float32), SR)
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", tmp, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out]); os.remove(tmp)
print(f"{out}: {total}s, voice {20*np.log10(np.sqrt((v[np.abs(v)>.02]**2).mean())):.1f} dB, music {20*np.log10(np.sqrt((bed**2).mean())):.1f} dB, effects peak {20*np.log10(np.abs(fx).max()):.1f} dB")
