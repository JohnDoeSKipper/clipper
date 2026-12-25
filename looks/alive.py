"""Small movements that need no film model: the drawing itself is bent, by code, in seconds. python looks/alive.py <look>_<n> <picture or clip> <out.mp4> <seconds>
What moves is written in alive.json, in points of the 1080 wide picture:
  sway   box, by     cloth: still at the top of the box, most at the hem, and the wave runs down
  bob    box, by, up, every     something that floats: the whole box goes slowly sideways (by) and up and down (up)
  fly    picture, size, stops     a butterfly with two wings that flies from stop to stop: [lands, leaves, x, y], and closes and opens its wings slowly while it sits
  candle at, wide, by     candlelight: everything near the flame gets brighter and darker, and the flame leans"""
import cv2, json, numpy as np, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); FPS = 12
name, src, out, sec = sys.argv[1:5]; J = json.load(open(f"{HERE}/alive.json"))[name]
if src.endswith(".mp4"): a = cv2.VideoCapture(src).read()[1]
else:
    big = f"/tmp/big_{os.path.basename(src)}"
    if not os.path.exists(big): from upscale import up; cv2.imwrite(big, up(cv2.imread(src)))
    a = cv2.imread(big)
H, W = a.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); s = lambda v, p, q: (lambda u: u * u * (3 - 2 * u))(np.clip((v - p) / (q - p), 0, 1)); tau = 2 * np.pi
def soft(b, f): x0, y0, x1, y1 = b; l, t, r, d = f if isinstance(f, list) else (f,) * 4; return s(X, x0 - l, x0) * (1 - s(X, x1, x1 + r)) * s(Y, y0 - t, y0) * (1 - s(Y, y1, y1 + d))
M = []
for j in J:
    if j["do"] == "sway": x0, y0, x1, y1 = j["box"]; M.append((j, soft(j["box"], j.get("soft", 34)), np.clip((Y - y0) / (y1 - y0), 0, 1.05)))
    if j["do"] == "bob": M.append((j, soft(j["box"], j.get("soft", 90)), None))
    if j["do"] == "candle": x, y = j["at"]; M.append((j, np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * j["wide"] ** 2))[..., None], None))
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
for j in J:
    if j["do"] == "fly": j["img"] = cv2.imread(f"{HERE}/{j['picture']}", cv2.IMREAD_UNCHANGED)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "13", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE); r = np.random.default_rng(4); flick = 0.
for n in range(round(float(sec) * FPS)):
    t = n / FPS; dx = np.zeros((H, W), np.float32); dy = dx.copy(); g = min(1, t / .5); light = 1.
    for i, (j, m, h) in enumerate(M):
        if j["do"] == "sway":
            q = j["by"] * (.75 + .25 * np.sin(t * .9 + .6)) * m * h ** 1.5 * (np.sin(tau * (t / 2.3) - 1.5 * h + i) + .28 * np.sin(tau * (t / 1.1) - 4.2 * h + i)) * g; dx += q; dy -= .16 * np.abs(q) * h
        if j["do"] == "bob": e = j.get("every", 4.); dx += j.get("by", 0) * m * np.sin(tau * t / e + 1.7 * i) * g; dy += j.get("up", 0) * m * np.sin(tau * t / e * 1.0 + 1.1 * i + .5) * g
        if j["do"] == "candle": flick = .55 * flick + r.normal(0, 1) * .5; light = light * (1 + j["by"] * (np.tanh(flick) - .25) * (.35 + .65 * m) * np.float32((.7, .9, 1.1)))
    im = cv2.remap(a, (X - dx).astype(np.float32), (Y - dy).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if not isinstance(light, float): im = np.clip(im * light, 0, 255).astype(np.uint8)
    for j in J:
        if j["do"] == "fly": im = fly(im, j, t, n)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
