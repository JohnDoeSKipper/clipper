"""davinci decode, the look the owner locked on 2026-12-25 for every video ("One long look"): the whole painting first,
then one camera that never cuts and never hurries, a warm voice, a quiet piano. The painting is the main attention.
Everything about the look is fixed here; a spec only says where to look and when (PLAYBOOK, Paintings channel)."""
import math, os, re, subprocess, sys
import multiprocessing as mp

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import core as C

cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
FY = 800                    # the place the camera looks at sits at this height on the screen
U = 1500.0                  # the painting is measured in units: 1500 across
TALL = 1180                 # a tall painting, seen whole, is at most this many pixels high
PTALL = 1040                # and any other picture this many, so that its title has room above it
CREAM, SAND, GOLD = (255, 250, 238), (235, 224, 200), (240, 222, 178)


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def ease(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def seen(t, a, b, r=.6):
    return ease(seg(t, a, a + r)) * (1 - ease(seg(t, b - r, b)))


# ---------------------------------------------------------------- pictures
def load(path, most=12300):
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    if im is None:
        raise FileNotFoundError(f"cannot open the picture {path}")
    k = most / max(im.shape[:2])
    return cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else im


def grade(im, gamma=.86, sat=1.12):
    """old varnish is dark and brown on a phone: a little more light, a little more colour"""
    s = np.arange(256) / 255.
    lut = np.clip(np.clip(s ** gamma * 255, 0, 255) * .82 + (s * s * (3 - 2 * s)) ** .92 * 255 * .18, 0, 255).astype(np.uint8)
    im = cv2.LUT(im, lut)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    return cv2.addWeighted(im, sat, cv2.merge([g] * 3), 1 - sat, 0)


def pyramid(im):
    P = [im]
    while min(P[-1].shape[:2]) > 500:
        P.append(cv2.resize(P[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    return P


def draw(P, cx, cy, w, unit=U):
    """the picture as the camera sees it: the point (cx, cy) lands on (W / 2, FY), w units fill the width"""
    k, i = P[0].shape[1] / unit, 0
    z = W / w / k
    while z < .72 and i < len(P) - 1:
        i += 1
        z *= 2
    k = P[i].shape[1] / unit
    z = W / w / k
    M = np.float32([[z, 0, W / 2 - cx * k * z + (z - 1) * .5], [0, z, FY - cy * k * z + (z - 1) * .5]])
    return cv2.warpAffine(P[i], M, (W, H), flags=cv2.INTER_CUBIC if z > .9 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


# ---------------------------------------------------------------- the camera
RHO = 1.05


def _path(a, b):
    (x0, y0, w0), (x1, y1, w1) = a, b
    u1, r2 = math.hypot(x1 - x0, y1 - y0), RHO * RHO
    if u1 < 1e-3:
        return None, abs(math.log(w1 / w0)) / RHO
    b0 = (w1 * w1 - w0 * w0 + r2 * r2 * u1 * u1) / (2 * w0 * r2 * u1)
    b1 = (w1 * w1 - w0 * w0 - r2 * r2 * u1 * u1) / (2 * w1 * r2 * u1)
    r0, r1 = math.log(-b0 + math.sqrt(b0 * b0 + 1)), math.log(-b1 + math.sqrt(b1 * b1 + 1))
    return (r0, u1), (r1 - r0) / RHO


def glide(a, b):
    """the smoothest way from one view to another (van Wijk & Nuij): it steps back a little when the way is long"""
    (x0, y0, w0), (x1, y1, w1) = a, b
    k, D = _path(a, b)
    if k is None:
        return lambda p: (x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, w0 * (w1 / w0) ** p)
    r0, u1 = k

    def f(p):
        s = p * D
        u = w0 / RHO ** 2 * (math.cosh(r0) * math.tanh(RHO * s + r0) - math.sinh(r0))
        q = clamp(u / u1)
        return x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, w0 * math.cosh(r0) / math.cosh(RHO * s + r0)
    return f


def unhurried(a, b):
    """seconds the camera needs from view a to view b"""
    return clamp(.55 + .42 * _path(a, b)[1], .9, 2.0)


class Camera:
    """stops = [(arrive, leave, view on arriving, view on leaving)]; in between it glides; everything is rounded off so that nothing jerks"""

    def __init__(self, stops, total, soft=.22):
        N = 60
        n = int(total * N) + 2
        V, j = np.zeros((n, 3)), 0
        G = [glide(stops[i][3], stops[i + 1][2]) for i in range(len(stops) - 1)]
        for k in range(n):
            t = k / N
            while j < len(stops) - 1 and t >= stops[j + 1][0]:
                j += 1
            a, b, v0, v1 = stops[j]
            if t <= b or j == len(stops) - 1:
                p = clamp((t - a) / max(1e-3, b - a))
                V[k] = [v0[0] + (v1[0] - v0[0]) * p, v0[1] + (v1[1] - v0[1]) * p, v0[2] * (v1[2] / v0[2]) ** p]
            else:
                V[k] = G[j](ease((t - b) / (stops[j + 1][0] - b)))
        V[:, 2] = np.log(V[:, 2])
        r = int(3 * soft * N)
        g = np.exp(-.5 * (np.arange(-r, r + 1) / (soft * N)) ** 2)
        V = np.stack([np.convolve(np.pad(V[:, i], r, mode="edge"), g / g.sum(), "valid") for i in range(3)], 1)
        V[:, 2] = np.exp(V[:, 2])
        self.V, self.N = V, N

    def __call__(self, t):
        x = clamp(t * self.N, 0, len(self.V) - 1.001)
        i = int(x)
        return tuple(self.V[i] * (1 - x + i) + self.V[i + 1] * (x - i))


# ---------------------------------------------------------------- words on the screen
_fonts = {}


def font(name, size):
    if (name, size) not in _fonts:
        _fonts[(name, size)] = ImageFont.truetype(os.path.join(C.ROOT, "assets", "fonts", name + ".ttf"), size)
    return _fonts[(name, size)]


def phrases(TL, most=5):
    """captions of up to five words that follow the breath of the sentence"""
    out = []
    for s in TL:
        part = []
        for w in s["words"]:
            part.append(w)
            if w[0].rstrip("\"'”’")[-1:] in tuple(".,?!;:") or w is s["words"][-1]:
                n = -(-len(part) // most)
                q = [round(k * len(part) / n) for k in range(n + 1)]
                out += [part[x:y] for x, y in zip(q, q[1:])]
                part = []
    r = []
    for p in out:                                     # very short pieces of one sentence stay together
        if r and len(r[-1]) + len(p) <= most and p[0][1] - r[-1][-1][2] < .35 and r[-1][-1][0].rstrip("\"'”’")[-1:] not in tuple(".?!"):
            r[-1] = r[-1] + p
        else:
            r.append(p)
    nice = lambda x: re.sub(r'(^|[\s(])"', r"\1“", x.replace("...", "…").replace("'", "’")).replace('"', "”")
    return [dict(a=c[0][1] - .08, s=nice(" ".join(x[0] for x in c)),
                 b=r[k + 1][0][1] - .08 if k + 1 < len(r) and r[k + 1][0][1] - c[-1][2] < .7 else c[-1][2] + .55) for k, c in enumerate(r)]


def small(text, size, col, spacing=0, name="Cormorant-600", widest=980):
    F = font(name, size)
    while sum(F.getlength(c) + spacing for c in text) > widest and size > 20:
        size -= 1
        F = font(name, size)
    im = Image.new("RGBA", (int(sum(F.getlength(c) + spacing for c in text)) + 40, int(size * 1.6)), (*col, 0))
    d, x = ImageDraw.Draw(im), 20
    for c in text:
        d.text((x, size * 1.15), c, font=F, fill=(*col, 255), anchor="ls")
        x += F.getlength(c) + spacing
    return np.asarray(im)


def paste(f, a, x, y, k=1.0, shade=0.0):
    h, w = a.shape[:2]
    x, y, q = int(x), int(y), 26
    if shade:
        r = f[y - q:y + h + q, x - q:x + w + q]
        b = cv2.GaussianBlur(cv2.copyMakeBorder(a[..., 3], q, q, q, q, cv2.BORDER_CONSTANT), (0, 0), 9).astype(np.float32) / 255
        r[:] = cv2.multiply(r, cv2.merge([1 - np.clip(b * 2.2, 0, 1) * shade * k] * 3), dtype=cv2.CV_8U)
    m = a[..., 3:].astype(np.float32) / 255 * k
    f[y:y + h, x:x + w] = np.clip(f[y:y + h, x:x + w] * (1 - m) + a[..., 2::-1].astype(np.float32) * m, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the film
class Film:
    def __init__(self, spec, TL, root):
        self.TL, self.total, self.late = TL, TL[-1]["scene_end"], []
        p = spec["painting"]
        im = load(os.path.join(root, p["file"]))
        self.sharp = p.get("px", im.shape[1]) / U                           # pixels of the scan per unit (a draft draws a small preview, but moves as the real film will)
        self.P, self.PH = pyramid(grade(im)), U * im.shape[0] / im.shape[1]
        self.full = max(U, self.PH * W / TALL)
        self.whole = (U / 2, self.PH / 2)
        ev = spec["timeline"]
        self.cam = Camera(self.stops([e for e in ev if e["type"] in ("look", "whole")]), self.total)
        self.lights = [e for e in ev if e["type"] == "light"]
        self.pics = []
        for e in ev:
            if e["type"] == "picture":
                im = load(os.path.join(root, e["file"]), 3000)
                self.pics.append(dict(P=pyramid(grade(im, .9, 1.05)), w=im.shape[1], h=im.shape[0], a=e["at"], b=e["to"], lab=self.label(e.get("title", ""), e.get("by", ""))))
        t = next((e for e in ev if e["type"] == "title"), None)
        first = next((i for i, s in enumerate(spec["script"]) if s.get("beat") == "reveal1"), min(2, len(TL) - 1))
        self.title = (t["at"], t["to"]) if t else (TL[first]["start"] + .3, TL[first]["end"] + .1)
        self.lab = self.label(p["title"], p.get("by") or " · ".join(x for x in (p.get("artist"), p.get("year")) if x))
        self.mark = small("davinci decode", 34, GOLD, 5)
        self.words, self._c = phrases(TL), {}
        b = cv2.GaussianBlur(cv2.resize(cv2.resize(self.P[-1], (W, H)), (108, 192)), (0, 0), 13)
        self.back = cv2.convertScaleAbs(cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC), alpha=.20)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.vig = cv2.merge([1 - .30 * np.clip(((xx / W - .5) * 1.5) ** 2 + ((yy / H - .45) * 1.25) ** 2, 0, 1) - .30 * np.clip((yy - 1180) / 420, 0, 1)] * 3)

    @staticmethod
    def label(title, by):
        return [small(title, 40, CREAM) if title else None, small(by, 31, SAND) if by else None]

    # ---- where the camera is
    def view(self, e, at_end=False):
        """the view of an event: (x, y, width) in units"""
        stay = max(.5, e["to"] - e["at"]) if at_end else 0
        if e["type"] == "whole":
            return (*self.whole, self.full * (1 - .012 * min(stay, 4) if at_end else 1))
        cx, cy, rx, ry = e["region"]
        if "view" in e:
            w = e["view"][1 if at_end else 0] * U
        else:
            w = max(2 * rx * U * 1.35, 2 * ry * self.PH * 1.35 * W / 1150)
            w = min(max(w, 110.0, W / (1.9 * self.sharp)), self.full)         # never closer than the scan is sharp
            w *= 1 - min(.10, .03 + .02 * stay) if at_end else 1
        if at_end and "pan" in e:
            cx, cy = e["pan"]
        x, y = cx * U, cy * self.PH
        x = clamp(x, w / 2, U - w / 2) if w < U else U / 2
        up, down = FY / W * w, (H - FY) / W * w                              # keep the frame filled when the painting is tall enough
        if up + down <= self.PH:
            if y - up < -.08 * w:
                y = up
            if y + down > self.PH + .75 * w:
                y = self.PH + .75 * w - down
        return x, y, w

    def stops(self, ev):
        """[(arrive, leave, view on arriving, view on leaving)] from the looks of the timeline. An event without "to" is held until
        the camera has to leave for the next one. A move always gets the time it needs: if two places are asked for too quickly,
        the camera leaves the first one sooner, and only then arrives at the second one later (self.late)."""
        ev = sorted((dict(e) for e in ev), key=lambda e: e["at"])
        S = [dict(a=0.0, b=None, v=(*self.whole, self.full * 1.0933), e=dict(type="whole"), least=2.4)]
        for e in ev:
            last, v = S[-1], self.view(e)
            need = unhurried(last["v"], v)
            leave = e["at"] - need if last["b"] is None else min(last["b"], e["at"] - need)
            last["b"] = max(last["a"] + last["least"], leave)
            a = max(e["at"], last["b"] + need * .8)
            if a - e["at"] > .05:
                self.late.append((e["at"], a - e["at"]))
            S.append(dict(a=a, b=e.get("to"), v=v, e=e, least=.6))
        if S[-1]["b"] is None or S[-1]["b"] > self.total - 1.5:
            S[-1]["b"] = self.total
        out = [(0.0, S[0]["b"], S[0]["v"], (*self.whole, self.full))]
        return out + [(s["a"], max(s["b"], s["a"] + .4), s["v"], self.view({**s["e"], "at": s["a"], "to": s["b"]}, True)) for s in S[1:]]

    # ---- one picture
    def spotlight(self, f, t, cam):
        """the places the story names stay lit while the rest of the painting steps back"""
        on = [(e["region"], seen(t, e["at"], e["to"], e.get("fade", .45)) * e.get("strength", 1.0)) for e in self.lights]
        dim = .56 * max([k for _, k in on], default=0)
        if dim < .01:
            return f
        q, z = 8, W / cam[2]
        yy, xx = np.mgrid[0:H // q, 0:W // q].astype(np.float32) * q
        m = np.zeros_like(xx)
        for (cx, cy, rx, ry), k in on:
            r = np.sqrt(((xx - W / 2 - (cx * U - cam[0]) * z) / (rx * U * z)) ** 2 + ((yy - FY - (cy * self.PH - cam[1]) * z) / (ry * self.PH * z)) ** 2)
            m = np.maximum(m, k * np.clip(1.45 - r, 0, 1) ** .8)
        m = cv2.resize(1 - dim * (1 - np.clip(m, 0, 1)), (W, H), interpolation=cv2.INTER_LINEAR)
        return cv2.multiply(f, cv2.merge([m] * 3), dtype=cv2.CV_8U)

    def paint(self, t):
        c = self.cam(t)
        z, f = W / c[2], draw(self.P, *c)
        x0, y0, x1, y1 = W / 2 - c[0] * z, FY - c[1] * z, W / 2 + (U - c[0]) * z, FY + (self.PH - c[1]) * z
        if x0 > 0 or y0 > 0 or x1 < W or y1 < H:                           # around the painting: its own colours, very dark, and a soft edge
            m = np.zeros((H, W), np.uint8)
            cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)) - 1, int(round(y1)) - 1), 255, -1)
            sh = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4)), (0, 0), 9), (W, H)).astype(np.float32) / 255
            f = np.where(m[..., None] > 0, f, cv2.multiply(self.back, cv2.merge([1 - .55 * sh] * 3), dtype=cv2.CV_8U))
        return self.spotlight(f, t, c)

    def frame(self, t):
        f = self.paint(t)
        for p in self.pics:                                                # the one other picture: it fades in, and away again
            k = ease(seg(t, p["a"] - .15, p["a"] + .55)) * (1 - ease(seg(t, p["b"] - .7, p["b"])))
            if k > 0:
                ow, oh = p["w"], p["h"]
                z = 1.02 + .05 * seg(t, p["a"], p["b"] + 1.4)
                wide = max(ow, oh * W / PTALL) / z                             # units across: a tall picture stays whole
                v = draw(p["P"], ow / 2, oh * .47, wide, ow)
                x0, x1 = int(round(W / 2 - ow / 2 * W / wide)), int(round(W / 2 + ow / 2 * W / wide))
                y0, y1 = int(FY - oh * .47 * W / wide), int(FY + oh * .53 * W / wide)
                b = self.back.copy()
                b[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] = v[max(0, y0):min(H, y1), max(0, x0):min(W, x1)]
                f = cv2.addWeighted(f, 1 - k, b, k, 0)
        f = cv2.multiply(f, self.vig, dtype=cv2.CV_8U)
        paste(f, self.mark, (W - self.mark.shape[1]) / 2, 120, .9, .45)
        for lab, a, b in [(self.lab, *self.title)] + [(p["lab"], p["a"] + .5, p["b"] - .25) for p in self.pics]:
            k = seen(t, a, b)
            if k > .01:
                for x, y in zip(lab, (196, 250)):
                    if x is not None:
                        paste(f, x, (W - x.shape[1]) / 2, y, k, .55)
        self.caption(f, t)
        return f

    def caption(self, f, t, y=1490, size=86, wide=940):
        c = next((c for c in self.words if c["a"] <= t < c["b"]), None)
        if not c:
            return
        if c["a"] not in self._c:
            F, ws, best = font("Cormorant-700", size), c["s"].split(" "), None
            if F.getlength(c["s"]) > wide:
                for k in range(1, len(ws)):
                    a, b = " ".join(ws[:k]), " ".join(ws[k:])
                    best = min(best or (9e9,), (max(F.getlength(a), F.getlength(b)), [a, b]))
            lines = best[1] if best else [c["s"]]
            im = Image.new("L", (W, int(size * 1.12 * len(lines) + 90)), 0)
            d = ImageDraw.Draw(im)
            for i, x in enumerate(lines):
                d.text((W / 2, 45 + size * .86 + i * size * 1.08), x, font=F, fill=255, anchor="ms")
            sh = np.asarray(im.filter(ImageFilter.GaussianBlur(16)), np.float32) * 1.5 + np.asarray(im.filter(ImageFilter.GaussianBlur(4)), np.float32) * .9
            self._c = {c["a"]: (np.asarray(im, np.float32)[..., None] / 255, np.clip(sh, 0, 200)[..., None] / 255, len(lines))}
        m, s, n = self._c[c["a"]]
        k = ease(seg(t, c["a"], c["a"] + .18)) * (1 - ease(seg(t, c["b"] - .16, c["b"])))
        y0 = int(y - (n - 1) * size * .54 - 45)
        b = f[y0:y0 + m.shape[0]].astype(np.float32) * (1 - s * k * .85)
        f[y0:y0 + m.shape[0]] = np.clip(b * (1 - m * k) + 255 * m * k, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the sound
R = 48000


def _ffmpeg_audio(x, *args):
    """runs sound through ffmpeg: float in, float out"""
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ac", str(x.shape[1]), *args[0], "-i", "-", *args[1], "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32)


