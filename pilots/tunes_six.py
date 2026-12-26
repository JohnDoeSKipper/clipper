"""Music and sounds for the three films for grown-ups (SET=six). Read by mix4.py, which brings the voice, the word times and the small sounds.
One piece of music for each channel, the same in every film: it starts with the first word, grows until the story turns, steps back for the part about you, and ends on one long chord. No toys: no bells, no plucked strings, no jokes.
  diogenes  E minor, a low pulse, a high cold voice, a muffled piano                    (dark, a question)
  dionysus  B minor that ends in D major, strings that breathe, a muffled piano         (a life, and what is left of it)
  daedalus  F sharp minor, a precise muted pulse and ticks; the piano belongs to people  (a machine, and the hand that made it)
Sounds are few, soft, close and real: cloth, metal, fire, wood, breath."""
import importlib.util
spec_ = importlib.util.spec_from_file_location("synth", f"{HERE}/synth.py"); Y = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(Y)
DUCK_SIX = .22                       # the music hardly moves under the voice; it is simply quiet
at = lambda i, w, n=0: word(i, w, n) if w else A[i]
def grid(ch, bar, t0=0., t1=None):
    """[(from, to, chord notes, bass)], bar after bar"""
    o = []; t = t0; k = 0
    while t < (t1 or total): o.append((t, min(t + bar, (t1 or total)), *ch[k % len(ch)])); t += bar; k += 1
    return o

# ---------- sounds of real things ----------
def env(d, a=.01, r=.05): t = T(d); return np.minimum(1, t / a) * np.minimum(1, np.maximum(0, d - t) / r)
def cloth(d=.35, lo=500, hi=5200): t = T(d); g = np.interp(t, np.linspace(0, d, 14), np.r_[0, r.uniform(.2, 1, 12), 0]); return norm(band(N(d), lo, hi) * g ** 1.5)
def grain(d, lo, hi, rate, sharp=60):
    """many tiny knocks one after the other: something hard that slides over something rough"""
    x = np.zeros(int(d * SR)); 
    for t in np.sort(r.uniform(0, d - .02, int(d * rate))): n = int(.018 * SR); a = int(t * SR); x[a:a + n] += r.normal(0, 1, n) * np.exp(-np.arange(n) / SR * sharp * 6) * r.uniform(.2, 1)
    return norm(band(x, lo, hi) * env(d, .04, .08))
def metal(f=900, d=1.2, dull=5., spread=(1, 2.41, 3.9, 5.1, 6.8)): t = T(d); return norm(sum(np.sin(2 * np.pi * f * k * (1 + r.uniform(-.004, .004)) * t + r.uniform(0, 6)) * np.exp(-t * dull * (1 + .55 * j)) / (1 + j) for j, k in enumerate(spread)) * np.minimum(1, t / .0015))
def slide(d=.6): return norm(grain(d, 2400, 9000, 420) + .5 * band(N(d), 3000, 8000) * np.sin(np.pi * T(d) / d) ** 2)                                   # a ring on skin
def ringturn(d=.7): x = grain(d, 1800, 7000, 160); m = metal(3100, .25, 30); a = int(.55 * d * SR); x = x * .8; x[a:a + len(m)] += m[:max(0, len(x) - a)] * .5; return norm(x)
def rumble(d=2.6): t = T(d); return norm(band(N(d), 24, 95) * np.minimum(1, t / .08) * np.exp(-t * 1.3) + .35 * band(N(d), 90, 420) * np.exp(-t * 2.4))
def stones(d=1.4, n=16):
    x = np.zeros(int(d * SR))
    for t in np.sort(r.uniform(0, 1, n) ** 1.4 * (d - .12)): y = tap(r.uniform(180, 600), r.uniform(1200, 3600), .10, r.uniform(45, 90)) * r.uniform(.15, 1); a = int(t * SR); x[a:a + len(y)] += y
    return norm(x)
