"""Small repairs on drawn pictures before they start to move, and a look at the clips afterwards. Pictures live in looks/in/pic_<id>.jpg.
python looks/touch.py crop  <id> <new id> <x0> <y0> <x1>       a part of the picture, drawn again at full size: a crowd of small figures becomes three faces
python looks/touch.py hand  <id> <new id> [strength]           takes pores and fine wrinkles out of hands, so that they look like clay and not like skin
python looks/touch.py soft  <id> <new id> [blur] [dark]        a face in the middle stays sharp, the people behind it go out of focus
python looks/touch.py out   <id> <new id> "<x,y x,y ...>" "<x0,y0,x1,y1 ...>"   a sixth finger goes away: what is inside the line becomes background, with the light and colour of the boxes (put them on the background around it; draw the line along the new edge of the hand)
python looks/touch.py even  <id> <new id> "<x0,y0,x1,y1 ...>"          scratches, stamps and letters inside the boxes are smoothed into the clay around them
python looks/touch.py clips <out.jpg> <folder> <id> [<id> ...] six pictures of every clip in a row, and numbers: jumps, light, sharpness"""
import os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 704, 1280

def load(i): return cv2.imread(f"{HERE}/in/pic_{i}.jpg")
def save(i, im): cv2.imwrite(f"{HERE}/in/pic_{i}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 96, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); print(i, im.shape)

def crop(a, b, x0, y0, x1):
    sys.path.insert(0, HERE); from upscale import up
    im = load(a); x0, y0, x1 = int(x0), int(y0), int(x1); h = round((x1 - x0) * H / W); assert y0 + h <= im.shape[0] + 1, "too low"; save(b, cv2.resize(up(im[y0:y0 + h, x0:x1]), (W, H), interpolation=cv2.INTER_AREA))

def hand(a, b, k=1.):
    im = load(a); s = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    for c, d in ((26, 15), (22, 15), (18, 13)): s = cv2.bilateralFilter(s, d, c * float(k), 9)
    s = cv2.resize(s, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_AREA); hue, sat, val = cv2.split(cv2.cvtColor(im, cv2.COLOR_BGR2HSV)); _, cr, cb = cv2.split(cv2.cvtColor(im, cv2.COLOR_BGR2YCrCb))
    m = ((cr > 132) & (cr < 182) & (cb > 84) & (cb < 130) & ((hue < 17) | (hue > 172)) & (sat < 205) & (val > 14)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8)), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); skin = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 4000]).astype(np.float32); f = cv2.GaussianBlur(skin, (0, 0), 3)[:, :, None]; save(b, np.clip(im * (1 - f) + s * f, 0, 255).astype(np.uint8))

def soft(a, b, blur=9., dark=.8):
    im = load(a); h, w = im.shape[:2]; m = np.full((h, w), cv2.GC_PR_BGD, np.uint8); p = lambda *q: np.int32([(x * w, y * h) for x, y in q])
    cv2.ellipse(m, (int(w * .5), int(h * .38)), (int(w * .43), int(h * .27)), 0, 0, 360, cv2.GC_PR_FGD, -1); cv2.ellipse(m, (int(w * .49), int(h * .46)), (int(w * .25), int(h * .27)), 0, 0, 360, cv2.GC_FGD, -1)      # the head
    cv2.fillPoly(m, [p((0, .78), (0, 1), (1, 1), (1, .78), (.76, .65), (.68, .66), (.33, .67), (.27, .66))], cv2.GC_FGD); m[:int(h * .12)] = cv2.GC_BGD; m[:int(h * .55), :int(w * .07)] = cv2.GC_BGD; m[:int(h * .55), int(w * .93):] = cv2.GC_BGD      # the shoulders, and what is surely behind
    cv2.fillPoly(m, [p((0, .76), (.267, .655), (.213, .563), (0, .547))], cv2.GC_BGD); cv2.fillPoly(m, [p((1, .75), (.753, .625), (.774, .563), (1, .547))], cv2.GC_BGD); cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    f = ((m == 1) | (m == 3)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(f); f = cv2.morphologyEx((lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); al = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 1.6)[:, :, None]
    k = (1 - cv2.dilate(f, np.ones((15, 15), np.uint8))).astype(np.float32)[:, :, None]; back = cv2.GaussianBlur(im * k, (0, 0), float(blur)) / np.maximum(cv2.GaussianBlur(k[:, :, 0], (0, 0), float(blur))[:, :, None], 1e-3) * float(dark); save(b, np.clip(im * al + back * (1 - al), 0, 255).astype(np.uint8))

def nums(t): return [[int(v) for v in q.split(",")] for q in t.split()]
def grain(shape, size, amount, seed=3): return cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, shape[:2]).astype(np.float32), (0, 0), size)[:, :, None] * amount

