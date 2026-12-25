"""Small movements that need no film model: the drawing itself is bent, by code, in seconds. python looks/alive.py <look>_<n> <picture or clip> <out.mp4> <seconds>
What moves is written in alive.json, in points of the 1080 wide picture:
  sway   box, by     cloth: still at the top of the box, most at the hem, and the wave runs down
  bob    box, by, up, every     something that floats: the whole box goes slowly sideways (by) and up and down (up)
  fly    picture, size, stops     a butterfly with two wings that flies from stop to stop: [lands, leaves, x, y], and closes and opens its wings slowly while it sits
  fold   box, at, every     two wings that open and close round the line x = at
  lift   box, by, up, when, long     one part, such as an eyebrow, a pupil or a toy ship, moves to a new place (up is negative) and stays there
  slide  box, by, up, when, long     the same as lift, but for things that stand in the scene, after the figures have moved
  turn   box, at, by, when, long, rock, every     a head or a foot turns round the point at: by degrees from when on, and rocks by that many degrees all the time
  part   poly, at, by, up, when, long, keys, nod, rock, every, keep, wide     the same for a head in front of something: it is cut out along its own edge (poly is a rough line around it) and the wall behind it is painted in, except in the box keep. nod: [when, down], for yes. keys: [when, degrees] one after the other
  lids   eyes [x, y, half width, half height], skin box, line, half, open (seconds, or null for an eye that stays shut), or blink (seconds), or close (the second they fall shut), tilt, flat (in a drawing: no wool, no shadow)     round puppet eyes behind felt lids: they open in two steps, like a real puppet's, or blink
  rain   things [x, y, half width, half height], speed, patch, low     small round things, such as buttons, fall behind whatever stands below the line low; patch is a clean piece of the wall
  glint  box, how many     small stars of light that come and go on the brightest spots
  crowd  lines [x, y, half width], speed, far, by, every     a crowd that runs along these lines, given in the direction of running. far: [heights in the picture, how large things look there]. by, every: each animal hops in its own rhythm
  view   at, turn, zoom     the finished picture, turned and larger
  glow   at, wide, by, when, every     sunlight: grows from when on, and breathes
  candle at, wide, by     candlelight: everything near the flame gets brighter and darker, and the flame leans"""
import cv2, json, numpy as np, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); FPS = 12
name, src, out, sec = sys.argv[1:5]; J = json.load(open(f"{HERE}/alive.json"))[name]
if src.endswith(".mp4"): a = cv2.VideoCapture(src).read()[1]
else:
    big = f"/tmp/big_{os.path.basename(src)}"
    if not os.path.exists(big): from upscale import up; cv2.imwrite(big, up(cv2.imread(src)))
    a = cv2.imread(big)
im0 = a.copy(); H, W = a.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); s = lambda v, p, q: (lambda u: u * u * (3 - 2 * u))(np.clip((v - p) / (q - p), 0, 1)); tau = 2 * np.pi
def soft(b, f): x0, y0, x1, y1 = b; l, t, r, d = f if isinstance(f, list) else (f,) * 4; return s(X, x0 - l, x0) * (1 - s(X, x1, x1 + r)) * s(Y, y0 - t, y0) * (1 - s(Y, y1, y1 + d))
M = []
for j in J:
    if j["do"] == "sway": x0, y0, x1, y1 = j["box"]; M.append((j, soft(j["box"], j.get("soft", 34)), np.clip((Y - y0) / (y1 - y0), 0, 1.05)))
    if j["do"] == "bob": M.append((j, soft(j["box"], j.get("soft", 90)), None))
    if j["do"] in ("lift", "slide"): M.append((j, soft(j["box"], j.get("soft", 20)), None))
    if j["do"] in ("turn", "fold"): M.append((j, soft(j["box"], j.get("soft", 40)), None))
    if j["do"] in ("candle", "glow"): x, y = j["at"]; M.append((j, np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * j["wide"] ** 2))[..., None], None))