def groan(d=1.3, f=86):
    """a heavy old hinge: a low tone that catches and slips"""
    t = T(d); p = np.cumsum(f * (1 + .16 * np.sin(2 * np.pi * .9 * t) + .05 * np.sin(2 * np.pi * 5.3 * t))) / SR; s = (p % 1) ** 3; return norm(band(s - s.mean(), 120, 1500) * (.55 + .45 * np.sin(2 * np.pi * 2.1 * t)) * np.sin(np.pi * t / d) ** .8 + .25 * band(N(d), 300, 1800) * np.sin(np.pi * t / d))
def fire(d):
    """a small fire: a low flutter and dry cracks"""
    t = T(d); x = .30 * band(N(d), 90, 900) * (1 + .5 * np.interp(t, np.arange(0, d + .2, .11), r.uniform(-1, 1, len(np.arange(0, d + .2, .11)))))
    for u in np.sort(r.uniform(0, d - .06, int(d * 7))): y = tap(900, 7500, .05, r.uniform(110, 260)) * r.uniform(.05, 1) ** 2; a = int(u * SR); x[a:a + len(y)] += y * 1.3
    return norm(x) * env(d, .25, .35)
def breath(d=.55): return norm(band(N(d), 400, 3800) * np.sin(np.pi * T(d) / d) ** 1.6)
def step(hard=False): return norm(thud(70, .20, 24) * .8 + np.pad(tap(300 if not hard else 900, 1500 if not hard else 4000, .06, 80), (int(.010 * SR), int(.20 * SR) - int(.06 * SR) - int(.010 * SR))) * (.35 if not hard else .5))
def rainfall(d): x = band(N(d), 900, 9000) * .5; x += grain(d, 1400, 9000, 90, 30) * .6 * np.abs(band(N(d), 5, 40)).clip(0, 1); return norm(x) * env(d, .3, .4)
def pen(d=.9): t = T(d); return norm(band(N(d), 1800, 7600) * np.clip(np.interp(t, np.arange(0, d + .1, .07), r.uniform(-.3, 1, len(np.arange(0, d + .1, .07)))), 0, 1) ** 1.5)
def scrape(d=1.2): t = T(d); return norm(band(N(d), 1100, 6500) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(58 + 24 * np.sin(2 * np.pi * 1.7 * t)) / SR)) * env(d, .06, .25) + .35 * metal(1450, d, 1.2) * env(d, .2, .3))
def coin(f=3700):                                    # short and dull, a coin on skin and wood: nothing that rings like a toy
    t = T(.22); return norm(sum(np.sin(2 * np.pi * f * k * t + r.uniform(0, 6)) * np.exp(-t * d) * a for k, d, a in ((1.07, 110, 1), (1.25, 120, .8), (2.16, 130, .6), (2.95, 150, .5), (3.63, 160, .35), (4.16, 170, .3))) * np.minimum(1, t / .0008) + tap(900, 6000, .22, 120))
