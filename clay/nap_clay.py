"""Napoleon and the rabbits, in clay."""
from nap_sets import *
TIMES = "pilots/work/dionysus_five.json"
SUN = (.50, .80, -1.0)
LIGHTS = dict(day=dict(sun=SUN, sunE=5.6, sky="#ffe7b4", skyE=1.0), table=dict(sun=(.45, .55, -1.0), sunE=4.6, sky="#ffe7b4", skyE=.7), inside=dict(sun=(.35, 1.0, -.55), sunE=3.4, sky="#ffd9b0", skyE=.75), top=dict(sun=(.55, .55, -1.0), sunE=5.2, sky="#ffe7b4", skyE=.9))
ACTORS = dict(napoleon=napoleon, berthier=berthier, farmer=farmer, saladman=Salad, r1=lambda: Rabbit("r1", "tan", .40, 3), r2=lambda: Rabbit("r2", "grey", .38, 5), r3=lambda: Rabbit("r3", "rust", .36, 9), **{f"g{i}": (lambda i=i: general(i)) for i in range(3)})
def whip():
    with Set("whip") as S: S.ob = tube([(0, 0, -50), (0, 0, -49)], .05, mat=clay("#4a2415", size=.5), name="whip")
PLACES = dict(meadow=meadow, horde=horde, few=few, cages=cages, table=table, carriage=carriage, inside=inside, farm=farm, salad=salad, blades=blades, whip=whip)

M, HD, FW = "meadow", "horde", "few"
RUN = dict(gait=0, stride=1.0, lift=.8, pump=.8, bow=13, lid=0, low=0, brow=1.0, mouth="yell", hlk="fist", hlx=-1.30, hly=-.70, hlz=2.75, hrk="fist", hrx=1.30, hry=-.70, hrz=2.75)
PROUD = dict(lid=.42, low=.25, mouth="smile", brow=.25, tuck=1, hrout=.5, hrk="rest", hrx=.41, hry=-1.03, hrz=2.49, hlk="rest", hlx=-1.15, hly=.25, hlz=1.75, nod=-5)
BOW = dict(bow=46, nod=10, ly=.5, lid=.55, hlk="open", hlx=-.55, hly=-1.25, hlz=2.1, hrk="rest", hrx=.75, hry=.3, hrz=2.1)
SIT = dict(z=-1.12, fly=-1.6, fry=-1.6, flz=1.12, frz=1.12, flp=-70, frp=-70, flx=-.25, frx=.25)
def nose(t0=0, n=5, every=.62): return [(t0 + every * i + .24 * j, .16, dict(twitch=1 if j == 0 else -.3)) for i in range(n) for j in (0, 1)]      # a sniff now and then, not a tremble
def flap(words, open="talk", shut="line", hold=.12): return [x for w in words for x in ((w, 0, {"mouth": open}), (w + f"+{hold}", 0, {"mouth": shut}))]
def little(t, i, every=1.25, high=.2): """a small hop now and then, everybody at another moment"""; p = (t / every + i * .377) % 1; return high * math.sin(math.pi * min(1, p / .42)) ** 2
def sway(t, i, w=1.6): return math.sin(t * w + i * 1.7)
def H(s, n=HD): return SETS[n].h
def spread(r, a, b): return a + (b - a) * r
def turn_to(x, y, tx=0, ty=0): return math.degrees(math.atan2(tx - x, -(ty - y)))     # which way to stand to look at a point
def wrap(a): return (a + 180) % 360 - 180
def clear(h, a): [h.away(i) for i in range(a, h.n)]

# ---------- what the rabbits do: every line is smooth in time, and no two rabbits do it at once
RUNB = .60                                                    # seconds a hop takes
def rush_right(s, t, D, k):
    h = H(s); t0 = s.clock("1:rabbits") - s.at0 - .60
    for i, r in enumerate(h.r): h.hop(i, -13.5 - r["a"] * 24 + 12.0 * r["sp"] * max(0, t - t0), spread(r["z"], -7, 10), 90 + 10 * (r["ph"] - .5), t, .75, RUNB)
def chase(s, t, D, k):
    h = H(s); y0 = 5 - 9.5 * t
    for i, r in enumerate(h.r): b = r["a"] ** .8; x = (r["z"] * 2 - 1) * (2.2 + 6.5 * b); x += math.copysign(1.2, x) if b < .12 else 0; h.hop(i, x, y0 + 1.4 + 22 * b - .9 * r["sp"] * t, 3 * (r["ph"] - .5), t, .8, RUNB)
def meet(s, t, D, k, turn_at=9, body_at=9):
    """they sit all over the grass, each looking its own way; then every head turns"""
    h = H(s)
    for i, r in enumerate(h.r):
        x = (r["a"] * 2 - 1) * 8.5; y = -1.5 + 19 * r["z"] ** 1.1; face = r["ph"] * 360; e = ease(min(1, max(0, (t - turn_at - .15 * r["a"]) / .45)), "soft"); q = max(0, min(1, (t - body_at - .3 * r["ph"]) / .5)); w = wrap(turn_to(x, y, 0, -12) - face); tr = face + w * ease(q, "soft"); yaw = max(-88, min(88, w * (1 - ease(q, "soft")))) * e + (1 - e) * 16 * sway(t, i, 1.0); up = math.sin(q * math.pi); h.put(i, x, y, up * .4, tr, ("sit", "gather", up), yaw=yaw, nod=(1 - e) * (14 + 10 * math.sin(i) + 4 * sway(t, i, 1.5)) if i % 3 else 0)
