"""Small things that move by code inside a finished drawing: flames that lean, footprints that appear one after the other, candles that light up, a thing that rolls to and fro, a heap that sinks, somebody who walks in.
A pose of looks/moves.py written as T("lean", ...) comes from here; all numbers are places in the drawing (704 x 1280). Nothing is asked from the picture model, and nothing but the thing itself changes."""
import os
import cv2, numpy as np
from heal import heal, shape, fill, texture, zones
HERE = os.path.dirname(os.path.abspath(__file__)); IN = HERE + "/in"
smooth = lambda v: (lambda q: q * q * (3 - 2 * q))(np.clip(v, 0, 1))
def grid(im): y, x = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32); return x, y
def warp(im, x, y): return cv2.remap(im, x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def soft(m, s): return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), s)[..., None]
def mix(a, b, m): return np.clip(a * (1 - m) + b * m, 0, 255).astype(np.uint8)

def lean(im, flames, by):
    """flames: (x, top, base, half its width); by: how far the tip of each one goes to the side"""
    x, y = grid(im); X, Y = x.copy(), y.copy()
    for (cx, top, base, r), a in zip(flames, by):
        if not a: continue
        t = np.clip((base - y) / (base - top), 0, 1.6); w = 1 - smooth((np.abs(x - cx) - 1.6 * r - abs(a)) / (2.2 * r)); w = w * (1 - smooth((top - 14 - y) / 40)); X -= a * t ** 1.5 * w; Y -= -abs(a) * .28 * t * w      # a bent flame is a little lower
    return warp(im, X, Y)

def nudge(im, parts, by, fall=42):
    """parts of the picture (outlines) that move a little as one piece: by = for each one (pivot x, pivot y, degrees, to the right, down); what is around it gives way within `fall` pixels"""
    x, y = grid(im); X, Y = x.copy(), y.copy()
    for p, (px, py, a, dx, dy) in zip(parts, by):
        if not (a or dx or dy): continue
        m = shape(im, *(p if isinstance(p[0][0], (tuple, list)) else [p])); w = 1 - smooth((cv2.distanceTransform(255 - m, cv2.DIST_L2, 5) - 2) / fall); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 3); c, s = np.cos(np.radians(-a)), np.sin(np.radians(-a)); u, v = x - px - dx, y - py - dy; X += w * (px + c * u - s * v - x); Y += w * (py + s * u + c * v - y)
    return warp(im, X, Y)

def crowd(im, people, step, cloths=(), high=13, wide=9, seed=1, still=()):
    """many small people who jump, each at another moment: (x, y, r) = a head with its raised arms; step 0 to 3 goes round and round; high: how many pixels somebody with r = 40 jumps. cloths: (x, y, r) = handkerchiefs that swing from side to side, wide pixels for r = 18. still: outlines in front that do not move"""
    r = np.random.default_rng(seed); x, y = grid(im); U = np.zeros_like(x); V = np.zeros_like(x); S = np.full_like(x, 1e-9); w0 = np.zeros_like(x); A, B = np.zeros_like(x), np.zeros_like(x)
    box = lambda cx, cy, k, m: (slice(max(0, int(cy - m * k)), int(cy + m * k)), slice(max(0, int(cx - m * k)), int(cx + m * k)))
    for cx, cy, k in people:      # every head moves as one stiff piece; between two heads the nearer one decides
        j = int(r.integers(4)); a = -high * k / 40 * r.uniform(.75, 1.2) * (0, 1, .3, .85)[(step + j) % 4]; s = r.uniform(-.25, .25) * high * k / 40 * (1, -1, .5, -.5)[(step + j) % 4]; q = box(cx, cy, k, 2.6); d = np.hypot((x[q] - cx) / 1.12, np.where(y[q] < cy, y[q] - cy, (y[q] - cy) / .9)) / k; w = 1 - smooth((d - 1.) / .75); p = 1 / (d + .12) ** 9; U[q] += p * s; V[q] += p * a; S[q] += p; w0[q] = np.maximum(w0[q], w)
    for cx, cy, k in cloths: j = int(r.integers(2)); s = wide * k / 18 * (1 if (step + j) % 2 else -1) * r.uniform(.8, 1.2); q = box(cx, cy, k, 2.4); w = 1 - smooth((np.hypot(x[q] - cx, y[q] - cy) / k - .95) / 1.1); A[q] += w * s; B[q] -= w * abs(s) * .3
    for cx, cy, k in people: q = box(cx, cy, k, 1.6); h = smooth((np.hypot(x[q] - cx, y[q] - cy) / k - .8) / .28); A[q] *= h; B[q] *= h      # a handkerchief never pulls at a face
    U, V = U / S * w0 + A, V / S * w0 + B
    if still: h = 1 - smooth(1 - cv2.distanceTransform(255 - shape(im, *still), cv2.DIST_L2, 5) / 22); U, V = U * h, V * h
    return warp(im, x - cv2.GaussianBlur(U.astype(np.float32), (0, 0), 1.5), y - cv2.GaussianBlur(V.astype(np.float32), (0, 0), 1.5))

