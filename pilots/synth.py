"""A small synthesiser for film music: warm analogue pads, a low pulse, a felt piano (Salamander samples, muffled), a slow high line, booms, risers, air, and a long dark hall.
Everything is written as numbers here; nothing is sampled from anybody's record. All times in seconds, notes as MIDI numbers, sound 48 kHz stereo."""
import os, sys
import numpy as np
SR = 48000; HR = 24000                        # pads and lines are made at half speed: nothing in them sounds above 9 kHz
HERE = os.path.dirname(os.path.abspath(__file__)); hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def curve(K, n, sr=HR, t0=0.):
    """a value that glides from key to key: [(second, value), ...], as an array of n samples"""
    return np.interp(t0 + np.arange(n) / sr, [k for k, _ in K], [v for _, v in K])
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def lowpass(x, fc, sr=SR, order=4): f = np.fft.rfftfreq(len(x), 1 / sr); return np.fft.irfft(np.fft.rfft(x, axis=0) / np.sqrt(1 + (f / fc) ** (2 * order)).reshape((-1,) + (1,) * (x.ndim - 1)), len(x), axis=0)
def highpass(x, fc, sr=SR, order=2): f = np.fft.rfftfreq(len(x), 1 / sr); f[0] = 1e-3; return np.fft.irfft(np.fft.rfft(x, axis=0) / np.sqrt(1 + (fc / f) ** (2 * order)).reshape((-1,) + (1,) * (x.ndim - 1)), len(x), axis=0)

