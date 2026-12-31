"""Eyes of a clay puppet, moved by code: the pupils slide to another place, or skin-coloured lids come down. Nothing is drawn again, so nothing else can change.
looks/eyes.json: {"<picture>": [[x, y, half width, half height], ...]} = the eyeballs in pixels of the first picture (704 x 1280); a fifth number = an eye with a thick clay pad as its lid (class Pad); a seventh thing for hard cases = {"edge": [middle, slope, bend] of the pad's lower edge in half heights, "pupil": [x, y, radius]} (without a pad it is the fifth thing; "white": 1 = a ball with one side in cold light is kept whole; "dark": how light a pupil out of focus may be, .6 = normal)
python looks/eyes.py find <out.jpg> <pictures>                   looks for eyeballs, writes them into eyes.json (pictures that are already in it stay as they are) and shows them with their numbers
python looks/eyes.py show <out.jpg> <picture> '{"look": [-0.8, 0], "lid": 0.4, "who": [0, 1]}'      the pose next to the first picture
tilt, dx, dy = the head leans (degrees) and moves (parts of the distance between the eyes).
look = where the pupils go: -1 = left edge, 0 = middle, 1 = right edge; the same for up (-1) and down (1); null = stays. lid = how far the lids are closed, 1 = shut. who = only these eyes."""
import json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); IN = f"{HERE}/in"; FILE = f"{HERE}/eyes.json"
el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(n) | 1, int(n) | 1))
def known(): return json.load(open(FILE)) if os.path.exists(FILE) else {}

