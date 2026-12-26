"""Looks at every picture of a filmed story, the way nobody can by eye: does something tremble, does something jump, what moves so fast that it needs camera blur?
python clay/check.py cuts <story>                                          the times at which a clay story cuts, in seconds
python clay/check.py film <folder with f_00000.jpg ...> <story or cuts>    a line for every shot, then what to fix
python clay/check.py sheet <folder> <story or cuts> <out.jpg> [pictures per shot] [only shots]"""
import glob, json, math, os, re, sys
from multiprocessing import Pool
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; WIDE = 270        # pictures are compared at this width
TREMBLE, JUMP, FAST = .95, 2.2, 13                                            # what is too much: back and forth, sudden, pixels a picture (at 1080 wide)
cv2.setNumThreads(1)

def first(c): return math.ceil(c * FPS - .016)      # a shot begins with the first picture at or after its cut
def cuts(story):
    """from the story's shots and the times of the spoken words, without Blender"""
    if "," in story: return [float(x) for x in story.split(",")]
    src = open(f"{HERE}/film3d.py").read(); a = src.index("class Clock"); space = dict(json=json, os=os, HERE=HERE); exec(src[a:src.index("\nSHAPES", a)], space)
    text = open(f"{HERE}/{story}.py").read(); at = re.findall(r'^ dict\(at="([^"]+)"', text, re.M); clock = space["Clock"](os.path.join(HERE, "..", re.search(r'^TIMES = "([^"]+)"', text, re.M)[1])); return [max(0, clock(x) - (.10 if i else 9)) for i, x in enumerate(at)] + [clock.total]

def shot(q):
    """one shot: (how much changes, the most, back and forth, the fastest 5% of the picture, sudden changes)"""
    i, files, first = q; I = []
    for f in files: im = cv2.imread(f, 0); I.append(cv2.resize(im, (WIDE, round(WIDE * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA))
    if len(I) < 6: return i, 0, 0, 0, 0, []
    S = [cv2.GaussianBlur(x, (0, 0), 1.2).astype(np.float32) for x in I]; D = np.array([np.abs(b - a).mean() for a, b in zip(S, S[1:])]); J = np.array([np.abs(b - (a + c) / 2).mean() * 2 for a, b, c in zip(S, S[1:], S[2:])])
    near = lambda k: np.median(np.r_[D[max(0, k - 6):k], D[k + 1:k + 7]]); sudden = [first + k + 1 for k in range(1, len(D) - 1) if D[k] > JUMP * near(k) + .8]
    F = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fast = [np.percentile(np.hypot(*np.moveaxis(F.calc(a, b, None), -1, 0)), 95) * 1080 / WIDE for a, b in zip(I, I[1:])]
    return i, np.median(D), D.max(), np.median(J / (D[:-1] + D[1:] + 1e-6)), max(fast), sudden

def film(folder, story):
    F = sorted(glob.glob(folder + "/f_*.jpg")); T = [first(c) for c in cuts(story)]; T[-1] = min(T[-1], len(F)); Q = [(i, F[a:b], a) for i, (a, b) in enumerate(zip(T, T[1:]))]
    lost = sorted(set(range(T[-1])) - {int(f[-9:-4]) for f in F}); print(len(F), "pictures,", len(Q), "shots", f"MISSING {lost[:9]}" if lost else "")
    with Pool() as P: R = sorted(P.imap_unordered(shot, Q))
    for (i, mid, most, back, fast, sudden), (_, f, a) in zip(R, Q): print(f"shot {i:2d}  {a / FPS:6.2f}-{(a + len(f)) / FPS:6.2f} s  changes {mid:5.2f} (most {most:6.2f})  back and forth {back:.2f}  fastest {fast:5.1f} px", *[f"SUDDEN at {k / FPS:.2f} s" for k in sudden], "TREMBLES" if back > TREMBLE and mid > .5 else "")
    print("needs camera blur (pilots/shutter.py):", ",".join(str(r[0]) for r in R if r[4] > FAST) or "nothing")

def sheet(folder, story, out, n=3, only=None):
    T = [first(c) for c in cuts(story)]; I = []
    for i, (a, b) in enumerate(zip(T, T[1:])):
        if only and str(i) not in only.split(","): continue
        for j in range(int(n)):
            k = a + int((b - a) * (j + .5) / int(n)); im = cv2.imread(f"{folder}/f_{k:05d}.jpg")
            if im is None: continue
            im = cv2.resize(im, (WIDE, round(WIDE * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA); [cv2.putText(im, f"{i}  {k / FPS:.1f}", (5, 18), 0, .5, c, w, cv2.LINE_AA) for c, w in (((0, 0, 0), 3), ((0, 255, 255), 1))]; I.append(im)
    I += [np.zeros_like(I[0])] * (-len(I) % 7); cv2.imwrite(out, np.vstack([np.hstack(I[k:k + 7]) for k in range(0, len(I), 7)]), [1, 88]); print(out)

if __name__ == "__main__":
    do, *a = sys.argv[1:]
    if do == "cuts": print(",".join("%.4f" % (round(t * FPS) / FPS) for t in cuts(a[0])))          # the picture at which the film really cuts
    else: dict(film=film, sheet=sheet)[do](*a)
