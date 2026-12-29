"""Gives blank clay eyes their pupils: the picture model draws eyes that should be shut as white balls. python looks/pupils.py <new picture> <picture> <x,y,half width,half height,look x,look y> ...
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
if __name__ == "__main__":
    im = cv2.imread(f"{IN}/pic_{sys.argv[2]}.jpg")
    for s in sys.argv[3:]: give(im, *map(float, s.split(",")))
    cv2.imwrite(f"{IN}/pic_{sys.argv[1]}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 96])
