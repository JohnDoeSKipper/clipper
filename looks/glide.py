"""The camera moves through a picture that stands still: people like statues, frozen in one moment, while the camera, the focus and the light move. Nothing can change its shape.
from glide import Still;  Still(picture, depth).frame(t) for t from 0 to 1.   python looks/glide.py <out.mp4> <picture> <depth.png> <seconds> [key=value ...]
cam = (x0, y0, z0, x1, y1, z1): sideways, up and forward, in hundredths of the picture width; focus = (from, to), 0 far .. 1 near; sweep = how much the light moves; dust = how many motes"""
import os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ease = lambda t: t * t * (3 - 2 * t)

class Still:
    def __init__(s, pic, dep, size=(1080, 1920), cam=(-1.6, 0, 0, 1.6, 0, 3), focus=None, sweep=.10, dust=26, seed=3, blur=5.5, flicker=0.):
        W, H = s.size = size; x = cv2.imread(pic); assert x is not None, pic
        if x.shape[1] < W - 60:
            from upscale import up; x = up(x, W)
        x = cv2.resize(x, (W, round(x.shape[0] * W / x.shape[1])), interpolation=cv2.INTER_LANCZOS4); o = (x.shape[0] - H) // 2; x = x[o:o + H] if o >= 0 else cv2.copyMakeBorder(x, -o, H - x.shape[0] + o, 0, 0, cv2.BORDER_REPLICATE); s.x = x.astype(np.float32) / 255
        d = cv2.imread(dep, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535; d = cv2.resize(d, (W, round(d.shape[0] * W / d.shape[1])), interpolation=cv2.INTER_CUBIC); d = d[o:o + H] if o >= 0 else cv2.copyMakeBorder(d, -o, H - d.shape[0] + o, 0, 0, cv2.BORDER_REPLICATE)
        lo, hi = np.percentile(d, [1, 99.5]); d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1); g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        r, e = 18, 4e-4; b = lambda k: cv2.boxFilter(k, -1, (2 * r + 1, 2 * r + 1)); mg, md = b(g), b(d); a = (b(g * d) - mg * md) / (b(g * g) - mg * mg + e); d = np.clip(b(a) * g + b(md - a * mg), 0, 1)      # the edges of the depth follow the edges of the picture
        s.d = cv2.GaussianBlur(cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), (0, 0), 3); s.cam, s.focus, s.sweep, s.blur, s.flicker = cam, focus, sweep, blur, flicker
        s.w, s.h = W // 2, H // 2; s.ds = cv2.resize(s.d, (s.w, s.h), interpolation=cv2.INTER_AREA); s.uy, s.ux = np.mgrid[0:s.h, 0:s.w].astype(np.float32) * 2 + .5
        if focus: s.soft = [s.x] + [cv2.GaussianBlur(s.x, (0, 0), k) for k in (blur * .35, blur * .7, blur)]
        k = np.random.default_rng(seed); s.m = np.stack([k.uniform(0, W, dust), k.uniform(0, H, dust), k.uniform(.4, 2.2, dust), k.uniform(-14, 14, dust), k.uniform(-20, -4, dust), k.uniform(0, 6.3, dust)], 1); s.k = k.uniform(0, 6.3, 4)
        s.shade = cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 14)
    def frame(s, t, sec=0.):
        W, H = s.size; q = ease(np.clip(t, 0, 1)) * .75 + np.clip(t, 0, 1) * .25; cx, cy, cz = (np.array(s.cam[:3]) * (1 - q) + np.array(s.cam[3:]) * q) / 100
        sx, sy = s.ux.copy(), s.uy.copy(); mx, my = W / 2, H / 2; keep = 1.012 + abs(np.array(s.cam)).reshape(2, 3)[:, :2].max() / 100 * .9      # a little closer, so that no edge comes into view
        for _ in range(5):
            d = cv2.remap(s.ds, (sx - .5) / 2, (sy - .5) / 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); z = keep * (1 + cz * (.35 + 1.3 * d)); p = d - .45; sx = mx + (s.ux - mx) / z - cx * W * p; sy = my + (s.uy - my) / z - cy * W * p
        up = lambda k: cv2.resize(k, (W, H), interpolation=cv2.INTER_LINEAR); X, Y = up(sx), up(sy); get = lambda im: cv2.remap(im, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); y = get(s.x)
        if s.focus:
            f = s.focus[0] * (1 - q) + s.focus[1] * q; dd = cv2.remap(s.d, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); c = np.clip((np.abs(dd - f) - .10) / .55, 0, 1) * 3; c = cv2.GaussianBlur(c, (0, 0), 5); L = [y] + [get(k) for k in s.soft[1:]]; y = sum(np.clip(1 - np.abs(c - i), 0, 1)[..., None] * L[i] for i in range(4))
        gx = np.linspace(0, 1, W, dtype=np.float32)[None]; a = -.15 + 1.3 * q; band = np.exp(-((gx - a) / .42) ** 2); light = 1 + s.sweep * (band - .55) + s.flicker * (.6 * np.sin(sec * 11 + s.k[0]) * np.sin(sec * 4.1 + s.k[1]) + .4 * np.sin(sec * 23 + s.k[2])); y = y * light[..., None] if np.ndim(light) == 2 else y * light
        for px, py, r, vx, vy, ph in s.m:      # dust in the light
            u, v = (px + vx * sec + 9 * np.sin(sec * .7 + ph)) % W, (py + vy * sec) % H; b = cv2.remap(s.shade, np.float32([[u]]), np.float32([[v]]), cv2.INTER_LINEAR)[0, 0] if False else s.shade[int(v), int(u)]
            g = .10 * (.5 + .5 * np.sin(sec * .9 + ph)) * (1 if b < .3 else .35); R = int(r * 3) + 1; x0, y0 = int(u), int(v)
            if R <= x0 < W - R - 1 and R <= y0 < H - R - 1: yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; y[y0 - R:y0 + R + 1, x0 - R:x0 + R + 1] += (g * np.exp(-((xx - (u - x0)) ** 2 + (yy - (v - y0)) ** 2) / (2 * r * r)))[..., None] * np.float32([.78, .90, 1.])
        return np.rint(np.clip(y, 0, 1) * 255).astype(np.uint8)

if __name__ == "__main__":
    out, pic, dep, secs, *kv = sys.argv[1:]; kw = {k: eval(v) for k, v in (x.split("=", 1) for x in kv)}; S = Still(pic, dep, **kw); n = round(float(secs) * 30); W, H = S.size
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE); [p.stdin.write(S.frame(i / (n - 1), i / 30).tobytes()) for i in range(n)]; p.stdin.close(); p.wait()
