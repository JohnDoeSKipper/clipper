"""Cloth that moves in the wind, by code, when the film model puts legs under it. python looks/sway.py <clip or picture> <out.mp4> <seconds> <x0 y0 x1 y1 of the cloth> <px at the hem>
The first frame is bent like a flag: still at the top, most at the hem, and the wave runs down. Works on drawings that stand on blank paper."""
import cv2, numpy as np, subprocess, sys
src, out, sec, x0, y0, x1, y1, amp = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:9]); c = cv2.VideoCapture(src); a = c.read()[1]; H, W = a.shape[:2]; FPS = 12
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); s = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1)); f = 34
box = s(X, x0 - f, x0) * (1 - s(X, x1, x1 + 24)) * (1 - s(Y, y1, y1 + f)); h = np.clip((Y - y0) / (y1 - y0), 0, 1.05); mid = (X - (x0 + x1) / 2) / (x1 - x0)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "13", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for n in range(round(sec * FPS)):
    t = n / FPS; g = .75 + .25 * np.sin(t * .9 + .6)   # the wind is never quite the same
    dx = amp * g * box * h ** 1.5 * (np.sin(2 * np.pi * (t / 2.3) - 1.5 * h) + .28 * np.sin(2 * np.pi * (t / 1.1) - 4.2 * h + 3 * mid)) * min(1, t / .5); dy = -.16 * np.abs(dx) * h
    ff.stdin.write(cv2.remap(a, (X - dx).astype(np.float32), (Y - dy).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes())
ff.stdin.close(); ff.wait()
