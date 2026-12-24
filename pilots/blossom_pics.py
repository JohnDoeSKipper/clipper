"""Prepares the pictures of the Almond Blossom film: crops, sharper small ones, the tree lifted off its sky, and three rooms the story needs.
python pilots/blossom_pics.py <folder of fetched pictures> <pilots/img>"""
import heapq, json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../looks"); raw, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
from upscale import up
rd = lambda n: cv2.imread(f"{raw}/{n}_0.jpg"); save = lambda n, im, q=93: cv2.imwrite(f"{out}/bl_{n}.jpg", im, [1, q])
def crop(im, b): h, w = im.shape[:2]; return im[int(b[1] * h):int(b[3] * h), int(b[0] * w):int(b[2] * w)]
def fit(im, w): return im if im.shape[1] <= w else cv2.resize(im, (w, round(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA)
smooth = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
CUT = dict(baby=(0, 0, 1, 1), self87=(.004, .004, .996, .996), self=(.004, .004, .996, .996), selfnga=(.004, .004, .99, .99), corridor=(.034, .032, .962, .972), mother=(.012, .012, .985, .985), cradle=(.014, .016, .984, .976), grief=(.004, .004, .985, .99), painter=(.006, .006, .99, .99), paris=(.006, .006, .99, .99), road=(.004, .004, .996, .996), crows=(.004, .006, .996, .994), steps=(.018, .018, .982, .982))
for n, b in CUT.items(): save(n, fit(crop(rd(n), b), 2700 if n != "crows" else 3480))
save("theo", up(crop(rd("theo"), (.014, .014, .985, .985)), 2200))
o = crop(rd("onions"), (.004, .0, .972, .985)).astype(np.float32); o = 255 * np.clip((o - 6) / 158, 0, 1) ** .86; save("onions", np.clip(o * np.float32((.96, 1, 1.02)), 0, 255).astype(np.uint8))   # a dark photo of a bright picture
j = up(crop(rd("jo"), (.03, .01, .97, .985)), 2200); g = cv2.cvtColor(j, cv2.COLOR_BGR2GRAY).astype(np.float32); lo, hi = np.percentile(g, (1, 99)); g = np.clip((g - lo) / (hi - lo), 0, 1) ** 1.25; save("jo", np.clip(np.dstack([24 + g * 172, 34 + g * 196, 46 + g * 200]), 0, 255).astype(np.uint8))   # the real baby, 1890

# the tree lifted off its sky
b = cv2.resize(rd("blossom"), (2800, 2212), interpolation=cv2.INTER_AREA); h, w = b.shape[:2]; save("blossom", b, 94); lab = cv2.cvtColor(b, cv2.COLOR_BGR2LAB).astype(np.float32); hsv = cv2.cvtColor(cv2.GaussianBlur(b, (0, 0), 1.6), cv2.COLOR_BGR2HSV)
m = cv2.inRange(hsv, (86, 48, 105), (112, 255, 225)); m = cv2.erode(m, np.ones((5, 5), np.uint8)); mf = (m > 0).astype(np.float32); small = lambda x: cv2.resize(x, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
num, den = small(lab * mf[..., None]), small(mf); sky = np.zeros_like(num); got = np.zeros_like(den)
for s in (6, 14, 34, 90): a, d = cv2.GaussianBlur(num, (0, 0), s), cv2.GaussianBlur(den, (0, 0), s); k = np.clip(d * 8, 0, 1) * (1 - got); sky += a / np.maximum(d, 1e-4)[..., None] * k[..., None]; got += k
sky = cv2.resize(sky / np.maximum(got, 1e-4)[..., None], (w, h), interpolation=cv2.INTER_CUBIC); dl = lab - sky; dist = np.sqrt((dl[..., 0] * .75) ** 2 + (dl[..., 1] * 1.25) ** 2 + (dl[..., 2] * 1.25) ** 2); a = smooth(cv2.GaussianBlur(dist, (0, 0), 1.0), 15, 27)
core = cv2.morphologyEx((a > .55).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); q, lb, st, _ = cv2.connectedComponentsWithStats(core, connectivity=8); keep = np.isin(lb, [i for i in range(1, q) if st[i, 4] > 900]).astype(np.uint8); a = np.maximum(a, cv2.GaussianBlur(cv2.erode(keep, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.2)) * cv2.GaussianBlur(cv2.dilate(keep, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.2)
tex = lab - cv2.GaussianBlur(lab, (0, 0), 16); y0, x0, n = int(.862 * h), int(.888 * w), 250; p = tex[y0:y0 + n, x0:x0 + n]; p = np.concatenate([np.concatenate([p, p[:, ::-1]], 1), np.concatenate([p[::-1], p[::-1, ::-1]], 1)], 0); t = np.tile(p, (h // p.shape[0] + 1, w // p.shape[1] + 1, 1))[:h, :w]
f = cv2.dilate(a, np.ones((9, 9), np.uint8)); f = cv2.GaussianBlur(f, (0, 0), 3)[..., None]; save("sky", cv2.cvtColor(np.clip(lab * (1 - f) + (sky + t * .9) * f, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR))
# blossoms: what is bright and pale on the tree, gathered into clusters that can open one by one
bl = smooth(lab[..., 0], 176, 204) * smooth(-np.hypot(lab[..., 1] - 124, lab[..., 2] - 138), -34, -20) * a; c = cv2.morphologyEx((cv2.GaussianBlur(bl, (0, 0), 4) > .32).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))); c = cv2.morphologyEx(c, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))); q, lb, st, ce = cv2.connectedComponentsWithStats(c, connectivity=8); F = []; fm = np.zeros((h, w), np.uint8)
pet = cv2.distanceTransform(c, cv2.DIST_L2, 5)
for i in range(1, q):
    if st[i, 4] < 1500: continue
    fm[lb == i] = 1; r = lb == i; ys, xs = np.nonzero(r); k = max(1, round(st[i, 4] / 15000)); pts = np.float32(np.column_stack([xs, ys])); cen = cv2.kmeans(pts[::7], k, None, (3, 20, 1.), 3, cv2.KMEANS_PP_CENTERS)[2] if k > 1 else pts.mean(0)[None]
    for x, y in cen: dd = np.hypot(pts[:, 0] - x, pts[:, 1] - y); near = dd if k == 1 else dd[np.argmin(np.hypot(pts[:, None, 0] - cen[None, :, 0], pts[:, None, 1] - cen[None, :, 1]) if len(pts) < 200000 else np.stack([np.hypot(pts[:, 0] - u, pts[:, 1] - v) for u, v in cen], 1), 1) == [tuple(z) for z in cen].index((x, y))]; F.append([round(float(x) / w, 4), round(float(y) / h, 4), round(float(np.percentile(near, 98) + 14) / w, 4)])
fm = cv2.GaussianBlur(cv2.dilate(fm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))).astype(np.float32), (0, 0), 2.5) * a
cv2.imwrite(f"{out}/bl_flowers.png", np.dstack([b, (fm * 255).astype(np.uint8)])); br = np.clip(a * (1 - .92 * fm), 0, 1); cv2.imwrite(f"{out}/bl_branches.png", np.dstack([b, (br * 255).astype(np.uint8)]))
# when the growing tree reaches each spot, from the trunk up
s = 5; H, W = h // s, w // s; A = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA); cost = 1 / (.04 + np.clip(A, 0, 1)); T = np.full((H, W), 1e9); hq = []
for x in range(int(.44 * W), int(.80 * W)):
    if A[H - 1, x] > .5: T[H - 1, x] = 0; hq.append((0., H - 1, x))
heapq.heapify(hq)
while hq:
    d, y, x = heapq.heappop(hq)
    if d > T[y, x]: continue
    for dy, dx, z in ((0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.41), (1, -1, 1.41), (-1, 1, 1.41), (-1, -1, 1.41)):
        v, u = y + dy, x + dx
        if 0 <= v < H and 0 <= u < W and (e := d + z * cost[v, u]) < T[v, u]: T[v, u] = e; heapq.heappush(hq, (e, v, u))
G = np.clip(T / np.percentile(T[A > .4], 99.5), 0, 1); G = cv2.GaussianBlur(G.astype(np.float32), (0, 0), 1.2); cv2.imwrite(f"{out}/bl_grow.png", (cv2.resize(G, (1400, 1106), interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255).astype(np.uint8))
for f_ in F: f_.append(round(float(G[min(H - 1, int(f_[1] * H)), min(W - 1, int(f_[0] * W))]), 3))
json.dump(F, open(f"{out}/bl_flowers.json", "w")); print(len(F), "blossoms")
# the macro of the opening, four times sharper
z = rd("blossom"); H0, W0 = z.shape[:2]; box = (.16, .44, .50, .96); save("macro", up(z[int(box[1] * H0):int(box[3] * H0), int(box[0] * W0):int(box[2] * W0)], 3000)); 

# his sons' bedroom, with the blossom on the wall
r = fit(rd("bedroom"), 3000); H1, W1 = r.shape[:2]; P = lambda *p: np.float32([[x * W1, y * H1] for x, y in p]); hole = np.zeros((H1, W1), np.uint8); cv2.fillPoly(hole, [P((.602, 0), (.89, 0), (.89, .285), (.664, .285), (.604, .245)).astype(np.int32)], 255); k = 8; q = cv2.inpaint(cv2.resize(r, (W1 // k, H1 // k), interpolation=cv2.INTER_AREA), cv2.resize(hole, (W1 // k, H1 // k), interpolation=cv2.INTER_NEAREST), 9, cv2.INPAINT_TELEA); wall = cv2.resize(cv2.GaussianBlur(q, (0, 0), 3), (W1, H1), interpolation=cv2.INTER_CUBIC).astype(np.float32); hole = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 7)[..., None]
pt = r[int(.205 * H1):int(.245 * H1), int(.592 * W1):int(.65 * W1)].astype(np.float32); pt = pt - cv2.GaussianBlur(pt, (0, 0), 12); pt = np.tile(np.concatenate([np.concatenate([pt, pt[:, ::-1]], 1), np.concatenate([pt[::-1], pt[::-1, ::-1]], 1)], 0), (H1 // (2 * pt.shape[0]) + 1, W1 // (2 * pt.shape[1]) + 1, 1))[:H1, :W1]; r = r * (1 - hole) + (wall + pt * .8) * hole
fr = cv2.copyMakeBorder(cv2.resize(b, (1400, 1106)), 16, 16, 16, 16, cv2.BORDER_CONSTANT, value=(40, 60, 70)); fr = cv2.copyMakeBorder(fr, 62, 62, 62, 62, cv2.BORDER_CONSTANT, value=(120, 205, 235)); fr = cv2.copyMakeBorder(fr, 12, 12, 12, 12, cv2.BORDER_CONSTANT, value=(30, 70, 110)); hh, ww = fr.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), P((.622, .034), (.868, .006), (.872, .256), (.626, .236))); hm = cv2.warpPerspective(np.ones((hh, ww), np.float32), M, (W1, H1), flags=cv2.INTER_AREA)[..., None]; hang = cv2.warpPerspective(fr, M, (W1, H1), flags=cv2.INTER_AREA); sh = cv2.GaussianBlur(np.roll(hm[..., 0], (16, -12), (0, 1)), (0, 0), 9)[..., None]; r = r * (1 - sh * .38); r = r * (1 - hm) + hang * hm; save("bedroom", np.clip(r, 0, 255).astype(np.uint8))

# the museum: the painting on its wall, and people of all ages looking up at it
W2, H2 = 2400, 3600; Y, X = np.mgrid[0:H2, 0:W2].astype(np.float32); lit = np.exp(-(((X - W2 / 2) / 1150) ** 2 + ((Y - 1150) / 1250) ** 2)); g = np.float32((96, 104, 110)) * (.42 + 1.05 * lit)[..., None]; fl_ = smooth(Y, 2790, 2800)[..., None]; g = g * (1 - fl_) + np.float32((52, 92, 138)) * (.45 + .5 * lit + .25 * smooth(Y, 3600, 2800))[..., None] * fl_; g += np.random.default_rng(1).normal(0, 5, (H2, W2, 1)).astype(np.float32); g = np.clip(g, 0, 255).astype(np.uint8)
fw, fh, fy = 1720, round(1720 * h / w), 470; fx = (W2 - fw) // 2; sh = np.zeros((H2, W2), np.float32); cv2.rectangle(sh, (fx - 60, fy + 10), (fx + fw + 30, fy + fh + 130), 1., -1); g = np.clip(g * (1 - cv2.GaussianBlur(sh, (0, 0), 38)[..., None] * .55), 0, 255).astype(np.uint8)
for e, col in ((66, (28, 58, 92)), (58, (92, 178, 226)), (40, (52, 122, 172)), (20, (140, 214, 246)), (8, (30, 60, 88))): cv2.rectangle(g, (fx - e, fy - e), (fx + fw + e, fy + fh + e), col, -1)
g[fy:fy + fh, fx:fx + fw] = cv2.resize(b, (fw, fh), interpolation=cv2.INTER_AREA); im = Image.fromarray(g[..., ::-1]); K = 1
def person(x, top, s, coat, hair, tilt=0, hat=None, arm=None, skirt=False, bald=False):   # seen from behind, head tipped back
    lay = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = lambda u, v: (x + u * s, top + v * s); skin = (214, 160, 122, 255)
    d.polygon([c(-20, 78), c(20, 78), c(24, 122), c(-24, 122)], fill=skin); body = [(-30, 112), (-78, 128), (-100, 168), (-112, 300), (-104, 420), (-112 if not skirt else -150, 760), (112 if not skirt else 150, 760), (104, 420), (112, 300), (100, 168), (78, 128), (30, 112)]; d.polygon([c(*q) for q in body], fill=coat + (255,)); d.line([c(0, 130), c(2, 420), c(0, 760)], fill=tuple(int(v * .62) for v in coat) + (255,), width=int(7 * s)); d.line([c(-66, 190), c(-74, 400)], fill=tuple(int(v * .66) for v in coat) + (255,), width=int(8 * s)); d.line([c(66, 190), c(74, 400)], fill=tuple(int(v * .66) for v in coat) + (255,), width=int(8 * s))
    if arm: (ax, ay), (bx, by) = arm; d.line([c(84 if bx > 0 else -84, 166), c(ax, ay), c(bx, by)], fill=coat + (255,), width=int(44 * s), joint="curve"); d.ellipse([c(bx - 19, by - 19), c(bx + 19, by + 19)], fill=skin)
    d.ellipse([c(-50 + tilt, -8), c(50 + tilt, 104)], fill=skin if bald else hair + (255,)); d.ellipse([c(-58 + tilt, 40), c(-44 + tilt, 70)], fill=skin); d.ellipse([c(44 + tilt, 40), c(58 + tilt, 70)], fill=skin)
    if bald: d.chord([c(-50 + tilt, -8), c(50 + tilt, 104)], 0, 180, fill=hair + (255,))
    if hat: d.ellipse([c(-86 + tilt, 14), c(86 + tilt, 52)], fill=hat + (255,)); d.chord([c(-52 + tilt, -26), c(52 + tilt, 66)], 180, 360, fill=hat + (255,))
    a_ = np.asarray(lay, np.float32); al = a_[..., 3] / 255; soft = cv2.GaussianBlur(al, (0, 0), 15 * s); rim = np.clip(al - np.roll(soft, int(20 * s), 0), 0, 1)[..., None]; col = a_[..., :3] * (.52 + .3 * smooth(Y, 3500, 2000)[..., None]) + rim * np.float32((150, 205, 215)) * .85; global im; q_ = np.asarray(im, np.float32); im = Image.fromarray(np.clip(q_ * (1 - al[..., None]) + col * al[..., None], 0, 255).astype(np.uint8))
person(330, 2230, 1.75, (58, 74, 116), (60, 40, 30)); person(2060, 2190, 1.85, (120, 62, 40), (92, 60, 34), hat=(206, 160, 74)); person(1660, 2330, 1.55, (70, 96, 84), (186, 126, 60), skirt=True); person(760, 2300, 1.65, (150, 104, 44), (40, 30, 28))
person(1190, 2210, 1.9, (46, 50, 66), (214, 208, 200), bald=True); person(1490, 2700, 1.12, (178, 62, 44), (112, 66, 30), arm=((132, 60), (112, -78))); person(930, 2790, .98, (86, 138, 160), (224, 176, 92), skirt=True); person(480, 2820, .95, (208, 158, 60), (52, 34, 24), arm=((-128, 70), (-104, -66)))
save("gallery", np.asarray(im)[..., ::-1])