def hum(d, f=100, g=.3): t = T(d); return norm(np.sin(2 * np.pi * f * t) + g * np.sin(2 * np.pi * 2 * f * t) + .15 * np.sin(2 * np.pi * 3 * f * t) + .4 * band(N(d), 80, 500)) * env(d, .15, .25)
def page(d=.5): t = T(d); return norm(band(N(d), 700, 7000) * (np.exp(-((t - .12) / .05) ** 2) + .8 * np.exp(-((t - .34) / .06) ** 2)))
def water(d): t = T(d); x = band(N(d), 500, 5200) * (.7 + .3 * np.interp(t, np.arange(0, d + .1, .05), r.uniform(-1, 1, len(np.arange(0, d + .1, .05))))); return norm(x) * env(d, .25, .3)
def applause(d, n=90):
    """many people clapping, each with their own hands and their own speed"""
    x = np.zeros((int(d * SR), 2), np.float32)
    for _ in range(n):
        f = r.uniform(650, 2300); y = band(r.normal(0, 1, int(.035 * SR)) * np.exp(-np.arange(int(.035 * SR)) / SR * r.uniform(110, 220)), f * .6, f * 1.8); v = r.uniform(.15, 1) ** 1.6; pan = r.uniform(-.8, .8); q = r.uniform(.19, .30); t = r.uniform(0, q)
        while t < d - .05: a = int((t + r.normal(0, .012)) * SR) if t > .05 else int(t * SR); g = v * r.uniform(.7, 1); k = len(x[a:a + len(y)]); x[a:a + k, 0] += y[:k] * g * (1 - max(0, pan)); x[a:a + k, 1] += y[:k] * g * (1 + min(0, pan)); t += q
    t = T(d); voices = sum(band(N(d), f, f * 1.35) * np.interp(t, np.arange(0, d + .3, .23), r.uniform(.2, 1, len(np.arange(0, d + .3, .23)))) for f in (380, 560, 830, 1150, 1500)); x += (norm(voices) * .9)[:, None] * np.abs(x).max() * .8; return x / np.abs(x).max() * env(d, .35, .5)[:, None]
def lay2(a, x, g): i = int(max(0, a) * SR); x = x[:max(0, M - i)]; fx[i:i + len(x)] += (x * g).astype(np.float32)
def muffled(x, fc): f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x, axis=0) / np.sqrt(1 + (f / fc) ** 6).reshape((-1,) + (1,) * (x.ndim - 1)), len(x), axis=0)

# ---------- diogenes ----------
def bows(S_, a, b, n, bass, q, bright):
    """one bar of a real string section, low and dark: double basses, cellos, violas, violins"""
    c = float(np.interp(a, [t for t, _ in bright], [v for _, v in bright])); k = dict(bright=c, wet=.38, players=2)
    S_.bow("bass", a, b, bass if bass > 27 else bass + 12, .36 * q, pan=.25, **k); S_.bow("cello", a, b, n[0] + (12 if n[0] < 41 else 0), .38 * q, pan=.35, **k); S_.bow("viola", a, b, n[2] if n[2] > 47 else n[2] + 12, .28 * q, pan=-.05, **k); S_.bow("section", a, b, n[3] if n[3] > 54 else n[3] + 12, .40 * q, pan=-.4, **k)
def sing(S_, K, g, who="violin", players=2):
    """one slow tune, bowed: K = [(start, end, note), ...]"""
    [S_.bow(who, a, b, p, g * (.85 + .15 * (i % 2)), .45, .55, 7000, -.15 if who == "violin" else .15, players, .5, [(0, .8), (.45, 1), (1, .7)]) for i, (a, b, p) in enumerate(K)]
