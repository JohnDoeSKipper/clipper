"""Motion blur for films that were drawn picture by picture: every picture is smeared along the way things move while a camera's shutter is open (half the time of a picture).
python shutter.py <in folder> <out folder> <cuts in seconds, comma> <fps> [shots whose near things stand still while the background rushes by] [only shots]"""
import sys, os, glob, math, cv2, numpy as np
from multiprocessing import Pool
OPEN = .5                                                   # how much of the time the shutter is open
cv2.setNumThreads(1)
def flow(a, b, D):
    f = D.calc(a, b, None); return cv2.medianBlur(f.astype(np.float32), 5)
def small(im, w=540): return cv2.cvtColor(cv2.resize(im, (w, int(w * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
def widest(v, reach, cell=12):
    """for every place the fastest movement in its neighbourhood"""
    h, w = v.shape[:2]; H, W = -(-h // cell), -(-w // cell); p = cv2.copyMakeBorder(v, 0, H * cell - h, 0, W * cell - w, cv2.BORDER_REPLICATE).reshape(H, cell, W, cell, 2).transpose(0, 2, 1, 3, 4).reshape(H, W, cell * cell, 2)
    m = (p ** 2).sum(-1); i = np.argsort(m, -1)[..., int(cell * cell * .9)]; t = np.take_along_axis(p, i[..., None, None], 2)[:, :, 0]; best = t.copy(); r = max(1, int(np.ceil(reach / cell)))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            q = np.roll(t, (dy, dx), (0, 1)); 
            if dy > 0: q[:dy] = 0
            if dy < 0: q[dy:] = 0
            if dx > 0: q[:, :dx] = 0
            if dx < 0: q[:, dx:] = 0
            far = (q ** 2).sum(-1); go = far > (best ** 2).sum(-1); best[go] = q[go]
    return cv2.resize(best, (W * cell, H * cell), interpolation=cv2.INTER_LINEAR)[:h, :w]
def smear(im, v, near_still):
    """v = movement in pixels of a picture of half the size"""
    h, w = im.shape[:2]; m, l = v.shape[:2]; z = w / l; top = np.percentile(np.hypot(v[..., 0], v[..., 1]), 99.7) * z
    if top < 3: return im
    n = int(np.clip(np.ceil(top * OPEN / 2.5), 3, 21)); big = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR); at = lambda a, M: cv2.remap(a, M, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); grid = lambda a, b: np.dstack(np.meshgrid(np.arange(b, dtype=np.float32), np.arange(a, dtype=np.float32)))
    v = v.astype(np.float32); src = cv2.LUT(im, ((np.arange(256) / 255) ** 2.2).astype(np.float32)); G, g = grid(h, w), grid(m, l); V = big(v) * z; q = lambda a: (a * a).sum(-1); e = q(v); T = np.zeros_like(src); S = np.zeros((h, w), np.float32)
    if not near_still: d = widest(v, (top * OPEN / 2 + 6) / z).astype(np.float32); f = q(d); D = big(d) * z; go = (f > e * 1.2 + .3).astype(np.float32)
    for s in ((np.arange(n) + .5) / n * OPEN - OPEN / 2).astype(np.float32):
        c = at(src, G - s * V)
        if near_still: k = big(np.exp(-q(at(v, g - s * v) - v) / (.13 + .10 * e)) + 1e-3); T += c * k[..., None]; S += k; continue        # does the place we took it from move the same way?
        k = big(np.exp(-q(at(v, g - s * d) - d) / (.25 + .12 * f)) * go)[..., None]; T += c + (at(src, G - s * D) - c) * k; S += 1
    return np.clip((T / S[..., None]) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8)
def one(q):
    f, out, k, a, b, near = q; D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); rd = lambda i: cv2.imread(f % i); im = rd(k); g = small(im); V = []
    if k + 1 < b: V.append(flow(g, small(rd(k + 1)), D))
    if k - 1 >= a: V.append(-flow(g, small(rd(k - 1)), D))
    v = sum(V) / len(V) if V else None
    if v is not None: im = smear(im, v, near)
    cv2.imwrite(out % k, im, [1, 96]); return k
if __name__ == "__main__":
    src, dst, cuts, fps = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(",")], float(sys.argv[4]); near = {int(x) for x in sys.argv[5].split(",") if x} if len(sys.argv) > 5 else set(); only = {int(x) for x in sys.argv[6].split(",")} if len(sys.argv) > 6 and sys.argv[6] else None
    os.makedirs(dst, exist_ok=True); N = 1 + max(int(f[-9:-4]) for f in glob.glob(src + "/f_*.jpg")); T = [math.ceil(c * fps - .016) for c in cuts[:-1]] + [N]; pick = [int(x) for x in os.environ.get("PICK", "").split(",") if x]
    J = [(src + "/f_%05d.jpg", dst + "/f_%05d.jpg", k, a, b, i in near) for i, (a, b) in enumerate(zip(T, T[1:])) if only is None or i in only for k in range(a, b) if not pick or k in pick]
    with Pool(4) as P:
        for i, k in enumerate(P.imap_unordered(one, J, 4)): pass
    print("blurred", len(J), "pictures")