class Eye:
    def __init__(s, big, e, k, off):
        cx, cy, rx, ry = [v * k for v in e[:4]]; cy -= off; s.rx, s.ry = rx, ry; m = 1.7; s.x0, s.y0 = max(0, int(cx - rx * m)), max(0, int(cy - ry * m)); s.a = a = big[s.y0:int(cy + ry * m) + 1, s.x0:int(cx + rx * m) + 1]; h, w = a.shape[:2]; s.cx, s.cy = cx - s.x0, cy - s.y0; s.f = a.astype(np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s.xx, s.yy = xx, yy; s.u, s.v = (xx - s.cx) / rx, (yy - s.cy) / ry; r = np.sqrt(s.u ** 2 + s.v ** 2); lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); s.L, A = lab[..., 0], lab[..., 1] - 128; white = np.percentile(s.L[r < .8], 70)
        dark = ((s.L < white * .52) & (r < 1.25)).astype(np.uint8); black = np.percentile(s.L[r < 1.], 1); s.pupil = None
        pick = []
        for f in (.52, .38, .28, .20):      # a dark curtain right behind the eye must not swallow the pupil: look for it darker and darker
            n, lb, st, ce = cv2.connectedComponentsWithStats(((s.L < white * f) & (r < 1.25)).astype(np.uint8))
            for i in range(1, n):      # the pupil: a full round or oval spot, nearly black, inside the ball (an eyebrow reaches far out of it, a shadow is not black)
                q = float(np.hypot((ce[i][0] - s.cx) / rx, (ce[i][1] - s.cy) / ry)); size = st[i, 4] / (rx * ry * 3.14); p = lb == i; out = float((r[p] > 1.08).mean())
                if not .012 < size < .40 or q > 1.02 or out > (.06 if q < .85 else .22): continue
                (_, (w2, h2), _) = cv2.minAreaRect(np.argwhere(p).astype(np.float32)); w2, h2 = w2 + 1, h2 + 1; full = min(1, st[i, 4] / (.785 * w2 * h2)); deep = float(np.percentile(s.L[p], 20))
                pick.append((st[i, 4] ** .5 * full ** 2 * (min(w2, h2) / max(w2, h2)) ** .7 * (1 - .5 * q) * float(np.clip(1 - (deep - black) / (white * .30), .05, 1)) * (1 if f > .5 else .95), f, p.astype(np.uint8)))
        if len(e) > 4 and "pupil" in e[4]: x_, y_, r_ = [v * k for v in e[4]["pupil"]]; pick = [(1, .3, ((np.hypot(xx + s.x0 - x_, yy + s.y0 + off - y_) < r_ * 1.15) & (s.L < white * e[4].get("dark", .6)) & (r < .99)).astype(np.uint8))]      # by hand: a pupil that the search does not find
        g = np.full((h, w), cv2.GC_BGD, np.uint8); g[r < 1.14] = cv2.GC_PR_BGD; g[r < 1.0] = cv2.GC_PR_FGD; g[r < .5] = cv2.GC_FGD; g[(dark > 0) & (r > .5)] = cv2.GC_BGD
        if pick:
            _, f, p = max(pick, key=lambda c: c[0]); cs, _ = cv2.findContours(p, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea); (px, py), pr = cv2.minEnclosingCircle(c); area = cv2.contourArea(c); pr = min(pr, 1.12 * (area / np.pi) ** .5); s.pupil = (px, py, pr); g[(np.hypot(xx - px, yy - py) < (2.3 * pr if f < .5 else 0)) & (r < .84) & (g == cv2.GC_BGD)] = cv2.GC_FGD; g[cv2.dilate(p, el(3)) > 0] = cv2.GC_FGD
        F, G = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), .8), cv2.COLOR_BGR2LAB), g, None, F, G, 6, cv2.GC_INIT_WITH_MASK); m = ((g == 1) | (g == 3)).astype(np.uint8)      # the ball without nose, lid and eyebrow
        ok = (r < .7) & (s.L > white * .8); m[(A > np.median(A[ok]) + 9) & (r > 1.) & (s.L > white * .45)] = 0; B = lab[..., 2]; m[(B < np.median(B[(r < .7) & (s.L > white * .8)]) - (60 if len(e) > 4 and "white" in e[4] else 20)) & (s.L > white * .45) & (r > .4)] = 0      # a lilac hat behind the eye is no eye
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, el(rx * .25)); n, lb, st, _ = cv2.connectedComponentsWithStats(m); m = (lb == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = cv2.drawContours(np.zeros_like(m), cs, -1, 1, -1); s.m = m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), rx * .06) > .5).astype(np.uint8)
        ball = np.median(A[(m > 0) & (s.L > white * .8)]); skin = (cv2.dilate(m, el(rx * .12)) == 0) & (r < 1.6) & (s.v > -.3) & (A > ball + 6) & (s.L > 80); ring = (cv2.dilate(m, el(rx * .12)) == 0) & (r < 1.45); s.skin = None
        if skin.sum() > 20: l_ = s.L[skin]; c = s.f[skin][(l_ >= np.percentile(l_, 50)) & (l_ <= np.percentile(l_, 88))]; s.skin = np.median(c, 0)      # the lit skin, not the shadow beside the nose
        elif np.median(s.L[ring]) < 80: s.skin = np.median(s.f[ring], 0)      # a black sheep has black lids
        elif np.median(s.L[ring & (s.v > .2)]) > 150: s.skin = np.median(s.f[ring & (s.v > .2)], 0) * .95      # and a white one white lids
        s.rest = ((cv2.dilate(p, el(5)) > 0) & (cv2.erode(m, el(3)) == 0) & (r < 1.3)).astype(np.uint8) if pick else np.zeros_like(m); s.under = cv2.inpaint(a, cv2.dilate(s.rest | p, el(3)), 3, cv2.INPAINT_TELEA).astype(np.float32) if s.rest.any() else s.f      # a bit of the pupil on the edge of a lid
        s.clean = s.f.copy()
        if s.pupil:      # the ball without its pupil: the light of the rest of it
            px, py, pr = s.pupil; q = np.hypot(xx - px, yy - py) / pr; inn = cv2.erode(m, el(rx * .06)) > 0; far = np.median(s.L[inn & (q > 1.9)]) if (inn & (q > 1.9)).sum() > 9 else white; edge = 1.25
            for z in np.arange(1.0, 2.6, .1):      # where the soft edge of the pupil ends (pupils out of focus have a wide one)
                k_ = inn & (q > z) & (q <= z + .1)
                if k_.sum() > 5 and np.median(s.L[k_]) < .955 * far: edge = z + .1
            s.edge = edge = min(edge, 1.9); c = (inn & (q > edge + .12)).astype(np.float32); z = np.broadcast_to(np.median(s.f[c > 0], 0) if c.sum() > 9 else np.float32([215, 235, 238]), s.f.shape).astype(np.float32)
            for g_ in (.60, .34, .18):      # from the light of the whole ball to the light right here
                g_ = max(1.5, rx * g_); n_ = cv2.GaussianBlur(c, (0, 0), g_)[..., None]; w_ = np.clip(n_ / .12, 0, 1); z = z * (1 - w_) + w_ * cv2.GaussianBlur(s.f * c[..., None], (0, 0), g_) / np.maximum(n_, 1e-3)
            k_ = np.clip((edge + .55 - q) / .45, 0, 1)[..., None]; k_ = k_ * k_ * (3 - 2 * k_); s.clean = s.f * (1 - k_) + z * k_
    def look(s, tx, ty):
        """the eye with its pupil in another place"""
        if not s.pupil: return s.f
        px, py, pr = s.pupil; q = np.hypot(s.xx - px, s.yy - py) / pr; part = np.where(q[..., None] < s.edge + .55, s.f / np.maximum(s.clean, 1), 1); fade = (np.clip((s.edge + .3 - q) / .4, 0, 1) * cv2.GaussianBlur(cv2.erode(s.m, el(3)).astype(np.float32), (0, 0), 1))[..., None]; part = np.where((q > .92)[..., None], np.minimum(part, 1.01), part); part = 1 + (part - 1) * fade
        gx, gy = max(0, s.rx * .97 - pr), max(0, s.ry * .97 - pr); X = px if tx is None else s.cx + tx * gx; Y = py if ty is None else s.cy + ty * gy; n = np.hypot((X - s.cx) / max(gx, 1), (Y - s.cy) / max(gy, 1))
        if n > 1: X, Y = s.cx + (X - s.cx) / n, s.cy + (Y - s.cy) / n
        kx, ky = 1 - .13 * abs(X - s.cx) / s.rx, 1 - .13 * abs(Y - s.cy) / s.ry; M = np.float32([[1 / kx, 0, px - X / kx], [0, 1 / ky, py - Y / ky]]); part = cv2.warpAffine(part.astype(np.float32), M, (s.a.shape[1], s.a.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=(1, 1, 1)); o = (cv2.dilate(s.rest, el(9)) > 0) & (s.m == 0); near = cv2.GaussianBlur((cv2.dilate(s.rest, el(9)) > 0).astype(np.float32), (0, 0), 1.5)[..., None]; z = np.where(o[..., None], s.under, s.clean * part).astype(np.float32); return z * (1 - near) + cv2.GaussianBlur(z, (0, 0), 1.1) * near if s.rest.any() else z      # where the old pupil lay on the edge of the ball, the edge stays soft
    def lids(s, now, far, tone):
        """skin-coloured clay over the ball with the light of the ball; one thin crease where the lids meet"""
        m, rx, ry, u, v = s.m, s.rx, s.ry, s.u, s.v; core = cv2.erode(m, el(rx * .10)); G = cv2.cvtColor(np.clip(s.clean, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32); c = (core > 0).astype(np.float32); g = rx * .25; light = cv2.GaussianBlur(G * c, (0, 0), g) / np.maximum(cv2.GaussianBlur(c, (0, 0), g), 1e-3); light = np.clip(light / np.percentile(light[core > 0], 60), .82, 1.08)
        k = m > 0; lo, hi, le, ri = v[k].min(), v[k].max(), u[k].min(), u[k].max(); U, V = (u - (le + ri) / 2) / ((ri - le) / 2), (v - (lo + hi) / 2) / ((hi - lo) / 2); R = np.sqrt(U * U + V * V); light = light * (1.08 - .15 * np.clip((R - .5) / .5, 0, 1) ** 2 - .05 * V); lid = (.65 * tone + .35 * (tone if s.skin is None else s.skin)) * light[..., None] ** np.float32([1.35, 1.1, .8])      # shade on clay skin is warmer, not grey
        grain = s.f - cv2.GaussianBlur(s.f, (0, 0), 2.5); q = np.hypot(s.xx - s.pupil[0], s.yy - s.pupil[1]) / s.pupil[2] if s.pupil else np.full(m.shape, 9.); lid += np.where((q < 1.5)[..., None] | (core == 0)[..., None], 0, grain) * .6; t = max(1.8, rx * .035); bend = (1 - np.clip(U, -1, 1) ** 2); at = .24 + .30 * bend if far >= 1 else -1.05 + 1.5 * far + .16 * bend; d = (V - at) * ry
        line = np.exp(-(d / t) ** 2); below = np.exp(-((d - 2.4 * t) / (1.7 * t)) ** 2); lid = lid * (1 - line[..., None] * np.float32([.80, .74, .58])) * (1 + .06 * below[..., None])
        if far >= 1: return lid
        o = np.clip(.5 - d / 1.6, 0, 1)[..., None]; shade = 1 - .30 * np.exp(-np.clip(d, 0, None) / (rx * .12))[..., None] * (d > 0)[..., None]; return now * shade * (1 - o) + lid * o      # half closed: the ball below the lid gets its shadow

class Pad(Eye):
    """an eye with a thick clay pad as its upper lid (a fifth number in eyes.json: where the lower edge of the pad is, -1 = top of the ball, 0 = middle; a sixth one if the pad is thin: how high it is, .55 = half the ball): the pupil slides along the edge, the pad itself comes down"""
    def __init__(s, big, e, k, off):
        cx, cy, rx, ry = [v * k for v in e[:4]]; cy -= off; s.rx, s.ry = rx, ry; m = 1.7; s.x0, s.y0 = max(0, int(cx - rx * m)), max(0, int(cy - ry * m)); s.a = a = big[s.y0:int(cy + ry * m) + 1, s.x0:int(cx + rx * m) + 1]; h, w = a.shape[:2]; s.cx, s.cy = cx - s.x0, cy - s.y0; s.f = f = a.astype(np.float32); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s.xx, s.yy = xx, yy; s.u, s.v = (xx - s.cx) / rx, (yy - s.cy) / ry
        lab = cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), max(.8, rx * .02)), cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]; r = np.hypot(s.u, s.v); low = (r < .8) & (s.v > e[4] + .25); white = np.percentile(L[low], 75); dark = ((L < white * .5) & (r < 1.05) & (s.v > e[4] - .3)).astype(np.uint8); dark = next(c & dark for c in (cv2.dilate(cv2.morphologyEx(dark, cv2.MORPH_OPEN, el(max(3, rx * q))), el(rx * .10)) for q in (.36, .26, .16, .05)) if (c & dark).any())      # the line under the pad is thin, the pupil is not
        n, lb, st, ce = cv2.connectedComponentsWithStats(dark); near = lambda i: float(np.hypot((ce[i][0] - s.cx) / rx, (ce[i][1] - s.cy) / ry)); i = max(range(1, n), key=lambda i: min(st[i, 4], .25 * rx * ry * 3.14) * max(.01, 1.15 - near(i)) * min(1, st[i, 4] / (st[i, 2] * st[i, 3]) / .75) ** 3); pu = lb == i; hand = e[6] if len(e) > 6 else {}
        if "pupil" in hand: pu = np.hypot(xx + s.x0 - hand["pupil"][0] * k, yy + s.y0 + off - hand["pupil"][1] * k) < hand["pupil"][2] * k
        c = np.flatnonzero(pu.any(0)); x0, x1 = c.min(), c.max() + 1
        g = cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3); P = []      # the edge of the pad: from top to bottom it gets lighter there
        for x in range(int(s.cx - .86 * rx), int(s.cx + .86 * rx) + 1):
            if x0 - .10 * rx <= x <= x1 + .10 * rx or not 0 <= x < w: continue
            y = np.arange(max(0, int(s.cy + (e[4] - .32) * ry)), min(h, int(s.cy + (e[4] + .32) * ry))); c = g[y, x]; j = int(np.argmax(c)); P.append((x, y[j], c[j]))
        P = np.array(P, float); u = (P[:, 0] - s.cx) / rx; ok = P[:, 2] > .35 * np.percentile(P[:, 2], 80)
        for _ in range(6): q = np.polyfit(u[ok], P[ok, 1], 2, w=P[ok, 2] ** .5); d = np.abs(np.polyval(q, u) - P[:, 1]); ok = (d < max(1.5, 1.6 * np.median(d[ok]) + .5)) & (P[:, 2] > .2 * np.percentile(P[:, 2], 80))
        if "edge" in hand: q = (np.float32(hand["edge"][::-1]) + np.float32([0, 0, cy / ry])) * ry - np.float32([0, 0, s.y0])      # by hand: edge = [middle, slope, bend] in half heights
        s.edge_ = np.polyval(q, s.u); s.d = d = yy - s.edge_      # how far below the edge
        ab = lab[..., 1:]; ok = low & (L > white * .85) & ~cv2.dilate(pu.astype(np.uint8), el(rx * .2)).astype(bool); c0 = np.median(ab[ok], 0); c1 = np.median(ab[(r > 1.2) & (r < 1.5) & (s.v > -.1) & (L > 60)], 0) - c0; to = ((ab - c0) @ c1) / max(1., c1 @ c1)      # 0 = the colour of the ball, 1 = the colour of the skin around it
        big_ = lambda m: (lambda n, lb, st, _: (lb == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8) if n > 1 else m)(*cv2.connectedComponentsWithStats(m)); m = (((r < .97) | ((to < .45) & (r < 1.05) & (L > white * .40))) & (d > 0)) | (pu & (d > -1)); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, el(rx * .25)); m = big_(cv2.morphologyEx(m, cv2.MORPH_OPEN, el(rx * .30))); m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), rx * .05) > .5).astype(np.uint8); m[d < 0] = 0; s.ball = m
        if "pupil" in hand: s.pupil = px, py, pr = hand["pupil"][0] * k - s.x0, hand["pupil"][1] * k - off - s.y0, hand["pupil"][2] * k
        else:
            cs, _ = cv2.findContours((pu & (d > 1)).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)[:, 0].astype(float); c = c[(d[c[:, 1].astype(int), c[:, 0].astype(int)] > 2.5)]; A = np.c_[2 * c, np.ones(len(c))]; z = np.linalg.lstsq(A, (c ** 2).sum(1), rcond=None)[0]; s.pupil = px, py, pr = z[0], z[1], float(np.sqrt(z[2] + z[0] ** 2 + z[1] ** 2)) + .5
        q = np.hypot(xx - px, yy - py) / pr; wide = 1.45; far = (m > 0) & (q > wide + .1) & (d > .12 * ry); X = lambda k_: np.stack([np.ones_like(s.u), s.u, s.v, s.u ** 2, s.v ** 2, s.u * s.v], -1)[k_]; C = np.linalg.lstsq(X(far), f[far], rcond=None)[0]; s.plain = plain = np.maximum((X(np.ones_like(far)) @ C).reshape(h, w, 3), 20.); plain[:] = np.minimum(plain, np.percentile(f[far], 97, 0))
        side = (np.abs(xx - px) > pr * wide) & (np.abs(xx - px) < pr * wide + .45 * rx) & (np.abs(s.u) < .85); s.R = R = {}      # the edge and its shadow, step by step below the pad, from the two sides of the pupil
        lo, hi = -int(.14 * ry) - 2, int(.22 * ry) + 2; prof = np.ones((2, hi - lo + 1, 3), np.float32)
        for j, kk in enumerate(((xx < px), (xx > px))):
            for i, z in enumerate(range(lo, hi + 1)):
                o = side & kk & (np.abs(d - z) < .6)
                prof[j, i] = np.median(f[o] / plain[o], 0) if o.sum() > 2 else np.nan
        if np.isnan(prof[0]).all(): prof[0] = prof[1]
        if np.isnan(prof[1]).all(): prof[1] = prof[0]
        for j in (0, 1):
            for c_ in range(3): v = prof[j, :, c_]; g_ = np.isnan(v); v[g_] = np.interp(np.flatnonzero(g_), np.flatnonzero(~g_), v[~g_])
        t = np.clip((xx - (px - pr * wide)) / (2 * pr * wide), 0, 1); i_ = np.clip(d - lo, 0, hi - lo); i0 = np.floor(i_).astype(int); i1 = np.minimum(i0 + 1, hi - lo); fr = (i_ - i0)[..., None]; both = [prof[j][i0] * (1 - fr) + prof[j][i1] * fr for j in (0, 1)]; s.shade = both[0] * (1 - t[..., None]) + both[1] * t[..., None]; s.shade = np.where((d > hi)[..., None], 1, s.shade)
        k_ = np.clip((wide + .12 - np.where(d > 0, q, np.maximum(np.abs(xx - px) / pr, .2))) / .3, 0, 1) * (d > lo + 1) * (d < 2.6 * pr + hi); left = (cv2.cvtColor(np.clip(plain * s.shade, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) - L > 14) & (q > 1.1) & (q < 2.1) & (d > -1) & (r < .92); left = cv2.dilate(cv2.morphologyEx(left.astype(np.uint8), cv2.MORPH_OPEN, el(2)), el(max(3, rx * .07)))      # the shadow around the old pupil
        k_ = cv2.GaussianBlur(np.maximum(k_, left).astype(np.float32), (0, 0), .8)[..., None]; base = plain * s.shade; c = ((m > 0) & (k_[..., 0] < .02) & (d > 1)).astype(np.float32); z = np.zeros_like(f)
        for g_ in (.50, .28, .14):      # what the ball around the pupil has more or less of
            g_ = max(1.5, rx * g_); n_ = cv2.GaussianBlur(c, (0, 0), g_)[..., None]; w_ = np.clip(n_ / .12, 0, 1); z = z * (1 - w_) + w_ * cv2.GaussianBlur((f - base) * c[..., None], (0, 0), g_) / np.maximum(n_, 1e-3)
        s.clean = f * (1 - k_) + np.where((d > 0)[..., None], base + z * np.clip(d / 4, 0, 1)[..., None], base) * k_
        n_ = 24; pq = np.array([np.median(f[(np.abs(q - z) < .06) & (d > .10 * ry)], 0) if ((np.abs(q - z) < .06) & (d > .10 * ry)).sum() > 2 else [np.nan] * 3 for z in np.linspace(0, 1.4, n_)])
        for c_ in range(3): v = pq[:, c_]; g_ = np.isnan(v); v[g_] = np.interp(np.flatnonzero(g_), np.flatnonzero(~g_), v[~g_])
        z = np.linspace(0, 1.4, n_); c = np.median(f[(q < .92) & (d > .06 * ry)], 0); dot = pq[z < .22].mean() < .72 * pq[(z > .45) & (z < .85)].mean(); pq = pq if dot else np.where((z < 1.)[:, None], c, np.maximum(pq, c)); s.prof = pq; band = (d <= 0) & (d > -.10 * ry); s.m = cv2.dilate((m | (band & (np.abs(s.u) < 1.0) & (r < 1.1))).astype(np.uint8), el(3)); s.rest = np.zeros_like(m); s.top = -(e[5] if len(e) > 5 else .55) * ry; o = (d < .30 * s.top) & (d > .92 * s.top) & (np.abs(s.u) < .6); s.skin = np.median(f[o], 0); g_ = lab - np.median(lab[o], 0)
        o = (np.hypot(g_[..., 1], g_[..., 2]) < 13) & (np.abs(g_[..., 0]) < 60) & (d <= 1) & (d > s.top - 2) & (r < 1.12); o = big_(cv2.morphologyEx(cv2.morphologyEx(o.astype(np.uint8), cv2.MORPH_CLOSE, el(rx * .2)), cv2.MORPH_OPEN, el(min(rx * .2, -.5 * s.top)))); s.both = cv2.morphologyEx((s.m | o | ((to < .45) & (L > white * .6) & (r < 1.05) & (d <= 0) & (d > -.30 * ry))).astype(np.uint8), cv2.MORPH_CLOSE, el(rx * .12))
    def look(s, tx, ty):
        px, py, pr = s.pupil; gx, gy = max(0, s.rx * .95 - pr), max(0, s.ry * .95 - pr); X = px if tx is None else s.cx + tx * gx; e = lambda x: float(np.interp(x, s.xx[0], s.edge_[0])); Y = py + e(X) - e(px) if ty is None else s.cy + ty * gy; n = np.hypot((X - s.cx) / max(gx, 1), (Y - s.cy) / max(gy, 1))
        if n > 1: X, Y = s.cx + (X - s.cx) / n, s.cy + (Y - s.cy) / n
        q = np.hypot((s.xx - X) / (1 - .13 * abs(X - s.cx) / s.rx), (s.yy - Y) / (1 - .13 * abs(Y - s.cy) / s.ry)) / pr; z = np.linspace(0, 1.4, len(s.prof)); disc = np.stack([np.interp(q, z, s.prof[:, c]) for c in range(3)], -1); a = np.clip((1.25 - q) / .25, 0, 1) * np.clip(s.d / 1.5 + .3, 0, 1) * cv2.GaussianBlur(cv2.erode(s.ball, el(3)).astype(np.float32), (0, 0), 1); near = np.clip(1 - s.d / max(2., .10 * s.ry), 0, 1); disc = disc * (1 - .35 * near[..., None]); s.now = s.clean * (1 - a[..., None]) + np.minimum(disc, s.clean) * a[..., None]; return s.now.astype(np.float32)
    def lids(s, now, far, tone):
        """the pad comes down: its own clay is drawn longer, its edge and shadow go along"""
        hh = np.zeros(s.a.shape[1], np.float32); ys = np.where(s.ball > 0, s.yy, -1).max(0); e = s.edge_[0]; has = ys > 0; hh[has] = np.maximum(0, ys - e)[has]; c = max(1, int(np.flatnonzero(has).mean())) if has.any() else 0; full = np.max(hh); hh = cv2.GaussianBlur(hh[None], (0, 0), max(1, s.rx * .05))[0]; bend = np.sqrt(np.clip(1 - np.clip(s.u[0], -1, 1) ** 2, 0, 1)); move = min(far, 1) * .74 * np.minimum(full * (.35 + .65 * bend), hh * 1.02 + .02 * full); top = e + s.top; e2 = e + move; w_ = np.minimum(.16 * s.ry, .5 * (e - top)); src = np.where(s.yy < e2 - w_, top + (s.yy - top) * (e - w_ - top) / np.maximum(1, e2 - w_ - top), s.yy - move); src = np.where(s.yy < top, s.yy, src).astype(np.float32)      # the clay is drawn longer, its edge keeps its thickness
        xs = np.clip(s.xx, s.cx - .80 * s.rx, s.cx + .80 * s.rx); ye = np.interp(xs.ravel(), s.xx[0], e).reshape(xs.shape); src = np.where(s.yy < top, s.yy, ye + src - e - 1.); lid = cv2.remap(s.clean.astype(np.float32), xs.astype(np.float32), src.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); d2 = s.yy - e2; inside = cv2.GaussianBlur(s.both.astype(np.float32), (0, 0), 1.0)[..., None]; s.m = s.both
        if far >= 1:      # below the closed lid: the lower pad
            v = np.clip(d2 / np.maximum(1, ys - e2), 0, 1)[..., None]; low = np.broadcast_to(s.skin, lid.shape) * (1.0 - .16 * v) * (1 - .35 * np.exp(-np.clip(d2 - 1, 0, None) / max(1.5, .05 * s.ry)))[..., None]; o = np.clip(d2 + .5, 0, 1)[..., None]; lid = lid * (1 - o) + low * o; return s.f * (1 - inside) + lid * inside
        o = np.clip(.8 - d2, 0, 1)[..., None]; sh = (1 - .22 * np.exp(-np.clip(d2 - 1, 0, None) / max(1.5, .10 * s.ry)))[..., None]; z = lid * o + now * sh * (1 - o); return s.f * (1 - inside) + z * inside

def turn(im, A, B, tilt=0., dx=0., dy=0.):
    """the head around the eyes A and B leans and moves a little, as one piece; the soft background gives way (tilt in degrees, dx and dy in parts of the distance between the eyes)"""
    (ax, ay), (bx, by) = A, B; D = float(np.hypot(bx - ax, by - ay)); cx, cy = (ax + bx) / 2, (ay + by) / 2; X0, X1, Y0, Y1 = [int(v) for v in (max(0, cx - 3.4 * D), min(im.shape[1], cx + 3.4 * D), max(0, cy - 3.9 * D), min(im.shape[0], cy + 3.4 * D))]; yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    r = np.sqrt(((xx - cx) / (1.75 * D)) ** 2 + (np.where(yy < cy, (yy - cy) / (2.15 * D), (yy - cy) / (1.75 * D))) ** 2); w = np.clip((1.85 - r) / .85, 0, 1); w = w * w * (3 - 2 * w); py = cy + 1.6 * D; t_ = np.deg2rad(tilt) * w      # it leans around the neck
    c, s = np.cos(-t_), np.sin(-t_); ux, uy = xx - cx - dx * D * w, yy - py - dy * D * w; return X0, Y0, cv2.remap(im, (cx + c * ux - s * uy).astype(np.float32), (py + s * ux + c * uy).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def make(big, name, k, off, look=None, lid=0, who=None, tilt=0, dx=0, dy=0):
    """the enlarged picture with other eyes (and the head leaning a little); k = how much larger it is than the first picture, off = rows cut away at the top"""
    out = big.copy(); K = known()[name]; W = [i for i in range(len(K)) if who is None or i in who]; E = [(Pad if len(K[i]) > 4 and not isinstance(K[i][4], dict) else Eye)(big, K[i], k, off) for i in W] if look or lid else []; t = [e.skin for e in E if e.skin is not None]; tone = np.mean(t, 0) if t else np.float32([120, 160, 220])
    for e in E:
        n = e.look(*look) if look else e.f; n = e.lids(n, lid, tone) if lid else n; w = cv2.GaussianBlur(cv2.dilate(e.m | (e.rest if look or lid >= 1 else 0), el(3)).astype(np.float32), (0, 0), 1.1)[..., None]; h, b = e.m.shape; p = out[e.y0:e.y0 + h, e.x0:e.x0 + b]; out[e.y0:e.y0 + h, e.x0:e.x0 + b] = np.rint(np.clip(p * (1 - w) + n * w, 0, 255)).astype(np.uint8)
    if tilt or dx or dy:
        for i, j in zip(W[::2], W[1::2]): x, y, c = turn(out, *[(K[q][0] * k, K[q][1] * k - off) for q in (i, j)], tilt, dx, dy); out[y:y + c.shape[0], x:x + c.shape[1]] = c
    return out

def find(im):
    lab = cv2.cvtColor(cv2.GaussianBlur(im, (0, 0), 1), cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]; n, lb, st, ce = cv2.connectedComponentsWithStats((L < 92).astype(np.uint8)); P = []; O = []; H, W = L.shape; yy, xx = np.mgrid[0:H, 0:W]
    for i in range(1, n):      # pupils: small, dark, round, on something light
        x, y, w, h, a = st[i]
        if not 14 < a < 9000 or max(w, h) > 1.9 * min(w, h) or a < .55 * w * h: continue
        px, py, pr = ce[i][0], ce[i][1], (a / np.pi) ** .5; z = int(pr * 3) + 3; ys, xs = slice(max(0, int(py) - z), int(py) + z), slice(max(0, int(px) - z), int(px) + z); d = np.hypot(xx[ys, xs] - px, yy[ys, xs] - py); ring = (d > 1.35 * pr + 1) & (d < 1.8 * pr + 1.5); c = lab[ys, xs][ring]; m = np.median(c, 0)
        if m[0] > 135 and abs(m[1] - 128) < 17 and -8 < m[2] - 128 < 58 and (np.abs(c[:, 0] - m[0]) < 40).mean() > .66: P.append((px, py, pr, m))
    for px, py, pr, m in P:
        z = int(pr * 6.5) + 4; ys, xs = slice(max(0, int(py) - z), int(py) + z), slice(max(0, int(px) - z), int(px) + z); d = np.hypot(xx[ys, xs] - px, yy[ys, xs] - py); mine = np.ones(d.shape, bool); q = lab[ys, xs] - m; far = np.sqrt((.55 * q[..., 0]) ** 2 + (1.7 * q[..., 1]) ** 2 + (1.2 * q[..., 2]) ** 2)
        for o in P: mine &= d <= np.hypot(xx[ys, xs] - o[0], yy[ys, xs] - o[1]) + 1e-6
        for wide in (30, 25, 21, 17, 13, 10):      # the ball = everything around the pupil that has nearly the colour next to the pupil
            c = (((far < wide) | (d < 1.45 * pr + 1)) & mine).astype(np.uint8); c = cv2.morphologyEx(c, cv2.MORPH_OPEN, el(max(3, pr * .9))); _, l2 = cv2.connectedComponents(c); q = l2[min(l2.shape[0] - 1, int(py) - ys.start), min(l2.shape[1] - 1, int(px) - xs.start)]
            if not q: continue
            cs, _ = cv2.findContours((l2 == q).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); k = max(cs, key=cv2.contourArea); (cx, cy), r = cv2.minEnclosingCircle(k)
            if r < 5.4 * pr + 4 and cv2.contourArea(k) / (np.pi * r * r) > .60: O.append([round(float(cx + xs.start)), round(float(cy + ys.start)), round(float(r)), round(float(r))]); break
    return sorted(O, key=lambda e: (round(e[1] / 90), e[0]))
if __name__ == "__main__":
    what, out, *a = sys.argv[1:]
    if what == "find":
        K = known(); R = []
        for n in a:
            im = cv2.imread(f"{IN}/pic_{n}.jpg"); K.setdefault(n, find(im)); v = im.copy()
            for i, (x, y, rx, ry) in enumerate(K[n]): cv2.ellipse(v, (x, y), (rx, ry), 0, 0, 360, (255, 0, 255), 2); cv2.putText(v, str(i), (x - 9, y - ry - 6), 0, .8, (255, 0, 255), 2)
            cv2.putText(v, n, (8, 40), 0, 1.2, (255, 0, 255), 3); R.append(cv2.resize(v, (528, 960), interpolation=cv2.INTER_AREA)); print(n, K[n])
        json.dump(K, open(FILE, "w"), separators=(",", ":")); cv2.imwrite(out, np.hstack(R), [1, 92])
    else:
        n, spec = a[0], json.loads(a[1]); k = 1080 / 704; b = cv2.resize(cv2.imread(f"{IN}/pic_{n}.jpg"), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); s = make(b, n, k, 0, **spec); cv2.imwrite(out, np.hstack([b, s]), [1, 94])