def quiet(s, t, D, k): meet(s, t, D, k)
def heads(s, t, D, k):
    h = H(s)
    for i, r in enumerate(h.r):
        if i > 44: h.away(i); continue
        row = i // 7; x = (i % 7 - 3) * 1.15 + (.55 if row % 2 else 0) + .3 * (r["a"] - .5); y = row * 1.55 + .4 * (r["z"] - .5); face = r["ph"] * 360; T1 = .30 + .07 * (i % 4); T2 = .80 + .30 * r["a"]; e = ease(min(1, max(0, (t - T1) / .36)), "soft"); q = max(0, min(1, (t - T2) / .48)); w = wrap(-face); tr = face + w * ease(q, "soft"); up = math.sin(q * math.pi); h.put(i, x, y, up * .4, tr, ("sit", "gather", up), yaw=max(-92, min(92, w * (1 - ease(q, "soft")))) * e, nod=(1 - e) * 16 * (i % 2), tip=(1 - e) * 6 * math.sin(i))
def charge(s, t, D, k):
    """straight at us: the herd parts just before the lens (nobody may run through it), one jumps right into the picture"""
    h = H(s); lens = -9.5
    for i, r in enumerate(h.r):
        if i == 0:
            far = 2.05 + 8.6 * (D - t); q = min(1, max(0, (t - D + .46) / .60)); y = lens + far
            if q <= 0: h.hop(i, .12, y, 0, t, .8, RUNB)
            else: h.put(i, .12, y, .42 * math.sin(q * math.pi * .62), 0, ("gather", "stretch", min(1, q / .4)), pitch=-10 + 8 * q, nod=-2, ears=.4)
            continue
        x = (r["a"] * 2 - 1) * (2.0 + 6 * r["z"]); y = 1.0 + 26 * r["z"] - 11 * r["sp"] * t - 1.5; far = y - lens
        if far < -1.5: h.away(i); continue
        side = math.copysign(1, x if abs(x) > .4 else (-1) ** i); x = side * max(abs(x), 1.95 * ease(min(1, max(0, (7.5 - far) / 5.0)), "soft")); h.hop(i, x, y, 4 * (r["ph"] - .5), t, .95, RUNB)
def arrive(h, i, r, x, y, ta, t, v=7.5, scale=1.0):
    """runs up to (x, y), is there at ta, and stands up on its hind legs"""
    a = math.atan2(x, y); far = max(0, ta - t) * v; tr = turn_to(x, y); p = ease(min(1, max(0, (t - ta + .12) / .45)), "soft"); g = math.hypot(x, y); slow = min(1, far / 2.2)
    if p <= 0: h.hop(i, x + math.sin(a) * far, y + math.cos(a) * far, tr, t, .6, RUNB, scale=scale)
    else: h.put(i, x * (1 - .10 * p) + math.sin(a) * far, y * (1 - .10 * p) + math.cos(a) * far, little(t, i, 1.5, .08) * p, tr, ("gather", "stand", p), nod=(-22 + 4 * sway(t, i)) * p, pitch=6 * p, yaw=9 * sway(t, i + 3, 1.2) * p, ears=.25 * (1 - p), scale=scale)
def boots(s, t, D, k):
    h = H(s); spots = [(-1.35, -.55, .45), (1.25, -.75, .70), (-.2, -1.5, .9), (1.55, .45, 1.05), (-1.6, .55, 1.15), (.75, -1.75, 1.35), (-1.1, -1.75, 1.45), (2.0, -1.1, 1.6), (-2.1, -.9, 1.7), (0, 1.5, 1.3), (2.3, .9, 1.75), (-2.4, 1.0, 1.8)]
    for i, r in enumerate(h.r):
        if i >= len(spots): h.away(i); continue
        arrive(h, i, r, *spots[i], t)
def climb(t, i, z, t0=0.0): return z * ease(min(1, max(0, (t - t0 - .12 * (i % 5)) / .6)), "soft")
def legs(s, t, D, k):
    h = H(s); spots = [(-1.15, -.75, 0), (1.10, -.85, 0), (.05, -1.35, 0), (-1.55, .35, 0), (1.5, .3, 0), (-.85, -.95, 1.25), (.95, -.80, 1.05), (2.0, -1.2, 0), (-2.1, -1.1, 0), (.9, -2.0, 0), (-1.0, -2.1, 0), (2.4, .6, 0), (-2.5, .5, 0)]
    for i, r in enumerate(h.r):
        if i >= len(spots): h.away(i); continue
        x, y, z = spots[i]; h.put(i, x, y, climb(t, i, z) + little(t, i, 1.1, .10), turn_to(x, y), "stand", nod=-24 + 3 * sway(t, i), pitch=10, yaw=9 * sway(t, i + 2, 1.8))
def coatful(s, t, D, k, n=99):
    h = H(s); sp = [(-1.30, -.65, 2.0, 0), (1.32, -.50, 1.75, 0), (-.62, -1.35, 1.35, 0), (.80, -1.25, 1.30, 0), (-1.45, .1, 3.35, 1), (1.5, .15, 3.2, 1), (-.9, -1.6, 0, 0), (.6, -1.9, 0, 0), (1.9, -.9, 0, 0), (-2.0, -.8, 0, 0)]
    for i, r in enumerate(h.r):
        if i >= min(n, len(sp)): h.away(i); continue
        x, y, z, top = sp[i]; a = turn_to(x, y); w = .035 * (1 + sway(t, i, 2.4)); h.put(i, x, y, z + w, a if not top else (30 if x < 0 else -30), "stand" if not top else "sit", nod=(-14 if not top else 6) + 3 * sway(t, i), yaw=(65 if x < 0 else -65) * (1 if i in (0, 3) else -.4) + 6 * sway(t, i, 1.1) if not top else 12 * sway(t, i, 1.3), pitch=8 if not top else 0)
