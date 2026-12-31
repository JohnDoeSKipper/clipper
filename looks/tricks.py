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

def mouth(im, mouths, k):
    """open mouths (x, y, half width, half height) that close: k = how much of the height is left, for each one"""
    x, y = grid(im); Y = y.copy()
    for (cx, cy, rx, ry), s in zip(mouths, k):
        d = np.abs(y - cy); R = ry * 3.4; n = np.where(d < ry * s, d / s, np.where(d < R, ry + (d - ry * s) * (R - ry) / (R - ry * s), d)); w = 1 - smooth((np.abs(x - cx) - .9 * rx) / (1.2 * rx)); Y += np.where(d < R, (np.sign(y - cy) * n + cy - y) * w, 0)
    return warp(im, x, Y)
def march(im, people, step, bob=5, turn=2.2, seed=1, **k):
    """little figures go on in small steps: people = (outline, to the right, down in every step); every other step one of them is lifted a little and leans to the other side"""
    r = np.random.default_rng(seed); by = []
    for p, dx, dy in people: j = int(r.integers(2)); up = (step + j) % 2; y = max(q[1] for q in p); x = np.mean([q[0] for q in p if q[1] > y - 40]); by.append((x, y, turn if up else -turn, dx * step, dy * step - bob * up))
    return limb(im, [p for p, *_ in people], by, joint=0, smoothed=2., **k)
def pull(im, places):
    """soft places of a face (a corner of the mouth, an eyebrow) are pushed a little: (x, y, half width, half height, to the right, down)"""
    x, y = grid(im); U, V = np.zeros_like(x), np.zeros_like(x)
    for cx, cy, rx, ry, dx, dy in places: w = 1 - smooth((np.hypot((x - cx) / (rx + abs(dx)), (y - cy) / (ry + abs(dy))) - .45) / .95); U += w * dx; V += w * dy
    return warp(im, x - U, y - V)
def gaze(im, base, e):
    """the eyes look somewhere before something else happens (base: number of the picture, e: E(...) of looks/moves.py)"""
    from eyes import make; return make(im, base, 1., 0, **e)
def chain(im, steps):
    """several of these things, one after the other"""
    for s in steps: im = globals()[s["do"]](im, **{k: v for k, v in s.items() if k != "do"})
    return im

def cut(im, p, grow=9, keep=11, s=1.5):
    """the exact mask of a thing inside a rough outline p"""
    m = shape(im, *(p if isinstance(p[0][0], (tuple, list)) else [p])); ys, xs = np.nonzero(m); y0, y1, x0, x1 = max(0, ys.min() - 40), min(im.shape[0], ys.max() + 41), max(0, xs.min() - 40), min(im.shape[1], xs.max() + 41); q = m[y0:y1, x0:x1]; g = np.full(q.shape, cv2.GC_BGD, np.uint8); g[cv2.dilate(q, np.ones((grow, grow), np.uint8)) > 0] = cv2.GC_PR_BGD; g[q > 0] = cv2.GC_PR_FGD; g[cv2.erode(q, np.ones((keep, keep), np.uint8)) > 0] = cv2.GC_FGD
    cv2.grabCut(im[y0:y1, x0:x1].copy(), g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); a = ((g == 1) | (g == 3)).astype(np.uint8) * 255; a = (cv2.GaussianBlur(cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), (0, 0), s) > 120).astype(np.uint8) * 255; out = np.zeros_like(m); out[y0:y1, x0:x1] = a; return out