def crowd(j):   # for every point near a line: how far along it is, how far to the side, and how much it belongs to the stream
    q = 4; h, w = H // q + 1, W // q + 1; y, x = np.mgrid[0:h, 0:w].astype(np.float32) * q; f = lambda v, b: cv2.resize(cv2.GaussianBlur(v.astype(np.float32), (0, 0), b), (W, H), interpolation=cv2.INTER_LINEAR); far = lambda v: np.interp(v, *j["far"]).astype(np.float32); R = []; near = []
    for L in j["lines"]:
        L = np.float32(L); c = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; g = np.arange(0, c[-1], 4); P = np.stack([np.interp(g, c, L[:, k]) for k in range(3)], 1); P = np.stack([np.convolve(np.pad(P[:, k], 30, "edge"), np.hanning(61) / np.hanning(61).sum(), "valid") for k in range(3)], 1).astype(np.float32); T_ = np.gradient(P[:, :2], axis=0); T_ /= np.hypot(*T_.T)[:, None] + 1e-6; z = far(P[:, 1]); u = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T) / z[1:])].astype(np.float32)
        d = (x[..., None] - P[::4, 0]) ** 2 + (y[..., None] - P[::4, 1]) ** 2; k = d.argmin(2) * 4; e = np.sqrt(d.min(2)); ax, ay = x - P[k, 0], y - P[k, 1]; near.append(e / P[k, 2]); R.append([u, P, T_, z, u[k] + (ax * T_[k, 0] + ay * T_[k, 1]) / z[k], (ay * T_[k, 0] - ax * T_[k, 1]) / z[k], 1 - s(e, P[k, 2] * .93, P[k, 2] * 1.07)])
    first = np.argmin(near, 0); r = np.random.default_rng(3); n = cv2.resize(r.normal(0, 1, (H // 70, W // 70)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    return [(u, P, T_, z, f(U, 1), f(N_, 1), f(m * (first == i), 2), f(n, 1)) for i, (u, P, T_, z, U, N_, m) in enumerate(R)]
def run(j, t, im):   # the streams move on, the meadow between them stays where it is
    o = im.astype(np.float32)
    for u, P, T_, z, U, N_, m, own in j["run"]:
        b = U - j["speed"] * (t - float(sec) / 2) - j["by"] * np.sin(tau * t / j["every"] + 2.6 * own); g = lambda v: np.interp(b, u, v).astype(np.float32); k = g(z) * N_
        o = o * (1 - m[..., None]) + cv2.remap(im, g(P[:, 0]) - g(T_[:, 1]) * k, g(P[:, 1]) + g(T_[:, 0]) * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * m[..., None]
    return np.clip(o, 0, 255).astype(np.uint8)
def cutout(j):   # the part on its own, with a clean edge, and the picture without it
    q = .5; b = cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); rough = np.zeros(b.shape[:2], np.uint8); cv2.fillPoly(rough, [np.int32(np.float32(j["poly"]) * q)], 1); r_ = j.get("rough", 22); k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1)); inner, outer = cv2.erode(rough, k(int(r_ * q)), borderValue=1), cv2.dilate(rough, k(int(r_ * q)))
    gc = np.full(b.shape[:2], cv2.GC_BGD, np.uint8); gc[outer > 0] = cv2.GC_PR_BGD; gc[rough > 0] = cv2.GC_PR_FGD; gc[inner > 0] = cv2.GC_FGD; cv2.setRNGSeed(1); cv2.grabCut(b, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK); m = ((gc == 1) | (gc == 3)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k(2)); n_, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.float32)
    al = np.clip((cv2.GaussianBlur(cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 2.2) - .32) / .5, 0, 1); hole = cv2.dilate((cv2.resize(al, None, fx=.25, fy=.25) > .02).astype(np.uint8), k(j.get("wide", 2))); small = cv2.inpaint(cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), hole, 5, cv2.INPAINT_TELEA); wall = cv2.GaussianBlur(cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 3).astype(np.float32); h_ = cv2.GaussianBlur(cv2.resize(hole * 1., (W, H)).astype(np.float32), (0, 0), 1.5 * j.get("wide", 2))[..., None]
    if j.get("keep"): x0, y0, x1, y1 = j["keep"]; h_[y0:y1, x0:x1] = 0      # what stands in front of the part stays as it is, such as a collar
    return al, wall * h_, 1 - h_