def whirl(s, t, D, k):
    N = s.actors["napoleon"]; th = t * 2 * math.pi * 1.15; wind = ease(min(1, t / .4), "soft"); N.act(dict(mouth="yell", angry=.8, brow=-.1, lid=.2, low=.2, bob=.04 * math.sin(th), lean=4 * math.cos(th), hrk="fist", hrx=1.25 + .22 * math.cos(th), hry=-.3 + .22 * math.sin(th), hrz=4.0, hlk="fist", hlx=-1.5, hly=-.6, hlz=2.6, flx=-.25, frx=.25, yaw=10 * math.sin(th * .5)))
    P = [Vector((1.25 + .22 * math.cos(th), -.3 + .22 * math.sin(th), 4.15))]; A = P[0]
    for j in range(1, 13): a = th - .24 * j; P.append(A + Vector((math.cos(a) * .42 * j * wind, math.sin(a) * .42 * j * wind, .75 + .10 * j + .22 * math.sin(j * .8 - th))))
    o = SETS["whip"].ob; swap(o, tube(P, [.12] * 2 + [.085] * 9 + [.05, .03], seg=12, n=7, mat=o.data.materials[0])); h = H(s)
    for i, r in enumerate(h.r):
        if i > 24: h.away(i); continue
        a = 2.4 * i; rr = 2.5 + .34 * i ** .9; x, y = math.sin(a) * rr, -math.cos(a) * rr * .85; f = turn_to(x, y); h.put(i, x, y, 0, f, "sit", yaw=26 * math.sin(th - a - .6), nod=-24 + 4 * math.cos(th - a))
def split_path(q):
    return catmull([(q * .5, 19, 0), (q * .7, 12, 0), (q * 1.6, 7.5, 0), (q * 4.3, 4.2, 0), (q * 5.2, .2, 0), (q * 4.4, -3.6, 0), (q * 2.2, -4.6, 0), (q * .9, -4.2, 0)], 10)
_paths = {}
def split(s, t, D, k):
    h = H(s)
    for i, r in enumerate(h.r):
        q = -1 if i % 2 else 1; C = _paths.setdefault(q, split_path(q)); u = -.60 + .80 * r["a"] + t * .48 * r["sp"]; u = max(-.5, min(.985, u)); at = lambda v: (lambda f, j: C[j].lerp(C[j + 1], f - j))(max(0, min(.999, v)) * (len(C) - 1), min(len(C) - 2, int(max(0, min(.999, v)) * (len(C) - 1)))); p = at(u); d = (at(min(.999, max(0, u) + .06)) - at(max(0, u - .03))).normalized(); side = Vector((-d.y, d.x, 0)); off = (r["z"] - .5) * 3.2
        if u < 0: p = p + Vector((0, -u * 26, 0))
        p = p + side * off; h.hop(i, p.x, p.y, math.degrees(math.atan2(d.x, -d.y)), t, .55, RUNB, scale=1.3)
def pincer(s, t, D, k):
    h = H(s)
    for i, r in enumerate(h.r):
        if i > 100: h.away(i); continue
        q = -1 if i % 2 else 1; stop = 1.6 + 3.6 * ((r["a"] * 7.3 + r["z"] * 3.1) % 1); v = 8.0 * r["sp"]; far = 3.2 + 13 * r["a"] - stop; u = max(0, t - .15) * v; m = 2.4; x = stop + (far - u if u < far - m else m * max(0, 1 - (u - far + m) / (2 * m)) ** 2 if far > m else far * max(0, 1 - u / (2 * far)) ** 2); run = min(1, (x - stop) / m); y = -3.2 + 8 * r["z"]; tr = -q * 90 + 12 * (r["ph"] - .5); a2 = turn_to(q * x, y)      # they slow down softly and look at him
        h.hop(i, q * x, y, tr + wrap(a2 - tr) * (1 - run), t, .65, RUNB, run=run, yaw=6 * sway(t, i) * (1 - run), nod=-14 * (1 - run))
def flick(s, t, D, k):
    S = SETS["table"]; draw_arrow(S, -1, 0); draw_arrow(S, 1, 0); hit = s.clock("2:beaten") - s.at0 + .02; S.peg.skull.location = (-.3, -3.1, .62); S.peg.skull.rotation_euler = (0, 0, 0); S.bear.rotation_euler = (0, 0, 0); a = ease(min(1, max(0, (t - .05) / .7)), "soft"); wind = ease(min(1, max(0, (t - hit + .42) / .32)), "soft"); go = ease(min(1, max(0, (t - hit + .06) / .16)), "soft"); back = ease(min(1, max(0, (t - hit - .30) / .7)), "soft")
    S.hand.location = Vector((8.5, -1.0, 4.5)).lerp(Vector((3.45, .75, 2.45)), a) + Vector((.75 * wind - 1.55 * go + 5 * back, -.6 * back, .10 * wind + .8 * back)); S.hand.rotation_euler = (0, math.radians(90 - 26 * wind + 40 * go), 0)
    q = max(0, t - hit - .04); f = min(1, (q / .46) ** 1.8) if q > 0 else 0; b = math.sin(min(1, max(0, q - .46) / .30) * math.pi) * .10 if q > .46 else 0; ang = -98 * f + b * 60; S.bear.location = (.7 - 1.0 * f, .9, .06 + .98 * abs(math.sin(math.radians(ang)))); S.bear.rotation_euler = (0, math.radians(ang), 0)
