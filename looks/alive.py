"""Small movements that need no film model: the drawing itself is bent, by code, in seconds. python looks/alive.py <look>_<n> <picture or clip> <out.mp4> <seconds>
What moves is written in alive.json, in points of the 1080 wide picture:
  sway   box, by     cloth: still at the top of the box, most at the hem, and the wave runs down
  bob    box, by, up, every     something that floats: the whole box goes slowly sideways (by) and up and down (up)
  candle at, wide, by     candlelight: everything near the flame gets brighter and darker, and the flame leans"""
import cv2, json, numpy as np, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); FPS = 12
name, src, out, sec = sys.argv[1:5]; J = json.load(open(f"{HERE}/alive.json"))[name]
if src.endswith(".mp4"): a = cv2.VideoCapture(src).read()[1]
else: from upscale import up; a = up(cv2.imread(src))
H, W = a.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); s = lambda v, p, q: (lambda u: u * u * (3 - 2 * u))(np.clip((v - p) / (q - p), 0, 1)); tau = 2 * np.pi
def soft(b, f): x0, y0, x1, y1 = b; l, t, r, d = f if isinstance(f, list) else (f,) * 4; return s(X, x0 - l, x0) * (1 - s(X, x1, x1 + r)) * s(Y, y0 - t, y0) * (1 - s(Y, y1, y1 + d))
M = []
for j in J:
    if j["do"] == "sway": x0, y0, x1, y1 = j["box"]; M.append((j, soft(j["box"], j.get("soft", 34)), np.clip((Y - y0) / (y1 - y0), 0, 1.05)))
    if j["do"] == "bob": M.append((j, soft(j["box"], j.get("soft", 90)), None))
    if j["do"] == "candle": x, y = j["at"]; M.append((j, np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * j["wide"] ** 2))[..., None], None))
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "13", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE); r = np.random.default_rng(4); flick = 0.
for n in range(round(float(sec) * FPS)):
    t = n / FPS; dx = np.zeros((H, W), np.float32); dy = dx.copy(); g = min(1, t / .5); light = 1.
    for i, (j, m, h) in enumerate(M):
        if j["do"] == "sway":
            q = j["by"] * (.75 + .25 * np.sin(t * .9 + .6)) * m * h ** 1.5 * (np.sin(tau * (t / 2.3) - 1.5 * h + i) + .28 * np.sin(tau * (t / 1.1) - 4.2 * h + i)) * g; dx += q; dy -= .16 * np.abs(q) * h
        if j["do"] == "bob": e = j.get("every", 4.); dx += j.get("by", 0) * m * np.sin(tau * t / e + 1.7 * i) * g; dy += j.get("up", 0) * m * np.sin(tau * t / e * 1.0 + 1.1 * i + .5) * g
        if j["do"] == "candle": flick = .55 * flick + r.normal(0, 1) * .5; light = light * (1 + j["by"] * (np.tanh(flick) - .25) * (.35 + .65 * m) * np.float32((.7, .9, 1.1)))
    im = cv2.remap(a, (X - dx).astype(np.float32), (Y - dy).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    ff.stdin.write((np.clip(im * light, 0, 255).astype(np.uint8) if not isinstance(light, float) else im).tobytes())
ff.stdin.close(); ff.wait()
