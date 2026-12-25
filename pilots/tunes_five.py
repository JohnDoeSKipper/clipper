"""Music and sounds for the three films of round five. Read by mix4.py (SET=five), which brings the orchestra, the sounds and the word times.
Every channel keeps the instruments of its approved film: diogenes a plucked guitar, a music box and soft strings; dionysus a little army band; daedalus marimba, plucked bass and small clicks."""
import math
seg = lambda t, a, b: min(1., max(0., (t - a) / (b - a)))
soft_ = lambda x: x * x * (3 - 2 * x)
def steps(a, b, n, g=.10, pan=0., f=70, to=None):
    for i in range(n): put(a + (b - a) * i / max(1, n - 1), thud(f, .2, 20), g, pan + .12 * (-1) ** i, to)
def creak(d=.35, f=520): t = T(d); return norm(band(N(d) * (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(38 + 30 * t / d) / SR))), f, f * 4) * np.sin(np.pi * t / d) ** .7)
def pop(f=420, d=.10): t = T(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * t / d)) / SR) * np.exp(-t * 34) * np.minimum(1, t / .002)
def crickets(d): t = T(d); return norm(np.sin(2 * np.pi * 4300 * t) * np.maximum(0, np.sin(2 * np.pi * 23 * t)) ** 2 * (np.sin(2 * np.pi * 1.15 * t) > .1) + .6 * np.sin(2 * np.pi * 3750 * t) * np.maximum(0, np.sin(2 * np.pi * 19 * t)) ** 2 * (np.sin(2 * np.pi * .83 * t + 1) > .25)) * np.sin(np.pi * t / d) ** .4
def clink(f=2600, d=.16): return norm(sum(np.sin(2 * np.pi * f * k * T(d)) * np.exp(-T(d) * (30 + 14 * j)) / (j + 1) for j, k in enumerate((1, 1.53, 2.31, 3.7))))