def diogenes():
    S_ = Y.Score(total, 5); w = at; bar = 4.4; CH = [((40, 47, 54, 55), 28), ((36, 43, 52, 59), 36), ((45, 52, 59, 60), 33), ((35, 47, 54, 57), 35)]; turn, crown, ask, you, last = w(6, "Or"), A[8], A[9], A[11], A[15]; G = grid(CH, bar)
    for a, b, n, bass in G:
        q = np.interp(a, [0, turn, A[7], crown, ask, you, last, total], [.55, .75, 1, 1.15, .7, .62, .75, .6]); S_.pad(a, b, n, .034 * q, [(0, 380), (A[7], 900), (crown, 1700), (ask, 520), (last, 700), (total, 350)], 1.3, 2.4); S_.sub(a, b - .2, bass + (12 if bass < 30 else 0), .070 * q); bows(S_, a, b, n, bass, q, [(0, 2600), (A[7], 4200), (crown, 6500), (ask, 3000), (total, 3000)])
    root = lambda t: CH[int(t / bar) % 4][1] + (12 if CH[int(t / bar) % 4][1] < 34 else 0)
    S_.pulse(A[3], ask, root, bar / 16, [(A[3], .015), (A[7], .06), (crown, .13), (ask, .05)], [(A[3], 170), (A[7], 320), (crown, 560), (ask, 220)]); S_.pulse(you, last, root, bar / 8, [(you, .05), (last, .03)], 210)
    # the high cold voice comes when the question comes
    m = [71, 69, 67, 66, 71, 74, 76, 79]; t = w(6, "Or") - .2; K = []; k = 0; d = max(1.2, (crown - t) / 7)
    while t < crown + 1.0: K.append((t, t + d - .15, m[k % 8])); t += d; k += 1
    sing(S_, K, .22); K = [(you + .4 + i * 2.6, you + 2.9 + i * 2.6, p - 12) for i, p in enumerate((67, 66, 64, 71, 69, 66)) if you + .4 + i * 2.6 < total - 3]; sing(S_, K, .20, "cello")
    for a, p, v in ((.0, 64, 36), (A[1], 59, 32), (A[2], 67, 32), (A[3], 64, 34), (A[4], 66, 30), (A[6], 71, 36), (w(6, "Or"), 59, 34), (ask, 64, 38), (w(9, "It"), 66, 34), (A[10], 71, 36), (w(10, "Give", 1), 67, 34), (w(10, "How"), 66, 36), (you, 52, 44), (A[12], 64, 32), (A[13], 67, 32), (A[14], 59, 36), (last, 64, 36), (w(15, "So"), 66, 34), (w(15, "look"), 71, 36), (E[15] + .15, 52, 46)): S_.felt(a, p, v, .38)
    S_.boom(w(7, "behind"), .30); S_.boom(crown, .34); S_.rise(crown - 2.6, crown, .035); S_.boom(you, .30, 38); S_.air(0, total, .010); x = S_.mix()
    g = w(5, "Gone"); i, j = int((g - .06) * SR), int((g + .75) * SR); q = np.ones(M); q[i:j] = .12; k_ = np.hanning(int(.10 * SR)); q = np.convolve(q, k_ / k_.sum(), "same"); x = x[:M] * q[:len(x), None]       # when he disappears, everything stops for a moment
    put(.05, slide(.95), .10, -.1); put(.95, metal(2600, .5, 16), .035, .1); put(A[1] - .05, rumble(3.2), .42); put(A[1] + .5, stones(1.8, 22), .10, .25); put(w(1, "hollow") - .9, groan(1.5, 74), .10, -.2, far); put(w(1, "dead") - .5, breath(1.4), .030, 0, far); put(w(2, "takes") + .1, metal(2300, .35, 24), .05); put(w(2, "climbs"), cloth(.6, 300, 3600), .07); put(w(2, "climbs") + .3, stones(.8, 7), .05, -.3)
    f0, f1 = A[3] - .05, g - .04; put(f0, fire(f1 - f0), .085, .15); put(g + .55, fire(A[7] - g - .5), .075, .15); put(w(3, "turns"), ringturn(.8), .10); put(w(3, "faces"), metal(2900, .3, 26), .035); put(A[5] + .1, ringturn(.7), .10); put(w(5, "He", 1), ringturn(.6), .11); put(g - .55, np.flip(cloth(.55, 200, 2400) * np.exp(-T(.55) * 5)), .10)
    a, b = A[7] + .1, w(7, "past") - .1; [put(a + (b - a) * k / 4, step(), .11, .12 * (-1) ** k) for k in range(4)]; put(w(7, "past") + .15, groan(1.2, 62), .13, .1, far); put(w(7, "into") + .3, cloth(.8, 700, 5200), .05, .3); put(w(7, "one"), hum(1.4, 55, .5), .05); put(w(7, "behind") + .25, breath(.6), .07, .1)
    put(A[8] + .45, metal(620, 1.6, 4.5), .055); put(w(8, "nobody") - .1, cloth(.7, 200, 1800), .05, 0, far); put(A[9], pen(1.3), .055, .2); put(w(9, "It"), hum(2.0, 60, .2), .02); put(w(10, "How"), ringturn(.8), .07); put(w(10, "tell"), groan(.8, 150), .030, .3, far)
    put(A[12] + .10, scrape(1.15), .125, -.15); put(w(12, "empty"), hum(1.6, 72, .6), .045, .2); [put(w(12, "read") + .1 + .34 * k, tap(300, 2200, .05, 90), .055) for k in range(4)]; put(w(12, "phone"), breath(1.2), .025, .35, far)
    [put(w(13, "much") - .2 + u, coin(f_), .055, p) for u, f_, p in ((0, 3500, -.1), (.16, 4100, .1), (.42, 3800, 0))]; [put(w(13, "kept") + .05 + .42 * k, step(True), .10, .1) for k in range(4)]; put(A[14] - .1, rainfall(min(2.8, last - A[14] + .2)), .040); put(w(14, "facing"), metal(2700, .35, 22), .04); put(last, hum(w(15, "So") - last + .3, 98), .035); put(w(15, "So") + .25, tap(400, 3000, .08, 50), .05)
    return x, -13.0

