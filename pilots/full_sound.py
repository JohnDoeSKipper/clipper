"""Music and effects for the four full-length pilots. Called by sound.py, which owns the instruments and the mix."""
import json, os
import numpy as np


def score(ch, k):
    G = type("G", (), k); L, E, total, put, fx, SR, word = G.L, G.E, G.total, G.put, k["fx"], G.SR, G.word
    T, norm, swish, thud, knock, ting, click, pluck, cello, pad, band, noise, loop, rng = G.T, G.norm, G.swish, G.thud, G.knock, G.ting, G.click, G.pluck, G.cello, G.pad, G.band, G.noise, G.loop, G.rng
    bed = k["bed"]
    if ch == "davinci_blossom":                                                                  # Schumann's "Dreaming", from his Scenes from Childhood
        import fetch, piano
        fetch.ensure_piano()
        m = next(m for m in json.load(open(os.path.join(fetch.ROOT, "catalog/music.json"))) if m["id"] == "schumann-traumerei"); p = m["play"]
        b = piano.render(fetch.ensure_score(m), total, eighth_bpm=p["bpm"] * .96, pickup=p["pickup"], bar=p["bar"])[:len(bed)]; bed[:len(b)] += b
        strokes_ = lambda d=.8: norm(band(noise(d), 700, 5200) * np.abs(np.sin(np.pi * 6.5 * T(d))) ** 1.5 * np.sin(np.pi * T(d) / d))      # a brush working on canvas
        for i, a in enumerate(L): put(fx, max(0, a - .14), strokes_(.85), .042, rng.uniform(-.4, .4))
        for w_ in ((4, "it"), (5, "making"), (5, "determined"), (10, "hang"), (13, "cradle"), (14, "six"), (18, "his")): put(fx, word(*w_) - .25, strokes_(.8), .036, rng.uniform(-.4, .4))
        put(fx, L[7] + .1, strokes_(2.6), .06); put(fx, L[4], swish(.7, 900, 6000), .05); put(fx, word(4, "letter"), norm(band(noise(.22), 1500, 7000) * np.exp(-T(.22) * 18)), .05)      # paper
        for i in range(14): put(fx, L[7] + 1.1 + i * .15 + rng.uniform(0, .08), ting(rng.choice([1568, 1760, 2093, 2349, 2637]), .8), .013, rng.uniform(-.7, .7))      # blossoms open
        loop(L[8] - .2, L[9], norm(band(noise(6), 250, 1400)), .012); loop(L[10] - .2, word(10, "hang"), norm(band(noise(5), 250, 1800)), .02)                      # air, wind over the roofs
        for i in range(4): put(fx, word(10, "hang") + .1 + i * .82, G.creak(.55, 170), .016, .25 * (-1) ** i)                                                     # the cradle
        for i, a in enumerate((.15, .75, 1.25, 1.9)):                                                                                                         # crows
            d = .34; t = T(d); f = (720 - 180 * t / d) * (1 + .03 * np.sin(2 * np.pi * 34 * t)); x = norm(band(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 + .5 * rng.normal(0, 1, len(t))), 600, 2600) * np.minimum(1, t / .03) * np.exp(-t * 6)); put(fx, L[14] + a, x, (.032, .02, .026, .014)[i], (-.5, .2, .5, .7)[i])
        put(fx, word(14, "dead"), thud(44, 1.4), .2); put(fx, word(14, "theo"), thud(41, 1.6), .22)
        put(fx, word(16, "pillow") - .35, swish(.8, 200, 1500), .07, -.2); put(fx, word(16, "pillow") + .5, norm(band(noise(.4), 60, 500) * np.exp(-T(.4) * 14)), .16, .4)          # whump
        loop(L[17], E[17] + .3, norm(band(noise(6), 220, 850) * (1 + .6 * np.sin(2 * np.pi * 2.9 * T(6)) * np.sin(2 * np.pi * 1.1 * T(6)))), .010)                    # a quiet museum
        put(fx, E[19] + .5, ting(1568, 2.4), .05); return
    if ch == "davinci":
        import fetch, piano
        fetch.ensure_piano()
        m = next(m for m in json.load(open(os.path.join(fetch.ROOT, "catalog/music.json"))) if m["id"] == "mozart-fantasia-d-minor"); p = m["play"]
        b = piano.render(fetch.ensure_score(m), total, **{a: (v * .95 if a == "eighth_bpm" else v) for a, v in (("eighth_bpm", p["bpm"]), ("pickup", p["pickup"]), ("bar", p["bar"]))})[:len(bed)]; bed[:len(b)] += b
        for a in L[1:]: put(fx, a - .1, swish(.7, 350, 2600), .075, rng.uniform(-.4, .4))
        rope = lambda d=.7: norm(band(noise(d), 180, 1400) * np.sin(np.pi * T(d) / d) ** 2 * (1 + .8 * np.sign(np.sin(2 * np.pi * 23 * T(d)))))
        for a in (word(6, "wrap"), word(6, "cords"), word(8, "pull"), word(10, "tighten")): put(fx, a, rope(.8), .11)
        put(fx, word(8, "pull"), thud(46, 1.2), .42); put(fx, word(10, "tighten"), thud(50, 1.0), .3); put(fx, word(12, "convicts"), knock(), .4); put(fx, word(12, "convicts") + .28, knock(), .3)
        put(fx, word(9, "ring"), ting(2350, 1.6), .06); put(fx, word(14, "finished"), thud(60, .8), .2); put(fx, L[19] - .05, swish(1.4, 300, 2200), .1); put(fx, E[19] + .5, ting(1568, 2.4), .06)
    elif ch == "diogenes":
        put(bed, 0, pad([73.4, 110, 146.8, 174.6], total), .55)
        for i, a in enumerate(L):
            if i in (0, 2, 5, 9, 11, 13, 15, 17, 18, 19): put(bed, a, cello([73.4, 0, 69.3, 0, 0, 87.3, 0, 0, 0, 98, 0, 110, 0, 73.4, 0, 55, 0, 65.4, 87.3, 73.4][i], min(5.5, total - a)), .7)
        sc = [146.8, 174.6, 196, 220, 261.6, 293.7]; b = .42                                   # a lyre
        for i in range(int((total - 3) / b)):
            a = 1 + i * b
            if L[2] < a < L[3] or L[14] - .1 < a < L[15] + .4 or a > L[19]: continue
            if i % 8 in (0, 2, 3, 5, 6): put(bed, a, pluck(sc[[0, 2, 3, 1, 4, 3, 5, 2][(i + i // 8) % 8]], 1.9, .5, i % 8), .3, (i % 5 - 2) * .12)
        t = T(1.1); put(fx, 0, norm(band(noise(1.1), 60, 700) * np.exp(-((t - .28) / .16) ** 2)), .3)
        for a in L[1:]: put(fx, a - .14, swish(.32, 500, 3000), .09)                            # a new sheet of paper slides in
        murmur = lambda d: norm(band(noise(d), 220, 900) * (1 + .7 * np.sin(2 * np.pi * 3.1 * T(d)) * np.sin(2 * np.pi * 1.3 * T(d))))
        loop(0, E[2], murmur(6), .022); loop(L[8], E[12], murmur(6), .016); x = norm(band(noise(6), 90, 1600)); loop(L[3] - .1, L[4], x, .085)
        put(fx, word(3, "pirates"), thud(52, .9), .3); G.coins(word(2, "buys"), word(2, "buys") + .8, 9, .05); G.coins(L[11], L[11] + .9, 14, .05); G.coins(word(12, "pay"), E[12], 8, .03)
        put(fx, word(6, "sitting"), thud(70, .5), .25); put(fx, word(7, "lying"), thud(64, .6), .28); put(fx, L[9] + .3, swish(.3, 900, 5000), .1)
        d = 1.9; t = T(d); roar = norm(band(np.sign(np.sin(2 * np.pi * np.cumsum(62 + 40 * np.sin(np.pi * t / d)) / SR)) * (1 + .6 * rng.normal(0, 1, len(t))), 70, 700) * np.sin(np.pi * t / d) ** .7); put(fx, word(15, "feed") - .1, roar, .2)
        for r in range(2): put(fx, word(17, "buzzes") + r * .42, norm(np.sign(np.sin(2 * np.pi * 155 * T(.3))) * np.hanning(len(T(.3))) ** .2) , .035)
        put(fx, word(17, "midnight"), ting(1320, 1.2), .05); put(fx, L[19] - .05, thud(48, .9), .28)
    elif ch == "dionysus":
        stop, warm = word(13, "waits"), L[15]
        sc = [73.4, 73.4, 87.3, 73.4, 98, 87.3, 73.4, 65.4]; b = .36
        for i in range(int((stop - .6) / b)):                                                   # the night: a low, nervous pulse
            a = .5 + i * b; put(bed, a, pluck(sc[(i // 2) % 8] * 2, .9, .35, i % 4), .4 if i % 2 else .62)
            if i % 4 == 0: put(bed, a, thud(56, .4), .42)
            if i % 16 == 0: put(bed, a, cello(sc[(i // 16) % 8], min(5.8, total - a)), .5)
        put(bed, 0, pad([73.4, 87.3, 110], stop + 1.2), .5)
        for i in range(int((L[14] - stop - .1) / .5)): put(fx, stop + i * .5, click(1300 if i % 2 else 1700), .16)   # only the clock is left
        hs = [146.8, 185, 220, 293.7, 370, 293.7, 220, 185]
        for i in range(int((total - warm - 1) / .4)): put(bed, warm + i * .4, pluck(hs[(i + i // 8) % 8], 2.0, .5, i % 8), .36, (i % 5 - 2) * .12)
        put(bed, warm - .3, pad([146.8, 185, 220], total - warm + .3), .4)
        for a in L[1:]: [put(fx, a - .1 + j * .05, swish(.12, 1800, 7000), .045) for j in range(6)]                  # stitches
        t = T(L[5] - L[4] + .3); f = 520 + 230 * np.sin(2 * np.pi * .55 * t - 1.5); s = norm(band(np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR), 200, 2600)); put(fx, L[4], s * np.minimum(1, t / .2) * np.minimum(1, (t[-1] - t) / .5), .075)
        for w_ in ("two", "three", "four", "five"): put(fx, word(6, w_), thud(58, .6), .42); put(fx, word(6, w_), ting(880, .4), .05)
        put(fx, word(1, "launched"), thud(48, 1.0), .35)
        rg = T(.9); r = norm((np.sin(2 * np.pi * 440 * rg) + np.sin(2 * np.pi * 480 * rg)) * (np.sin(2 * np.pi * 20 * rg) > 0) * np.minimum(1, (rg[-1] - rg) / .1)); put(fx, L[8] - .05, r, .035)
        for i in range(3): put(fx, L[11] + .2 + i * 1.1, ting(1180, 1.0), .05)
        put(fx, E[19] + .6, pluck(146.8, 2.4, .6, 2), .2); put(fx, E[19] + .6, pluck(293.7, 2.4, .6, 4), .14)
    else:
        b = .3; cs = [[196, 246.9, 293.7, 392], [174.6, 220, 261.6, 349.2], [164.8, 196, 246.9, 329.6], [146.8, 220, 293.7, 370]]
        for i in range(int((total - 1) / b)):
            a = .2 + i * b
            if word(12, "dry") - .1 < a < L[15]: continue                                       # the music holds its breath until the click
            c = cs[(i // 8) % 4]; soft = L[16] < a < L[17]; put(bed, a, pluck(c[[0, 2, 1, 3, 2, 1, 3, 2][i % 8]] * (1 if soft else 2), .8, .3, i % 8), (.4 if i % 4 else .6) * (.7 if soft else 1), (i % 3 - 1) * .3)
            if i % 8 == 0: put(bed, a, pluck(c[0] / 2, 2.2, .2, 9), .8)
        def snap(a, g=1): put(fx, a, click(1500), .6 * g); put(fx, a + .012, knock(), .35 * g); put(fx, a + .05, click(800), .25 * g)
        for a in (word(0, "clicks") + .12, L[14] + .06, word(19, "click") + .1): snap(a, 1.2)
        for a in L[1:]:
            if abs(a - L[14]) > .01: put(fx, a - .1, swish(.3, 900, 6000), .07)
        for i in (2, 3, 4, 5, 7): [put(fx, L[i] + .1 + j * .16, swish(.14, 2200, 8000), .045) for j in range(5)]    # chalk
        loop(L[8], L[9], G.rice_boil(3), .05); loop(L[11], word(12, "dry"), G.rice_boil(5), .07); loop(L[15], L[16], G.rice_boil(3), .06); loop(L[6], L[7], norm(band(noise(4), 100, 1500) * (1 + (rng.random(4 * SR) > .9995) * 14)), .05)
        put(fx, word(10, "cup"), norm(band(noise(1.2), 500, 3000) * np.sin(np.pi * T(1.2) / 1.2) * (1 + .5 * np.sin(2 * np.pi * 11 * T(1.2)))), .08)
        for i in range(12): put(fx, np.interp(i, [0, 11], [L[12], word(12, "dry")]), click(1300), .07)
        t = T(E[13] - word(12, "jumps") + .2); put(fx, word(12, "jumps") - .1, norm(np.sin(2 * np.pi * np.cumsum(np.linspace(90, 230, len(t))) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(np.linspace(90, 230, len(t))) / SR)) * np.linspace(.1, 1, len(t)) * np.minimum(1, (t[-1] - t) / .05), .07)
        loop(L[16], L[17], norm(band(noise(6), 250, 1100) * (1 + .6 * np.sin(2 * np.pi * .33 * T(6)))), .05)
        put(fx, E[19] + .5, thud(70, .4), .55); put(fx, E[19] + .5, knock(), .3)
