"""Prepares the pictures of the Almond Blossom film: the painting twice as sharp, its blue ground alone, and the four other pictures the story names.
python pilots/blossom_pics.py <folder of fetched pictures> <pilots/img>"""
import os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../looks"); raw, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
from upscale import net, up
rd = lambda n: cv2.imread(f"{raw}/{n}_0.jpg"); save = lambda n, im, q=93: cv2.imwrite(f"{out}/bl_{n}.jpg", im, [1, q])
def crop(im, b): h, w = im.shape[:2]; return im[int(b[1] * h):int(b[3] * h), int(b[0] * w):int(b[2] * w)]
def fit(im, w): return im if im.shape[1] <= w else cv2.resize(im, (w, round(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA)
smooth = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
for n, b in dict(self=(.004, .004, .996, .996), grief=(.004, .004, .985, .99), crows=(.004, .006, .996, .994)).items(): save(n, fit(crop(rd(n), b), 2700 if n != "crows" else 3480))
save("theo", up(crop(rd("theo"), (.014, .014, .985, .985)), 2200))
j = up(crop(rd("jo"), (.03, .01, .97, .985)), 2200); g = cv2.cvtColor(j, cv2.COLOR_BGR2GRAY).astype(np.float32); lo, hi = np.percentile(g, (1, 99)); g = np.clip((g - lo) / (hi - lo), 0, 1) ** 1.25; save("jo", np.clip(np.dstack([24 + g * 172, 34 + g * 196, 46 + g * 200]), 0, 255).astype(np.uint8))   # the real baby, 1890

# the whole painting, twice as sharp, in overlapping tiles; a third of the plain enlargement keeps the real grain of the canvas
im = rd("blossom"); H, W = im.shape[:2]; T, P = 768, 24; big = np.zeros((H * 2, W * 2, 3), np.uint8)
for y in range(0, H, T):
    for x in range(0, W, T):
        a, b, c, d = max(0, y - P), min(H, y + T + P), max(0, x - P), min(W, x + T + P); z = net.run(None, {"x": im[a:b, c:d][..., ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255})[0][0].clip(0, 1).transpose(1, 2, 0)[..., ::-1]
        z = cv2.resize(z, ((d - c) * 2, (b - a) * 2), interpolation=cv2.INTER_AREA); e, f = min(H, y + T), min(W, x + T); big[y * 2:e * 2, x * 2:f * 2] = (z[(y - a) * 2:(e - a) * 2, (x - c) * 2:(f - c) * 2] * 255 + .5).astype(np.uint8)
save("whole", cv2.addWeighted(big, .7, cv2.resize(im, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC), .3, 0), 92)

# the blue ground alone, before the branches: the tree is found by its distance from the sky colour around it, and painted over with sky
b = cv2.resize(rd("blossom"), (2800, 2212), interpolation=cv2.INTER_AREA); h, w = b.shape[:2]; lab = cv2.cvtColor(b, cv2.COLOR_BGR2LAB).astype(np.float32); hsv = cv2.cvtColor(cv2.GaussianBlur(b, (0, 0), 1.6), cv2.COLOR_BGR2HSV)
m = cv2.inRange(hsv, (86, 48, 105), (112, 255, 225)); m = cv2.erode(m, np.ones((5, 5), np.uint8)); mf = (m > 0).astype(np.float32); small = lambda x: cv2.resize(x, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
num, den = small(lab * mf[..., None]), small(mf); sky = np.zeros_like(num); got = np.zeros_like(den)
for s in (6, 14, 34, 90): a, d = cv2.GaussianBlur(num, (0, 0), s), cv2.GaussianBlur(den, (0, 0), s); k = np.clip(d * 8, 0, 1) * (1 - got); sky += a / np.maximum(d, 1e-4)[..., None] * k[..., None]; got += k
sky = cv2.resize(sky / np.maximum(got, 1e-4)[..., None], (w, h), interpolation=cv2.INTER_CUBIC); dl = lab - sky; dist = np.sqrt((dl[..., 0] * .75) ** 2 + (dl[..., 1] * 1.25) ** 2 + (dl[..., 2] * 1.25) ** 2); a = smooth(cv2.GaussianBlur(dist, (0, 0), 1.0), 15, 27)
core = cv2.morphologyEx((a > .55).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); q, lb, st, _ = cv2.connectedComponentsWithStats(core, connectivity=8); keep = np.isin(lb, [i for i in range(1, q) if st[i, 4] > 900]).astype(np.uint8); a = np.maximum(a, cv2.GaussianBlur(cv2.erode(keep, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.2)) * cv2.GaussianBlur(cv2.dilate(keep, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.2)
tex = lab - cv2.GaussianBlur(lab, (0, 0), 16); y0, x0, n = int(.862 * h), int(.888 * w), 250; p = tex[y0:y0 + n, x0:x0 + n]; p = np.concatenate([np.concatenate([p, p[:, ::-1]], 1), np.concatenate([p[::-1], p[::-1, ::-1]], 1)], 0); t = np.tile(p, (h // p.shape[0] + 1, w // p.shape[1] + 1, 1))[:h, :w]
f = cv2.dilate(a, np.ones((9, 9), np.uint8)); f = cv2.GaussianBlur(f, (0, 0), 3)[..., None]; save("sky", cv2.cvtColor(np.clip(lab * (1 - f) + (sky + t * .9) * f, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR))