# ---------- dionysus ----------
JOY = [(0, 66, 1), (1, 66, 1), (2, 67, 1), (3, 69, 1), (4, 69, 1), (5, 67, 1), (6, 66, 1), (7, 64, 1), (8, 62, 1), (9, 62, 1), (10, 64, 1), (11, 66, 1), (12, 66, 1.5), (13.5, 64, .5), (15, 64, 2)]                     # Beethoven, 1824
def orchestra(t0, t1, q=.40):
    """what the hall hears: the hymn from the last movement, strings and low brass"""
    b = Band(); b.ins("str", 48, 110, 64, 100); b.ins("vc", 42, 104, 54, 90); b.ins("br", 60, 92, 74, 95); b.ins("tim", 47, 104, 60, 95); b.ins("ch", 52, 92, 64, 110); t = t0; i = 0
    while t < t1 - .05:
        for a, p, d in JOY:
            u = t + a * q
            if u < t1: b.n("str", u, (p, p + 12), min(d * q * 1.02, t1 - u), 92); b.n("ch", u, (p, p - 12), min(d * q, t1 - u), 80); a % 2 == 0 and b.n("vc", u, (38 if int(a) % 8 < 4 else 45), q * 1.9, 96); a % 4 == 0 and (b.n("br", u, (50, 57, 62) if int(a) % 8 < 4 else (45, 57, 61), q * 3.8, 80), b.n("tim", u, 38, q, 84))
        t += 16 * q
    b.n("str", t1, (50, 57, 62, 66, 74), .7, 112); b.n("br", t1, (38, 50, 57, 62), .7, 110); b.n("tim", t1, 38, .6, 116); b.n("ch", t1, (62, 66, 69, 74), .7, 104); return b.play()