def limb(im, parts, by, front=(), top=(), joint=18, grain=None, lines=None, across=False, smoothed=1.5, haze=0, like=None, apart=False, wide=9, sure=(), plate=None, spread=0, exact=False, cast=None):
    """an arm, a broom, a crown (rough outline, cut out exactly) that moves far: what is behind it is filled in, then it is laid back, by = (pivot x, pivot y, degrees, to the right, down, and if wanted: size, 1 = the other way round, how much of its length is left: a finger that bends towards us is shorter). exact: the outline is right to the pixel. apart: the parts stand close together (fingers), the colour of one must not run into the place of the other. sure: outlines that belong to the part for certain (a white stick in front of a white scarf), one list for each part. plate: a whole picture without the parts, for what cannot be guessed from the edges (faces behind an arm). front: outlines of things beside it whose colour must not run into the empty place and which stay as they are; top: outlines of what is in front of it (the hand that holds it); joint: this close to the pivot everything stays as it was drawn; haze: how unsharp the filled place is; like: (dx, dy) the empty place looks like the one so far to the right and down (written lines go on), but only below the last line; lines: upright lines behind it, as in heal.zones (across: lines from left to right)"""
    x, y = grid(im); body = shape(im, *front, *top) if front or top else np.zeros(im.shape[:2], np.uint8); M = [shape(im, p) if exact else cut(im, p, s=smoothed) | (shape(im, *sure[i]) if i < len(sure) and sure[i] else 0) for i, p in enumerate(parts)]; out = im; T = lambda a: a.transpose(1, 0, 2).copy() if a.ndim == 3 else a.T.copy()
    for n, (m, (px, py, *_)) in enumerate(zip(M, by)):
        hole = cv2.dilate(m, np.ones((wide, wide), np.uint8)); hole[(body > 0) | (np.hypot(x - px, y - py) < joint)] = 0; skip = cv2.bitwise_or(body, cv2.dilate(np.max(M[n:], 0) if apart else m, np.ones((wide, wide), np.uint8))) & (255 - hole)
        out = (T(zones(T(out), T(hole), [[(b, a) for a, b in l] for l in lines], skip=T(skip))) if across else zones(out, hole, lines, skip=skip)) if lines else heal(out, hole, grain, skip=skip if skip.any() else None)
        if like:
            R = np.float32([[1, 0, -like[0]], [0, 1, -like[1]]]); far = cv2.warpAffine(255 - cv2.dilate(cv2.bitwise_or(np.max(M, 0), body), np.ones((9, 9), np.uint8)), R, im.shape[1::-1]); k = cv2.bitwise_and(cv2.erode(far, np.ones((9, 9), np.uint8)), hole); k = soft(k, 2.) * soft(cv2.dilate(hole, np.ones((3, 3), np.uint8)), 1.) * (smooth((y - np.interp(x, [a for a, _ in lines[-1]], [b for _, b in lines[-1]]) - 2) / 5)[..., None] if across and lines else 1); out = mix(out, cv2.warpAffine(im, R, im.shape[1::-1]), k)
        if plate: out = mix(out, cv2.imread(f"{IN}/pic_{plate}.jpg"), soft(hole, 1.) if not spread else soft(cv2.dilate(hole, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * spread + 1,) * 2)), 2.))        # spread: the plate goes over softly into the drawing by itself, so more of it is taken
        if haze and not plate: out = mix(out, cv2.GaussianBlur(out, (0, 0), haze), soft(cv2.erode(hole, np.ones((3, 3), np.uint8)), 2.))
    for m, (px, py, a, dx, dy, *z) in zip(M, by):
        R = cv2.getRotationMatrix2D((px, py), -a, z[0] if z else 1); R[:, 2] += (dx, dy); R = R @ np.float64([[-1, 0, 2 * px], [0, 1, 0], [0, 0, 1]]) if len(z) > 1 and z[1] else R
        if len(z) > 2: ys, xs = np.nonzero(m); v = np.float64([xs.mean() - px, ys.mean() - py]); v /= np.hypot(*v); S = np.eye(2) + (z[2] - 1) * np.outer(v, v); R = R @ np.vstack([np.hstack([S, (np.float64([px, py]) - S @ (px, py))[:, None]]), [0, 0, 1]])
        w = cv2.warpAffine(cv2.erode(m, np.ones((3, 3), np.uint8)), R, im.shape[1::-1])
        if cast: k = soft(cv2.warpAffine(w, np.float32([[1, 0, cast[0]], [0, 1, cast[1]]]), im.shape[1::-1]), cast[2]) * cast[3] * (1 - soft(w, .8)); out = np.clip(out * (1 - k) + .5, 0, 255).astype(np.uint8)        # its soft shadow goes with it: (right, down, how soft, how dark)
        out = mix(out, cv2.warpAffine(im, R, im.shape[1::-1], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), soft(w, .9))
    out = mix(out, im, soft(shape(im, *top), 1.)) if top else out
    for px, py, *_ in by if joint else (): out = mix(out, im, (1 - smooth((np.hypot(x - px, y - py) - joint * .7) / (joint * .6)))[..., None])
    return out