def diogenes():
    """a music box for the secret in the box, a guitar for the town; the strings only come when somebody comes running"""
    b = Band(); w = word
    for n, p, v, x, rev in (("box", 10, 92, 80, 90), ("gtr", 24, 100, 50, 70), ("bass", 32, 92, 62, 40), ("piz", 45, 92, 44, 60), ("str", 48, 74, 64, 105), ("cel", 8, 70, 92, 95), ("vc", 42, 86, 54, 90), ("cl", 71, 78, 76, 80), ("bsn", 70, 92, 58, 70), ("harp", 46, 84, 88, 95), ("hn", 60, 64, 48, 95), ("tim", 47, 92, 62, 90), ("fl", 73, 70, 78, 95)): b.ins(n, p, v, x, rev)
    b.ins("dr", 0, 70, drum=True); D, Bm, G, A7, Em, Fs = (38, (57, 62, 66)), (35, (59, 62, 66)), (43, (59, 62, 67)), (45, (57, 61, 64)), (40, (59, 64, 67)), (42, (57, 61, 66))
    TUNE = [74, None, 78, 81, None, 79, 78, None, 76, None, 74, 76, 78, None, None, None, 79, None, 78, 76, None, 74, 71, None, 73, None, 74, 76, 74, None, None, None]
    def tune(a, z, q=.32, v=74, inst="box", k0=0):
        i = 0
        while a + i * q < z: p = TUNE[(i + k0) % 32]; p and b.n(inst, a + i * q, p, q * 2.2, v); i += 1
    def stroll(a, z, q=.32, v=70, mel=None, ch=(D, G, Bm, A7)):
        i = 0
        while a + i * q < z - .08:
            t = a + i * q; c = ch[(i // 8) % len(ch)]
            if i % 4 == 0: b.n("bass", t, c[0] + (7 if i % 8 == 4 and c[0] < 43 else 0), .5, v + 8)
            if i % 4 == 2: b.n("gtr", t, c[1], .42, v - 12)
            if i % 4 == 3: b.n("gtr", t, c[1][2] + 12 * (i % 16 == 7), .28, v - 18)
            if mel and TUNE[i % 32]: b.n(mel, t, TUNE[i % 32], .55, v - 4)
            i += 1
    # a box, and what is in it
    tune(.10, A[1] - .25, v=78); [b.n("gtr", .10 + k * 1.28, c, 1.2, 56) for k, c in enumerate(((50, 57, 62), (50, 57, 62), (47, 54, 62)))]
    for k, p in enumerate((62, 66, 69, 74, 78, 81, 86)): b.n("harp", w(0, "nobody") + .02 + k * .075, p, 1.6, 60)
    t = A[1] - .08; [b.n("piz", t + k * .24, p, .12, 78) for k, p in enumerate((50, 57, 56, 57, 50, 57))]; b.n("bsn", t + .02, 38, .3, 74); b.n("cel", w(1, "beetle"), (86, 90), 1.2, 64)
    stroll(w(1, "That's") - .06, A[2] - .3, v=66); b.n("cl", w(1, "anyway") + .05, 78, .16, 70); b.n("cl", w(1, "anyway") + .24, 74, .4, 64)
    # the town
    stroll(A[2] - .12, w(2, "a", 1) - .2, v=74, mel="fl"); [b.n("cel", w(2, "And") + .55 + .34 * k, p, 1.2, 62) for k, p in enumerate((81, 86, 90))]
    b.n("bsn", w(2, "beetle"), 50, .22, 90); b.n("bsn", w(2, "beetle") + .26, 45, .22, 84); b.n("bsn", w(2, "beetle") + .52, 38, .5, 92)
    # how's your beetle?
    a = A[3]; [b.n("piz", a + k * .27, p, .12, 72) for k, p in enumerate((62, 64, 66, 69))]; b.n("cl", w(3, "beetle", 0, True) + .06, 81, .2, 62)
    b.n("bsn", w(3, "Fine", 0, True) + .06, 50, .16, 84); b.n("piz", w(3, "Yours") + .02, (69, 73), .14, 74); b.n("cl", w(3, "Yours", 0, True) + .05, 81, .22, 60); b.n("bsn", w(3, "Fine", 1, True) + .06, 50, .16, 86); b.n("bsn", w(3, "Fine", 1, True) + .30, 38, .3, 84)
    # night
    t = A[4] - .10; b.n("str", t, (47, 54, 59, 62), 2.7, 54); b.n("str", t + 2.65, (43, 50, 59, 62), 2.4, 58); [b.n("cel", t + .15 + k * .42, p, 1.3, 58) for k, p in enumerate((78, 74, 71, 74, 78, 83, 81, 78, 74, 71, 67, 71))]; b.n("vc", t + .2, 35, 2.4, 60); b.n("vc", t + 2.65, 43, 2.3, 60)
    # maybe, maybe, maybe
    a = A[5]; [b.n("piz", a + k * .21, p, .1, 72) for k, p in enumerate((59, 62, 66, 62))]; b.n("bsn", w(5, "button") + .02, 47, .2, 82); t = w(5, "Maybe", 1) - .10
    for k in range(4): [b.n("box", t + k * .465 + j * .06, p + (0, 2, 4, 7)[k], .6, 72) for j, p in enumerate((74, 78, 81, 86))]
    t = w(5, "Maybe", 2); b.n("piz", t - .05, 62, .1, 60); b.n("vc", t + .55, 38, 1.7, 58)                                   # and nothing in it
    # nobody would ever find out
    a = A[6] - .05; z = w(6, "beetle") - .30; i = 0
    while a + i * .24 < z: b.n("piz", a + i * .24, (50, 57, 53, 57)[i % 4] if a + i * .24 < w(6, "They'd") - .1 else (50, 57, 54, 57)[i % 4], .1, 66 + min(18, i)); i += 1
    b.n("str", a, (50, 57, 62, 65), w(6, "They'd") - a, 50); b.n("cl", a + .5, 77, 1.1, 56); b.n("cl", a + 1.7, 74, .8, 54); k = w(6, "beetle"); b.n("bsn", k, (38, 50), .3, 92); b.n("piz", k, (62, 66, 69), .2, 86); b.n("cel", k, 86, 1, 66)
    # the man who made the town
    a = A[7] - .15; b.n("tim", a + .55, 38, 1.6, 88); b.n("str", a, (38, 45, 50, 57), 2.6, 62); b.swell("str", a, a + 1.9, 48, 112); b.n("hn", a + .75, (50, 57), 1.9, 72); b.n("hn", a + 2.3, (54, 62), 1.6, 74); b.n("vc", a + .1, 38, 3.4, 78); [b.n("harp", a + 1.0 + k * .10, p, 2, 58) for k, p in enumerate((50, 57, 62, 66, 69, 74, 78, 81))]
    a = w(7, "Because") - .1; b.swell("str", a - .05, a, 100, 100); b.n("str", a, (55, 59, 62, 67), 1.75, 62); [b.n("cel", w(7, "head") - .15 + k * .08, p, 1.4, 66) for k, p in enumerate((79, 83, 86, 91))]
    a = w(7, "And") - .06; b.n("str", a, (47, 53, 59, 62), E[7] + .55 - a, 60); b.n("vc", a, 35, 2.0, 78); b.n("tim", w(7, "pain") - .16, 35, .5, 96); b.n("tim", w(7, "pain") + .12, 35, .4, 76); b.n("tim", w(7, "pain") + .74, 35, .5, 92); b.n("tim", w(7, "pain") + 1.02, 35, .4, 70)
    # it hurts
    a = A[8]; b.n("cl", w(8, "hurts") + .05, 77, .30, 74); b.n("cl", w(8, "hurts") + .34, 74, .7, 66); b.n("gtr", a - .05, (50, 57, 62), 1.2, 52); t = w(8, "And") - .05; [b.n("piz", t + k * .22, p, .1, 70) for k, p in enumerate((50, 52, 54, 55, 57, 59, 61, 62, 64, 66)) if t + k * .22 < w(8, "up")]; b.n("bsn", w(8, "check") + .10, 45, .16, 84); b.n("bsn", w(8, "check") + .32, 38, .4, 82)
    # so how?
    a = A[9] - .05; [b.n("box", a + k * .36, p, .9, 70) for k, p in enumerate((74, 78, 81, 79, 78, 76))]; b.n("str", a, (52, 59, 64, 67), 2.0, 44); b.n("cel", w(9, "word") + .28, 85, 1.0, 60)
    # you fell, you cried, somebody came running
    a = w(10, "You") - .10; [b.n("piz", a + k * .115, p, .08, 84) for k, p in enumerate((62, 66, 69, 74, 78))]; b.n("tim", a + .74, 38, .4, 92); b.n("vc", w(10, "You", 1), 62, .55, 76); b.n("vc", w(10, "You", 1) + .55, 58, .8, 74)
    a = w(10, "And") - .06; i = 0
    while a + i * .13 < w(10, "and", 1) - .15: b.n("str", a + i * .13, ((50, 57, 62), (52, 57, 62), (54, 62, 66), (55, 62, 67))[min(3, i // 3)], .12, 56 + 2 * i); i += 1
    a = w(10, "and", 1) - .10; PROG = ((0, (43, 55, 59, 62, 67)), (1.35, (45, 52, 61, 64, 69)), (2.5, (38, 50, 57, 62, 66)))
    for d, c in PROG: b.n("str", a + d, c, 1.45, 72); b.n("gtr", a + d, c[1:4], 1.2, 60); b.n("bass", a + d, c[0], 1.2, 74)
    [b.n("box", a + .1 + k * .32, p, .9, 74) for k, p in enumerate((79, 78, 76, 74, 73, 76, 81, None, 78)) if p]
    # never a label
    a = A[11] - .10; stroll(a, w(11, "label") + .1, v=62, ch=(Bm, G)); t = w(11, "label") - .05; [b.n("harp", t + .15 + k * .17, p, 1.0, 54) for k, p in enumerate((86, 83, 81, 78, 76, 74, 71, 69, 66))]; b.n("bsn", t + 1.70, 47, .3, 64)
    # evening
    a = A[12] - .12; b.n("vc", a, 50, 1.7, 74); b.n("vc", a + 1.7, 47, 1.0, 68); b.n("str", a, (50, 57, 62, 66), 1.8, 46); b.n("str", a + 1.8, (47, 54, 59, 62), 2.0, 48); b.n("str", w(12, "word") + .25, (43, 50, 59, 62), 1.6, 52)
    a = w(12, "and") - .08; b.swell("str", a - .06, a, 90, 90); b.swell("str", a, a + 2.4, 90, 118)
    for d, c in ((0, (43, 55, 59, 62, 67)), (1.28, (45, 57, 61, 64, 69)), (2.56, (38, 50, 57, 62, 66))): b.n("str", a + d, c, 1.35 if d < 2 else 3.0, 78); b.n("bass", a + d, c[0], 1.2 if d < 2 else 2.4, 80); b.n("gtr", a + d, c[1:], 1.2 if d < 2 else 2.4, 66)
    [b.n("box", a + k * .32, p, 1.1, 82) for k, p in enumerate((74, None, 78, 81, None, 79, 78, 76, 74)) if p]; [b.n("cel", a + 2.56 + .32 + k * .16, p, 1.6, 60) for k, p in enumerate((78, 81, 86, 90))]; b.n("hn", a + 1.28, (57, 61), 1.2, 64); b.n("hn", a + 2.56, (54, 62), 2.6, 66); x = b.play()
    # the sounds
    t = w(0, "nobody") + .02; put(t, creak(.42), .050, .1); put(t + .1, swish(.8, 1200, 7000), .030); put(w(1, "That's") + .02, norm(knock(250)), .16); [put(A[1] - .02 + k * .085, tap(1800, 6500, .04, 160), .040, .25 * (-1) ** k) for k in range(15) if k % 7 < 5]
    [put(p, bird(f), .022, q) for p, f, q in ((.7, 3300, .5), (.92, 3600, .5), (9.7, 3400, -.5), (9.88, 3200, -.5), (13.2, 3700, .5), (13.4, 3500, .5), (32.8, 3300, -.4), (33.0, 3650, -.4), (56.9, 3400, .5), (57.1, 3700, .5))]; put(A[2] - .1, crowd(5.6), .016)
    [put(w(2, "And") + .05 + .22 * k, creak(.22, 640), .028, (-.4, 0, .4)[k]) for k in range(3)]; put(A[4] - .3, crickets(5.4), .020); put(A[4] - .25, swish(5.2, 90, 420), .035); put(w(4, "Because") + .1, creak(.4, 300), .020)
    put(w(5, "button") - .62, norm(knock(320)), .16); [put(w(5, "Maybe", 1) - .10 + k * .465 + (.0 if k else .06), pop(360 + 70 * k), .16, .2 * (-1) ** k) for k in range(4)]; put(w(5, "Maybe", 2) - .02, swish(2.2, 140, 700), .075); put(w(5, "Maybe", 2) + .02, creak(.3, 420), .03)
    put(A[7] - .10, thud(42, 1.6, 3.2), .30); put(A[7] + .55, swish(1.3, 120, 1400), .07); put(A[7] - .10 + 2.35, norm(knock(170, .2)), .30, .2); put(w(7, "Because") + .18, pop(300, .12), .20); put(w(7, "Because") + .16, creak(.6, 480), .040)
    for d, g in ((-.16, .34), (.12, .22), (.74, .30), (1.02, .20)): put(w(7, "pain") + d, thud(48, .4, 11), g)
    k = w(8, "open") - .28; put(k, creak(.75, 380), .035); put(w(8, "up") + .10, pop(260, .14), .26); a = w(10, "You") - .10; steps(a, a + .5, 4, .10, -.3); put(a + .76, thud(66, .4, 12), .34); put(a + .78, tap(250, 2200, .22, 26), .12); a = w(10, "And") - .1; steps(a, a + 1.65, 8, .11, .2, 64); put(a + 1.7, swish(.4, 200, 1500), .05)
    t = w(11, "label") - .05; put(t, pop(520, .07), .10); [put(t + .25 + k * .30, swish(.28, 900, 5200), .030, .3 * (-1) ** k) for k in range(4)]; put(t + 1.66, tap(700, 4200, .09, 60), .11); put(A[12] - .2, crickets(8.2), .011); a = w(12, "and") - .1; steps(a, a + 1.5, 8, .10, .35, 66); put(a + 1.65, swish(.35, 250, 1800), .045)
    return x, -15.5

_dio = dionysus
def dionysus():
    """the band plays for a great man, bows, and then he runs"""
    global Band
    B0 = Band
    class Opening(B0):      # the first five seconds are new, the rest is the approved piece
        done = False
        def n(s, name, t, note, d, v=70):
            if not Opening.done and t < word(0, "and") - .12 and t > .19: return
            B0.n(s, name, t, note, d, v)
        def play(s):
            Opening.done = True; F = [(0, 67, .14), (.16, 67, .14), (.32, 67, .14), (.48, 74, .62), (1.16, 71, .15), (1.33, 74, .15), (1.50, 79, 1.05)]
            for d, p, l in F: B0.n(s, "tpt", .15 + d, p, l, 92); B0.n(s, "fife", .15 + d, p + 12, l, 74)
            for d in (0, .16, .32, .48, 1.16, 1.33, 1.50): B0.n(s, "sn", .15 + d, 38, .05, 76)
            B0.n(s, "tuba", .63, 43, .5, 96); B0.n(s, "tuba", 1.65, 43, .9, 96); B0.n(s, "sn", 1.65, 49, .9, 70); B0.n(s, "tim", .63, 43, .4, 84); B0.n(s, "tim", 1.65, 43, .6, 92); t = 2.72; i = 0; m = [67, None, 67, 71, 74, None, 71, 67, 69]
            while t < word(0, "and") - .22:
                c = ((43, (55, 59, 62)), (50, (54, 57, 60)))[(i // 4) % 2]; B0.n(s, "tuba" if i % 2 == 0 else "bsn", t, c[0] if i % 2 == 0 else c[1][:2], .2, 86 if i % 2 == 0 else 66); m[i % 9] and B0.n(s, "tpt", t, m[i % 9], .2, 72); B0.n(s, "sn", t, 38, .05, 58 if i % 2 else 40); t += .27; i += 1
            return B0.play(s)
    Band = Opening
    try: x, db = _dio()
    finally: Band = B0
    k = int((word(0, "and") - .15) * SR); fx[:k] = 0; put(word(0, "most") + .02, swish(.5, 200, 1500), .06)                               # no running feet yet; they bow
    return x, db

def daedalus():
    """the same small workshop band as in the approved film. It stops for the look underneath, lands on the lock, and becomes a machine for the factory"""
    b = Band(); w = word
    for n, p, v, x, rev in (("mar", 12, 96, 46, 60), ("vib", 11, 62, 82, 90), ("bass", 32, 92, 60, 40), ("piz", 45, 84, 76, 60), ("pad", 89, 46, 64, 110), ("kal", 108, 100, 54, 70), ("cel", 8, 70, 86, 90), ("str", 48, 66, 64, 105), ("gtr", 24, 86, 50, 70), ("tpt", 56, 58, 74, 80), ("harp", 46, 78, 88, 95)): b.ins(n, p, v, x, rev)
    b.ins("dr", 0, 70, drum=True); q = .30; C1 = [(48, (64, 67, 71, 74)), (45, (64, 67, 72, 76)), (41, (65, 69, 72, 76)), (43, (62, 67, 71, 74))]; AM = [(45, (60, 64, 69, 72)), (41, (60, 65, 69, 72)), (48, (60, 64, 67, 72)), (43, (59, 62, 67, 71))]
    def groove(a, z, ch=C1, full=True, mel="mar", v=0, i0=0):
        i = i0; t = a
        while t < z - .05:
            bass, c = ch[(i // 8) % 4]; k = i % 8
            if k in (0, 5) or (k == 3 and full): b.n("bass", t, bass + (0 if k != 5 else 7), .32, 82 + v)
            p = [0, None, 2, 1, None, 3, 2, None][k]
            if p is not None: b.n(mel, t, c[p] + (12 if full and (i // 32) % 2 and k == 5 else 0), .4, (72 if k in (0, 5) else 58) + v)
            if full and k in (2, 6): b.n("piz", t, list(c[1:3]), .2, 54 + v)
            b.n("dr", t, 37 if k == 4 and full else 42, .1, (46 if k == 4 else 30) + v)
            if k == 0 and full: b.n("pad", t, [bass + 12, c[0], c[1]], q * 8, 50)
            t += q; i += 1
    under = A[3]; lock = 43.30; land = w(8, "cloth", 0, True)
    groove(.15, A[2] - .15); groove(A[2] - .05, w(2, "So") - .2, AM, False, "vib", -4)
    [b.n("piz", w(2, "thread") - .10 + k * .175, p, .12, 78) for k, p in enumerate((76, 74, 72, 71, 69, 67, 65))]; b.n("bass", E[2] - .1, 40, .5, 84)          # the seam opens, stitch after stitch
    a = under + .95; b.n("pad", a, (48, 55, 60, 64), 1.3, 78); [b.n("harp", a - .55 + k * .07, p, 1.6, 66) for k, p in enumerate((55, 60, 64, 67, 71, 74, 79, 83))]; b.n("vib", a, (72, 76, 79), 1.4, 70)
    groove(A[4] - .05, w(4, "So") - .15, C1, False, "mar", 0); b.n("cel", w(4, "eye") - .30, (84, 88), 1.0, 78); b.n("cel", w(4, "wrong") - .08, (75, 79), 1.0, 80); b.n("bass", w(4, "wrong") - .08, 39, .5, 84)
    a = w(4, "goes") - .45; [b.n("vib", a + k * .15, p, .5, 66) for k, p in enumerate((84, 83, 79, 76, 74, 71, 67, 64, 62))]; a = A[5]; groove(a, w(5, "and") + .1, AM, False, "kal", 2)
    a = w(5, "makes") - .1; [b.n("harp", a + k * .09, p, 1.2, 74) for k, p in enumerate((60, 64, 67, 72, 76, 79, 84))]
    a = w(6, "catches"); b.n("mar", a - .05, (60, 67, 72), .3, 98); b.n("bass", a - .05, 36, .5, 98); [b.n("vib", w(6, "pulls") + k * .11, p, .4, 72) for k, p in enumerate((60, 62, 64, 67, 69, 72, 74, 76, 79, 81))]; groove(w(6, "and") - .06, E[6] + .1, C1, True, "mar", 6)
    a = A[7] - .1; [b.n("pad", a + d, c, 2.5, 66) for d, c in ((0, (53, 60, 65, 69)), (2.4, (55, 59, 62, 67)))]; [b.n("cel", a + .1 + k * .45, p, 1.2, 62) for k, p in enumerate((81, 84, 88, 86, 84, 81, 79, 76, 74, 79))]; b.n("bass", a, 41, 1.6, 66); b.n("bass", a + 2.4, 43, 1.6, 66)
    for k, p in enumerate((60, 64, 67, 72, 76, 79, 84)): b.n("mar", lock - .90 + k * .12, p, .2, 74 + 3 * k)                                                       # pull tight
    b.n("pad", lock + .02, (48, 55, 64, 67, 72), 2.1, 88); b.n("mar", lock + .02, (60, 64, 67, 72), .8, 100); b.n("bass", lock + .02, 36, 1.4, 98); [b.n("cel", lock + .10 + j * .09, p, 1.4, 82) for j, p in enumerate((72, 76, 79, 84, 88))]
    t = 45.5; i = 0; d = .30      # the machine gets going
    while t < 48.98: c = C1[(i // 16) % 4]; b.n("mar", t, c[1][(0, 2, 1, 3)[i % 4]] + 12 * (i % 8 == 5), .1, 70 + min(24, i)); i % 2 == 0 and b.n("bass", t, c[0] + 7 * (i % 4 == 2), .1, 84); b.n("dr", t, 42, .05, 34 + min(20, i)); d = max(.085, d * .945); t += d; i += 1
    b.n("str", 45.6, (48, 55, 60, 64), 3.35, 60); b.swell("str", 45.6, 48.9, 40, 122); b.swell("str", 49.0, 49.05, 90, 90)
    # New York: a small guitar and a kalimba
    a = A[9] - .05; WZ = [(48, (60, 64, 67)), (45, (60, 64, 69)), (41, (60, 65, 69)), (43, (59, 62, 67))]; e = .36; i = 0
    while a + i * e < w(9, "what") - .15:
        c = WZ[(i // 6) % 4]; t = a + i * e; i % 6 == 0 and b.n("bass", t, c[0], .9, 72); b.n("gtr", t, c[1][(0, 1, 2, 1, 2, 1)[i % 6]], .6, 62); p = [79, None, 76, 74, None, 72, 76, None, 74, 72, None, 69, 72, None, 69, 72, 74, 76, 74, None, None, 71, None, None][i % 24]; p and b.n("kal", t, p, .7, 72); i += 1
    a = w(9, "what") - .08; b.n("str", a, (45, 52, 60, 64), 1.5, 68); b.n("str", a + 1.4, (41, 53, 57, 60), 1.4, 72); b.n("gtr", a, (57, 60, 64), 1.3, 60); [b.n("kal", a + .15 + k * .42, p, .9, 62) for k, p in enumerate((76, 72, 71, 69, 65))]
    a = A[10] - .02; [b.n("bass", a + k * .34, p, .26, 84) for k, p in enumerate((48, 47, 45, 43, 41))]; b.n("kal", a + .1, (64, 67), .5, 60)
    a = w(10, "Another") - .04; [b.n("tpt", a + d, p, l, 80) for d, p, l in ((0, 67, .13), (.15, 67, .13), (.30, 67, .13), (.45, 72, .30), (.80, 76, .30), (1.15, 79, .6))]; [b.n("bass", a + d, p, .3, 90) for d, p in ((.0, 43), (.45, 48), (.80, 48), (1.15, 48))]; [b.n("mar", w(10, "got") - .25 + k * .075, 72 + k, .1, 78) for k in range(14)]
    # your sleeve
    groove(A[11] - .1, w(11, "idea") - .05, C1, False, "mar", -8); a = w(11, "Every") - .1; b.n("pad", a, (53, 60, 65, 69), 2.0, 62); b.n("pad", a + 2.0, (55, 59, 62, 67), 1.6, 62); [b.n("cel", w(11, "stitch") - .3 + k * .21, p, .8, 60) for k, p in enumerate((72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96))]
    e = w(11, "kind") - .02; b.n("pad", e, (48, 55, 60, 64, 67), 3.0, 78); [b.n("mar", e + j * .14, p, .9, 80) for j, p in enumerate((60, 64, 67, 72, 76))]; b.n("bass", e, 36, 2.6, 92); b.n("cel", e + .72, (84, 88, 91), 2.2, 74); b.n("vib", e + .1, (67, 72, 76), 2.4, 62); b.n("str", e, (48, 55, 64, 67), 3.0, 56); m = b.play()
    # the sounds
    stitch_ = lambda g=1.: norm(.8 * tap(500, 3200, .07, 90) + .5 * np.pad(clink(r.uniform(1500, 1750), .05), (int(.02 * SR), 0))[:int(.07 * SR)]) * g
    k0 = w(0, "thousands") - .45; [put(k0 + abs(g - .5) * 2.4 + .1, tap(2200, 7000, .04, 140), .035, (g - .5) * 1.2) for g in np.linspace(0, 1, 34)]
    a, v0, v1 = w(1, "never") - .25, 2.2, .75; z = a + 1.3; last = -1      # the machine in the second picture, then slowly
    for n in range(int(5.17 * 200), int(9.55 * 200)):
        t = n / 200; c = v0 * min(t, a) if t < a else v0 * a + (v0 * (t - a) - (v0 - v1) * (t - a) ** 2 / (2 * (z - a)) if t < z else (v0 + v1) / 2 * (z - a) + v1 * (t - z)); k = math.floor(c)
        if last >= 0 and k > last: put(t, stitch_(), .16, -.15)
        last = k
    put(w(2, "goes") + .10, stitch_(), .20); put(w(2, "comes") + .5, tap(400, 1800, .08, 60), .08); [put(w(2, "thread") - .05 + k * .175, pop(500 + 60 * k, .06), .09, -.3 + .1 * k) for k in range(7)]
    put(under + .02, clunk_ := norm(thud(105, .35, 16) + .6 * np.pad(tap(500, 4200, .12, 60), (0, int(.35 * SR) - int(.12 * SR)))), .30); put(under + .10, swish(.95, 160, 2600), .16); put(under + 1.02, thud(58, .6, 8), .26); put(18.72, swish(.5, 700, 5200), .06); put(19.30, ting(2600, 1.0, 5), .05, -.3); put(19.38, ting(2100, 1.0, 5), .05, .3)
    put(w(4, "goes") - .1, stitch_(), .22); put(w(5, "lifts") - .3, tap(500, 2400, .10, 50), .07); put(w(5, "makes") + .05, pop(380, .12), .10); put(w(6, "hook") - .1, swish(.7, 500, 4200), .08, -.3); put(w(6, "catches") - .04, norm(clink(1900, .2) + 0), .13); put(w(6, "catches") - .04, clunk_, .24); put(w(6, "pulls"), swish(1.2, 240, 2600), .08, .3); put(w(6, "swings") - .05, swish(2.1, 180, 1900), .11)
    [put(37.4 + k * .52, norm(knock(r.uniform(300, 420), .12)), .045, .3 * (-1) ** k) for k in range(7)]; put(w(7, "get"), swish(1.0, 300, 2600), .09); put(lock - .92, swish(.95, 700, 5600), .11); put(lock - .02, clunk_, .46); put(lock + .02, ting(1568, 1.6, 3), .07)
    T0, s0, s1, d = 45.50, 1.1, 90., 1.80; g = math.log(s1 / s0) / d; turn = lambda t: s0 / g * (math.exp(g * min(max(0, t - T0), d)) - 1) + s1 * max(0, t - T0 - d)      # the same clock as the picture: one tick for every stitch
    n = 0
    for k in range(int(45.5 * SR / 48), int(49.0 * SR / 48)):
        t = k * 48 / SR; c = math.floor(turn(t) + .60)
        if c > n: n = c; rate = s0 * math.exp(g * min(max(0, t - T0), d)); put(t, stitch_(), .20 / (1 + rate / 26), .15 * (-1) ** n)
    hum = T(3.5); f = np.array([s0 * math.exp(g * min(t, d)) for t in hum]); put(45.5, norm(np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR) + .25 * np.sin(6 * np.pi * np.cumsum(f) / SR)) * (f / s1) ** .8 * np.minimum(1, (3.5 - hum) / .05), .055); put(48.9, swish(.5, 200, 2600), .10); put(49.0, clunk_, .22)
    [put(w(9, "in") - .20 + .13 * abs(i - 3) + .05 * (i % 2) + .30, thud(92 - 4 * i, .25, 16), .12, (i - 3) * .15) for i in range(7)]; [put(49.3 + k * .91, stitch_(), .045, -.2) for k in range(9)]; steps(53.3, 54.7, 6, .06, .4, 110); [put(55.7 + k * .55, swish(.4, 1400, 6200), .026, .3 * (-1) ** k) for k in range(5)]; steps(58.5, 60.0, 5, .13, -.3, 74)
    put(w(10, "patented") - .02, norm(knock(150, .2)), .30); c = w(10, "got"); [put(c - .28 + .065 * k, clink(r.uniform(2700, 3300), .14), .040) for k in range(16)]; [put(c - .24 + .040 * k + .32, clink(r.uniform(3000, 4700), .24), .055, .5 * (-1) ** k) for k in range(16, 46)]
    put(63.25, swish(.9, 200, 1800), .06); a, z = w(11, "stitch") - .35, w(11, "gave") + .3; [put(a + (z - a) * k / 26 + .1, tap(2200, 7000, .04, 140), .030, -.4 + k * .03) for k in range(27)]
    return m, -13.5
MUSIC.update(diogenes=diogenes, dionysus=dionysus, daedalus=daedalus)