def turned(j, t, src):
    k = np.clip((t - j.get("when", 0)) / j.get("long", .8), 0, 1); k = k * k * (3 - 2 * k); d = 0.
    for a0, a1 in zip([[0, 0]] + j.get("keys", []), j.get("keys", [[j.get("when", 0), j.get("by", 0)]])): q = np.clip((t - a1[0]) / j.get("long", .8), 0, 1); d += (a1[1] - a0[1]) * q * q * (3 - 2 * q)
    d += j.get("rock", 0) * np.sin(tau * t / j.get("every", 1.) + j.get("from", 0)); x, y = j["at"]; V = cv2.getRotationMatrix2D((x, y), -d, 1); V[1, 2] += j.get("up", 0) * k; V[0, 2] += j.get("side", 0) * k
    for a0, a1 in zip([[0, 0]] + j.get("nod", []), j.get("nod", [])): q = np.clip((t - a1[0]) / j.get("long", .8), 0, 1); V[1, 2] += (a1[1] - a0[1]) * q * q * (3 - 2 * q)
    al = cv2.warpAffine(j["alpha"], V, (W, H), flags=cv2.INTER_LINEAR)[..., None]; return ((src * j["rest"] + j["wall"]) * (1 - al) + cv2.warpAffine(src, V, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * al).astype(np.uint8)
def lids(im, j, t):
    if j.get("tilt"):      # a head that lies on its side: the picture is turned for a moment, and only the eye comes back
        (x, y), r_ = j["eyes"][0][:2], max(j["eyes"][0][2:]) * 1.2; V = cv2.getRotationMatrix2D((x, y), j["tilt"], 1); q = lids(cv2.warpAffine(im, V, (W, H), flags=cv2.INTER_CUBIC), {**j, "tilt": 0}, t); q = cv2.warpAffine(q, cv2.invertAffineTransform(V), (W, H), flags=cv2.INTER_CUBIC); m = np.clip((r_ - np.hypot(X - x, Y - y)) / 6, 0, 1)[..., None]; return (im * (1 - m) + q * m).astype(np.uint8)
    x0, y0, x1, y1 = j["skin"]; sk = im0[y0:y1, x0:x1]; f = im.astype(np.float32)
    for k, (cx, cy, rx, ry) in enumerate(j["eyes"]):
        if "blink" in j:
            c = next((t - b for b in j["blink"] if 0 <= t - b < 4 / FPS - .01), None)
            if c is None: continue
            shut = round(c * FPS) in (1, 2)
        elif "close" in j:
            if t < j["close"]: continue
            shut = t >= j["close"] + .3
        else:
            half, op = j["half"][k], j["open"][k]
            if op is not None and t >= op: continue
            shut = half is None or t < half
        w, h = int(rx * 2 + 24), int(ry * 2 + 24); l, u = int(cx - w / 2), int(cy - h / 2); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x -= w / 2; y -= h / 2; e = 1 - np.sqrt((x / rx) ** 2 + (y / ry) ** 2); m = np.clip(e * min(rx, ry) / 2.4 + .5, 0, 1)
        q = cv2.resize(sk, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32) * (1. if j.get("flat") else (1.03 - .16 * (y / ry * .5 + .5) - .22 * np.exp(-np.clip(e, 0, 1) * min(rx, ry) / 9))[..., None])
        arc = lambda c, d: np.float32([(a_ + w / 2, h / 2 + c * ry + d * ry * (1 - (a_ / rx) ** 2)) for a_ in np.linspace(-.93 * rx, .93 * rx, 30)])
        L = arc(.10, .42) if shut else arc(-.12, .16)
        if not shut: edge = np.interp(x[0], L[:, 0] - w / 2, L[:, 1] - h / 2); m = m * np.clip((edge[None] - y) / 2 + .5, 0, 1); sh = np.clip(1 - (y - edge[None]) / 26, 0, 1) * (y > edge[None]) * np.clip(e * 40, 0, 1); f[u:u + h, l:l + w] *= (1 - (0 if j.get("flat") else .45) * sh)[..., None]
        g = np.zeros((h, w), np.uint8); cv2.polylines(g, [np.int32(L * 16)], False, 255, j.get("thick", 11), cv2.LINE_AA, 4); r_ = np.random.default_rng(k).normal(0, 0 if j.get("flat") else 1, (h, w)).astype(np.float32); g = np.clip(cv2.GaussianBlur(g, (0, 0), .7 if j.get("flat") else 1.6).astype(np.float32) / 255 * (1 + .25 * cv2.GaussianBlur(r_, (0, 0), 1.4) * 2.5), 0, 1)
        v = f[u:u + h, l:l + w]; v = v * (1 - m[..., None]) + q * m[..., None]; v = v * (1 - g[..., None]) + (np.float32(j["line"]) * (1 + .18 * cv2.GaussianBlur(r_, (0, 0), 1.0) * 2)[..., None]) * g[..., None]; f[u:u + h, l:l + w] = v
    return np.clip(f, 0, 255).astype(np.uint8)
def glints(j):
    x0, y0, x1, y1 = j["box"]; g = cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), 1.2)[y0:y1, x0:x1]; hot = (g == cv2.dilate(g, np.ones((41, 41), np.uint8))) & (g > 225); ys, xs = np.where(hot); q = np.random.default_rng(8); i = q.permutation(len(xs))[:j["how many"]]; return [(xs[k] + x0, ys[k] + y0, q.random(), 1.1 + 1.3 * q.random(), .6 + .6 * q.random()) for k in i]
