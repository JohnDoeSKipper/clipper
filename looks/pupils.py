"""Gives blank clay eyes their pupils: the picture model draws eyes that should be shut as white balls. python looks/pupils.py <new picture> <picture> <x,y,half width,half height,look x,look y> ...
python looks/pupils.py <new picture> <picture> skin:<x,y,half width,half height> ...      closed eyes whose lower half came out grey get the colour of the lid above
Pixels of the first picture (704 x 1280); look: -1 = left or up, 0 = middle, 1 = right or down. Then both eyes go into looks/eyes.json as usual."""
import os, sys
import cv2, numpy as np
IN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "in")
def give(im, x, y, rx, ry, lx, ly, size=.29):
    k = 4; r = rx * size; cx, cy = x + lx * (rx * .97 - r), y + ly * (ry * .97 - r); z = int(r * 2.2) + 2; x0, y0 = int(cx) - z, int(cy) - z; a = im[y0:y0 + 2 * z, x0:x0 + 2 * z].astype(np.float32); big = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); h = big.shape[0]
    yy, xx = np.mgrid[0:h, 0:h].astype(np.float32); u, v = ((xx + .5) / k + x0 - cx) / r, ((yy + .5) / k + y0 - cy) / r; q = np.hypot(u / (1 - .13 * abs(lx)), v / (1 - .13 * abs(ly))); light = big.mean() / 225
    shade = 1 - .24 * np.clip(1.26 - np.hypot(u - .10, v - .14), 0, .26) / .26; big = big * np.clip(shade, 0, 1)[..., None]      # the small shadow that a flat piece of black clay throws on the ball
    disc = np.float32([46, 42, 42]) * light * (1 - .22 * (u + v))[..., None] + np.random.default_rng(5).normal(0, 2, big.shape[:2])[..., None]; e = np.clip((1 - q) * r * 1.1 + .5, 0, 1)[..., None]; big = big * (1 - e) + np.clip(disc, 12, 110) * e
    im[y0:y0 + 2 * z, x0:x0 + 2 * z] = np.rint(np.clip(cv2.resize(big, (2 * z, 2 * z), interpolation=cv2.INTER_AREA), 0, 255)).astype(np.uint8)
def skin(im, cx, cy, rx, ry):
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((xx - cx) / rx, (yy - cy) / ry); g = ((lab[..., 1] - 128 < 10) & (r < 1.10) & (yy > cy - ry * .1)).astype(np.uint8); g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, l, st, _ = cv2.connectedComponentsWithStats(g); m = cv2.dilate((l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))); m[(r > 1.12)] = 0; s = np.median(lab[(r < .9) & (yy < cy - ry * .3) & (yy > cy - ry * .75)], 0)
    L = lab[..., 0]; soft = cv2.GaussianBlur(L * m, (0, 0), ry * .26) / np.maximum(cv2.GaussianBlur(m.astype(np.float32), (0, 0), ry * .26), 1e-3); v = np.clip((yy - (cy - ry * .07)) / ry, 0, 1); k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .9)[..., None]
    new = np.stack([np.clip(s[0] * (.97 - .16 * v ** 2 - .05 * np.abs(xx - cx) / rx) + (L - soft) * .45, 0, 250), s[1] + 3 + 4 * v, s[2] + 3 + 4 * v], 2); im[:] = cv2.cvtColor(np.clip(lab * (1 - k) + new * k, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
if __name__ == "__main__":
    im = cv2.imread(f"{IN}/pic_{sys.argv[2]}.jpg")
    for s in sys.argv[3:]: skin(im, *map(float, s[5:].split(","))) if s.startswith("skin:") else give(im, *map(float, s.split(",")))
    cv2.imwrite(f"{IN}/pic_{sys.argv[1]}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 96])