def plan(s, t, D, k):
    S = SETS["table"]; S.hand.location = (0, 0, -60); S.bear.location = (0, 0, -60); S.peg.skull.location = (0, -.2, .62); p = ease(min(1, max(0, (t - .10) / 1.15)), "soft"); draw_arrow(S, -1, p); draw_arrow(S, 1, p); S.peg.skull.rotation_euler = (0, .05 * math.sin(max(0, t - 1.1) * 9) * math.exp(-max(0, t - 1.1) * 2.5), 0)
def crates(s, t, D, k, opening=None):
    S = SETS["cages"]; h = S.h
    for i, (x, y, z) in enumerate(S.rooms):
        o = 0 if opening is None else ease(min(1, max(0, (t - opening - .10 * ((i * 7) % 5)) / .55)), "soft"); S.doors[i].location.z = z - .17 + 1.75 * o; out = ease(min(1, max(0, (t - (opening or 99) - .35 - .09 * ((i * 3) % 5)) / .5)), "soft"); h.put(i, x + .25 * math.sin(i * 2), y - .95 * out, z + little(t, i, 2.2, .05), 14 * math.sin(i * 1.7), "sit", yaw=24 * sway(t, i, 1.1) * (1 - out), nod=6 * math.sin(i) - 6 * out, ears=0 if (i * 5) % 7 else .8, scale=.92)
def crates_open(s, t, D, k): crates(s, t, D, k, .30)
def coach(s, t, D, k, roll=0.0, shake=0.0):
    S = SETS["carriage"]; S.root.location = (0, 0, 0); S.root.rotation_euler = (0, 0, 0); S.hold.location = (0, 0, shake); S.hold.rotation_euler = (0, 0, 0); S.door.rotation_euler = (0, 0, math.radians(-104))
    for w, r in zip(S.wheels, S.r): w.rotation_euler = (0, roll / r, 0)
def dive(s, t, D, k): hit = .95; q = max(0, t - hit); coach(s, t, D, k, 0, .13 * math.sin(q * 10) * math.exp(-q * 3) * min(1, q / .08))
def hopin(s, t, D, k):
    h = H(s); bump = 0
    for i, r in enumerate(h.r):
        if i > 54: h.away(i); continue
        t0 = -.35 + i * .052; q = (t - t0) / .62; lane = (r["z"] - .5) * 2.4
        if q < 0: d = -q * .62 * 8.5; x, y = -3.0 - d * .92 + lane * .4, -6.2 - d * .42 + lane; h.hop(i, x, y, 90 + 24, t, .55, RUNB)
        elif q < 1: a, b = Vector((-3.0 + lane * .4, -6.2 + lane, 0)), Vector((lane * .15, .2, 2.7)); p = a.lerp(b, q); h.put(i, p.x, p.y, p.z + 1.9 * math.sin(q * math.pi), turn_to(a.x, a.y, b.x, b.y), ("gather", "stretch", min(1, q / .25) * min(1, (1.25 - q) / .5)), pitch=-26 + 50 * q, ears=.9)
        else: h.away(i); bump += math.exp(-(q - 1) * 6) * min(1, (q - 1) / .12)
    coach(s, t, D, k, 0, -.05 * min(1.6, bump))
def ride(s, t, D, k):
    S = SETS["inside"]; h = S.h; j = lambda u: .035 * math.sin(u * 4.6) + .02 * math.sin(u * 7.3 + 1); S.hold.location = (0, 0, j(t) * .6); sp = [(-1.9, -.7, 1.28, 40), (1.95, -.8, 1.28, -40), (-3.0, -.2, 1.28, 30), (3.1, -.3, 1.28, -30), (-2.4, .6, 1.28, 30), (2.5, .5, 1.28, -30), (-.1, -.3, 5.92, 5), (-1.25, .2, 2.95, 20), (3.9, .7, 1.28, -30), (-3.9, .6, 1.28, 30), (1.15, -2.85, .1, 168), (-1.15, -2.95, .1, 192)]
    for i, r in enumerate(h.r): x, y, z, tr = sp[i]; e = 1 - ease(min(1, max(0, (t - .95 - .06 * i) / .5)), "soft"); h.put(i, x, y, z + j(t - .05 * (i % 4)), tr, "sit", yaw=(48 if x < 0 else -48) * e if abs(x) > 1 else 0, nod=(-6 if z < 3 else 10) + 2 * sway(t, i))
def feeding(s, t, D, k):
    h = H(s, FW)
    for i, r in enumerate(h.r):
        if i > 15: h.away(i); continue
        row = i // 8; x = (i % 8 - 3.5) * 1.05 + .4 * (row % 2) + .2 * (r["a"] - .5); y = -.55 + 1.35 * row; h.put(i, x, y, little(t, i, 1.3, .20) * (i % 3 != 0), 180 + 5 * math.sin(i), "stand" if i % 3 else "sit", nod=-16 + 3 * sway(t, i), yaw=8 * sway(t, i, 1.2))
