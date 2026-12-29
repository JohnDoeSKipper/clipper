"""Music and sounds for the three films of round seven (SET=seven): real tunes again, warm and for grown-ups, played by a small acoustic band.
Every channel keeps its own band and its own tune in every film:
  diogenes  nylon guitar, double bass, clarinet, bassoon, a cello, brushes. D minor, dry and a little sly.
  dionysus  a small theatre orchestra and a piano. The tune belongs to the story (here Beethoven's own hymn, 1824, free of rights).
  daedalus  a low marimba, plucked bass, brushes, vibraphone, muted guitar; for people a nylon guitar and a cello. A minor to C major.
The phrases are stretched so that whole bars fit between two turns of the story: the music always arrives with the picture. Sounds of real things come from tunes_six.py."""
exec(compile(open(f"{HERE}/tunes_six.py").read().split("# ---------- diogenes ----------")[0].split('"""', 2)[2], "tunes_six.py (sounds)", "exec"))
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def tone(n): return STEP[n[0]] + n.count("#") - n[1:].count("b") + 12 * (int(n[-1]) + 1)
def tune(s):
    """'D5:2 A4 r C5' -> [(eighth, note, length), ...], length in eighths"""
    o = []; t = 0
    for w in s.split():
        n, _, d = w.partition(":"); d = float(d or 1)
        if n != "r": o.append((t, tone(n), d))
        t += d
    return o, t
CHORDS = {"Dm": (38, (57, 62, 65)), "Dm7": (38, (57, 60, 65)), "G7": (43, (59, 62, 65)), "Bb": (46, (58, 62, 65)), "A7": (45, (55, 61, 64)), "Gm": (43, (58, 62, 67)), "F": (41, (57, 60, 65)), "C": (36, (55, 60, 64)), "Em7b5": (40, (58, 62, 67)),
          "D": (38, (57, 62, 66)), "A": (45, (57, 61, 64)), "G": (43, (59, 62, 67)), "Bm": (35, (59, 62, 66)), "Em": (40, (55, 59, 64)), "F#m": (42, (57, 61, 66)), "D/F#": (42, (57, 62, 69)), "A/C#": (37, (57, 64, 69)),
          "Am": (45, (57, 60, 64)), "Am7": (45, (55, 60, 64)), "F7": (41, (57, 60, 64)), "Cmaj": (36, (59, 64, 67)), "E7": (40, (56, 62, 64)), "Dm9": (38, (60, 64, 65))}

class Group(Band):
    """the band. fit(a, z, bars) gives the length of an eighth so that whole bars end exactly at z"""
    def __init__(s, *names):
        import mido; Band.__init__(s); prog = dict(gtr=(24, 100, 52), bass=(32, 98, 62), cl=(71, 80, 76), bsn=(70, 84, 50), piz=(45, 88, 44), str=(48, 78, 64), vc=(42, 92, 54), vn=(40, 80, 72), harp=(46, 80, 80), vib=(11, 72, 80), mar=(12, 96, 48), pno=(0, 88, 62), hn=(60, 78, 74), tim=(47, 92, 60), fl=(73, 72, 78), mute=(28, 78, 84), br=(61, 74, 70))
        for n in names: p, v, x = prog[n]; s.ins(n, p, v, x, 0)
        s.ins("dr", 0, 80, 64, 0, drum=True); s.ev.append((0, 0, mido.Message("program_change", channel=9, program=40)))      # brushes
    def fit(s, a, z, q=.30): n = max(1, round((z - a) / (8 * q))); return (z - a) / (8 * n), n
    def sing(s, inst, a, line, q, v=72, up=0, legato=.96, end=1e9, swing=0.):
        for t, p, d in tune(line)[0]:
            u = a + (t + (swing if t % 2 == 1 else 0)) * q
            if u < end - .05: s.n(inst, u, p + up, min(d * q * legato, end - u), v + (6 if t % 8 == 0 else 0))
    def low(s, a, z, chart, q, v=78, kind="two", inst="bass"):
        """the double bass under a chart of chords, one chord a bar"""
        C = chart.split(); k = 0
        while a + k * 8 * q < z - .1:
            r0, c = CHORDS[C[k % len(C)]]; nxt = CHORDS[C[(k + 1) % len(C)]][0]; t = a + k * 8 * q; fifth = r0 + 7 if r0 < 43 else r0 - 5
            pat = {"two": ((0, r0, 3.4), (4, fifth, 2.6), (7, nxt + (1 if nxt < r0 else -1), .8)), "walk": ((0, r0, 1.8), (2, c[0] - 12 if c[0] - 12 > 33 else c[0], 1.8), (4, fifth, 1.8), (6, nxt + (1 if nxt < r0 else -1), 1.6)), "one": ((0, r0, 7),), "plain": ((0, r0, 3.6), (4, fifth, 3.4)), "tip": ((0, r0, .7), (3, fifth, .6), (4, r0, .7), (6, r0 + 12 if r0 < 41 else r0, .6))}[kind]
            for b, p, d in pat:
                if t + b * q < z - .05: s.n(inst, t + b * q, p, min(d * q, z - t - b * q), v + (8 if b == 0 else 0))
            k += 1
    def comp(s, a, z, chart, q, v=56, inst="gtr", kind="off"):
        """chords of the guitar between the beats"""
        C = chart.split(); k = 0
        while a + k * 8 * q < z - .1:
            c = CHORDS[C[k % len(C)]][1]; t = a + k * 8 * q
            for b, x, d in {"off": ((2, c, .8), (6, c, .8)), "arp": tuple((i, c[(0, 1, 2, 1, 0, 1, 2, 1)[i]], 1.6) for i in range(8)), "held": ((0, c, 7.6),), "wide": ((0, c[0], 3), (1, c[1], 3), (2, c[2], 5), (4, c[1], 2), (5, c[2], 2))}[kind]:
                if t + b * q < z - .05: s.n(inst, t + b * q, x, min(d * q, z - t - b * q), v - (0 if b == 0 else 6))
            k += 1
    def brush(s, a, z, q, v=40, swing=0., back=True):
        """brushes on a snare drum, a soft tap on two and four"""
        i = 0
        while a + i * q < z - .05:
            t = a + (i + (swing if i % 2 else 0)) * q
            if back and i % 4 == 2: s.n("dr", t, 38, .1, v + 6)
            if i % 2 == 0 or i % 8 in (3, 7): s.n("dr", t, 42 if i % 4 else 51, .1, v - 12)
            if i % 8 == 0: s.n("dr", t, 36, .1, v + 2)
            i += 1
    def held(s, inst, a, z, chart, q, v=50):
        C = chart.split(); k = 0
        while a + k * 8 * q < z - .1: t = a + k * 8 * q; s.n(inst, t, CHORDS[C[k % len(C)]][1], min(8 * q * 1.02, z - t), v); k += 1

