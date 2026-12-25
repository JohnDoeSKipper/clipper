"""The bone-paper edge of the crimson graphic novel: the page shows wherever the brush ran dry. python looks/frame_noir.py  ->  looks/frame_noir.jpg and its mask"""
import os, cv2, numpy as np
import medium
from medium import W, H, step
HERE = os.path.dirname(os.path.abspath(__file__)); r = np.random.default_rng(21); YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def side(seed, base):   # where the strokes end, row by row: every stroke stops somewhere else, every bristle a little further
    q = np.random.default_rng(seed); y = 0; e = np.zeros(H, np.float32)
    while y < H: h = int(q.uniform(70, 190)); e[y:y + h] = base + q.uniform(0, 34); y += h
    e = cv2.GaussianBlur(e[:, None], (1, 0), sigmaX=1, sigmaY=9).ravel(); b = np.repeat(q.random(H // 3 + 2) ** 3.2, 3)[:H] * 62; return e + cv2.GaussianBlur(b.astype(np.float32)[:, None], (1, 0), sigmaX=1, sigmaY=1.1).ravel()
def streaks(seed): q = np.random.default_rng(seed); n = cv2.GaussianBlur(q.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=30, sigmaY=1.9); return medium.even(n)
L, R = side(1, 20), side(2, 20); s = streaks(3); inside = np.minimum(XX - L[:, None], (W - R[:, None]) - XX)
wob = lambda seed, a: cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (1, W)).astype(np.float32), (0, 0), 60).ravel() * a * 12
inside = np.minimum(inside, np.minimum(YY - (112 + wob(4, 5) + (s - .5) * 26), (H - 52 + wob(5, 5) + (s - .5) * 26) - YY))
dry = step(s - (.86 + inside / 700), 0, .02) * step(inside, 0, 6) * (inside < 120)      # near the edge the paper shines through between the bristles
paper = np.clip((1 - step(inside, -1.2, 1.2)) + dry * .9, 0, 1); page = medium.paper(31, (206, 227, 238), 4, 4)
cv2.imwrite(f"{HERE}/frame_noir.jpg", page, [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite(f"{HERE}/frame_noir_mask.png", (paper * 255).astype(np.uint8))