def appear(im, places, n, grain):
    """the places (outlines) are empty at first, then the first n of them are as they were drawn"""
    out = im
    for p in places: out = heal(out, shape(im, p), grain)
    for p in places[:n]: out = mix(out, im, soft(cv2.dilate(shape(im, p), np.ones((7, 7), np.uint8)), 2.2))
    return out

def candles(im, flames, n, torch, dark=.5):
    """the first n of the flames (x, top, base, half its width) burn; with each one it gets brighter. torch: (x, y, r) a place that stays bright"""
    x, y = grid(im); out = im.copy()
    for cx, top, base, r in flames[n:]:
        m = np.zeros(im.shape[:2], np.uint8); cv2.ellipse(m, (round(cx), round((top + base) / 2)), (round(r + 3), round((base - top) / 2 + 3)), 0, 0, 360, 255, -1); m[round(base):] = 0; k = np.zeros_like(m); k[round(base):] = 255; out = heal(out, m, skip=k); cv2.line(out, (round(cx), round(base)), (round(cx), round(base) - 6), (40, 52, 66), 2, cv2.LINE_AA)
    f = 1 - dark * (1 - n / len(flames)) * smooth((np.hypot(x - torch[0], y - torch[1]) - torch[2] * .35) / torch[2]); f = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 20)[..., None]; return np.clip(out * np.concatenate([f ** 1.25, f ** 1.08, f], 2), 0, 255).astype(np.uint8)

def roll(im, thing, foot, by, r):
    """a round thing (outline) rolls by some pixels on the place where it stands (foot); r: its radius"""
    m = shape(im, thing); x, (y0, y1, x0, x1) = fill(im, cv2.dilate(m, np.ones((9, 9), np.uint8))); back = im.copy(); back[y0:y1, x0:x1] = np.clip(x, 0, 255); c = (foot[0], foot[1] - r); M = cv2.getRotationMatrix2D(c, -np.degrees(by / r), 1); M[0, 2] += by; a = cv2.warpAffine(im, M, im.shape[1::-1], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); q = cv2.warpAffine(cv2.erode(m, np.ones((3, 3), np.uint8)), M, im.shape[1::-1]); return mix(back, a, soft(q, 1.1))

def sink(im, heaps, k, up=(0, 0), ground=None, corner=None):
    """heaps on a plain yellow ground: (left, right, top, bottom); k: how high each one is, 1 = as drawn; up: how far it still hangs in the air (it falls). ground: outline of the place that is empty then; corner: where wall and floor meet, [(x, y), ...]"""
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.int32); q = ((h[..., 2] < 95) | (h[..., 1] < 85) | (h[..., 0] > 60)).astype(np.uint8); m = np.zeros(im.shape[:2], np.uint8)
    for l, r, t, b in heaps:      # the outline: first by colour, then exactly
        g = np.full(q[t - 30:b + 30, max(0, l - 30):r + 30].shape, cv2.GC_BGD, np.uint8); a = q[t - 30:b + 30, max(0, l - 30):r + 30] * 1; a[:18] = a[-18:] = 0; near = cv2.dilate(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), np.ones((11, 11), np.uint8)); g[near > 0] = cv2.GC_PR_BGD; g[a > 0] = cv2.GC_PR_FGD; g[cv2.erode(a, np.ones((9, 9), np.uint8)) > 0] = cv2.GC_FGD; cv2.grabCut(im[t - 30:b + 30, max(0, l - 30):r + 30].copy(), g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); a = ((g == 1) | (g == 3)).astype(np.uint8) * 255; a = (cv2.GaussianBlur(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), (0, 0), 2.2) > 120).astype(np.uint8) * 255; m[t - 30:b + 30, max(0, l - 30):r + 30] |= a
    out = zones(im.transpose(1, 0, 2).copy(), shape(im, ground).T.copy(), [[(y, x) for x, y in corner]]).transpose(1, 0, 2).copy() if any(up) else im.copy()
    for (l, r, t, b), s, u in zip(heaps, k, up):
        if s == 1 and not u: continue
        o = np.zeros_like(m); o[t - 12:b + 12, l - 6:r + 6] = m[t - 12:b + 12, l - 6:r + 6]; x, (y0, y1, x0, x1) = fill(out, cv2.dilate(o, np.ones((13, 13), np.uint8))) if not u else (0, (0, 0, 0, 0)); out[y0:y1, x0:x1] = np.clip(x, 0, 255); M = np.float32([[1, 0, 0], [0, s, b * (1 - s) - u]]); out = mix(out, cv2.warpAffine(im, M, im.shape[1::-1], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), soft(cv2.warpAffine(o, M, im.shape[1::-1]), 1.1))
    return out

