"""A blink, made by code: skin-coloured clay over both eyeballs, with the light of the eyeballs and one thin crease.
looks/lids.json: {"<picture>": [[x, y, half width, half height], ...]} = the eyeballs in pixels of the first picture (704 x 1280)
python looks/lids.py <picture> <out.jpg>"""
import json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); IN = f"{HERE}/in"

def shut(big, name, k, off):
    """the enlarged picture with closed eyes; k = how much larger it is than the first picture, off = rows cut away at the top"""
    out = big.copy(); E = []; el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(n) | 1, int(n) | 1))
    for e in json.load(open(f"{HERE}/lids.json"))[name]:
        cx, cy, rx, ry = [v * k for v in e[:4]]; cy -= off; x0, x1, y0, y1 = max(0, int(cx - rx * 1.7)), int(cx + rx * 1.7) + 1, max(0, int(cy - ry * 1.7)), int(cy + ry * 1.7) + 1; a = big[y0:y1, x0:x1]; h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = (xx - (cx - x0)) / rx, (yy - (cy - y0)) / ry; r = np.sqrt(u * u + v * v); lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); L, A = lab[..., 0], lab[..., 1] - 128
        g = np.full((h, w), cv2.GC_BGD, np.uint8); g[r < 1.14] = cv2.GC_PR_BGD; g[r < 1.0] = cv2.GC_PR_FGD; g[r < .62] = cv2.GC_FGD; g[(r > .62) & (L < 95)] = cv2.GC_BGD; F = np.zeros((1, 65)); G = np.zeros((1, 65)); cv2.grabCut(cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), .8), cv2.COLOR_BGR2LAB), g, None, F, G, 6, cv2.GC_INIT_WITH_MASK); m = ((g == 1) | (g == 3)).astype(np.uint8)      # the ball without nose and eyebrow
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, el(rx * .25)); n, lb, st, _ = cv2.connectedComponentsWithStats(m); m = (lb == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = cv2.drawContours(np.zeros_like(m), cs, -1, 1, -1); m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), rx * .06) > .5).astype(np.uint8)
        ball = np.median(A[(m > 0) & (L > 150)]); skin = (cv2.dilate(m, el(rx * .12)) == 0) & (r < 1.55) & (v > -.2) & (A > ball + 6) & (L > 100); E.append((x0, y0, a, u, v, L, m, np.median(a[skin].astype(np.float32), 0), rx, ry))
    tone = np.mean([e[7] for e in E], 0)
    for x0, y0, a, u, v, L, m, own, rx, ry in E:
        f = a.astype(np.float32); wide = cv2.dilate(m, el(3)); soft = cv2.GaussianBlur(wide.astype(np.float32), (0, 0), 1.2); core = cv2.erode(m, el(rx * .10)); hole = cv2.dilate(((L < 165) & (cv2.erode(m, el(rx * .3)) > 0)).astype(np.uint8), el(max(5, rx * .16))); c = ((core > 0) & (hole == 0)).astype(np.float32); s = rx * .25; light = cv2.GaussianBlur(L * c, (0, 0), s) / np.maximum(cv2.GaussianBlur(c, (0, 0), s), 1e-3); light = np.clip(light / np.percentile(light[core > 0], 60), .82, 1.08)
        k = m > 0; lo, hi, le, ri = v[k].min(), v[k].max(), u[k].min(), u[k].max(); U, V = (u - (le + ri) / 2) / ((ri - le) / 2), (v - (lo + hi) / 2) / ((hi - lo) / 2); R = np.sqrt(U * U + V * V); light = light * (1.06 - .15 * np.clip((R - .5) / .5, 0, 1) ** 2 - .05 * V); lid = (.65 * tone + .35 * own) * light[..., None] ** np.float32([1.35, 1.1, .8])      # shade on clay skin is warmer, not grey
        grain = f - cv2.GaussianBlur(f, (0, 0), 2.5); lid += np.where((hole > 0)[..., None] | (core == 0)[..., None], 0, grain) * .6; t = max(1.8, rx * .035); d = (V - (.24 + .30 * (1 - np.clip(U, -1, 1) ** 2))) * ry; line = np.exp(-(d / t) ** 2); below = np.exp(-((d - 2.4 * t) / (1.7 * t)) ** 2); lid = lid * (1 - line[..., None] * np.float32([.80, .74, .58])) * (1 + .06 * below[..., None])
        s = soft[..., None]; hh, ww = m.shape; out[y0:y0 + hh, x0:x0 + ww] = np.rint(np.clip(out[y0:y0 + hh, x0:x0 + ww] * (1 - s) + lid * s, 0, 255)).astype(np.uint8)
    return out
if __name__ == "__main__":
    n, o = sys.argv[1:]; b = cv2.imread(f"{IN}/pic_{n}.jpg"); cv2.imwrite(o, shut(b, n, 1., 0), [1, 96])