def room(x, S_=None, wet=.20, d=1.9, top=5200):
    """the band in a small wooden hall"""
    n = int(d * SR); u = np.arange(n) / SR; h = np.stack([r.normal(0, 1, n) for _ in "lr"], 1) * np.exp(-u * 6.9 / d)[:, None] * np.minimum(1, u / .012)[:, None]; H = np.fft.rfft(h, 2 * n, axis=0); f = np.fft.rfftfreq(2 * n, 1 / SR); H *= (1 / np.sqrt(1 + (f / top) ** 4) * (1 - 1 / np.sqrt(1 + (f / 170) ** 4)))[:, None]; h = np.fft.irfft(H, 2 * n, axis=0)[:n]; h /= np.sqrt((h ** 2).sum(0))
    m = len(x) + n; return (x + wet * np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(h, m, axis=0), m, axis=0)[:len(x)]).astype(np.float32)
def level(x, K): t = np.arange(len(x)) / SR; return x * np.interp(t, [a for a, _ in K], [v for _, v in K])[:, None].astype(np.float32)
def stop(x, a, z, low_=.0, k=.05):
    """the band stops from a to z"""
    q = np.ones(len(x)); q[int(max(0, a) * SR):int(z * SR)] = low_; h = np.hanning(int(k * SR)); return x * np.convolve(q, h / h.sum(), "same")[:, None].astype(np.float32)
def long_(x): return np.pad(x, ((0, max(0, M - len(x))), (0, 0)))[:M]

