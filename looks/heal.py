"""Small things painted out of a finished drawing by code, when the picture model does not do it (looks/mend.json asked twice).
heal(): the place is filled smoothly from its edge, with the grain of the clay around it. zones(): for a place crossed by upright lines (a car door, a pillar): strip by strip. shape(): the mask of outlines [(x, y), ...].
Used by looks/tricks.py. By hand: im = cv2.imread(...); cv2.imwrite(..., heal(im, shape(im, [(x, y), ...]), (x, y of clean clay))). On a plain wall give fill() only pixels of that wall as known, or the neighbour's colour runs in."""
import sys, os
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); IN = HERE + "/in"

def fill(im, m, known=None):
    """smooth surface over the mask (Laplace), solved from coarse to fine"""
    h, w = m.shape; ys, xs = np.nonzero(m); y0, y1, x0, x1 = max(0, ys.min() - 24), min(h, ys.max() + 25), max(0, xs.min() - 24), min(w, xs.max() + 25)
    a = im[y0:y1, x0:x1].astype(np.float32); k = (m > 0 if known is None else ~known)[y0:y1, x0:x1]; x = a.copy(); x[k] = np.median(a[~k], 0)
    for s in (16, 8, 4, 2, 1):
        g = (max(2, a.shape[1] // s), max(2, a.shape[0] // s)); inv = (~k).astype(np.float32); W = cv2.resize(inv, g, interpolation=cv2.INTER_AREA); A = cv2.resize(a * inv[..., None], g, interpolation=cv2.INTER_AREA) / np.maximum(W, 1e-3)[..., None]; X = cv2.resize(x, g, interpolation=cv2.INTER_AREA); free = W < .5; X[~free] = A[~free]
        for _ in range(400): X[free] = cv2.blur(X, (3, 3), borderType=cv2.BORDER_REPLICATE)[free]
        x = cv2.resize(X, a.shape[1::-1], interpolation=cv2.INTER_CUBIC); x[~k] = a[~k]
    return x, (y0, y1, x0, x1)

def texture(im, grain, H, W, t=44):
    """the fine grain of the clay around (x, y), as a carpet of H x W"""
    gx, gy = grain; p = im[gy - t // 2:gy + t // 2, gx - t // 2:gx + t // 2].astype(np.float32); p = np.clip(p - cv2.GaussianBlur(p, (0, 0), 4), -7, 7); p = np.concatenate([np.concatenate([p, p[:, ::-1]], 1), np.concatenate([p[::-1], p[::-1, ::-1]], 1)], 0); return np.tile(p, (H // p.shape[0] + 1, W // p.shape[1] + 1, 1))[:H, :W]

def heal(im, m, grain=None, skip=None, edge=1.4):
    """m: 0/255. grain: (x, y) middle of a quiet place of the same clay; its fine texture is laid over the filled place. skip: a mask of things next to the place whose colour must not run into it; there the edge stays sharp"""
    big = cv2.dilate(m, np.ones((3, 3), np.uint8)) if skip is None else m; x, (y0, y1, x0, x1) = fill(im, big, None if skip is None else (big == 0) & (skip == 0))
    if grain: x = x + texture(im, grain, y1 - y0, x1 - x0)
    s = cv2.GaussianBlur((cv2.dilate(m, np.ones((5, 5), np.uint8)) if skip is None else cv2.bitwise_and(cv2.dilate(m, np.ones((5, 5), np.uint8)), 255 - skip) | m).astype(np.float32) / 255, (0, 0), edge if skip is None else .8)[y0:y1, x0:x1, None]; out = im.copy(); out[y0:y1, x0:x1] = np.clip(im[y0:y1, x0:x1] * (1 - s) + x * s, 0, 255); return out

def zones(im, m, lines, grain=(), skip=None):
    """a place crossed by upright lines (a car door, a pillar): each line is [(x, y), ...] from top to bottom; between two lines only the clay of the same strip is used, so the lines stay sharp. grain: one (x, y) or None for each strip; skip: a mask of places whose colour is not taken"""
    h, w = m.shape; Y = np.arange(h); cut = [np.full(h, -99.)] + [np.interp(Y, [q[1] for q in l], [q[0] for q in l]) for l in lines] + [np.full(h, w + 99.)]; X = np.arange(w)[None]; new = np.zeros((h, w, 3), np.float32); W = np.zeros((h, w, 1), np.float32)
    for n, (l, r) in enumerate(zip(cut, cut[1:])):
        z = (X >= l[:, None]) & (X < r[:, None]); me = (z & (m > 0)).astype(np.uint8)
        if not me.any(): continue
        x, (y0, y1, x0, x1) = fill(im, me, (X >= l[:, None] + 3) & (X < r[:, None] - 3) & (m == 0) & (True if skip is None else skip == 0))
        if n < len(grain) and grain[n]: x = x + texture(im, grain[n], y1 - y0, x1 - x0)
        k = cv2.GaussianBlur(z.astype(np.float32), (0, 0), .7)[..., None]; new[y0:y1, x0:x1] += x * k[y0:y1, x0:x1]; W[y0:y1, x0:x1] += k[y0:y1, x0:x1]
    new = np.where(W > .02, new / np.maximum(W, 1e-3), im); s = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 1.2)[..., None]; return np.clip(im * (1 - s) + new * s, 0, 255).astype(np.uint8)

def line(im, pts, colour, width=2, a=.6, soft=1.4, fade=True):
    """a soft groove (between two fingers, along a door) through the points; it gets weaker towards the end if fade"""
    l = np.zeros(im.shape[:2], np.float32); n = 200; t = np.linspace(0, len(pts) - 1, n); xs, ys = np.interp(t, range(len(pts)), [p[0] for p in pts]), np.interp(t, range(len(pts)), [p[1] for p in pts])
    for i in range(n): cv2.circle(l, (round(xs[i]), round(ys[i])), width, float(1 - i / n if fade else 1), -1)
    l = cv2.GaussianBlur(l, (0, 0), soft)[..., None] * a; return np.clip(im * (1 - l) + np.float32(colour) * l, 0, 255).astype(np.uint8)

def plaster(im, m, light=.74, warm=.22, smooth=True, thread=None):
    """real skin becomes white plaster like the other statues: its colour goes, its shade stays, pores are smoothed. m: the place, 0/255; thread: a mask of where the red thread runs, which keeps its colour"""
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); red = (((hsv[..., 0] < 5) | (hsv[..., 0] > 172)) & (hsv[..., 1] > 165) & (hsv[..., 2] > 60)).astype(np.uint8) * (0 if thread is None else (thread > 0).astype(np.uint8)); red = cv2.GaussianBlur(cv2.dilate(red, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.)
    skin = np.clip((lab[..., 1] - 131) / 5, 0, 1) * np.clip((lab[..., 2] - 131) / 5, 0, 1) * (1 - np.clip(red * 1.5, 0, 1)); skin = cv2.GaussianBlur(cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), (0, 0), 1.5) * (1 - np.clip(red * 1.5, 0, 1)); k = (skin * cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3))[..., None]
    L = lab[..., 0]; L = (.35 * L + .65 * cv2.bilateralFilter(L, 9, 14, 5)) if smooth else L; n = np.stack([255 * (L / 255) ** light, 128 + (lab[..., 1] - 128) * warm * .8, 128 + (lab[..., 2] - 128) * warm], -1); n = cv2.cvtColor(np.clip(n, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32); return np.clip(im * (1 - k) + n * k, 0, 255).astype(np.uint8)

def shape(im, *polys):
    m = np.zeros(im.shape[:2], np.uint8); [cv2.fillPoly(m, [np.int32(p)], 255) for p in polys]; return m