def mix(voice, sr, music, total):
    """the voice in front in a small room, the piano far below it, stepping back further while the voice speaks"""
    M = int(total * R)
    v = _ffmpeg_audio(voice[:, None], ["-ar", str(sr)], ["-ar", str(R)])
    v = np.pad(v, (0, max(0, M - len(v))))[:M]
    v = v * .125 / np.sqrt((v[np.abs(v) > .02] ** 2).mean())
    q = np.hanning(61)
    e = np.convolve(np.convolve(np.abs(v), np.ones(4800) / 4800, "same")[::480], q / q.sum(), "same")
    e = np.interp(np.arange(M), np.arange(len(e)) * 480, np.clip(e / np.percentile(e, 80), 0, 1))       # where the voice is
    m = np.pad(music, ((0, max(0, M - len(music))), (0, 0)))[:M]
    m = m / np.sqrt((m ** 2).mean()) * .125 * 10 ** (-19.5 / 20) * 2.2 * (1 - .60 * e)[:, None]
    n, rng = int(.55 * R), np.random.default_rng(3)
    room = []
    for _ in "lr":
        x = rng.normal(0, 1, n) * np.exp(-np.arange(n) / R * 5.5 / .55)
        fr = np.fft.rfftfreq(n, 1 / R)
        h = np.fft.irfft(np.fft.rfft(x) / (1 + (fr / 5200) ** 6) * (1 - 1 / (1 + (fr / 260) ** 6)), n)
        h /= np.sqrt((h ** 2).sum())
        room.append(np.fft.irfft(np.fft.rfft(v, M + n) * np.fft.rfft(h, M + n), M + n)[:M])
    x = v[:, None] + .045 * np.stack(room, 1) + m
    x = np.tanh(x * np.minimum(1, (total - np.arange(M) / R) / .9)[:, None]) * .98
    return x