def driveoff(s, t, D, k):
    S = SETS["carriage"]; v = 5.5; f = math.radians(-62); S.root.rotation_euler = (0, 0, f); d = Vector((-math.cos(f), -math.sin(f), 0)); p = Vector((2.0, 3.0, 0)) + d * v * t; S.root.location = p; S.hold.location = (0, 0, .05 + .05 * math.sin(t * 5.2)); S.hold.rotation_euler = (.022 * math.sin(t * 4.1), .018 * math.sin(t * 3.3), 0); S.door.rotation_euler = (0, 0, math.radians(-22 - 14 * math.sin(t * 3.1)))
    for w, r in zip(S.wheels, S.r): w.rotation_euler = (0, -v * t / r, 0)
    h = H(s); tr = math.degrees(math.atan2(d.x, -d.y)); side = Vector((-d.y, d.x, 0))
    for i, r in enumerate(h.r):
        if i > 80: h.away(i); continue
        q = Vector((2.0, 3.0, 0)) + d * (v * r["sp"] * t - 5.4 - 15 * r["a"]) + side * (r["z"] - .5) * (5 + 6 * r["a"]); h.hop(i, q.x, q.y, tr, t, .7, RUNB)
def picnic(s, t, D, k):
    h = H(s, FW); spots = [(-2.0, -1.6), (-2.9, -.4), (-1.5, -3.0), (2.1, -3.2), (-3.4, -2.2), (3.4, -3.6), (-2.4, 1.2), (2.4, 1.3), (-4.2, .6), (4.9, .4), (.2, -4.2), (-4.6, -1.6), (5.2, -2.4), (-1.0, 2.4), (1.2, 2.6), (-3.2, 3.0), (3.6, 3.0), (-5.6, 2.0), (5.8, 1.8), (-.4, 4.4), (2.2, 4.8), (-2.6, 5.2), (4.6, 5.0), (-5.0, 4.8), (6.6, 4.0), (0.6, 7)]
    for i, r in enumerate(h.r): x, y = spots[i]; near = i < 6; h.put(i, x, y, little(t, i, 3.1, .06), turn_to(x, y) + (0 if i % 4 else 40), "sit", yaw=10 * sway(t, i, 1.0), nod=(16 if near or i % 2 else -8) + 4 * sway(t, i, 2.6), tip=4 * math.sin(i))