def signet(im, stone, gone, band, outline, to, step):
    """a ring with a big stone is turned on its finger: 1 = the stone has moved a little, 2 = it is half gone behind the finger, 3 = only the band is left. stone: (x, y, half width, half height), gone: outline of everything that belongs to stone and setting, band: outline of what stays, outline: the edge of the finger, over which the stone goes [(x, y), ...], to: the direction (x, y)"""
    x, y = grid(im); cx, cy, rx, ry = stone; u = np.float64(to) / np.hypot(*to); hole = shape(im, gone); keep = shape(im, band); hole[keep > 0] = 0; inside = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(inside, [np.int32(list(outline) + [(outline[-1][0], im.shape[0]), (im.shape[1], im.shape[0]), (im.shape[1], outline[0][1])])], 255); hole &= cv2.erode(inside, np.ones((3, 3), np.uint8)); empty = mix(heal(im, hole, skip=keep | cv2.dilate(255 - inside, np.ones((9, 9), np.uint8)) & ~hole), im, soft(keep, .9))
    if step == 3: return empty
    d, q = ((12, .84), (30, .52))[step - 1]; S = np.eye(2) + (q - 1) * np.outer(u, u); c = np.float64([cx, cy]); R = np.hstack([S, (c + u * d - S @ c)[:, None]]); e = np.zeros(im.shape[:2], np.uint8); cv2.ellipse(e, (round(cx), round(cy)), (round(rx), round(ry)), 0, 0, 360, 255, -1); m = cv2.warpAffine(e, R, im.shape[1::-1]); a = cv2.warpAffine(im, R, im.shape[1::-1], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if step == 1: return mix(heal(im, cv2.dilate(e, np.ones((5, 5), np.uint8)) & ~keep, skip=keep), a, soft(m, .9))
    return mix(empty, a, soft(m, .9) * (1 - soft(inside, .9)))
def drop(im, x, y, r, colour=(246, 226, 196)):
    """one drop of clear, a little blue water that hangs on a face: a small lens with a light spot"""
    X, Y = grid(im); u, v = (X - x) / r, (Y - y) / r; h = np.where(v < 0, v / 1.55, v); w = np.where(v < 0, np.sqrt(np.clip(1 - h ** 2, 1e-4, 1)) * (1 - .42 * np.clip(-h, 0, 1) ** 1.2), np.sqrt(np.clip(1 - h ** 2, 1e-4, 1))); d = np.where(np.abs(h) < 1, np.abs(u) / np.maximum(w, .02), 9.); d = np.maximum(d, np.abs(h)); e = (d - 1) * r * w; a = np.where(np.abs(h) < 1, 1 - smooth((e + .8) / 1.6), 0); a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), .7); q = np.clip(d, 0, 1)
    big = warp(im, X - (X - x) * (1 - q ** 2) * .5, Y - (Y - y) * (1 - q ** 2) * .5).astype(np.float32); o = big * .52 + np.float32(colour) * .48; o = o * (1.02 + .10 * np.clip(v, -1, 1) - .16 * smooth((q - .7) / .3))[..., None]; k = 1 - smooth((np.hypot((u + .33) / .26, (v + .20) / .36) - .7) / .5); o = o * (1 - k[..., None]) + 255 * k[..., None]
    s = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 1.5], [0, 1, r * .28]]), im.shape[1::-1]), (0, 0), r * .22) * .32 * (1 - a); return np.clip(im * (1 - s[..., None]) * (1 - a[..., None]) + o * a[..., None], 0, 255).astype(np.uint8)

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