def loudness(path):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    k = o[o.rindex("Summary:"):]
    g = lambda n: float(k[k.index(n) + len(n):].split()[0])
    return g("I:"), g("Peak:")


def sound(voice, sr, music, total, path):
    """-15 LUFS, the loudness of the film the owner approved"""
    raw = path + ".raw.wav"
    x = mix(voice, sr, music, total)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", str(R), "-i", "-", "-c:a", "pcm_f32le", raw], input=x.astype(np.float32).tobytes(), check=True)
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"volume={-15 - loudness(raw)[0]:.2f}dB,alimiter=limit=0.80:level=false:attack=3:release=80", "-ar", str(R), path])
    os.remove(raw)
    print("  loudness %.1f LUFS, peak %.1f dB" % loudness(path), flush=True)


# ---------------------------------------------------------------- filming
_film = None


def _part(a):
    lo, hi, path = a
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "1", path], stdin=subprocess.PIPE)
    for k in range(lo, hi):
        p.stdin.write(_film.frame(k / FPS).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg could not write " + path)
    return path


def render(spec, TL, voice, sr, root, out_path, tmp, frames_only=None):
    """spec has all cue strings already resolved to seconds."""
    global _film
    _film = film = Film(spec, TL, root)
    for at, d in film.late:
        print(f"WARNING: the camera reaches the place it should show at {at:.1f}s {d:.1f}s late: give it more time (an earlier \"to\" before it, or one look less)")
    if frames_only is not None:
        paths = []
        for t in frames_only:
            p = os.path.join(tmp, f"{spec['id']}_{t:06.2f}.png")
            cv2.imwrite(p, film.frame(t))
            paths.append(p)
        return paths
    import piano
    n, N = os.cpu_count() or 2, int(round(film.total * FPS))
    parts = [(N * i // n, N * (i + 1) // n, os.path.join(tmp, f"{spec['id']}_{i}.mp4")) for i in range(n)]
    with mp.get_context("fork").Pool(n) as pool:
        pool.map(_part, parts, chunksize=1)
    m = spec["music"]
    music = piano.render(os.path.join(root, m["midi"]), film.total, eighth_bpm=m.get("bpm", 84), pickup=m.get("pickup", 0), bar=m.get("bar", 8), start=m.get("start", 0))
    wav, lst = os.path.join(tmp, spec["id"] + ".wav"), os.path.join(tmp, spec["id"] + "_parts.txt")
    sound(voice, sr, music, film.total, wav)
    with open(lst, "w") as f:
        f.write("".join(f"file '{os.path.abspath(p)}'\n" for _, _, p in parts))
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                           "-c:a", "aac", "-b:a", "256k", "-ar", str(R), "-movflags", "+faststart", "-t", f"{film.total:.3f}", out_path])
    for x in [p for _, _, p in parts] + [lst]:
        os.remove(x)
    return out_path
