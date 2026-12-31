"""A thing that leaves the picture can take its light with it from one picture to the next, which looks like a fault. This lets the light go slowly instead.
python clay/fade.py <folder with f_00000.jpg ...> <last picture that still has the light> [pictures it takes, 14] [only above this line, 1640]
The first run keeps the pictures as they were in <folder>_keep."""
import os, shutil, sys
import cv2, numpy as np
D, A = sys.argv[1].rstrip("/"), int(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 14; low = float(sys.argv[4]) if len(sys.argv) > 4 else 1640; K = D + "_keep"; os.makedirs(K, exist_ok=True); f = lambda d, n: f"{d}/f_{n:05d}.jpg"
for n in range(A, A + N + 2): os.path.exists(f(K, n)) or shutil.copy(f(D, n), f(K, n))
rd = lambda n: cv2.imread(f(K, n)); gray = lambda a: cv2.cvtColor(cv2.resize(a, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); lin = lambda a: (a.astype(np.float32) / 255) ** 2.2
def flow(a, b): v = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(gray(a), gray(b), None); return cv2.resize(cv2.GaussianBlur(v, (0, 0), 6), (1080, 1920)) * 2      # a(x) = b(x + v)
y, x = np.mgrid[0:1920, 0:1080].astype(np.float32); warp = lambda a, v: cv2.remap(a, x + v[..., 0], y + v[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
i0 = rd(A + 1); light = cv2.GaussianBlur(lin(warp(rd(A), -flow(i0, rd(A + 2)))) - lin(i0), (0, 0), 1.6) * (1 - np.clip((y - low) / 110, 0, 1))[..., None]
for n in range(A + 1, A + N + 1):
    t = (n - A) / (N + 1); im = rd(n); o = np.maximum(0, lin(im) + (light if n == A + 1 else warp(light, flow(im, i0))) * (1 - t * t * (3 - 2 * t))); cv2.imwrite(f(D, n), np.clip(o ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8), [1, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
print("the light of picture", A, "goes until picture", A + N)