N = "napoleon"
def runs(a, b, d, cycles, **k): return [dict(RUN, **a, **k), (0, d, b, "lin"), (0, d, dict(gait=cycles), "lin")]
SHOTS = [
 dict(at="0", act={N: [dict(PROUD, turn=8, lx=-.65, ly=.15, yaw=-10, nod=-8), (1.55, .5, dict(yaw=0, nod=-4)), (1.65, .3, dict(lx=0, ly=-.05)), (2.05, .35, dict(brow=.8, lid=.36)), ("blink", 1.5)]}, cam=((2.2, -7.3, 2.9), (.10, 0, 4.72), 38, 2.0), to=((1.0, -11.6, 4.0), (.05, 0, 4.30)), sets=[M]),
 dict(at="0:The", act={N: [dict(PROUD, y=-2.2, nod=-9, bow=-3, lid=.45, lx=0, ly=-.1), (1.2, .4, dict(lx=.7, ly=-.35, yaw=9)), ("blink", .5)], **{f"g{i}": [dict(x=(-4.45, 4.55, -7.6)[i], y=(2.8, 3.1, 6.4)[i], turn=(26, -28, 18)[i], lid=.3, mouth="line", hlk="rest", hrk="rest"), (.10 + .14 * i, .8, BOW)] for i in range(3)}}, cam=((-.5, -19.5, 2.2), (0, 0, 3.9), 41, 2.8, 17), to=((-.3, -17.6, 2.4), (0, 0, 4.0), 41), sets=[M]),
 dict(at="0:and", act={N: runs(dict(y=2), dict(y=-6.2), .98, 1.9)}, cam=((-.6, -7.4, 4.3), (0, 2, 4.85), 40, 1.4), to=((-.6, -15.0, 4.3), (0, -6.2, 4.85)), ease="lin", sets=[M]),
 dict(at="0:for", act={N: runs(dict(x=-8.6, turn=78), dict(x=9.4), 3.0, 5.7)}, cam=((0, -40, 8.5), (0, 0, 7.2), 42, 5.6), fx=rush_right, sets=[M, HD]),
 dict(at="1.end+.12", act={N: runs(dict(y=5), dict(y=-4.5), 1.0, 2.0)}, cam=((.9, -3.4, 1.5), (0, 5, 3.2), 33, 2.4), to=((.9, -12.9, 1.5), (0, -4.5, 3.2)), ease="lin", fx=chase, sets=[M, HD]),
 dict(at="2", act={N: [dict(PROUD, turn=10), (1.0, .5, dict(nod=-9, yaw=-6)), ("blink", .85)]}, cam=((2.6, -13.5, 2.0), (.1, 0, 3.9), 37, 2.4), to=((2.0, -12.0, 2.2), (.1, 0, 4.0)), sets=[M]),
 dict(at="2:Napoleon", cam=((-.9, -9.8, 12.4), (0, -.5, .9), 41, 2.0), to=((-.6, -9.0, 11.6), (0, -.4, .9)), light="table", fx=flick, sets=["table"]),
 dict(at="2:To", act={N: [dict(PROUD, lid=.45, lx=0), (.40, .35, dict(lx=.75, lid=.5, tip=5, yaw=6)), (.95, .4, dict(brow=.8, low=.45)), ("blink", .35, 1.55)]}, cam=((-.5, -9.4, 4.7), (0, 0, 4.85), 43, 1.3), to=((-.35, -8.7, 4.7), (0, 0, 4.85)), sets=[M]),
 dict(at="2:his", act={"berthier": [dict(turn=6, mouth="smile", lid=.2, brow=.4, hlk="rest", hrk="rest"), (.18, .38, dict(hrk="point", hrx=1.35, hry=-1.0, hrz=4.7, brow=1.0, mouth="grin", lid=.02)), (.66, .36, dict(tip=7)), ("blink", .95)]}, cam=((.6, -10.8, 4.9), (.15, 0, 4.35), 44, 1.5), sets=[M]),
 dict(at="2:plans", act={"berthier": [dict(mouth="grin", lid=.12, brow=.8, hlk="grip", hlx=-.55, hly=-1.35, hlz=1.6, hrk="grip", hrx=.55, hry=-1.35, hrz=1.6, ly=-.3), (.06, .5, dict(hlz=2.25, hrz=2.25)), (.8, .4, dict(ly=.1, tip=-6))], "r1": [dict(y=-1.65, z=.75, pose="stand", ly=.0, lid=.1, earl=20, earr=12), (.06, .5, dict(z=1.42)), (.55, .3, dict(earl=2, earr=2, pupil=1.15)), *nose(.6, 2), ("blink", 1.0)]}, cam=((-.4, -9.6, 4.5), (0, 0, 4.2), 45, 1.6), sets=[M]),
 dict(at="3", cam=((-.9, -3.6, 4.75), (-.9, 3, 4.65), 42, 2.0), to=((-.1, -12.6, 5.0), (0, 3, 4.75)), fx=crates, sets=[M, "cages"]),
 dict(at="3:The", cam=((.4, -6.6, 3.6), (.1, 3, 3.5), 36, 2.0), to=((.2, -7.8, 3.6), (.1, 3, 3.5)), fx=crates_open, sets=[M, "cages"]),
 dict(at="4", act={N: [dict(y=-5.5, x=-1.25, turn=180, hlk="fist", hlx=-1.45, hly=-.1, hlz=2.05, hrk="fist", hrx=1.45, hry=-.1, hrz=2.05), (.45, .5, dict(yaw=25))]}, cam=((1.4, -18.5, 8.6), (.2, 0, 2.4), 38, 2.8), to=((1.2, -17.6, 8.2), (.2, 0, 2.4)), ease="lin", fx=quiet, sets=[M, HD]),
 dict(at="4:runs", cam=((.3, -7.4, 2.3), (.1, 0, 1.45), 41, 1.8), to=((.2, -6.2, 2.1), (.1, 0, 1.40)), fx=heads, sets=[M, HD]),
 dict(at="4:They", act={N: [dict(PROUD, lid=.4, nod=2, ly=-.25, mouth="smile"), (.16, .26, dict(mouth="line", lid=.2)), (.40, .28, dict(lid=0, low=0, brow=1.0, mouth="oh", pupil=.75, nod=-3))]}, cam=((.3, -9.6, 4.6), (0, 0, 4.8), 42, 1.3), to=((.2, -8.0, 4.6), (0, 0, 4.7)), sets=[M]),
 dict(at="4:at", cam=((0, -9.5, .85), (0, 2, 1.5), 33, 2.4), fx=charge, sets=[M, HD]),
 dict(at="5", act={f"g{i}": [dict(x=(-2.55, 0, 2.55)[i], y=(.7, 0, .8)[i], turn=(14, 0, -14)[i], mouth="laugh", lid=.88, low=.6, brow=.6, nod=-12, hlk="open", hlx=-.5, hly=-1.15, hlz=2.5, hrk="fist", hrx=.6, hry=-1.1, hrz=2.4), *[(-.2 + .29 * j + .11 * i, .29, dict(bob=.07 if j % 2 else -.04, nod=-18 if j % 2 else -10), "soft") for j in range(9)], *[(-.3 + .58 * j + .2 * i, .58, dict(tip=4 * (-1) ** (j + i)), "soft") for j in range(5)]] for i in range(3)}, cam=((.4, -14.4, 5.0), (0, 0, 4.9), 40, 2.0), to=((.2, -13.2, 5.0), (0, 0, 4.9)), sets=[M]),
 dict(at="5:Until", act={N: [dict(hlk="rest", hrk="rest"), (1.05, .28, dict(frx=.14, frz=.18)), (1.40, .25, dict(frz=0)), (1.65, .28, dict(flx=-.16, flz=.2)), (2.0, .25, dict(flz=0))]}, cam=((1.0, -7.8, 1.9), (.05, 0, 1.0), 53, 1.7), to=((.6, -7.0, 1.7), (.05, 0, 1.05)), fx=boots, sets=[M, HD]),
 dict(at="5:His", act={N: [dict(hlk="open", hlx=-1.7, hly=-.8, hlz=3.1, hrk="open", hrx=1.7, hry=-.8, hrz=3.1, mouth="oh", lid=0, low=0, brow=1.0, ly=-.8, nod=20), *[(-.1 + .42 * j, .42, dict(lean=5 * (-1) ** j), "soft") for j in range(4)]]}, cam=((-.8, -10.6, 2.9), (0, 0, 2.45), 46, 1.7), fx=legs, sets=[M, HD]),
 dict(at="5:His#1", act={N: [dict(hlk="open", hlx=-1.75, hly=-.5, hlz=3.6, hrk="open", hrx=1.75, hry=-.5, hrz=3.6, mouth="frown", lid=.05, low=0, brow=.8, lx=0, ly=.9), (.30, .28, dict(lx=-.8, ly=.1, yaw=-7)), (.66, .3, dict(lx=.8, yaw=7)), (1.05, .3, dict(lx=0, ly=.95, yaw=0, mouth="oh")), *[(-.1 + .5 * j, .5, dict(lean=3 * (-1) ** j), "soft") for j in range(4)]], "r3": [dict(x=.05, y=-.1, z=5.95, nod=24, ly=-.7, earl=10, earr=16), *nose(.2, 3), ("blink", .5)]}, cam=((-.2, -11.2, 5.2), (0, 0, 4.75), 41, 1.7), fx=coatful, sets=[M, HD]),
 dict(at="6", act={N: [dict(mouth="yell")]}, cam=((-.8, -16.0, 5.6), (.1, 0, 4.3), 37, 2.4), fx=whirl, sets=[M, HD, "whip"]),
 dict(at="6:So", act={N: [dict(y=-1.2, turn=180, hlk="open", hlx=-1.7, hlz=3.2, hrk="open", hrx=1.7, hrz=3.2), (.35, .5, dict(yaw=-30)), (1.0, .5, dict(yaw=30))]}, cam=((0, -5.5, 25), (0, 2.2, 0), 38, 4), light="top", fx=split, sets=[M, HD]),
 dict(at="6:and", act={N: [dict(mouth="frown", lid=.05, low=0, brow=.6, lx=-.9, yaw=-34, hlk="open", hlx=-1.6, hly=-.7, hlz=2.9, hrk="open", hrx=1.6, hry=-.7, hrz=2.9), (.50, .4, dict(lx=.9, yaw=34)), (1.15, .4, dict(lx=-.9, yaw=-30, mouth="oh", brow=1.0)), (1.75, .35, dict(lx=0, yaw=0, mouth="yell"))]}, cam=((0, -16.0, 5.0), (0, 0, 3.5), 37, 2.4), to=((0, -14.4, 4.7), (0, 0, 3.6)), fx=pincer, sets=[M, HD]),
 dict(at="7", cam=((0, -9.6, 13.4), (0, .7, 0), 42, 2.4), to=((0, -8.8, 12.4), (0, .7, 0)), light="table", fx=plan, sets=["table"]),
 dict(at="7.end-.05", act={N: [dict(mouth="line", lid=.1, low=0, brow=.7, lx=0, ly=-.1, hlk="open", hrk="open"), (.22, .32, dict(lid=.45, brow=-.1, mouth="frown", nod=6)), ("blink", .52)]}, cam=((.2, -9.2, 4.5), (0, 0, 4.8), 42, 1.3), sets=[M]),
 dict(at="8", act={N: [dict(RUN, x=-7.5, y=-4.6, turn=90), (0, .62, dict(x=-.5), "lin"), (0, .62, dict(gait=1.35), "lin"), (.52, .24, dict(turn=180, x=0, sq=.10)), (.74, .36, dict(z=3.75, y=-3.9, pitch=78, sq=0, hlx=-.8, hly=-.3, hlz=5.2, hrx=.8, hry=-.3, hrz=5.2, bow=0, stride=.55, lift=.4), "soft"), (1.02, .24, dict(y=-3.0, z=3.45)), (.8, 1.6, dict(gait=4.2), "lin"), (1.45, .55, dict(y=-1.9), "soft")]}, cam=((-2.2, -19.5, 4.9), (0, 0, 3.7), 39, 2.6), fx=dive, sets=[M, "carriage"]),
 dict(at="8:They", cam=((-6.8, -17.0, 5.2), (-1.4, -2, 3.2), 37, 2.6), to=((-6.0, -16.2, 5.1), (-1.2, -1.6, 3.3)), fx=hopin, sets=[M, HD, "carriage"]),
 dict(at="9", act={N: [dict(y=-.75, z=-.12, fly=-1.0, fry=-1.0, flz=.15, frz=.15, mouth="line", lid=.12, low=.05, brow=.6, lx=0, hlk="rest", hlx=-.55, hly=-1.45, hlz=1.7, hrk="rest", hrx=.55, hry=-1.45, hrz=1.7), (.30, .3, dict(lx=-.9)), (.80, .32, dict(lx=.9)), (1.35, .3, dict(lx=0, ly=-.1, lid=.3)), ("blink", 1.12, 1.8)], "r2": [dict(y=-2.0, z=1.42, turn=0, nod=-4), *nose(.3, 3), ("blink", .8)]}, cam=((0, -11.5, 4.4), (0, 0, 4.0), 38, 2.0), to=((0, -10.4, 4.4), (0, 0, 4.05)), light="inside", fx=ride, sets=["inside"]),
 dict(at="9:They", act={"farmer": [dict(y=3.6, x=.1, mouth="smile", lid=.4, low=.4, brow=.4, hlk="grip", hlx=-.62, hly=-1.35, hlz=2.55, hrk="grip", hrx=.62, hry=-1.35, hrz=2.55), *[(-.2 + .55 * j, .55, dict(tip=3.5 * (-1) ** j), "soft") for j in range(4)], ("blink", .9)]}, cam=((-.6, -11.0, 3.7), (0, 3, 3.2), 36, 2.4), to=((-.4, -10.2, 3.6), (0, 3, 3.2)), fx=feeding, sets=[M, "farm", FW, "armful"]),
 dict(at="10", act={"r1": [dict(turn=8, lid=.1, ly=.1), *nose(.15, 3), (.35, .22, dict(earl=34)), (.68, .25, dict(earl=4)), (.95, .3, dict(yaw=-10, lx=-.3, earr=-6, earl=-6)), ("blink", .75)]}, cam=((.3, -4.7, 1.35), (0, -.1, 1.28), 50, .9), to=((.2, -4.1, 1.3), (0, -.1, 1.25)), sets=[M]),
 dict(at="10:a#1", act={N: [dict(y=15, mouth="smile", lid=.4, gait=0, stride=.62, lift=.35, pump=.35), (0, 2.6, dict(y=9.4, gait=3.0), "lin")]}, cam=((0, -19.0, 1.0), (0, 10, 3.9), 46, 1.4, 31), sets=[M, "blades"]),
 dict(at="10:only", act={"saladman": [dict(y=9.4, gait=.2, stride=.62, lift=.35, sq=-.12), (0, .5, dict(sq=0)), (0, 2.1, dict(y=5.3, gait=2.6), "lin")]}, cam=((0, -19.0, 1.0), (0, 8, 3.7), 46, 1.4, 27), to=((0, -18.0, 1.0), (0, 6, 3.7), 52), sets=[M, "blades"]),
 dict(at="11", act={"r1": [dict(turn=0, lid=0, low=0, earl=-8, earr=-8, pupil=1.0), (.05, .28, dict(pupil=1.75, nod=-4, earl=-14, earr=-14)), (.08, 0, dict(mouth="open")), (.60, 0, dict(mouth="shut")), (.86, 0, dict(mouth="open")), (1.12, 0, dict(mouth="shut")), (1.36, 0, dict(mouth="open")), *nose(.45, 2)]}, cam=((0, -4.0, 1.15), (0, -.1, 1.22), 50, .9), to=((0, -3.1, 1.1), (0, -.1, 1.16)), ease="soft", sets=[M]),
 dict(at="12", cam=((3.2, -17, 6.8), (-.6, 5, 3.4), 38, 2.8), fx=driveoff, sets=[M, "carriage", HD]),
 dict(at="12:He", act={N: [dict(SIT, turn=6, mouth="line", lid=.38, low=.1, brow=.3, lx=-.1, ly=-.6, nod=12, hrk="grip", hrout=1, hrx=1.35, hry=-1.05, hrz=3.45, hlk="rest", hlx=-1.0, hly=-1.0, hlz=1.75), (.9, .5, dict(hrx=1.02, hry=-1.28, hrz=3.10)), (1.9, .5, dict(mouth="smile", low=.35)), (2.55, .45, dict(ly=.05, lx=0, nod=2, brow=.7)), (3.4, .45, dict(lid=.55, tip=5)), ("blink", 1.5, 3.1, 4.3)], "r1": [dict(x=-.80, y=-1.85, z=.62, turn=52, nod=-8, ly=.3), *[(1.1 + .24 * j, .22, dict(nod=-6 + 3 * (j % 2)), "soft") for j in range(16)], *[(1.1 + .24 * j, 0, dict(mouth="open" if j % 2 else "shut")) for j in range(16)], ("blink", .8, 2.4)]}, cam=((-1.0, -12.4, 3.1), (.15, -.5, 2.15), 42, 1.7), to=((-1.8, -17.0, 5.0), (.3, 0, 2.7)), fx=picnic, sets=[M, FW, "salad", "leaf"]),
]
def armful():
    with Set("armful") as S: S.ob = leafy(.85, 4); S.ob.location = (.1, 1.95, 2.35)
