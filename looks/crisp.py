"""Gives a moving picture the fine surface of the drawing it was made from. The film model works on a small picture, so fingerprints, hair and cloth get lost; here the finest layer of the drawing travels along with the movement and is laid over the clip again. Where something new comes into view, or moves too wildly to follow, the clip stays as it is.
from crisp import Crisp; c = Crisp(drawing, frames); c.at(k) -> frame k, or: python looks/crisp.py <clip.mp4> <drawing.png> <out.mp4>"""
import sys, cv2, numpy as np
class Crisp:
    def __init__(s, still, frames, sigma=3.2, amount=1.0):
        h, w = frames[0].shape[:2]; k = max(w / still.shape[1], h / still.shape[0]); a = cv2.resize(still, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); y, x = (a.shape[0] - h) // 2, (a.shape[1] - w) // 2; s.a = a[y:y + h, x:x + w]; s.f = frames; s.sg = sigma; s.lut = s.curves(s.a, frames); s.amount = amount
        s.grid = np.dstack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))); s.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.dis.setUseSpatialPropagation(True); s.g0 = s.gray(s.a); s.hf = s.a.astype(np.float32) - cv2.GaussianBlur(s.a, (0, 0), sigma).astype(np.float32); s.low = cv2.GaussianBlur(s.a, (0, 0), 5); s.prev = None; s.n = -1
    def tones(s, a, f):
        """the film model shifts light and colours, more and more towards the end of a clip: a curve for every colour that brings a frame back to the drawing"""
        L = []; A, F = [cv2.GaussianBlur(cv2.resize(x, (216, round(216 * x.shape[0] / x.shape[1])), interpolation=cv2.INTER_AREA), (0, 0), 1.5) for x in (a, f)]; q = np.r_[.5, 2, 5, np.arange(10, 95, 5), 95, 98, 99.5]
        for c in range(3):
            x, y = np.percentile(F[..., c], q), np.percentile(A[..., c], q); x = np.r_[0, np.maximum.accumulate(x) + np.arange(len(q)) * 1e-3, 256]; y = np.r_[0, y, 255]; v = np.interp(np.arange(256), x, y); v = np.convolve(np.pad(v, 12, mode="edge"), np.hanning(25) / np.hanning(25).sum(), "same")[12:-12]; L.append(np.arange(256) + np.clip(v - np.arange(256), -40, 40))
        return np.stack(L, 1)
    def curves(s, a, F):
        """one curve for every frame; they change slowly, so that a flickering candle still flickers"""
        n = len(F); K = sorted(set([*range(0, n, 4), n - 1])); T = np.stack([s.tones(a, F[k]) for k in K]); t = np.array(K) / max(1, n - 1); B = np.stack([np.ones_like(t), t, t * t], 1)[:, :min(3, len(K))]; C = np.linalg.lstsq(B, T.reshape(len(K), -1), rcond=None)[0]; t = np.arange(n) / max(1, n - 1); R = (np.stack([np.ones_like(t), t, t * t], 1)[:, :B.shape[1]] @ C).reshape(n, 256, 3)
        return np.clip(R, 0, 255).astype(np.uint8)
    def gray(s, im): return cv2.cvtColor(cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    def at(s, k):
        """the frames one after the other: every movement is measured from the one before on"""
        f = cv2.LUT(s.f[k], s.lut[k][None]); h, w = f.shape[:2]; fl = s.dis.calc(s.gray(f), s.g0, s.prev.copy() if s.prev is not None else None); s.prev = fl; F = cv2.resize(cv2.GaussianBlur(fl, (0, 0), 1.5), (w, h), interpolation=cv2.INTER_LINEAR) * 2; M = s.grid + F
        hf = cv2.remap(s.hf, M, None, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); lo = cv2.remap(s.low, M, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); b = cv2.GaussianBlur(f, (0, 0), 5); d = np.abs(lo.astype(np.float32) - b.astype(np.float32)).max(2); d = cv2.GaussianBlur(cv2.resize(d, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), 3)
        gx = cv2.resize(fl, (w // 4, h // 4), interpolation=cv2.INTER_AREA); st = sum(np.abs(np.gradient(gx[..., i], axis=j)) for i in (0, 1) for j in (0, 1)); st = cv2.GaussianBlur(st.astype(np.float32), (0, 0), 2)      # where the movement is torn, the surface is not laid over
        c = np.exp(-(d / 22) ** 2) * np.exp(-(st / .55) ** 2); c = cv2.resize(c.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)[..., None] * s.amount; g = cv2.GaussianBlur(f, (0, 0), s.sg).astype(np.float32); own = f.astype(np.float32) - g
        return np.clip(g + own * (1 - c) + hf * c, 0, 255).astype(np.uint8), float(c.mean())
if __name__ == "__main__":
    import subprocess; clip, pic, out = sys.argv[1:4]; v = cv2.VideoCapture(clip); F = []
    while True:
        ok, f = v.read()
        if not ok: break
        F.append(f)
    c = Crisp(cv2.imread(pic), F); h, w = F[0].shape[:2]; p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE); q = []
    for k in range(len(F)): g, m = c.at(k); q.append(round(m, 2)); p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait(); print(out, "surface kept:", q)