def glint(im, j, t):
    f = im
    for x, y, ph, e, z in j["pts"]:
        v = max(0., np.sin(tau * (t / e + ph))) ** 6 * z
        if v < .05: continue
        d = 34; y_, x_ = np.mgrid[-d:d + 1, -d:d + 1].astype(np.float32); st_ = np.exp(-np.abs(x_) / 1.6 - np.abs(y_) / 9) + np.exp(-np.abs(y_) / 1.6 - np.abs(x_) / 9) + .8 * np.exp(-(x_ ** 2 + y_ ** 2) / 26); u, l = y - d, x - d
        if u < 0 or l < 0 or y + d >= H or x + d >= W: continue
        c_ = f[u:y + d + 1, l:x + d + 1].astype(np.float32); f[u:y + d + 1, l:x + d + 1] = np.clip(c_ + (255 - c_) * np.clip(st_ * v, 0, 1)[..., None], 0, 255).astype(np.uint8)
    return f
def wings(a, f, deg, z):   # the two halves of the butterfly fold towards its body
    h, w = a.shape[:2]; c = w * .60; X_, Y_ = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); q = cv2.remap(a, (c + (X_ - c) / f).astype(np.float32), Y_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    d = int(max(h, w) * z * 1.5); M_ = cv2.getRotationMatrix2D((c, h / 2), deg, z); M_[:, 2] += (d / 2 - c, d / 2 - h / 2); return cv2.warpAffine(q, M_, (d, d), flags=cv2.INTER_AREA)
def paste(im, q, x, y):
    d = q.shape[0]; p = cv2.copyMakeBorder(im, d, d, d, d, cv2.BORDER_REPLICATE); x, y = int(round(x + d / 2)), int(round(y + d / 2))
    if x < 0 or y < 0 or x + d > p.shape[1] or y + d > p.shape[0]: return im
    al = q[..., 3:].astype(np.float32) / 255; v = p[y:y + d, x:x + d].astype(np.float32); sh = cv2.GaussianBlur(al[..., 0], (0, 0), 7); ys, xs = min(d, p.shape[0] - y - 16), min(d, p.shape[1] - x - 10); p[y + 16:y + 16 + ys, x + 10:x + 10 + xs] = (p[y + 16:y + 16 + ys, x + 10:x + 10 + xs] * (1 - .30 * sh[:ys, :xs, None])).astype(np.uint8)
    v = p[y:y + d, x:x + d].astype(np.float32); p[y:y + d, x:x + d] = (v * (1 - al) + q[..., :3] * al).astype(np.uint8); return p[d:-d, d:-d].copy()
def fly(im, j, t, n):
    st = j["stops"]; a = j["img"]; z = j["size"]
    for k, (t0, t1, x, y) in enumerate(st):
        if t0 <= t <= t1: return paste(im, wings(a, .72 + .28 * np.cos(tau * (t - t0) / 1.5), j.get("tilt", 14), z), x, y - a.shape[0] * z * .32)
        if k + 1 < len(st) and t1 < t < st[k + 1][0]:
            u = (t - t1) / (st[k + 1][0] - t1); e = u * u * (3 - 2 * u); x2, y2 = st[k + 1][2:]; X_ = x + (x2 - x) * e; Y_ = y + (y2 - y) * e - j.get("arc", 150) * np.sin(np.pi * u) + 16 * np.sin(tau * u * 2.2); return paste(im, wings(a, (1., .5, .24, .6)[n % 4], (14 if x2 < x else -14) * np.sin(np.pi * u) + j.get("tilt", 14) * (1 - np.sin(np.pi * u)), z), X_, Y_ - a.shape[0] * z * .32)
    return im
def rain_ready(j):   # each thing is lifted off the wall, the wall behind it is painted in, and what stands in front is remembered
    hs = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); gold = np.zeros((H, W), np.uint8); hide = gold.copy(); j["sprites"] = []
    for x, y, rx, ry in j["things"]:
        cv2.ellipse(gold, (x, y), (rx + 3, ry + 3), 0, 0, 360, 255, -1, cv2.LINE_AA); cv2.ellipse(hide, (x + 8, y + 9), (rx + 22, ry + 22), 0, 0, 360, 255, -1); d = max(rx, ry) + 8; al = np.zeros((2 * d, 2 * d), np.uint8); cv2.ellipse(al, (d * 16, d * 16), (rx * 16, ry * 16), 0, 0, 360, 255, -1, cv2.LINE_AA, 4)
        q = cv2.copyMakeBorder(a, d, d, d, d, cv2.BORDER_REPLICATE)[y:y + 2 * d, x:x + 2 * d]; j["sprites"].append((q, cv2.GaussianBlur(al, (0, 0), .8), d, rx, ry))
    h_, s_ = hs[..., 0], hs[..., 1]; front = (((s_ > 112) | ((s_ > 45) & ((h_ < 78) | (h_ > 128)))) & ((gold < 100) | (h_ < 18) | (h_ > 38)) & (Y > j["low"])).astype(np.uint8) * 255; k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); front = cv2.morphologyEx(cv2.morphologyEx(front, cv2.MORPH_OPEN, k(7)), cv2.MORPH_CLOSE, k(11))
    for x0, y0, x1, y1 in j.get("not front", []): front[y0:y1, x0:x1] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(front); front = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 9000]).astype(np.uint8) * 255; hide[front > 0] = 0
    sm = cv2.inpaint(cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), cv2.dilate((cv2.resize(cv2.max(hide, front), None, fx=.25, fy=.25) > 20).astype(np.uint8), k(3)), 5, cv2.INPAINT_TELEA); low = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 2), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    x0, y0, x1, y1 = j["patch"]; q = a[y0:y1, x0:x1].astype(np.float32); q -= cv2.GaussianBlur(q, (0, 0), 9); w_, v_ = x1 - x0, y1 - y0; low += np.vstack([np.hstack([q[::1 if i % 2 == 0 else -1, ::1 if n % 2 == 0 else -1] for n in range(W // w_ + 1)]) for i in range(H // v_ + 1)])[:H, :W]
    m = cv2.GaussianBlur(hide, (0, 0), 5).astype(np.float32)[..., None] / 255; j["clean"] = np.clip(a * (1 - m) + low * m, 0, 255).astype(np.uint8); j["front"] = cv2.GaussianBlur(front, (0, 0), 1.2).astype(np.float32) / 255; j["clean"] = (j["clean"] * (1 - j["front"][..., None]) + a * j["front"][..., None]).astype(np.uint8)
def rain(im, j, t, dx, dy):
    o = im.copy(); front = cv2.remap(j["front"], (X - dx).astype(np.float32), (Y - dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]; g_ = np.zeros((H // 4 + 1, W // 4 + 1), np.float32); P = []; top, end = -70, j.get("end", 1640)
    for n in range(2 * len(j["things"])):      # every lane has two of them, half a fall apart
        i = n % len(j["things"]); x, y = j["things"][i][:2]; q, al, d, rx, ry = j["sprites"][j.get("use", {}).get(str(i), i)]; v = j["speed"] * (.94 + .12 * ((i * 7) % 5) / 4); half = n >= len(j["things"])
        Y_ = top + (y - top + v * t + half * (end - top) / 2) % (end - top); X_ = x + half * (70 if i % 2 else -70) + 9 * np.sin(t * 3 + n * 1.7); P.append((X_, Y_, q, al, d, (22 if n % 2 else -22) * t + 40 * half)); cv2.ellipse(g_, (int((X_ + 16) / 4), int((Y_ + 20) / 4)), (rx // 4, ry // 4), 0, 0, 360, 1., -1)
    o = (o * (1 - .30 * cv2.resize(cv2.GaussianBlur(g_, (0, 0), 3), None, fx=4, fy=4)[:H, :W, None] * (1 - front))).astype(np.uint8)
    for X_, Y_, q, al, d, w_ in P:
        V = cv2.getRotationMatrix2D((d, d), w_, 1); V[0, 2] += X_ % 1; V[1, 2] += Y_ % 1; q = cv2.warpAffine(q, V, (2 * d, 2 * d), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); al = cv2.warpAffine(al, V, (2 * d, 2 * d)); x, y = int(X_) - d, int(Y_) - d; y0, y1 = max(0, y), min(H, y + 2 * d); x0, x1 = max(0, x), min(W, x + 2 * d)
        if y1 > y0 and x1 > x0: m = al[y0 - y:y1 - y, x0 - x:x1 - x, None].astype(np.float32) / 255 * (1 - front[y0:y1, x0:x1]); o[y0:y1, x0:x1] = (o[y0:y1, x0:x1] * (1 - m) + q[y0 - y:y1 - y, x0 - x:x1 - x] * m).astype(np.uint8)
    return o
for j in J:
    if j["do"] == "rain": rain_ready(j)
    if j["do"] == "crowd": j["run"] = crowd(j)
    if j["do"] == "part": j["alpha"], j["wall"], j["rest"] = cutout(j)
    if j["do"] == "glint": j["pts"] = glints(j)
    if j["do"] == "fly": j["img"] = cv2.imread(f"{HERE}/{j['picture']}", cv2.IMREAD_UNCHANGED)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "13", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE); r = np.random.default_rng(4); flick = 0.
for n in range(round(float(sec) * FPS)):
    t = n / FPS; dx = np.zeros((H, W), np.float32); dy = dx.copy(); g = min(1, t / .5); light = 1.; p = a
    for j, m, h in M:      # first what sits on a face, then the head, then the rest
        if j["do"] == "lift": k = np.clip((t - j["when"]) / j.get("long", .17), 0, 1); k = k * k * (3 - 2 * k); p = p if k == 0 else cv2.remap(p, (X - m * j.get("by", 0) * k).astype(np.float32), (Y - m * j.get("up", 0) * k).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for j in J:
        if j["do"] == "rain": p = j["clean"]
        if j["do"] == "lids": p = lids(p, j, t)
    for j in J:
        if j["do"] == "part": p = turned(j, t, p)
    for j in J:
        if j["do"] == "crowd": p = run(j, t, p)
    for i, (j, m, h) in enumerate(M):
        if j["do"] == "sway":
            q = j["by"] * (.75 + .25 * np.sin(t * .9 + .6)) * m * h ** 1.5 * (np.sin(tau * (t / 2.3) - 1.5 * h + i) + .28 * np.sin(tau * (t / 1.1) - 4.2 * h + i)) * g; dx += q; dy -= .16 * np.abs(q) * h
        if j["do"] == "bob": e = j.get("every", 4.); dx += j.get("by", 0) * m * np.sin(tau * t / e + 1.7 * i) * g; dy += j.get("up", 0) * m * np.sin(tau * t / e * 1.0 + 1.1 * i + .5) * g
        if j["do"] == "fold": k = .82 + .18 * np.cos(tau * max(0, t - j.get("when", 0)) / j.get("every", 1.4)); dx += m * (X - j["at"]) * (1 - 1 / k)
        if j["do"] == "slide": k = np.clip((t - j["when"]) / j.get("long", 1.), 0, 1); k = k * k * (3 - 2 * k); dx += m * j.get("by", 0) * k; dy += m * j.get("up", 0) * k
        if j["do"] == "turn":
            k = np.clip((t - j.get("when", 0)) / j.get("long", .8), 0, 1); w_ = np.deg2rad(j.get("by", 0) * k * k * (3 - 2 * k) + j.get("rock", 0) * np.sin(tau * t / j.get("every", 1.) + j.get("from", 0)) * g); x, y = j["at"]; dx += m * ((X - x) - ((X - x) * np.cos(w_) + (Y - y) * np.sin(w_))); dy += m * ((Y - y) - (-(X - x) * np.sin(w_) + (Y - y) * np.cos(w_)))
        if j["do"] == "glow": k = np.clip((t - j.get("when", -1)) / j.get("long", .8), 0, 1); light = light * (1 + j["by"] * k * (1 + .25 * np.sin(tau * t / j.get("every", 2.6))) * m * np.float32((.55, .95, 1.1)))
        if j["do"] == "candle": flick = .55 * flick + r.normal(0, 1) * .5; light = light * (1 + j["by"] * (np.tanh(flick) - .25) * (.35 + .65 * m) * np.float32((.7, .9, 1.1)))
    im = cv2.remap(p, (X - dx).astype(np.float32), (Y - dy).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for j in J:
        if j["do"] == "rain": im = rain(im, j, t, dx, dy)
    if not isinstance(light, float): im = np.clip(im * light, 0, 255).astype(np.uint8)
    for j in J:
        if j["do"] == "fly": im = fly(im, j, t, n)
        if j["do"] == "glint": im = glint(im, j, t)
        if j["do"] == "view": x, y = j["at"]; V = cv2.getRotationMatrix2D((x, y), j["turn"], j["zoom"]); V[:, 2] += (W / 2 - x, H * j.get("high", .36) - y); im = cv2.warpAffine(im, V, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