def leafset():
    with Set("leaf") as S: S.ob = leaf(1.0, stalk=.72)
PLACES.update(armful=armful, leaf=leafset)
_picnic = picnic
def picnic2(s, t, D, k):
    """the leaf's stalk runs through the fist, its tip reaches the rabbit's mouth, its face is turned to us"""
    _picnic(s, t, D, k); p = s.actors[N]; w = p.wrist[1]; bpy.context.view_layer.update(); B = p.body.matrix_world.to_3x3(); W = w.matrix_world; f = -W.to_3x3().col[2].normalized(); m = s.actors["r1"].skull.matrix_world @ Vector((0, -1.35, -.75)); d = (m - (W.translation + f * .3)).normalized()
    up = (f - d * f.dot(d)).normalized(); palm = d.cross(up); palm = palm if palm.z < 0 else -palm; w.rotation_euler = (B.inverted() @ Matrix((palm.cross(-up), palm, -up)).transposed()).to_euler(); w.scale = (-1, 1, 1); bpy.context.view_layer.update()
    o = SETS["leaf"].ob; o.location = w.matrix_world @ Vector((0, .20, -.215)) + d * .50; c = (s.cam.location - o.location).normalized() + Vector((0, 0, .7)); n = -(c - d * c.dot(d)).normalized(); o.rotation_euler = Matrix((n.cross(d), n, d)).transposed().to_euler()
SHOTS[-1]["fx"] = picnic2