class Score:
    def __init__(s, total, seed=5): s.total = total; s.n = int(total * SR); s.m = int(total * HR) + 1; s.dry = np.zeros((s.m, 2), np.float32); s.wet = np.zeros((s.m, 2), np.float32); s.hi = np.zeros((s.n, 2), np.float32); s.hiw = np.zeros((s.n, 2), np.float32); s.r = np.random.default_rng(seed)
    def _add(s, b, t, x, g, pan):
        a = int(t * HR); x = x[max(0, -a):]; a = max(0, a); x = x[:max(0, s.m - a)]
        if len(x): b[a:a + len(x), 0] += (x * g * np.cos((pan + 1) * np.pi / 4)).astype(np.float32); b[a:a + len(x), 1] += (x * g * np.sin((pan + 1) * np.pi / 4)).astype(np.float32)
    def pad(s, t0, t1, notes, g=.1, bright=700, attack=1.6, release=2.4, voices=4, detune=.09, wet=.6, wob=.25):
        """a chord of slightly detuned saw waves behind a soft filter; bright = where the filter closes, a number or keys"""
        n = int((t1 - t0 + release) * HR); t = np.arange(n) / HR; e = ease(t / attack) * ease((t1 - t0 + release - t) / release); fc = curve(bright, n, HR, t0) if isinstance(bright, (list, tuple)) else np.full(n, float(bright)); fc = fc * (1 + wob * .3 * np.sin(2 * np.pi * .11 * (t + t0)))
        for p in notes:
            for v in range(voices):
                f = hz(p + detune * (v - (voices - 1) / 2) + s.r.normal(0, .012)); drift = 1 + .0011 * np.sin(2 * np.pi * (.13 + .05 * v) * (t + t0) + s.r.uniform(0, 6)); ph = 2 * np.pi * np.cumsum(f * drift) / HR + s.r.uniform(0, 6); x = np.zeros(n); k = 1
                while k * f < 5200 and k <= 28: w = 1 / k / (1 + (k * f / fc) ** 4) ** .5; x += w * np.sin(k * ph) if w.max() > .002 else 0; k += 1
                pan = (v / (voices - 1) * 2 - 1) * .85 if voices > 1 else 0; x *= e * g / voices ** .5 * (1 if p > 45 else 1.25); s._add(s.dry, t0, x, 1 - wet * .6, pan); s._add(s.wet, t0, x, wet, -pan)
    def sub(s, t0, t1, p, g=.2, attack=.8, release=1.5): n = int((t1 - t0 + release) * HR); t = np.arange(n) / HR; x = (np.sin(2 * np.pi * hz(p) * t) + .18 * np.sin(4 * np.pi * hz(p) * t)) * ease(t / attack) * ease((t1 - t0 + release - t) / release); s._add(s.dry, t0, x, g, 0)
    def pulse(s, t0, t1, p, step, g=.1, bright=320, decay=.16, accent=4, wet=.25, swing=0.):
        """a muted low note, again and again; p a note or a function of the time"""
        k = 0; t = t0
        while t < t1 - 1e-6:
            q = p(t) if callable(p) else p; b = float(np.interp(t, [a for a, _ in bright], [v for _, v in bright])) if isinstance(bright, (list, tuple)) else bright; gg = float(np.interp(t, [a for a, _ in g], [v for _, v in g])) if isinstance(g, (list, tuple)) else g; n = int((decay * 5) * HR); u = np.arange(n) / HR; f = hz(q); fc = b * (.35 + np.exp(-u / (decay * .45))); x = np.zeros(n)
            for h in range(1, 13): x += np.sin(2 * np.pi * f * h * u + (h % 3)) / h / np.sqrt(1 + (f * h / fc) ** 4)
            x *= np.exp(-u / decay) * np.minimum(1, u / .006); a = 1. if accent and k % accent == 0 else .72; s._add(s.dry, t, x, gg * a, 0); s._add(s.wet, t, x, gg * a * wet, .0); k += 1; t += step
    def line(s, K, g=.07, vib=.12, bright=1500, glide=.10, wet=.75, pan=.0, colour=(1, .32, .10, .05), attack=.35, release=1.1):
        """one slow singing voice: K = [(start, end, note), ...]; it slides from note to note"""
        t0, t1 = K[0][0], K[-1][1]; n = int((t1 - t0 + release) * HR); t = np.arange(n) / HR + t0; P = np.full(n, float(K[0][2])); E = np.zeros(n)
        for j, (a, b, p) in enumerate(K):
            i = int((a - t0) * HR); w = ease((t - a) / glide); P = np.where(t >= a, P + (p - P) * w, P) if j else P; e = ease((t - a) / attack) * np.where(t > b - .25, ease((b + (release if j == len(K) - 1 else .5) - t) / ((release if j == len(K) - 1 else .5) + .25)), 1); E = np.maximum(E, np.where(t >= a, e, 0) * (1 if j == 0 else 1))
        ph = 2 * np.pi * np.cumsum(hz(P + vib * np.sin(2 * np.pi * 4.7 * t) * ease((t - t0) / 1.2))) / HR; x = sum(c * np.sin(ph * (k + 1) + k) / np.sqrt(1 + (hz(P) * (k + 1) / bright) ** 4) for k, c in enumerate(colour)); x = x + .25 * sum(c * np.sin(ph * (k + 1) * 1.0021 + 1) for k, c in enumerate(colour)); s._add(s.dry, t0, x * E, g * (1 - wet * .6), pan); s._add(s.wet, t0, x * E, g * wet, -pan)
    def _hi(s, b, t, x, g=1., pan=0.):
        a = int(t * SR); x = x[max(0, -a):]; a = max(0, a); x = x[:max(0, s.n - a)]; x = np.stack([x, x], 1) if x.ndim == 1 else x
        if len(x): b[a:a + len(x)] += (x * [g * np.cos((pan + 1) * np.pi / 4) * 1.41, g * np.sin((pan + 1) * np.pi / 4) * 1.41]).astype(np.float32)
    def felt(s, t, p, v=38, g=.5, hold=3.5, wet=.55, soft=1700, pan=0.):
        """a piano with a felt strip between hammer and string"""
        sys.path.insert(0, os.path.join(HERE, "../engine")); import fetch, piano
        if not hasattr(s, "_p"): fetch.ensure_piano(); s._p = piano
        x = np.asarray(s._p._voice(p, v, hold)[0] if isinstance(s._p._voice(p, v, hold), tuple) else s._p._voice(p, v, hold), float); x = x if x.ndim == 2 else np.stack([x, x], 1); x = lowpass(x, soft, SR, 1); x = x[:int((hold + 2.5) * SR)]; x *= np.minimum(1, np.arange(len(x))[::-1] / (1.2 * SR))[:, None]; m = np.abs(x).max() + 1e-9; x = x / m * g * (.35 + v / 100); s._hi(s.hi, t, x, 1 - wet * .4, pan); s._hi(s.hiw, t, x, wet, -pan)
    def boom(s, t, g=.5, f=41, d=3.2, wet=.5): n = int(d * SR); u = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * np.exp(-u * 16))) / SR) * np.exp(-u * 1.7) * np.minimum(1, u / .004); y = lowpass(s.r.normal(0, 1, n) * np.exp(-u * 9), 260); y /= np.abs(y).max(); s._hi(s.hi, t, x * .8 + y * .30, g); s._hi(s.hiw, t, x * .3 + y * .5, g * wet)
    def rise(s, t0, t1, g=.10, lo=300, hi=2600): n = int((t1 - t0) * SR); u = np.arange(n) / n; x = s.r.normal(0, 1, (n, 2)); a = lowpass(highpass(x, lo), hi); a /= np.abs(a).max(); s._hi(s.hi, t0, a * (u ** 2.6)[:, None], g); s._hi(s.hiw, t0, a * (u ** 2.6)[:, None], g * .6)
    def air(s, t0, t1, g=.012, lo=250, hi=2400): n = int((t1 - t0) * SR); u = np.arange(n) / SR; x = lowpass(highpass(s.r.normal(0, 1, (n, 2)), lo), hi, order=1); x /= np.abs(x).max(); s._hi(s.hi, t0, x * ((.7 + .3 * np.sin(2 * np.pi * .09 * u)) * ease(u / 2) * ease((t1 - t0 - u) / 2))[:, None], g)
    def hall(s, x, d=5.5, dark=2600):
        n = int(d * SR); u = np.arange(n) / SR; h = np.stack([s.r.normal(0, 1, n) for _ in "lr"], 1) * np.exp(-u * 6.9 / d)[:, None] * np.minimum(1, u / .025)[:, None]; h = highpass(lowpass(h, dark, order=1), 110); h /= np.sqrt((h ** 2).sum(0)); m = len(x) + n; return np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(h, m, axis=0), m, axis=0)[:len(x)]
    def mix(s, gains=None):
        """everything together, stereo 48 kHz; gains = keys of a master level"""
        up = lambda b: np.stack([np.interp(np.arange(s.n) / SR, np.arange(s.m) / HR, b[:, c]) for c in (0, 1)], 1); d = lowpass(up(s.dry), 9000, order=6) + s.hi; w = up(s.wet) + s.hiw; y = d + s.hall(w) * .9
        if gains: y *= np.interp(np.arange(s.n) / SR, [a for a, _ in gains], [v for _, v in gains])[:, None]
        return y.astype(np.float32)