def dionysus():
    S_ = Y.Score(total, 7); w = at; bar = 4.0; CH = [((47, 54, 59, 62), 35), ((43, 50, 59, 62), 31), ((50, 57, 62, 66), 38), ((45, 52, 61, 64), 33)]; stop, seen, turned, wave, you, last = A[5], A[7], w(8, "turns"), w(9, "they"), A[10], A[13]; still = E[5] - .2
    for a, b, n, bass in grid(CH, bar):
        q = np.interp(a, [0, A[1], A[4], stop - .1, stop, A[7], turned, wave, w(9, "So"), you, last, total], [.30, .5, .75, .8, .16, .22, .7, 1.25, 1.2, .75, .85, .7]); S_.pad(a, b, n, .026 * q, [(0, 420), (A[4], 700), (stop, 300), (turned, 700), (wave, 1900), (you, 800), (last, 1000), (total, 500)], 1.2, 2.6); S_.sub(a, b - .2, bass + (12 if bass < 34 else 0), .055 * q); bows(S_, a, b, n, bass, q, [(0, 2600), (turned, 3500), (wave, 9000), (you, 4000), (total, 3500)]); wave - 1 < a < you - 1 and [S_.bow("horn", a, b, p, .20, .9, 1.4, 4000, .1, 2, .5) for p in n[1:3]]
    # strings that rise when they can be seen
    t = turned; m = [66, 69, 71, 74, 73, 74, 78, 81]; K = []; d = max(.95, (you - t) / 8)
    for p in m: K.append((t, t + d - .08, p)); t += d
    sing(S_, K, .34, "violin", 3); sing(S_, [(a, b, p - 12) for a, b, p in K], .30, "viola"); sing(S_, [(a, b, p - 24) for a, b, p in K], .30, "cello")
    # and the hymn, very slowly, on the muffled piano, for the part that is about you
    q = (total - 2.2 - you) / 16.6
    for a, p, d in JOY: S_.felt(you + .25 + a * q, p, 38 if a % 4 else 44, .34, 3.2); a % 4 == 0 and S_.felt(you + .25 + a * q, (50, 45, 47, 43)[int(a) // 4 % 4], 34, .22, 4)
    for a, p, v in ((A[2], 59, 34), (w(2, "insists"), 62, 30), (A[3], 54, 36), (A[6], 59, 34), (w(6, "conducting"), 66, 30), (A[8], 62, 36), (w(8, "takes"), 66, 36), (E[13] + .1, 50, 46), (E[13] + .1, 62, 36)): S_.felt(a, p, v, .38)
    S_.boom(turned + .2, .26, 37); S_.rise(wave - 2.2, wave, .030); S_.air(0, total, .009); x = S_.mix()[:M]
    # the orchestra: we hear it as the hall does, until the voice says that he hears nothing; then through his ears
    o = orchestra(.0, stop + .05); o = o / (np.sqrt((o[:int(4 * SR)] ** 2).mean()) + 1e-9) * np.sqrt((x ** 2).mean()); deaf = w(1, "can't") - .05; t = np.arange(M) / SR; near, dull = muffled(o, 2600), muffled(o, 210); k = np.interp(t, [0, deaf, deaf + .5, A[4] - .3, A[4] + .2, w(4, "throws"), w(4, "crouches"), stop], [1, 1, 0, 0, .55, .55, .12, .30]); lv = np.interp(t, [0, deaf, deaf + .7, A[2], A[2] + .8, A[3], A[4] - .3, A[4] + .3, stop + .1, stop + 1.4, total], [1.15, 1.15, 1.6, .9, .35, .15, .30, 1.0, 1.15, 0, 0]); x = x + ((near * k[:, None] + dull * 1.7 * (1 - k)[:, None]) * lv[:, None])[:len(x)]
    ringing = np.sin(2 * np.pi * 3950 * t) * np.interp(t, [deaf, deaf + .5, A[2] - .2, A[2] + .3], [0, .006, .006, 0]); x += ringing[:, None]
    put(.02, swish(.30, 300, 2600), .09, -.2); put(.55, swish(.32, 300, 2600), .08, .2); put(w(1, "wrote") + .1, pen(.8), .035); [put(A[2] + .2 + .31 * k, step(True), .06, .4 - .2 * k, far) for k in range(5)]; put(w(2, "insists") + .30, norm(thud(95, .35, 14) + .7 * np.pad(page(.3), (0, int(.35 * SR) - int(.3 * SR)))), .22); put(w(2, "doors") - .3, groan(.9, 120), .035, .3, far); put(A[3] - .15, breath(.6), .05, .1); put(A[3] + .2, cloth(.4), .04, -.2)
    put(w(4, "throws") + .05, swish(.42, 250, 2400), .10); put(w(4, "crouches") + .1, cloth(.6, 200, 2200), .08); put(w(4, "turns") + .15, page(.55), .12, .15); put(stop + .75, tap(500, 4200, .06, 60), .05, .3); put(stop + 1.15, tap(300, 2600, .08, 50), .04, -.4)
    t0 = still
    while t0 < A[7] - .3: put(t0, swish(.40, 220, 1900), .075, r.uniform(-.3, .3)); put(t0 + .05, cloth(.35, 300, 3000), .025); t0 += .66                         # only his sleeves are left to hear
    c0, c1 = A[7] - .05, w(7, "He") - .05; ap = applause(c1 - c0 + .5, 110); lay2(c0, ap, .16); ap = applause(A[8] - c1 + 1.0, 80); lay2(c1 - .1, muffled(ap, 190) / (np.abs(muffled(ap, 190)).max() + 1e-9), .13)
    [put(w(8, "walks") + .30 * k, step(True), .075, .35 - .2 * k) for k in range(3)]; put(w(8, "takes") + .15, cloth(.42), .13); put(w(8, "turns") + .1, cloth(.5, 250, 2600), .08); put(w(9, "hats") - .2, swish(.9, 200, 1700), .06); put(w(9, "wave"), norm(sum(np.pad(cloth(.25, 600, 4200), (int(u * SR), int((2.4 - u) * SR)))[:int(2.6 * SR)] for u in r.uniform(0, 2.2, 26))), .06)
    put(w(11, "raise"), breath(1.3), .030, .3); put(w(11, "after") - .1, cloth(.8, 1500, 7000), .022, -.2); put(w(11, "job") - .4, water(1.5) * np.abs(np.sin(2 * np.pi * .7 * T(1.5))), .035, .3); put(A[12], water(E[12] - A[12] + .4), .030, -.2); put(w(13, "Take") + .30, cloth(.42), .14)
    return x, -13.5

# ---------- daedalus ----------
def daedalus():
    S_ = Y.Score(total, 9); w = at; bar = 3.6; CH = [((42, 49, 56, 57), 30), ((38, 50, 57, 61), 38), ((45, 52, 59, 61), 33), ((40, 52, 56, 59), 40)]; look_, loop, hook, fast, man, idea, last = A[2], A[5], A[6], w(7, "And"), A[8], A[10], A[11]; q8 = bar / 12
    for a, b, n, bass in grid(CH, bar):
        g = np.interp(a, [0, look_, loop - .1, loop, hook, fast, man - .1, man, A[9], last, total], [.45, .6, .7, .30, .8, 1.15, 1.2, .5, .7, .8, .6]); S_.pad(a, b, n, .034 * g, [(0, 420), (hook, 900), (fast, 1700), (man, 480), (last, 800), (total, 400)], 1.1, 2.4); S_.sub(a, b - .2, bass + (12 if bass < 34 else 0), .060 * g); bows(S_, a, b, n, bass, g, [(0, 2600), (hook, 3800), (fast, 6500), (man, 3000), (total, 3500)])
    root = lambda t: CH[int(t / bar) % 4][1] + (12 if CH[int(t / bar) % 4][1] < 34 else 0); tone = lambda t: CH[int(t / bar) % 4][0][[1, 2, 3, 2, 1, 3][int(round(t / q8)) % 6]] + 12
    for a, b, g0, g1 in ((0, loop, .05, .10), (hook, man, .10, .16)): S_.pulse(a, b, root, q8 * 2, [(a, g0), (b, g1)], 300); S_.pulse(a, b, tone, q8, [(a, g0 * .5), (b, g1 * .55)], [(a, 700), (b, 1500)], .11, 3)
    for a, p, v in ((0, 66, 34), (look_, 61, 36), (loop, 73, 34), (man, 57, 40), (man + 1.8, 61, 32), (w(8, "It"), 64, 34), (A[9], 66, 38), (w(9, "She"), 61, 34), (w(9, "And"), 69, 36), (idea, 54, 40), (w(10, "Another"), 57, 34), (last, 66, 38), (w(11, "He"), 69, 36), (w(11, "bread"), 73, 36), (w(11, "And"), 61, 40), (E[11] + .15, 54, 46), (E[11] + .15, 66, 36)): S_.felt(a, p, v, .40)
    sing(S_, [(A[9] + .3, A[9] + 2.6, 57), (A[9] + 2.8, idea - .2, 56), (idea, idea + 2.2, 54), (last, last + 2.8, 61), (last + 3.0, last + 5.6, 59), (last + 5.8, total - 1.6, 57)], .24, "cello"); S_.boom(look_ + .1, .26, 40); S_.boom(man, .32, 37); S_.rise(fast, man, .030); S_.air(0, total, .008); x = S_.mix()[:M]
    g = np.ones(M); i, j = int((loop + .05) * SR), int((w(5, "The") - .1) * SR); g[i:j] = .30; k_ = np.hanning(int(.14 * SR)); x = x * np.convolve(g, k_ / k_.sum(), "same")[:len(x), None]                                    # time stands still while the loop is open
    pierce = lambda: norm(np.pad(tap(250, 2600, .07, 60), (0, int(.05 * SR))) + .6 * np.pad(thud(120, .10, 40), (0, int(.02 * SR)))[:int(.07 * SR) + int(.05 * SR)]); tick = lambda: norm(tap(1500, 7500, .035, 170) + .4 * metal(3400, .035, 60)); clack = lambda: norm(tap(500, 4500, .06, 90) + .5 * metal(1300, .06, 50))
    put(w(0, "down") - .05, pierce(), .20); put(w(0, "back") + .1, cloth(.22, 1200, 6500), .06); put(w(0, "tied") + .2, cloth(.30, 700, 5000), .06); put(w(0, "knot") - .05, tick(), .07); put(A[1], hum(1.6, 58, .4), .05); [put(A[1] + .1 + .6 * k, clack(), .07) for k in range(2)]; put(w(1, "never") + .2, cloth(.3, 1500, 7000), .035)
    put(look_ + .05, groan(.9, 66), .08, 0, far); put(w(3, "right") - .1, metal(2500, .7, 9), .025); put(w(3, "goes"), pierce(), .15); put(A[4] + .25, tick(), .06); put(w(4, "bulges"), cloth(.5, 900, 5200), .045); put(w(5, "The"), hum(1.8, 52, .4), .05)
    put(w(6, "hook") - .1, swish(.7, 500, 4200), .055); put(w(6, "catches"), tick(), .11); put(w(6, "wide") - .15, cloth(.35, 700, 5200), .05); put(w(6, "throws") - .05, swish(.8, 350, 3000), .065); put(w(6, "spool") - .1, clack(), .08); put(A[7] + .35, cloth(.3, 1200, 7000), .06); put(w(7, "lock"), tick(), .12)
    # the machine starts, stitch after stitch, until the ticks are one tone
    d = man - fast; u = fast; k = 0
    while u < man - .02:
        p = min(1, (u - fast) / d * 1.6); rate = 1.3 * (90 / 1.3) ** p; g = .13 * (1 - .55 * p); put(u, clack() if rate < 12 else tap(700, 4200, .02, 200), g, .15 * (-1) ** k); u += 1 / rate; k += 1
    put(man, thud(48, 1.2, 4), .20); put(man + .3, pen(.5), .02); put(w(8, "richest"), norm(sum(np.pad(coin(f_), (int(u_ * SR), int((1.2 - u_) * SR)))[:int(1.5 * SR)] for u_, f_ in zip(np.sort(r.uniform(0, 1.0, 9)), r.uniform(2700, 4600, 9)))), .030); [put(w(9, "sewed") + .1 + .5 * k, cloth(.35, 1500, 7000), .030, .3 * (-1) ** k) for k in range(3)]
    put(A[10] + .3, cloth(.8, 250, 2800), .075); put(w(10, "Another") + .3, hum(1.8, 90, .6), .030); put(w(11, "seam"), cloth(.35, 900, 6000), .035); put(w(11, "put") + .35, norm(knock(150, .16) + .4 * metal(900, .16, 30)), .12)
    return x, -13.0
MUSIC.update(diogenes=diogenes, dionysus=dionysus, daedalus=daedalus)