def come(im, empty, thing, dx, dy, shade=None):
    """something that stands at the edge of the picture comes in: thing = its outline; empty = the same picture without it (looks/in/pic_<empty>.jpg); it stands dx, dy away from where it was drawn; shade: outline of its shadow on the ground, which goes with it"""
    e = cv2.imread(f"{IN}/pic_{empty}.jpg").astype(np.float32); m = cv2.erode(cut(im, thing), np.ones((3, 3), np.uint8)); M = np.float32([[1, 0, dx], [0, 1, dy]]); go = lambda a, M=M: cv2.warpAffine(a, M, im.shape[1::-1], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if shade: s = np.clip(cv2.GaussianBlur(im.astype(np.float32), (0, 0), 4) / np.maximum(cv2.GaussianBlur(e, (0, 0), 4), 1), .2, 1); s = 1 - (1 - s) * soft(shape(im, shade), 5.); e = e * np.clip(go(s, np.float32([[1, 0, dx], [0, 1, 0]])), .2, 1)
    return mix(e, go(im), soft(go(m), 1.))

def apart(im, e, outline, m, clear):
    """the exact outline of a thing whose empty place is known: m (cut by eye) is put right with the difference between the picture and the empty one, above the line y = clear; only warm colours (hair, skin) are added"""
    d = cv2.GaussianBlur(np.abs(im.astype(np.float32) - e).max(2), (0, 0), .8); p = shape(im, outline); near, core = cv2.dilate(p, np.ones((41, 41), np.uint8)), cv2.erode(p, np.ones((31, 31), np.uint8)); y = np.arange(im.shape[0])[:, None] < clear; m = m.copy(); q = im.astype(np.int32); warm = (q[..., 2] - q[..., 1] > 26) & (q[..., 2] - q[..., 0] > 26); m[(d > 46) & (near > 0) & y & warm] = 255; m[(d < 20) & (core == 0) & y] = 0; m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats((m > 127).astype(np.uint8)); return np.where(l == 1 + st[1:, 4].argmax(), m, 0).astype(np.uint8)
def stroll(im, empty, man, legs, k, foot, mid=341, ground=1190, up=210, clear=0):
    """a man seen from behind walks away through the empty picture: k = how small he is already, foot = 1: the other foot is lifted (his legs the other way round, the body leans to the other side); clear: above this line everything that differs from the empty picture belongs to him, so his outline is exact"""
    e = cv2.imread(f"{IN}/pic_{empty}.jpg"); m = cut(im, man); m = apart(im, e, man, m, clear) if clear else m; l = cut(im, legs); top = min(q[1] for q in legs); f = im.astype(np.float32); body = m.copy(); body[top + 14:][l[top + 14:] > 0] = 0; lm = l if not foot else cv2.warpAffine(l, np.float32([[-1, 0, 2 * mid], [0, 1, 0]]), im.shape[1::-1]); li = f if not foot else cv2.warpAffine(f, np.float32([[-1, 0, 2 * mid], [0, 1, 0]]), im.shape[1::-1])
    def place(a, q, turn, bob): R = cv2.getRotationMatrix2D((mid, top), turn, 1); R[:, 2] += (0, bob); S = np.float64([[k, 0, mid * (1 - k)], [0, k, ground * (1 - k) - up * (1 - k)], [0, 0, 1]]); R = (S @ np.vstack([R, [0, 0, 1]]))[:2]; return cv2.warpAffine(a, R, im.shape[1::-1], flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(cv2.erode(q, np.ones((3, 3), np.uint8)), R, im.shape[1::-1])
    (la, lq), (ba, bq) = place(li, lm, 0, 0), place(f, body, -2.2 if foot else 1.4, -5 if foot else 0); gy = np.nonzero((lq > 127).any(1))[0].max(); s = cv2.GaussianBlur(cv2.warpAffine(cv2.morphologyEx(np.maximum(lq, bq), cv2.MORPH_CLOSE, np.ones((95, 95), np.uint8)), np.float32([[1, -.34, .34 * gy], [0, -.085, 1.085 * gy - 18]]), im.shape[1::-1]).astype(np.float32) / 255, (0, 0), 5.5)[..., None] * .5; out = e * (1 - s * np.float32([.86, .96, 1.04])); out = mix(out, la, soft(lq, .9)); return mix(out, ba, soft(bq, .9))
def page(im, sheet, hands, k=None, spine=((100, 680), (128, 962)), free=((548, 716), (552, 972)), axis=325, up=(120, 60)):
    """a page of handwritten music is turned: the sheet gets other notes (its own, the other way round); k: the page that is being turned is still in the air, 1 = just lifted on the right, 0 = lies on the left. hands: they stay in front of it"""
    m = shape(im, sheet); h, w = m.shape; f = im.astype(np.float32); x, y = grid(im); keep = soft(np.max([cut(im, q) for q in hands], 0), 1.); q = cv2.erode(m, np.ones((9, 9), np.uint8)); ink = cv2.morphologyEx(im, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))); paper = cv2.GaussianBlur(ink, (0, 0), 5).astype(np.float32); r = np.clip(f / np.maximum(paper, 1), 0, 1); r = np.where(((cv2.dilate(shape(im, *hands), np.ones((13, 13), np.uint8)) > 0) | (cv2.erode(m, np.ones((33, 33), np.uint8)) == 0))[..., None], 1, r); r = cv2.remap(r, (2 * axis - x).astype(np.float32), y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1)); inner = soft(q, 3.); out = f * (1 - inner) + paper * r * inner
    if k is not None:
        s0, s1, f0, f1 = map(np.float32, (*spine, *free)); a, b = s0 + (f0 - s0) * k, s1 + (f1 - s1) * k; lift = np.sin(np.pi * k); a[1] -= up[0] * lift; b[1] -= up[1] * lift; t = np.linspace(0, 1, 40)[:, None]; bow = lambda p, q, c: (1 - t) ** 2 * p + 2 * t * (1 - t) * ((p + q) / 2 + np.float32([0, c])) + t ** 2 * q; top, low = bow(s0, a, 26 * lift + 14 * k), bow(s1, b, 20 * lift); P = np.vstack([top, low[::-1]]); pm = np.zeros((h, w), np.uint8); cv2.fillPoly(pm, [np.int32(P * 16)], 255, cv2.LINE_AA, 4)
        sh = cv2.GaussianBlur(cv2.warpAffine(pm, np.float32([[1, 0, 26], [0, 1, 20]]), (w, h)).astype(np.float32) / 255, (0, 0), 13)[..., None] * .42 * (m[..., None] > 0); out = out * (1 - sh)
        u = np.clip((x - np.interp(y, [s0[1], s1[1]], [s0[0], s1[0]])) / max(1, (a[0] + b[0] - s0[0] - s1[0]) / 2), 0, 1); v = np.clip((y - 660) / 310, 0, 1); col = np.float32([128, 226, 244]) * (1 - v[..., None]) + np.float32([70, 186, 226]) * v[..., None]; col = col * (.74 + .32 * np.sin(np.pi * (.12 + .62 * u)))[..., None]; col += cv2.GaussianBlur(np.random.default_rng(3).normal(0, 9, (h, w)).astype(np.float32), (0, 0), 1.6)[..., None]
        edge = np.zeros((h, w), np.uint8); cv2.polylines(edge, [np.int32((top + (0, 3)) * 16)], False, 255, 6, cv2.LINE_AA, 4); cv2.polylines(edge, [np.int32(np.float32([a + (-3, 2), b + (-3, -2)]) * 16)], False, 255, 5, cv2.LINE_AA, 4); e = cv2.GaussianBlur(edge.astype(np.float32) / 255, (0, 0), .9)[..., None]; col = col * (1 - e) + np.float32([190, 246, 255]) * e; pa = cv2.GaussianBlur(pm.astype(np.float32) / 255, (0, 0), .8)[..., None]; out = out * (1 - pa) + col * pa
    return np.clip(out * (1 - keep) + f * keep, 0, 255).astype(np.uint8)
def drive(im, empty, car, dx):
    """a car rolls through the picture; empty: the picture without it, or None if the car always covers its own old place"""
    e = cv2.imread(f"{IN}/pic_{empty}.jpg") if empty else im; m = cut(im, car, s=2.4); R = np.float32([[1, 0, dx], [0, 1, 0]]); q = cv2.warpAffine(cv2.erode(m, np.ones((3, 3), np.uint8)), R, im.shape[1::-1], borderMode=cv2.BORDER_CONSTANT); return mix(e, cv2.warpAffine(im, R, im.shape[1::-1], borderMode=cv2.BORDER_REPLICATE), soft(q, 1.1))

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