def out(a, b, line, boxes):
    im = load(a).astype(np.float32); h, w = im.shape[:2]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(nums(line), np.int32)], 255, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 1).astype(np.float32)[:, :, None] / 255; v = np.zeros((h, w), np.float32)
    for x0, y0, x1, y1 in nums(boxes): v[y0:y1, x0:x1] = 1
    back = np.zeros_like(im); done = np.zeros((h, w), np.float32)      # near boxes count first, far ones only where nothing near is left
    for s in (3, 6, 12, 24, 48, 96, 160): q = cv2.GaussianBlur(v, (0, 0), s); t = np.clip(q * 6, 0, 1) * (1 - done); back += cv2.GaussianBlur(im * v[:, :, None], (0, 0), s) / np.maximum(q, 1e-6)[:, :, None] * t[:, :, None]; done += t
    back = cv2.GaussianBlur(back / np.maximum(done, 1e-6)[:, :, None], (0, 0), 5) + grain(im.shape, .8, 1.3); edge = cv2.GaussianBlur(cv2.dilate(m[:, :, 0], np.ones((9, 9))) - m[:, :, 0], (0, 0), 9)[:, :, None]; save(b, np.clip(im * (1 - .5 * np.clip(edge, 0, 1)) * (1 - m) + back * m, 0, 255).astype(np.uint8))      # the new edge gets a little shadow

def even(a, b, boxes):
    im = load(a); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); d = cv2.absdiff(g, cv2.medianBlur(g, 45)); m = np.zeros_like(g)
    for x0, y0, x1, y1 in nums(boxes): m[y0:y1, x0:x1] = np.where(d[y0:y1, x0:x1] > 5, 255, 0)
    m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2))), np.ones((7, 7))); f = cv2.GaussianBlur(cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA).astype(np.float32), (0, 0), 2.5) + grain(im.shape, 1.2, 3.5); m = cv2.GaussianBlur(m, (0, 0), 2.5).astype(np.float32)[:, :, None] / 255; save(b, np.clip(im * (1 - m) + f * m, 0, 255).astype(np.uint8))

def clips(out, folder, *ids):
    rows = []
    for i in ids:
        f = f"{folder}/clip_{i}.mp4"; c = cv2.VideoCapture(f); F = []
        while True:
            ok, x = c.read()
            if not ok: break
            F.append(cv2.resize(x, (216, int(216 * x.shape[0] / x.shape[1])), interpolation=cv2.INTER_AREA))
        if not F: print(i, "no clip"); continue
        G = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32) for x in F]; d = np.array([np.abs(a - b).mean() for a, b in zip(G, G[1:])]); med = np.median(d) + .05; s = [cv2.Laplacian(g, cv2.CV_32F).std() for g in G]
        print(i, len(F), "frames, moves %.2f," % d.mean(), "jumps", [(k + 1, round(float(v / med), 1)) for k, v in enumerate(d) if v > 3 * med and v > 1.2][:6], "light %.0f > %.0f, sharp %.1f > %.1f" % (G[0].mean(), G[-1].mean(), s[0], s[-1]))
        I = [F[int(k)].copy() for k in np.linspace(0, len(F) - 1, 6)]; cv2.putText(I[0], i, (4, 16), 0, .5, (0, 255, 0), 1); rows.append(np.hstack([q[:384] for q in I]))
    if rows: c = 2 if len(rows) > 1 else 1; rows += [np.zeros_like(rows[0])] * (-len(rows) % c); cv2.imwrite(out, np.vstack([np.hstack(rows[k:k + c]) for k in range(0, len(rows), c)]), [1, 86])

if __name__ == "__main__": what, *a = sys.argv[1:]; dict(crop=crop, hand=hand, soft=soft, out=out, even=even, clips=clips)[what](*a)