# ---------- diogenes ----------
SLY = ["r D5 C5 A4:2 C5 A4 G4", "B4:2 A4 G4 F4 G4 A4:2", "r Bb4 A4 F4:2 A4 F4 E4", "E4:2 C#4 E4 G4:2 E4:2", "r D5 C5 A4:2 C5 D5 E5", "F5:2 E5 D5 B4 D5 G4:2", "Bb4 A4 G4 F4 E4 G4 C#5:2", "D5:3 A4 D4:4"]
SLYC = "Dm G7 Bb A7 Dm G7 Bb A7".split()
def sly(i, n): return " ".join(SLY[(i + k) % 8] for k in range(n)), " ".join(SLYC[(i + k) % 8] for k in range(n))
def diogenes():
    """a man with a ring: a guitar that knows more than it says; the band stops dead when he disappears"""
    b = Group("gtr", "bass", "cl", "bsn", "piz", "str", "vc", "harp", "vib", "hn", "tim", "mute"); w = at; SW = .22
    gone, only, pal, king, crown, plato, ask, you, seen, last = w(5, "Gone"), A[6], A[7], w(7, "And"), A[8], A[9], A[10], A[11], A[14], A[15]
    # a ring, a crack, a dead man
    q, n = b.fit(.10, A[3] - .10); m, c = sly(0, n); b.sing("gtr", .10, m, q, 88, 0, swing=SW, end=A[3] - .1); b.comp(.10, A[3] - .1, c, q, 44, "gtr"); b.low(A[1] - .02 if False else .10 + 8 * q, A[3] - .1, " ".join(c.split()[1:] + ["Dm"]), q, 74)
    b.n("str", w(1, "At") - .1, (38, 50, 53), w(1, "It's") - w(1, "At"), 44); b.n("vc", w(1, "And"), 38, 2.2, 60); b.n("bsn", w(1, "dead") - .05, 45, .5, 62); b.n("bsn", w(1, "man") - .05, 38, .9, 66); b.n("harp", w(1, "hollow") - .1, (57, 62, 69), 1.4, 50)
    # by the fire: the whole little band
    q, n = b.fit(A[3] - .1, gone - .06); m, c = sly(0, n); a, z = A[3] - .1, gone - .06; b.low(a, z, c, q, 84, "walk"); b.comp(a, z, c, q, 54); b.brush(a, z, q, 40, SW); b.sing("cl", a, m, q, 70, 0, swing=SW, end=z)
    t = gone + .60; b.n("bsn", t, 38, .22, 78); b.n("bsn", t + .24, 45, .30, 70)
    # an honest man. Or only a watched one
    z = pal - .15; b.n("str", only - .05, (50, 57, 62, 65), w(6, "Or") - only, 50); b.n("gtr", only, (50, 57, 65), 1.8, 60); t = w(6, "Or") - .05; b.n("str", t, (46, 58, 62, 65), (z - t) / 2, 52); b.n("str", t + (z - t) / 2, (45, 55, 61, 64), (z - t) / 2, 56); [b.n("gtr", t + k * (z - t) / 8, tone(p), (z - t) / 8 * .95, 66) for k, p in enumerate("F5 D5 C5 Bb4 A4 G4 E4 C#4".split())]
    # he walks past the guards: on tiptoe, one step after the other
    q, n = b.fit(pal - .1, king - .05, .27); a, z = pal - .1, king - .05; c = " ".join(("Dm Dm Gm A7 Dm Bb Gm A7").split()[:n]); b.low(a, z, c, q, 84, "tip"); b.brush(a, z, q, 34, 0, False)
    for k in range(n * 8): x = CHORDS[c.split()[k // 8]][1]; b.n("piz", a + k * q, x[(0, 2, 1, 2, 0, 2, 1, 2)[k % 8]] + (12 if k % 16 > 7 else 0), .12, 50 + min(24, 2 * k)); k % 8 == 6 and b.n("bsn", a + k * q, x[0] - 12, .4, 66)
    q, n = b.fit(king - .05, crown - .1, .24); a, z = king - .05, crown - .1
    for k in range(n * 8): b.n("piz", a + k * q, (50, 53, 57, 58, 61, 62, 65, 69)[min(7, k * 8 // (n * 8))], .11, 60 + k); k % 2 == 0 and b.n("bass", a + k * q, 38 + (k // 4) % 2, .2, 84)
    b.n("str", a, (38, 50, 57, 58), (z - a) * .6, 56); b.n("str", a + (z - a) * .6, (39, 51, 58, 61), (z - a) * .4, 62); b.swell("str", a, z, 60, 122); b.swell("str", z, z + .1, 122, 96); b.n("cl", w(7, "behind") - .05, 82, .16, 72); b.n("cl", w(7, "behind") + .18, 81, .9, 64)
    # the crown sits, and nobody saw a thing
    t = crown - .05; [b.n("hn", t + d, p, l, 84) for d, p, l in ((0, (50, 57), .28), (.30, (50, 57), .14), (.46, (53, 62), .62), (1.15, (57, 65), .9))]; b.n("tim", t, 38, .4, 90); b.n("tim", t + .46, 38, .4, 96); b.n("tim", t + 1.15, 41, .6, 90); b.n("bass", t, 38, .5, 92); b.n("bass", t + 1.15, 41, .8, 88); b.n("str", t, (50, 57, 62, 65), 1.1, 72); b.n("str", t + 1.15, (53, 57, 60, 65), 1.2, 74)
    t = w(8, "And") - .05; [b.n("gtr", t + k * .23, tone(p), .3, 68 - 4 * k) for k, p in enumerate("Bb4 A4 G4 F4 E4 C#4".split())]; b.n("bsn", w(8, "thing") - .02, 38, .5, 70)
    # Plato
    q, n = b.fit(plato - .1, ask - .1, .33); a, z = plato - .1, ask - .1; m, c = sly(4, n); b.sing("gtr", a, m, q, 76, 0, end=z); b.low(a, z, c, q, 62, "one"); b.held("vc", a, z, c, q, 34); b.sing("vc", a, "D4:8 " + "F4:4 D4:4 " + "Bb3:4 C#4:4 " + "D4:8", q, 62, end=z)
    # the worst man and the best man play the same tune, one after the other, then together
    q, n = b.fit(ask - .1, you - .15, .30); a, z = ask - .1, you - .15; m, c = sly(0, n); b.low(a, z, c, q, 80, "walk"); b.comp(a, z, c, q, 50); b.brush(a, z, q, 34, SW); b.sing("bsn", a, m, q, 80, -24, swing=SW, end=w(10, "Give", 1) - .1 if n > 2 else z); b.sing("cl", w(10, "Give", 1) - .1, sly(0, n)[0], q, 72, 0, swing=SW, end=w(10, "How") - .1); u = w(10, "How") - .05; b.sing("cl", u, SLY[4] + " " + SLY[6], q, 70, 0, end=z); b.sing("bsn", u, SLY[4] + " " + SLY[6], q, 76, -24, end=z)
    # and you: the same guitar, but today
    b.n("vib", you - .02, (62, 69, 77), 2.2, 66); b.n("bass", you - .02, 38, 1.4, 86); q, n = b.fit(A[12] - .12, seen - .12, .27); a, z = A[12] - .12, seen - .12; c = " ".join("Dm Dm Bb Bb Gm Gm A7 A7".split()[:n]) if n >= 8 else " ".join("Dm Bb Gm A7 Dm Bb Gm A7".split()[:n]); b.low(a, z, c, q, 84, "tip"); b.brush(a, z, q, 40, .0); b.comp(a, z, c, q, 46, "gtr", "arp")
    for k in range(n): x = CHORDS[c.split()[k]][1]; b.n("vib", a + (8 * k + 3) * q, x[2] + 12, 1.1, 54); b.n("vib", a + (8 * k + 6) * q, x[1] + 12, .9, 48); k % 2 and b.n("mute", a + (8 * k + 7) * q, x[0], .14, 60)
    # the stone was facing in
    b.n("str", seen - .1, (46, 53, 58, 62), last - seen, 54); b.n("vc", seen - .1, 46, last - seen, 56); [b.n("gtr", seen + k * .30, tone(p), .32 if k < 5 else 1.4, 66) for k, p in enumerate("D5 C5 Bb4 A4 F4 D4".split())]
    q, n = b.fit(last - .05, E[15] + .15, .32); a, z = last - .05, E[15] + .15; m, c = sly(8 - n if n < 8 else 0, n); b.sing("gtr", a, m, q, 80, 0, end=w(15, "hand") - .05); b.low(a, z, c, q, 70); b.held("str", a, z, c, q, 46); b.n("cl", w(15, "alone") - .05, 69, .5, 56); e = w(15, "hand") + .05; b.n("gtr", e, (50, 57, 62, 64), 2.6, 78); b.n("bass", e, 38, 2.4, 84); b.n("vc", e, 38, 2.2, 60); b.n("harp", e + .35, (74, 81), 1.8, 44)
    x = long_(room(b.play(), wet=.22)); x = stop(x, gone - .05, gone + .52)
    if os.environ.get("BAND"): return x, -14
    put(.05, slide(.95), .10, -.1); put(.95, metal(2600, .5, 16), .035, .1); put(A[1] - .05, rumble(3.2), .40); put(A[1] + .5, stones(1.8, 22), .10, .25); put(w(1, "hollow") - .9, groan(1.5, 74), .10, -.2, far); put(w(2, "takes") + .1, metal(2300, .35, 24), .05); put(w(2, "climbs"), cloth(.6, 300, 3600), .07); put(w(2, "climbs") + .3, stones(.8, 7), .05, -.3)
    put(A[3] - .05, fire(gone - A[3]), .085, .15); put(gone + .55, fire(pal - gone - .5), .075, .15); put(w(3, "turns"), ringturn(.8), .10); put(w(3, "faces"), metal(2900, .3, 26), .035); put(A[5] + .1, ringturn(.7), .10); put(w(5, "He", 1), ringturn(.6), .11); put(gone - .55, np.flip(cloth(.55, 200, 2400) * np.exp(-T(.55) * 5)), .10)
    [put(pal + .03 + .30 * k, step(), .09 * .9 ** k, .12 * (-1) ** k) for k in range(7)]; put(w(7, "past") + .15, groan(1.2, 62), .12, .1, far); put(w(7, "into") + .3, cloth(.8, 700, 5200), .05, .3); put(w(7, "behind") + .25, breath(.6), .07, .1)
    put(crown + .45, metal(620, 1.6, 4.5), .055); put(plato, pen(1.3), .055, .2); put(w(10, "How"), ringturn(.8), .07); put(w(12, "scratched") - .2, scrape(1.15), .12, -.15); [put(w(12, "read") + .1 + .34 * k, tap(300, 2200, .05, 90), .055) for k in range(4)]; put(w(12, "phone"), breath(1.2), .025, .35, far)
    [put(w(13, "much") - .2 + u, coin(f_), .055, p) for u, f_, p in ((0, 3500, -.1), (.16, 4100, .1), (.42, 3800, 0))]; [put(w(13, "kept") + .05 + .42 * k, step(True), .09, .1) for k in range(4)]; put(w(14, "facing"), metal(2700, .35, 22), .04)
    return x, -14.0
MUSIC.update(diogenes=diogenes)

# ---------- dionysus ----------
HYMN = "F#4:2 F#4:2 G4:2 A4:2 A4:2 G4:2 F#4:2 E4:2 D4:2 D4:2 E4:2 F#4:2 {end}"                                            # Beethoven, 1824. One bar = 8 eighths
HYMN1, HYMN2 = HYMN.format(end="F#4:3 E4 E4:4"), HYMN.format(end="E4:3 D4 D4:4"); HYMN3 = "E4:2 E4:2 F#4:2 D4:2 E4:2 F#4 G4 F#4:2 D4:2 E4:2 F#4 G4 F#4:2 E4:2 D4:2 E4:2 A3:4"
HC1, HC2, HC3 = "D A D A", "D A Bm D", "A7 D/F# A7 A"
def transpose(line, f):
    """the hymn with other notes: f changes every midi number"""
    return [(t, f(p), d) for t, p, d in tune(line)[0]]
MINOR = {66: 65, 67: 67, 69: 69, 64: 64, 62: 62}
def hall_band(t0, t1, q, loud=1.):
    """what the hall hears: the hymn from the last movement, strings, wind and kettle drums"""
    b = Group("str", "vn", "vc", "bass", "cl", "bsn", "hn", "tim", "fl"); a = t0; k = 0
    while a < t1 - .1:
        line, ch_ = ((HYMN1, HC1), (HYMN2, HC2))[k % 2]
        for t, p, d in tune(line)[0]:
            u = a + t * q
            if u < t1 - .06: x = min(d * q * .97, t1 - u); b.n("str", u, (p, p + 12), x, 84 * loud); b.n("vn", u, p + 12, x, 70 * loud); b.n("cl", u, p, x, 62 * loud); b.n("fl", u, p + 12, x, 54 * loud)
        b.low(a, min(t1, a + 32 * q), ch_, q, 84 * loud, "plain"); b.held("hn", a, min(t1, a + 32 * q), ch_, q, 58 * loud); [b.n("vc", a + i * 4 * q, CHORDS[c][0], 4 * q, 78 * loud) for i, c in enumerate([c for c in ch_.split() for _ in "ab"]) if a + i * 4 * q < t1 - .1]; [b.n("tim", a + i * 8 * q, 38 if i % 2 == 0 else 45, .5, 78 * loud) for i in range(4) if a + i * 8 * q < t1 - .1]
        a += 32 * q; k += 1
    for i, p in (("str", (50, 57, 62, 66, 74)), ("hn", (50, 57, 62)), ("bass", 38), ("tim", 38), ("vn", (78, 81)), ("cl", 74)): b.n(i, t1, p, .75, 104 * loud)      # the last chord
    return room(b.play(), wet=.30, d=2.2)
def dionysus():
    """the hymn is always there: loud in the hall, dull in his ears, on tiptoe behind his back, and at last where he can see it"""
    b = Group("piz", "bsn", "cl", "str", "vc", "vn", "bass", "harp", "hn", "tim", "fl"); S_ = Y.Score(total, 7); w = at; deaf, vienna, aside, beats, stop_, on, back, girl, turned, wave, you, last = w(1, "can't"), A[2], A[3], A[4], word(5, "ends", 0, True) - .1, w(5, "And"), A[7], A[8], w(8, "turns"), w(9, "they"), A[10], A[13]
    minor = lambda p: {66: 65}.get(p, p)      # the same hymn, in minor, on tiptoe
    q, n = b.fit(vienna - .05, beats - .15, .27); a, z = vienna - .05, beats - .15; c = " ".join(("Dm A7 Dm A7 Dm A7 Bb Dm").split()[:n]); b.low(a, z, c, q, 74, "tip", "piz")
    for k in range(math.ceil(n / 4)):
        for t, p, d in transpose((HYMN1, HYMN2)[k % 2], minor):
            u = a + (k * 32 + t) * q
            if u < z - .1: b.n("bsn", u, p - 12, .16, 80); b.n("piz", u, p + 12, .12, 66); d >= 2 and t % 4 == 2 and b.n("cl", u + q, p + 12, .10, 48)
    b.n("harp", aside - .05, (69, 74), 1.2, 46); b.n("cl", w(3, "Look", 1) - .06, 81, .22, 70)
    # he keeps going: nothing is left of the hymn but a few notes in the air
    for t, p in zip(np.linspace(on + .1, back - .7, 7), (66, 66, 67, 69, 69, 67, 66)): b.n("cl", t, p + 12, .55, 46)
    b.n("vn", on, 86, back - on, 26); b.n("bass", w(6, "He's") if any(x[0].startswith("He's") for x in L[6]["words"]) else A[6], 38, 2.4, 60); b.n("vc", w(6, "conducting") - .05, (45, 50), 1.7, 46)
    # behind him: the hall. He has no idea
    b.n("str", back - .05, (38, 50, 57, 62), w(7, "He") - back, 60); b.swell("str", back - .1, w(7, "He") - .1, 70, 124); b.swell("str", w(7, "He") - .05, w(7, "He"), 90, 90); b.n("bsn", w(7, "idea") - .05, 50, .22, 72); b.n("bsn", w(7, "idea") + .2, 45, .5, 66)
    # a girl of twenty
    q, n = b.fit(girl - .05, turned - .1, .30); a, z = girl - .05, turned - .1; c = " ".join("D D/F# G A Bm G A A".split()[:n]); b.comp(a, z, c, q, 58, "harp", "arp"); b.sing("fl", a, "A4:3 D5 F#5:4 E5:3 D5 B4:4 D5:3 C#5 B4:2 A4:2 F#4:4 E4:4 A4:8", q, 66, 0, end=z); b.low(a, z, c, q, 56, "one"); b.held("vc", a, z, c, q, 34)
    # everybody: the hymn, big and slow, where he can see it
    q, n = b.fit(turned, you - .1, .34); c = (HC1 + " " + HC2 + " " + HC3 + " " + HC2).split(); a, z = turned, you - .1; mel = tune(HYMN1 + " " + HYMN2 + " " + HYMN3 + " " + HYMN2)[0]; mel = [(t, p, d) for t, p, d in mel if t < n * 8]
    for t, p, d in mel:
        u = a + t * q; x = min(d * q * 1.0, z - u); up = u > wave - .1
        if u < z - .1: b.n("str", u, (p, p + 12) if up else p, x, 84 if up else 66); b.n("vn", u, p + 12, x, 80 if up else 52); up and b.n("hn", u, p, x, 62); S_.bow("violin", u, u + x, p + 12, .26 if up else .16, .10, .35, 9000, -.2, 3, .55); S_.bow("cello", u, u + x, p - 12, .22, .12, .4, 6000, .25, 2, .5)
    b.low(a, z, " ".join(c[:n]), q, 86, "plain"); [b.n("vc", a + k * 8 * q, CHORDS[x][0], 8 * q, 74) for k, x in enumerate(c[:n])]; [b.n("tim", u, 38, .6, v) for u, v in ((turned, 60), (wave, 104), (w(9, "They", 1) - .05, 88), (w(9, "Hundreds") - .05, 96))]; b.swell("str", turned, wave, 78, 118); b.swell("str", w(9, "So"), you - .1, 118, 66); [b.n("harp", wave - .6 + k * .07, p, 1.6, 62) for k, p in enumerate((50, 57, 62, 66, 69, 74, 78, 81))]
    # behind your back: a piano, and nobody listens
    q = (last - .1 - you) / (8 * max(1, round((last - .1 - you) / (8 * .36)))); a = you - .05; bars = round((last - .1 - you) / (8 * q)); C2 = (HC1 + " " + HC2 + " " + HC3 + " " + HC2).split()
    for t, p, d in tune(HYMN1 + " " + HYMN2 + " " + HYMN3 + " " + HYMN2)[0]:
        if t < bars * 8: S_.felt(a + t * q, p, 44 if t % 8 else 50, .44, d * q + .9, .42, 3600)
    for k in range(bars): r0, x = CHORDS[C2[k]]; S_.felt(a + k * 8 * q, r0 + 12 if r0 < 38 else r0, 40, .30, 8 * q, .42, 3000); [S_.felt(a + (8 * k + 2 + 2 * i) * q, x[i], 32, .22, 5 * q, .45, 2800) for i in range(3)]; S_.bow("cello", a + k * 8 * q, a + (k + 1) * 8 * q, r0 + 12 if r0 < 45 else r0, .17, .7, .8, 4000, .2, 2, .5)
    e = w(13, "sleeve") + .05; S_.bow("cello", last - .1, e, 57, .20, .8, .6, 4500, .2, 2, .5); [S_.felt(last - .05 + k * (e - last) / 7, p, 44, .42, 1.6, .42, 3600) for k, p in enumerate((64, 66, 67, 66, 64, 62, 61))]; [S_.felt(e, p, 46, .40, 4, .45, 3400) for p in (38, 50, 57, 62, 66)]; [S_.bow(i, e - .1, total - .4, p, .20, .5, 1.2, 5000, x, 2, .55) for i, p, x in (("cello", 50, .2), ("viola", 57, -.1), ("violin", 66, -.3))]
    y = long_(S_.mix()); x = long_(room(b.play(), wet=.26, d=2.2)); lv = lambda k: np.sqrt((k[np.abs(k).max(1) > .004] ** 2).mean()) + 1e-9; x = x / lv(x) * .10 + y / lv(y) * .085
    # the orchestra on the stage: as the hall hears it, until the voice says that he hears nothing; then through his ears
    o = long_(hall_band(.05, stop_, (stop_ - .05) / (8 * round((stop_ - .05) / (8 * .22))) if False else .215)); o = o / lv(o) * .12; t = np.arange(M) / SR; dull = muffled(o, 210); k = np.interp(t, [0, deaf, deaf + .5, beats - .3, beats + .1, w(4, "crouches") - .1, w(4, "crouches") + .3, w(4, "turns"), w(4, "turns") + .4, stop_], [1, 1, 0, 0, 1, 1, .15, .15, 1, 1]); lv2 = np.interp(t, [0, deaf, deaf + .6, vienna - .5, vienna, beats - .3, beats, A[5] - .3, A[5] + .1, stop_ - .1, stop_ + .1, stop_ + .7, stop_ + 1.3, total], [1.1, 1.1, 1.5, 1.2, 0, 0, 1.15, 1.15, .42, .42, .85, .85, 0, 0]); x = x + ((o * k[:, None] + dull * 1.6 * (1 - k)[:, None]) * lv2[:, None]).astype(np.float32)
    ringing = np.sin(2 * np.pi * 3950 * t) * np.interp(t, [deaf, deaf + .5, vienna - .5, vienna], [0, .005, .005, 0]); x += ringing[:, None].astype(np.float32)
    if os.environ.get("BAND"): return x, -14
    put(.02, swish(.30, 300, 2600), .09, -.2); put(.55, swish(.32, 300, 2600), .08, .2); put(w(1, "wrote") + .1, pen(.8), .035); put(w(2, "insists") + .30, norm(thud(95, .35, 14) + .7 * np.pad(page(.3), (0, int(.35 * SR) - int(.3 * SR)))), .20); put(aside - .15, breath(.6), .05, .1)
    put(w(4, "throws") + .05, swish(.42, 250, 2400), .10); put(w(4, "crouches") + .1, cloth(.6, 200, 2200), .08); put(w(4, "turns") + .15, page(.55), .12, .15); put(stop_ + 1.1, tap(500, 4200, .06, 60), .05, .3)
    t0 = E[5] - .2
    while t0 < back - .3: put(t0, swish(.40, 220, 1900), .075, r.uniform(-.3, .3)); put(t0 + .05, cloth(.35, 300, 3000), .025); t0 += .66                         # only his sleeves are left to hear
    c0, c1 = back - .05, w(7, "He") - .05; ap = applause(c1 - c0 + .5, 110); lay2(c0, ap, .15); ap = applause(girl - c1 + 1.0, 80); lay2(c1 - .1, muffled(ap, 190) / (np.abs(muffled(ap, 190)).max() + 1e-9), .13)
    [put(w(8, "walks") + .30 * k, step(True), .075, .35 - .2 * k) for k in range(3)]; put(w(8, "takes") + .15, cloth(.42), .12); put(turned + .1, cloth(.5, 250, 2600), .08); put(w(9, "hats") - .2, swish(.9, 200, 1700), .06); put(w(9, "wave"), norm(sum(np.pad(cloth(.25, 600, 4200), (int(u * SR), int((2.4 - u) * SR)))[:int(2.6 * SR)] for u in r.uniform(0, 2.2, 26))), .06)
    put(w(11, "raise"), breath(1.3), .028, .3); put(w(11, "after") - .1, cloth(.8, 1500, 7000), .022, -.2); put(w(11, "job") - .4, water(1.5) * np.abs(np.sin(2 * np.pi * .7 * T(1.5))), .032, .3); put(A[12], water(E[12] - A[12] + .4), .028, -.2); put(w(13, "Take") + .30, cloth(.42), .13)
    return x, -14.0
MUSIC.update(dionysus=dionysus)

# ---------- daedalus ----------
RIFF = ["A3 C4 E4 r G4 E4 r D4", "C4 r A3 C4 r F4 E4 r", "C4 E4 G4 r B4 G4 r E4", "D4 r B3 D4 r G4 F#4 r"]; RC = "Am7 F7 Cmaj G"
KNOT = "E5:3 D5 C5:2 A4:2 C5:3 B4 A4:4 G4:3 A4 B4:2 E5:2 D5:4 B4:4"                                      # the tune of the channel
HUNT = "E4:2 G4 A4 C5:4 B4:2 A4 G4 E4:4 F4:2 A4 C5 E5:3 D5 C5:2 B4:2 G4:4"; HC = "Cmaj Em F7 G"
CHORDS.update({"Em": (40, (55, 59, 64))})
def daedalus():
    """a clever machine in a warm room: it walks, looks underneath, holds its breath, runs, and then a man thinks of somebody else"""
    b = Group("mar", "bass", "vib", "mute", "gtr", "piz", "vc", "cl", "str", "hn", "harp"); S_ = Y.Score(total, 9); w = at; knot, imp, look_, needle, loop, hook, fast, man, girl, idea, last = w(0, "knot"), A[1], A[2], A[3], A[5], A[6], w(7, "And"), A[8], A[9], A[10], A[11]
    def groove(a, z, q, i0=0, v=0, full=True, inst="mar", up=0):
        """the riff; whole bars from a to z"""
        n = max(1, round((z - a) / (8 * q)))
        for k in range(n):
            t = a + k * 8 * q; j = (i0 + k) % 4; b.sing(inst, t, RIFF[j], q, 74 + v, up, .8, end=z - .03); c = RC.split()[j]; b.low(t, t + 8 * q, c, q, 86 + v, "tip")
            if full: b.brush(t, t + 8 * q, q, 40 + v); b.n("mute", t + 2 * q, CHORDS[c][1], .10, 56 + v); b.n("mute", t + 6 * q, CHORDS[c][1], .10, 60 + v)
        return n
    q, n = b.fit(.08, knot - .06, .262); groove(.08, knot - .06, q, 0, 0, True); b.n("vib", knot - .03, (64, 69, 76), 1.7, 74); b.n("bass", knot - .03, 45, .9, 90); b.n("harp", knot, (81, 88), 1.2, 44)
    q, n = b.fit(imp - .05, look_ - .25, .262); a, z = imp - .05, look_ - .25; b.low(a, z, " ".join(RC.split()[k % 4] for k in range(n)), q, 82, "tip"); b.brush(a, z, q, 32, back=False); [b.n("mute", a + (8 * k + i) * q, CHORDS[RC.split()[k % 4]][1][i % 3], .10, 60) for k in range(n) for i in (1, 3, 4, 6)]; b.sing("cl", a + 8 * q * max(0, n - 2), "r:2 E5:2 D5 C5 r A4 C5:2 B4:4", q, 56, 0, end=z)
    # under the table
    t = look_ - .10; [b.n("bass", t + k * .13, p, .14, 84) for k, p in enumerate((45, 43, 41, 40))]; b.n("str", t + .5, (40, 52, 59), needle - t - .5, 48); b.n("vc", t + .5, 40, needle - t - .4, 66)
    q, n = b.fit(needle - .05, loop - .1, .275); a, z = needle - .05, loop - .1; c = " ".join((RC + " " + RC + " " + RC).split()[:n]); b.low(a, z, c, q, 74, "two"); b.brush(a, z, q, 30, back=False); b.sing("vib", a, KNOT, q, 66, 0, end=z); b.comp(a, z, c, q, 40, "gtr", "arp")
    # the thousandth of a second
    t = loop - .06; b.n("vib", t, (72, 76, 83), hook - t, 64); [b.n("harp", t + .10 + k * .16, p, 2.0, 46) for k, p in enumerate((69, 72, 76, 83, 88))]; b.n("str", t, (57, 64, 72), hook - t, 40); S_.bow("violin", t, hook - .2, 88, .10, .8, .6, 7000, 0, 2, .7); b.n("bass", w(5, "entire") - .05, 41, 1.2, 70); b.n("bass", w(5, "around") - .05, 43, 1.0, 74)
    # the hook: every move is a hit
    q, n = b.fit(hook - .05, A[7] - .05, .245); groove(hook - .05, A[7] - .05, q, 0, 6, True); [(b.n("mar", w(6, x) - .02, p, .25, 98), b.n("piz", w(6, x) - .02, p, .2, 86)) for x, p in (("catches", (57, 64, 69)), ("pulls", (60, 67, 72)), ("throws", (64, 69, 76)))]; b.n("str", hook, (45, 57, 64), A[7] - hook, 44); b.swell("str", hook, A[7], 60, 118)
    t = A[7] - .04; b.n("mar", t, (45, 57, 64), .3, 96); b.n("bass", t, 33, .5, 96); b.n("str", t, (45, 52, 57), 1.0, 60); u = w(7, "lock") - .03; b.n("mar", u, (48, 60, 67, 76), .5, 104); b.n("bass", u, 36, .9, 100); b.n("vib", u, (67, 72, 76), 1.3, 80); b.n("str", u, (48, 55, 64), fast - u, 58)
    d = .250; t = fast - .04; k = 0
    while t < man - .10:      # faster and faster, until it is one sound
        j = (k // 8) % 4; c = CHORDS[RC.split()[j]]; b.n("mar", t, c[1][(0, 1, 2, 1, 0, 2, 1, 2)[k % 8]] + (12 if k % 8 == 5 else 0), .12, 72 + min(30, k)); k % 2 == 0 and b.n("bass", t, c[0] + (12 if k % 4 == 2 and c[0] < 41 else 0), .12, 88); b.n("dr", t, 42, .05, 36 + min(30, k)); k % 4 == 2 and b.n("dr", t, 38, .1, 48 + min(30, k)); t += d; d = max(.095, d * .958); k += 1
    b.n("str", fast, (45, 57, 64, 69), man - fast - .08, 56); b.swell("str", fast - .05, man - .12, 56, 126); b.swell("str", man - .08, man - .05, 84, 84); b.n("hn", man - 1.6, (57, 64), 1.5, 58)
    # Walter Hunt: a guitar, a cello, a room
    q, n = b.fit(man + .05, girl - .1, .33); a, z = man + .05, girl - .1; c = " ".join(HC.split()[k % 4] for k in range(n)); b.sing("gtr", a, HUNT, q, 80, 0, end=z); b.comp(a, z, c, q, 42, "gtr", "wide"); b.low(a, z, c, q, 62, "one"); S_.bow("cello", a, a + (z - a) * .5, 48, .16, .9, .8, 4000, .2, 2, .5); S_.bow("cello", a + (z - a) * .5, z, 53, .17, .7, .9, 4000, .2, 2, .5)
    # the daughter
    q, n = b.fit(girl - .05, idea - .3, .32); a, z = girl - .05, idea - .3; c = " ".join("Am7 Em F7 Cmaj Dm7 Am7 F7 G".split()[:n]); b.sing("cl", a, "E5:3 D5 C5:2 B4:2 G4:3 A4 B4:4 A4:3 C5 E5:2 D5:2 C5:4 E5:4 F5:3 E5 D5:4 C5:3 B4 A4:4 A4:3 B4 C5:2 E5:2 D5:8", q, 58, 0, end=z); b.comp(a, z, c, q, 50, "gtr", "arp"); b.low(a, z, c, q, 60, "one"); [S_.bow("cello", a + k * 8 * q, a + (k + 1) * 8 * q, CHORDS[x][0] + (12 if CHORDS[x][0] < 40 else 0), .15, .7, .8, 4000, .2, 2, .5) for k, x in enumerate(c.split())]
    # another man made a fortune
    t = idea - .05; b.n("gtr", t, (45, 52, 57, 60), 2.0, 62); b.n("vc", t, 45, 1.6, 60); u = w(10, "Another") - .05; [b.n("hn", u + d_, p, l, 72) for d_, p, l in ((0, 60, .14), (.18, 60, .14), (.36, 64, .30), (.72, 67, .8))]; [b.n("bass", u + d_, p, .3, 82) for d_, p in ((0, 48), (.36, 43), (.72, 36))]; b.n("mar", w(10, "fortune") - .02, (60, 64, 67, 72), .7, 74)
    # the seam on your sleeve: the machine once more, slowly
    q, n = b.fit(last - .05, w(11, "He") - .1, .29); a, z = last - .05, w(11, "He") - .1; [b.sing("mar", a + k * 8 * q, RIFF[k % 4], q, 62, 0, .9, end=z) for k in range(n)]; b.low(a, z, " ".join(RC.split()[k % 4] for k in range(n)), q, 70, "two"); b.brush(a, z, q, 26, back=False)
    e = w(11, "down") + .02; q, n = b.fit(z, e, .33); a = z; c = " ".join((HC + " " + HC).split()[8 - n if n < 8 else 0:][:n]); b.sing("gtr", a, HUNT + " " + HUNT, q, 74, 0, end=e - .05); b.comp(a, e, c, q, 40, "gtr", "wide"); b.held("str", a, e, c, q, 40); [S_.bow("cello", a + k * 8 * q, a + (k + 1) * 8 * q, CHORDS[x][0] + (12 if CHORDS[x][0] < 40 else 0), .20, .6, .8, 4500, .2, 2, .5) for k, x in enumerate(c.split())]
    b.n("gtr", e, (48, 55, 60, 64), 2.6, 74); b.n("bass", e, 36, 2.2, 88); b.n("vib", e + .30, (67, 76), 2.0, 52); b.n("mar", e, (48, 55), .6, 66); S_.bow("cello", e, total - .5, 48, .20, .3, 1.2, 4500, .2, 2, .5)
    y = long_(S_.mix()); x = long_(room(b.play(), wet=.20, d=1.7)); lv = lambda k: np.sqrt((k[np.abs(k).max(1) > .004] ** 2).mean()) + 1e-9; x = x / lv(x) * .10 + y / lv(y) * .055
    if os.environ.get("BAND"): return x, -14
    pierce = lambda: norm(np.pad(tap(250, 2600, .07, 60), (0, int(.05 * SR))) + .6 * np.pad(thud(120, .10, 40), (0, int(.02 * SR)))[:int(.07 * SR) + int(.05 * SR)]); tick = lambda: norm(tap(1500, 7500, .035, 170) + .4 * metal(3400, .035, 60)); clack = lambda: norm(tap(500, 4500, .06, 90) + .5 * metal(1300, .06, 50))
    put(w(0, "down") - .05, pierce(), .20); put(w(0, "back") + .1, cloth(.22, 1200, 6500), .06); put(w(0, "tied") + .2, cloth(.30, 700, 5000), .06); put(knot - .05, tick(), .07); [put(imp + .1 + .6 * k, clack(), .07) for k in range(2)]; put(w(1, "never") + .2, cloth(.3, 1500, 7000), .035)
    put(look_ + .05, groan(.9, 66), .08, 0, far); put(w(3, "goes"), pierce(), .15); put(A[4] + .25, tick(), .06); put(w(4, "bulges"), cloth(.5, 900, 5200), .045)
    put(w(6, "hook") - .1, swish(.7, 500, 4200), .055); put(w(6, "catches"), tick(), .11); put(w(6, "wide") - .15, cloth(.35, 700, 5200), .05); put(w(6, "throws") - .05, swish(.8, 350, 3000), .065); put(w(6, "spool") - .1, clack(), .08); put(A[7] + .35, cloth(.3, 1200, 7000), .06); put(w(7, "lock"), tick(), .12)
    d = man - fast; u = fast; k = 0
    while u < man - .02: p = min(1, (u - fast) / d * 1.6); rate = 1.3 * (90 / 1.3) ** p; put(u, clack() if rate < 12 else tap(700, 4200, .02, 200), .13 * (1 - .55 * p), .15 * (-1) ** k); u += 1 / rate; k += 1
    put(man, thud(48, 1.2, 4), .18); put(w(8, "richest"), norm(sum(np.pad(coin(f_), (int(u_ * SR), int((1.2 - u_) * SR)))[:int(1.5 * SR)] for u_, f_ in zip(np.sort(r.uniform(0, 1.0, 9)), r.uniform(2700, 4600, 9)))), .030); [put(w(9, "sewed") + .1 + .5 * k, cloth(.35, 1500, 7000), .030, .3 * (-1) ** k) for k in range(3)]
    put(idea + .3, cloth(.8, 250, 2800), .07); put(w(11, "seam"), cloth(.35, 900, 6000), .035); put(w(11, "put") + .35, norm(knock(150, .16) + .4 * metal(900, .16, 30)), .11)
    return x, -13.5
MUSIC.update(daedalus=daedalus)
