"""Stop-motion from single photographs, the way an animator works: a puppet in a few poses, each held for some twelfths of a second.
The poses are drawn by the picture model from the first picture. Here each one is laid exactly over the first picture, and only what really moved is taken from it, so that nothing else trembles.
python looks/poses.py <out.mp4> <first picture> <pose>:<twelfths> ...       pose = a picture, or - for the first picture; a/b = halfway between a and b"""
import subprocess, sys
import cv2, numpy as np

def load(p, size=None):
    x = cv2.imread(p); assert x is not None, p
    return x if size is None or x.shape[1::-1] == size else cv2.resize(x, size, interpolation=cv2.INTER_AREA)

def settle(base, new, thr=13., least=.0004):
    """the new pose on top of the first picture: aligned, same colours, and only the part that moved. Gives the picture and the mask"""
    h, w = base.shape[:2]; k = 480 / w; g = lambda x: cv2.GaussianBlur(cv2.cvtColor(cv2.resize(x, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), (0, 0), 1.2).astype(np.float32)
    M = np.eye(2, 3, dtype=np.float32)
    try: _, M = cv2.findTransformECC(g(base), g(new), M, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-6), None, 5)
    except cv2.error: pass
    M = M.copy(); M[:, 2] /= k; new = cv2.warpAffine(new, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    lab = lambda x: cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2LAB).astype(np.float32), (0, 0), 2.2); a, b = lab(base), lab(new); d = np.abs(a - b).max(2); calm = d < np.percentile(d, 60); off = np.array([np.median((base[..., c].astype(np.float32) - new[..., c])[calm]) for c in range(3)]); new = np.clip(new + off, 0, 255).astype(np.uint8); d = np.abs(a - lab(new)).max(2)
    m = (d > thr).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))); n, L, st, _ = cv2.connectedComponentsWithStats(m); keep = np.zeros(n, bool); keep[1:] = st[1:, 4] > least * h * w; m = keep[L].astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(m, cs, -1, 1, -1); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    return np.clip(base * (1 - m) + new * m, 0, 255).astype(np.uint8), m[..., 0]

def between(a, b, t=.5):
    """a pose between two poses: both are bent towards each other along the movement"""
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY); ab, ba = f.calc(ga, gb, None), f.calc(gb, ga, None); h, w = ga.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    A = cv2.remap(a, x - ab[..., 0] * t, y - ab[..., 1] * t, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); B = cv2.remap(b, x - ba[..., 0] * (1 - t), y - ba[..., 1] * (1 - t), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); d = cv2.GaussianBlur(np.abs(A.astype(np.float32) - B).max(2), (0, 0), 3)[..., None]; k = np.clip(d / 24, 0, 1); near = A if t < .5 else B
    return np.clip((A * (1 - t) + B * t) * (1 - k) + near * k, 0, 255).astype(np.uint8)

def film(out, first, plan, fps=12, size=(1080, 1920)):
    base = load(first); s = base.shape[1::-1]; P = {"-": base}
    def get(n):
        if n not in P: a, _, b = n.partition("/"); P[n] = between(get(a), get(b)) if b else settle(base, load(n, s))[0]
        return P[n]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{s[0]}x{s[1]}", "-r", str(fps), "-i", "-", "-vf", f"scale={size[0]}:{size[1]}:flags=lanczos,fps=24", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for x in plan: n, _, k = x.rpartition(":"); [p.stdin.write(get(n).tobytes()) for _ in range(int(k))]
    p.stdin.close(); p.wait()

if __name__ == "__main__": film(sys.argv[1], sys.argv[2], sys.argv[3:])
