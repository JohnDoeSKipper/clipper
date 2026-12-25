"""Slow motion without jerks: makes any moment between two frames of a clip, from the movement measured between them.
Smooth(frames).at(x) gives the picture at frame position x (4.3 = a third of the way from frame 4 to 5)."""
import cv2, numpy as np
class Smooth:
    def __init__(s, frames):
        s.f = frames; h, w = frames[0].shape[:2]; s.grid = np.dstack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))); s.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.g = {}; s.fl = {}
    def small(s, i):
        if i not in s.g: s.g[i] = cv2.resize(cv2.cvtColor(s.f[i], cv2.COLOR_BGR2GRAY), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        return s.g[i]
    def flow(s, i):
        if i not in s.fl:
            a, b = s.small(i), s.small(i + 1); h, w = s.f[0].shape[:2]; up = lambda q: cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_LINEAR) * 2
            s.fl = {i: (up(s.dis.calc(a, b, None)), up(s.dis.calc(b, a, None)))}
        return s.fl[i]
    def at(s, x):
        x = min(max(x, 0), len(s.f) - 1); i = min(int(x), len(s.f) - 2); t = x - i
        if t < .02 or len(s.f) < 2: return s.f[int(round(x))] if t < .02 else s.f[0]
        if t > .98: return s.f[i + 1]
        f, b = s.flow(i); t0 = -(1 - t) * t * f + t * t * b; t1 = (1 - t) ** 2 * f - t * (1 - t) * b
        p = cv2.remap(s.f[i], (s.grid + t0).astype(np.float32), None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); q = cv2.remap(s.f[i + 1], (s.grid + t1).astype(np.float32), None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return cv2.addWeighted(p, 1 - t, q, t, 0)
