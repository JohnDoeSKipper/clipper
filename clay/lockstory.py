"""What happens inside a lock, second by second. Nothing is drawn here: the 3D film (lock.py) and the flat films (pilots/plain.py) ask it where the key, the pins and the round part are.
Units: the pins stand 1 apart; the round part (the plug) has its middle at height 0 and its edge at height R."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f"{HERE}/../pilots/work/daedalus_four.json")); L = S["lines"]; total = S["total"]; A = [l["start"] for l in L]; E = [l["end"] for l in L]
def word(i, w, n=0, end=False): return [x[2 if end else 1] for x in L[i]["words"] if x[0].strip(".,!?\"'").lower() == w.lower()][n]
def clamp(x, a=0., b=1.): return min(b, max(a, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def soft(x): x = clamp(x); return x * x * (3 - 2 * x)
def smooth(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def back(x, k=1.4): x = clamp(x) - 1; return 1 + (k + 1) * x ** 3 + k * x ** 2     # lands with a little too much, then settles
def ramp(t, a, d, f=smooth): return f(seg(t, a, a + d))

R = 1.25                                                       # where the round part ends: the line that all the cuts must meet
X = [-2., -1., 0., 1., 2.]                                     # the five pins
LOW = [1.05, .66, 1.30, .84, 1.12]                             # how long the lower half of each pin is
UP = 1.15; REST = -.34; TOP = 4.15; PIN = .33                  # upper halves, how low the pins fall without a key, the roof over the springs, how thick the pins are
RIGHT = [R - l for l in LOW]; WRONG = [h - l for h, l in zip((1.74, .80, 1.70, .80, 1.78), LOW)]
BLADE = .82; TIP = 2.86; FOOT = -1.0                           # how high the uncut blade is, where it ends, where its lower edge runs
def edge(cuts, x):
    """height of the key's upper edge at x, when the key is all the way in"""
    if x > TIP: return -9.
    return min(BLADE, (TIP - x) * 1.25 - .62, *(c + max(0, abs(x - p) - .15) * 1.25 for c, p in zip(cuts, X)))
def tips(cuts, shift):
    """how high the key lifts each pin, when it still has to go "shift" to the left of its place"""
    if cuts is None: return [REST] * 5
    return [max(REST, *(edge(cuts, p + d * PIN / 6 - shift) - abs(d) * PIN / 6 * .95 for d in range(-6, 7))) for p in X]
OUT = -7.2
def key(t):
    """which key is there and how far it is from its place: (cuts, shift)"""
    w = word
    if w(4, "wrong") - .55 < t < A[5] - .02: return WRONG, OUT * (1 - ramp(t, w(4, "wrong") - .5, 1.45)) + OUT * ramp(t, E[4] + .05, .85, lambda x: x * x)
    if t >= A[5] - .02: return RIGHT, OUT * (1 - ramp(t, A[5], .95)) * .52 + OUT * .48 * (1 - ramp(t, A[5] + .75, w(5, "up") - A[5] - .85, soft))
    return None, OUT
def shake(t, a, deg): u = t - a; return deg * math.sin(min(u / .13, 1) * math.pi / 2) * math.exp(-max(0, u - .13) * 9) * (1 + .5 * math.sin(max(0, u - .13) * 48)) if u > 0 else 0.
def turn(t):
    """degrees the round part has turned; before the cuts line up it only jerks and stops"""
    w = word; a = sum(shake(t, b, d) for b, d in ((w(2, "to"), 5), (w(2, "turn") + .3, 5), (w(2, "won't"), 5), (w(2, "it") - .12, 4), (w(4, "Stuck") - .5, 4), (w(4, "Stuck") + .02, 6)))
    return a + 90 * ramp(t, w(6, "it") + .05, .75, lambda x: back(soft(x), .9))
def gap(t): w = word; return .30 * ramp(t, w(3, "cut") - .05, .45, back) * (1 - ramp(t, w(3, "every", 1) - .15, .4))          # the two halves come apart for a moment
def tick(t, i): return ramp(t, word(3, "cut", 1) + .1 + i * .20, .28, back)                                                    # a small mark on each cut
def line(t): return ramp(t, word(4, "pushes") + .25, .5)                                                                       # the line where the round part ends
def aligned(t): return ramp(t, word(6, "straight") - .1, .5)
def colour(t): w = word; return dict(plug=ramp(t, w(2, "round") - .05, .4), low=ramp(t, w(2, "pins") - .05, .35), up=ramp(t, w(3, "cut") - .05, .4), high=ramp(t, w(4, "too") - .1, .25), under=ramp(t, w(4, "too", 1) - .1, .25))
def opened(t): return ramp(t, word(1, "cut") - .1, 1.15) * (1 - ramp(t, A[7] - .1, .9))                                         # the front half moves away, and comes back at the end
def pins(t):
    """[(bottom, cut, bottom of the upper half, top)] of the five pins, and the round part's angle"""
    c, s = key(t); a = turn(t); g = gap(t); return [(h, h + l, h + l + g, h + l + g + UP) for h, l in zip(tips(c, s), LOW)], a
# the wooden lock: four pegs hang down into a bolt, a key with four teeth lifts them, the bolt slides
WX = [-1.35, -.45, .45, 1.35]; WPEG = 2.1
def wood(t): w = word; return dict(key_in=ramp(t, A[8] - .55, 1.0), lift=ramp(t, w(8, "ones") + .05, .65), slide=ramp(t, w(8, "made") + .15, .9))