def come(im, empty, dx, dy, over=26, back=()):
    """something that stands at the left edge comes in: empty = the same picture without it (looks/in/pic_<empty>.jpg); it stands dx, dy away from where it was drawn"""
    e = cv2.imread(f"{IN}/pic_{empty}.jpg"); d = np.abs(cv2.GaussianBlur(im, (0, 0), 1.2).astype(np.int32) - cv2.GaussianBlur(e, (0, 0), 1.2)).max(2); m = (d > over).astype(np.uint8); n, L, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))); m = np.isin(L, [i for i in range(1, n) if st[i, 4] > 4000]).astype(np.uint8) * 255; M = np.float32([[1, 0, dx], [0, 1, dy]]); a = cv2.warpAffine(im, M, im.shape[1::-1], borderMode=cv2.BORDER_REPLICATE); q = cv2.warpAffine(m, M, im.shape[1::-1], borderMode=cv2.BORDER_REPLICATE); return mix(e, a, soft(q, 1.2))

_H = {}
def hat(n, colour, w, turn, flip):
    """a clay hat out of looks/hats, in a colour (B, G, R) or None = as it is, w pixels wide, turned"""
    q = (n, colour, w, round(turn / 5) * 5 % 360, flip)
    if q not in _H:
        a = cv2.imread(f"{HERE}/hats/hat{n}.png", -1).astype(np.float32); a = a[:, ::-1] if flip else a
        if colour: g = a[..., :3].max(2); g = g / np.percentile(g[a[..., 3] > 200], 80); a[..., :3] = np.clip(np.float32(colour) * g[..., None] ** .9, 0, 255)
        k = w / max(a.shape[:2]); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h, v = a.shape[:2]; d = int((h * h + v * v) ** .5) + 4; M = cv2.getRotationMatrix2D((v / 2, h / 2), q[3], 1); M[:, 2] += (d / 2 - v / 2, d / 2 - h / 2); a[..., :3] *= a[..., 3:] / 255; _H[q] = cv2.warpAffine(a, M, (d, d), flags=cv2.INTER_CUBIC)
    return _H[q]
def fly(f, step, n=17, seed=5, floor=1750, g=3300):
    """hats thrown up by a crowd, in front of the finished film picture f; step: twelfths of a second since the first throw"""
    r = np.random.default_rng(seed); H, W = f.shape[:2]; C = [None, None, (34, 34, 40), (40, 62, 104), (70, 92, 226), (44, 170, 232), (74, 118, 84), (190, 130, 178)]; L = []; out = f.astype(np.float32)
    for i in range(n): w = r.uniform(.45, 1) ** 1.2; L.append(dict(w=int(170 + 210 * w), x=(i + .5 + r.uniform(-.3, .3)) / n * W * 1.02, y=floor + 160 * w, vx=r.uniform(-190, 190), up=r.uniform(620, 1500), t0=r.choice([-.12, 0, .05, .1, .2, .3, .42, .55]), a=r.uniform(0, 360), s=r.uniform(130, 330) * r.choice([-1, 1]), k=int(r.choice([0, 1, 2, 3, 0, 3, 1])), c=C[i % len(C)], flip=bool(r.integers(2))))
    for h in sorted(L, key=lambda h: h["w"]):
        t = step / 12 - h["t0"]
        if t < 0: continue
        x, y = h["x"] + h["vx"] * t, h["y"] - (2 * g * h["up"]) ** .5 * t + g * t * t / 2; a = hat(h["k"], h["c"] if h["k"] != 1 or h["c"] else None, h["w"], h["a"] + h["s"] * t, h["flip"]); d = a.shape[0]; x0, y0 = round(x - d / 2), round(y - d / 2); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + d), min(H, y0 + d)
        if X1 > X0 and Y1 > Y0: p = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; q = p[..., 3:] / 255; out[Y0:Y1, X0:X1] = out[Y0:Y1, X0:X1] * (1 - q) + p[..., :3]
    return np.clip(out, 0, 255).astype(np.uint8)
FRONT = dict(fly=fly)      # laid over the finished film picture, whatever the puppets behind it do

def make(im, do, **k):
    """the changed drawing and where it is different"""
    out = globals()[do](im, **k); d = cv2.absdiff(out, im).max(2); m = cv2.dilate((d > 2).astype(np.uint8), np.ones((5, 5), np.uint8)); return out, cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.)
