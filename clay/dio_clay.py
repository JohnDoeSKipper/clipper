"""Diogenes and Alexander, in clay."""
from sets import *
TIMES = "pilots/work/diogenes_four.json"
SUN = (.42, .72, -.78)
LIGHTS = dict(day=dict(sun=SUN, sunE=6.2, skyE=.78), back=dict(sun=(.42, .72, -.62), sunE=6.0, skyE=1.0, fill=((3.5, 5, 1.5), 700, "#ffe9cf", 6)), dream=dict(sun=(.3, .8, -.7), sky="#ffd9cc", skyE=.8), shade=dict(sun=SUN, sunE=6.2, skyE=1.45, sky="#b9dfe6"), room=dict(sun=(.30, .80, -.52), sunE=5.0, sky="#cfe6e4", skyE=.95), roomback=dict(sun=(.2, .8, -.5), sunE=3.2, sky="#cfe6e4", skyE=.8, fill=((2, 6, 2), 500, "#ffe6cc", 6)))
HEAD = (.1, -.2, 2.0)

def stick():
    with Set("stick") as S: S.ob = tube([(3.3, -1.6, .05), (3.05, -.4, 2.2), (2.75, 1.0, 4.9)], [.10, .085, .10], mat=clay("#7b5230", size=.7), name="stick"); tube([(2.78, .75, 4.65), (2.5, .5, 4.1), (2.55, .45, 3.5)], [.03, .03, .03], mat=clay("#e8d8b8", size=.4), name="string"); fuse([ball(.42, (2.55, .42, 3.15), (1, .8, 1.1), sub=4), ball(.2, (2.55, .42, 3.6), sub=3)], .04, 2, "bag", clay("#a8573a", size=.6), None, .03, .2)
def home():
    with Set("home") as S: box((2.6, 1.3, .16), (-1.2, -6.9, .10), clay("#7a8f4a", size=.8), "mat", r=.05, rot=(0, 0, .1)); o = turned([(.2, 0), (.42, .25), (.30, .5)], clay("#3f8f86", size=.6), "lamp", seg=36, thick=.06, lumps=.01); o.location = (-2.5, -3.6, .05)
def maphand():
    with Set("maphand") as S:
        S.e = empty("maphand"); sk = clay("#d59a70", sss=.1); h = hand("grip", sk, "maph", 1, 1.9); h.parent = S.e; tube([(0, 0, .05), (0, .02, 1.7)], [.30, .40], mat=sk, name="maparm", parent=S.e)
        tube([(0, .02, 1.05), (0, .03, 1.42)], [.42, .45], mat=clay("#c08a35", prints=.4, size=.8, rough=.36, shine=.8), name="mapband", parent=S.e); tube([(0, .03, 1.75), (0, .06, 3.4), (0, .1, 9.5)], [.66, .74, .95], mat=clay("#b5302a", size=.9), name="mapsleeve", parent=S.e)
def gold():
    """what the boss holds out: a contract and a bar of gold"""
    with Set("gold") as S: g = clay("#e6a92f", size=.6, prints=.2, rough=.34, shine=.9); S.ob = box((1.5, .62, .52), (.25, -3.25, 4.0), g, "bar", r=.10, rot=(.25, 0, .05)); box((1.1, .42, .06), (.25, -3.23, 4.29), clay("#c98a1e", size=.4), "stamp", r=.02, rot=(.25, 0, .05))
ACTORS = dict(diogenes=diogenes, alexander=alexander, you=modern, boss=boss, **{f"c{i}": (lambda i=i: citizen(i)) for i in range(5)}, **{f"s{i}": (lambda i=i: soldier(i)) for i in range(3)})
PLACES = dict(street=street, southsky=second_sky, sun=second_sky, map=warmap, palace=palace, riches=riches, office=office, window=office, shadow=blocker, stick=stick, home=home, maphand=maphand, gold=gold)

BED = dict(x=.1, y=-4.9, z=.80, pitch=-76, nod=30, lid=.45, low=.2, mouth="line", hlk="rest", hlx=-.42, hly=-.98, hlz=2.45, hl=(0, 40, 0), hrk="rest", hrx=.42, hry=-1.0, hrz=2.15, hr=(0, -40, 0), flp=-14, frp=12, flx=-.12, frx=.1)
SLEEP = {**BED, "lid": 1.0, "low": .1, "nod": 26, "tip": 8, "brow": -.1, "mouth": "smile"}
LAZY = {**BED, "hrk": "rest", "hrx": 1.15, "hry": .10, "hrz": 4.6, "hr": (0, 0, 0)}
ALEX = dict(x=-2.0, y=-6.6, turn=163, lid=.25, mouth="smile", brow=.3, hrk="fist", hrx=1.28, hry=-.42, hrz=2.45, hlk="fist", hlx=-1.28, hly=-.42, hlz=2.45, nod=12, lx=.12, ly=-.45, wind=.9)
def talk(a, b, *open_): return [(f"{a}", 0, {"mouth": "talk"})] if not open_ else open_
def flap(words, open="talk", shut="line", hold=.12):
    """the mouth opens on each of these words"""
    out = []
    for w in words: out += [(w, 0, {"mouth": open}), (w + f"+{hold}" if "+" not in w else w, 0, {"mouth": shut})]
    return out
def snore(k0=0): return [(k0 + .55 * i, .3, {"bob": .05 if i % 2 == 0 else 0, "nod": 23 if i % 2 == 0 else 27}, "soft") for i in range(8)]

def shadow_in(s, t, D, k): e = ease(min(1, max(0, (t - s.clock("2:shadow") + s.T[6] / 12 - .05) / .42)), "soft"); block(HEAD, SUN, 1.25 - 1.25 * e)
def in_shadow(s, t, D, k): block(HEAD, SUN, 0)
def shadow_out(s, t, D, k): e = ease(min(1, max(0, (t - .25) / .45)), "soft"); block(HEAD, SUN, -1.3 * e)
def flags(s, t, D, k):
    F = SETS["map"].flags; H = SETS["maphand"].e; n = 4; step = D / (n + .4); i = min(n - 1, int(t / step)); p = (t - i * step) / step; order = [2, 3, 4, 5]; a = Vector((6.5, -7, 3.2)) if i == 0 else F[order[i - 1]].location + Vector((0, 0, 2.9)); b = F[order[i]].location + Vector((.05, 0, 2.55)); q = ease(min(1, p / .45), "soft"); pos = a.lerp(b, q) + Vector((0, 0, math.sin(q * math.pi) * 1.2)); pos.z -= .15 if .45 <= p < .6 else 0; H.location = pos + Vector((.85, -.236, .471)) * .62; H.rotation_euler = (1.08, 0, 1.30)
    for j, f in enumerate(F): on = j < 2 or (j in order and order.index(j) < i) or (j in order and order.index(j) == i); f.scale = (1.7,) * 3 if on else (.001,) * 3
    if p < .45: F[order[i]].location, keep = F[order[i]].location, None; f = F[order[i]]; f.delta_location = pos - b + Vector((0, 0, 0))
    else: F[order[i]].delta_location = (0, 0, 0)
    for j in range(i): F[order[j]].delta_location = (0, 0, 0)
def dream(s, t, D, k):
    P = SETS["palace"]; e = ease(min(1, t / .4)); P.hold.scale = (e,) * 3; P.hold.location = (0, 0, .12 * math.sin(t * 2)); P.hold.rotation_euler = (0, 0, .25 - .12 * t)
    for i, o in enumerate(P.stars): q = abs(math.sin(k * .9 + i * 1.7)); o.scale = (q * 1.3,) * 3
def rain(s, t, D, k):
    R = SETS["riches"]; rnd = random.Random(5)
    for i, c in enumerate(R.fall): x, y, ph, sp = rnd.uniform(-2.3, 2.3), rnd.uniform(-.8, 1.6), rnd.uniform(0, 1), rnd.uniform(.9, 1.3); q = (t * sp * 1.1 + ph) % 1.0; c.location = (x, y, 9.5 - 8.4 * q * q - .6 * q); c.rotation_euler = (t * 7 + i, t * 5 + i * 2, i)
    for i, h in enumerate(R.hands): x, y, z, r = ((-3.0, -2.2, 2.6, .35), (-1.5, -3.2, 2.0, .15), (.2, -3.6, 1.7, 0), (1.7, -3.1, 2.1, -.18), (3.1, -2.1, 2.7, -.38))[i]; g = .28 * math.sin(k * .8 + i * 1.9); h.location = (x, y, z + g); h.rotation_euler = (math.pi - .15, r + .10 * math.sin(k * .7 + i), .3 * math.sin(i))
def desk_shadow(s, t, D, k): t0 = s.clock("11:somebody") - s.T[s.i25] / FPS if False else .55; e = ease(min(1, max(0, (t - t0) / .4)), "soft"); block((0, 0, 4.4), LIGHTS["room"]["sun"], 1.25 - 1.25 * e)
def desk_lean(s, t, D, k): block((1.15, 0, 4.4), LIGHTS["room"]["sun"], 0)

D1, A1 = "diogenes", "alexander"
CROWD = {f"c{i}": [dict(x=-11.0 + 2.15 * i, y=4.6 + (i % 2) * .7, turn=(18, 10, 4, 0, -6)[i], lid=.3, brow=.3, mouth="line", lx=.5, ly=.1, hlk="rest", hrk="rest"), (.15 + .13 * i, .42, dict(bow=52, nod=14, ly=.7, lid=.5, hlx=-.5, hly=-1.35, hlz=2.0, hrx=.5, hry=-1.35, hrz=2.0)), ("blink", .1 + .3 * i)] for i in range(5)}
GUARD = {f"s{i}": [dict(x=4.2 + 2.3 * i, y=1.2 - .5 * (i == 1), turn=-14 - 4 * i, lid=.35, mouth="line", hlk="fist", hlx=-1.15, hly=-.5, hlz=2.3, hrk="fist", hrx=1.15, hry=-.5, hrz=2.3)] for i in range(3)}
LAUGH = {n: [dict(v[0], mouth="laugh", lid=.86, low=.55, brow=.5, nod=-14, hlk="open", hlx=-.45, hly=-1.05, hlz=2.35, hrk="fist", hrx=.55, hry=-1.05, hrz=2.2)] + [(.17 * j + .05 * i, .16, dict(bob=.10 if j % 2 else -.05, nod=-20 if j % 2 else -9, tip=5 * (-1) ** (j // 2 + i)), "soft") for j in range(16)] for i, (n, v) in enumerate(GUARD.items())}
FACE = ((-1.75, -6.1, 7.6), (.1, -.35, 2.05), 68, .9)
NEAR = ["street", "shadow"]; BACK = ["street", "southsky", "sun"]
SHOTS = [
 dict(at="0", act={D1: [SLEEP, *snore()]}, cam=FACE, to=((-1.6, -5.8, 7.2), (.1, -.35, 2.05)), sets=["street"]),
 dict(at="0:sleeping", act={D1: [SLEEP, *snore(.2)]}, cam=((-7.2, -17, 5.2), (.2, -1.4, 2.7), 43, 2.2), to=((-6.6, -15.6, 4.9), (.2, -1.4, 2.7)), sets=["street", "stick", "home"]),
 dict(at="1", act={D1: [SLEEP, (.40, .17, dict(hry=-1.55, hrz=2.25)), (.58, .12, dict(hry=-1.0, hrz=2.1)), (.78, .17, dict(hry=-1.5, hrz=2.2)), (.96, .12, dict(hry=-1.0, hrz=2.1))]}, cam=((-3.0, -9.4, 6.2), (.1, -2.7, 1.7), 58, 1.1), sets=["street"]),   # he pats his cloak, twice
 dict(at="1:stick", act={D1: [SLEEP]}, cam=((-.6, -9.5, 3.6), (2.8, .2, 3.0), 52, 1.0), sets=["street", "stick"]),
 dict(at="1:big", act={D1: [SLEEP, *snore()]}, cam=((8.6, -13.5, 7.4), (.2, 1.0, 2.6), 41, 2.0), to=((7.6, -12.4, 6.6), (.2, 1.0, 2.6)), sets=["street", "stick", "home"]),
 dict(at="1:The", act={D1: [dict(SLEEP, nod=34), (.1, .2, dict(flp=-30, frp=20)), (.45, .2, dict(flp=10, frp=-16)), (.8, .2, dict(flp=-24, frp=18)), (1.15, .2, dict(flp=4, frp=-6))]}, cam=((.1, -15.5, 3.0), (.1, -2.5, 2.3), 50, 1.6), to=((.1, -14.3, 2.9), (.1, -2.5, 2.3)), sets=["street", "home", "stick"]),
 dict(at="2", act={D1: [SLEEP, ("2:shadow+.75", .25, dict(lidr=.30, brow=-.1, browr=.6, mouth="line", lx=-.30, ly=.45, nod=30, tip=2)), ("2:face", .2, dict(lx=-.45, ly=.6))]}, cam=((-1.55, -5.4, 6.6), (.1, -.35, 2.05), 72, .9), light="shade", fx=shadow_in, sets=NEAR),
 dict(at="3", act={A1: [dict(ALEX, brow=.1, hlk="fist")]}, cam=((1.0, .4, 1.7), (-1.8, -6.2, 4.5), 37, 2.2), to=((.8, -.1, 1.9), (-1.8, -6.2, 4.6)), halo=((-1.95, -6.4, 5.75), 1.45, 46), light="back", sets=BACK),
 dict(at="3:Twenty", act={A1: [dict(ALEX, nod=6, lx=.2, ly=-.2, mouth="smile", yaw=10), (.35, .25, dict(brow=.9, browr=.2, yaw=-4, tip=-6)), (.95, .25, dict(mouth="grin", lid=.4, low=.4)), ("blink", .75)]}, cam=((-.3, -.9, 5.1), (-2.08, -6.6, 5.55), 60, 1.0), halo=((-1.95, -6.4, 5.75), 1.7, 46), light="back", sets=BACK),
 dict(at="3:about", cam=((1.6, -7.4, 13.6), (1.7, .5, .6), 35, 2.2), to=((1.9, -6.6, 12.6), (2.0, .7, .6)), fx=flags, sets=["map", "maphand"]),
 dict(at="4", act=CROWD, cam=((-4.6, -10.5, 4.6), (-6.7, 4.8, 3.0), 40, 2.0), sets=["street"]),
 dict(at="4:Only", act={D1: [dict(LAZY, lid=.55, ly=.35, lx=-.4, mouth="grump"), (.35, .2, dict(hlx=-.25, hlz=2.2)), (.55, .2, dict(hlx=-.5, hlz=2.5)), (.75, .2, dict(hlx=-.25, hlz=2.2)), (.95, .2, dict(hlx=-.5, hlz=2.5)), ("blink", 1.1)]}, cam=((3.6, -10.5, 8.4), (.1, -2.3, 1.9), 46, 1.5), sets=["street", "home"]),
 dict(at="5", act={A1: [dict(ALEX, mouth="smile", nod=14), ("5:Ask-.15", .3, dict(hlk="open", hlx=-1.75, hly=-1.0, hlz=3.9, hrk="open", hrx=1.75, hry=-1.0, hrz=3.9, brow=.8)), *flap(["5:Ask", "5:me", "5:for"], shut="smile")]}, cam=((1.0, .1, 3.2), (-1.9, -6.4, 4.6), 40, 1.8), halo=((-1.95, -6.4, 5.75), 1.5, 46), light="back", sets=BACK),
 dict(at="5:anything", act={A1: [dict(ALEX, drape=1, hlk="open", hlx=-1.75, hly=-1.0, hlz=3.7, hrk="open", hrx=1.75, hry=-1.0, hrz=3.7)], D1: [dict(LAZY, lid=.5, lidr=.5, lx=-.35, ly=.5, mouth="line", brow=.1)]}, cam=((-6.4, -12.6, 7.6), (-.6, -2.6, 2.7), 41, 1.4, 11.5), sets=["street", "home"]),
 dict(at="6", cam=((0, -17, 4.2), (0, 0, 2.3), 48, 2.5), light="dream", fx=dream, sets=["palace"]),
 dict(at="7", act={D1: [dict(LAZY, lid=.42, lx=-.40, ly=.55, mouth="line", nod=32, brow=.2, angry=.1), ("7:Yes", 0, dict(mouth="talk")), ("7:Yes+.25", 0, dict(mouth="line")), ("7:says", .25, dict(lid=.55, tip=5)), ("blink", "7:says")]}, cam=((-1.4, -5.6, 6.7), (.1, -.35, 2.0), 70, .9), light="shade", fx=in_shadow, sets=NEAR),
 dict(at="7:Move", act={D1: [dict(LAZY, lid=.35, lx=-.40, ly=.55, mouth="talk", angry=.5, hlk="stop", hlx=-1.35, hly=-1.75, hlz=2.65, hl=(-50, 0, 20)), (.18, .16, dict(hlx=-2.15, hlz=2.95)), (.36, .16, dict(hlx=-1.3, hlz=2.6, mouth="line")), (.54, .16, dict(hlx=-2.15, hlz=2.95)), (.72, .16, dict(hlx=-1.3, hlz=2.6)), *flap(["7:You're", "7:my"]), ("7:sun", 0, dict(mouth="oh")), ("7:sun+.25", 0, dict(mouth="grump"))]}, cam=((-2.2, -9.6, 6.6), (-.45, -1.0, 2.4), 47, 1.2), light="shade", fx=in_shadow, sets=NEAR),
 dict(at="7.end", act={A1: [dict(ALEX, nod=10, mouth="smile", lid=.25), (.12, .2, dict(mouth="line", brow=1.0, lid=.02, low=0)), ("blink", .45, .8)]}, cam=((-.3, -.9, 5.1), (-2.08, -6.6, 5.55), 60, 1.0), halo=((-1.95, -6.4, 5.75), 1.7, 46), light="back", sets=BACK),
 dict(at="8", act=LAUGH, cam=((2.4, -11, 4.2), (6.2, .6, 3.6), 42, 1.8), sets=["street"]),
 dict(at="8:Alexander", act={A1: [dict(ALEX, nod=14, mouth="line", lid=.35, brow=.1, lx=.1, ly=-.5, angry=-.3), (.5, .3, dict(tip=6)), ("blink", .8)]}, cam=((-.2, -1.2, 4.7), (-2.2, -6.6, 5.35), 58, 1.0), to=((-.45, -1.9, 4.85), (-2.25, -6.6, 5.4)), halo=((-1.95, -6.4, 5.75), 1.7, 46), light="back", sets=BACK),
 dict(at="9", act={A1: [dict(ALEX, x=-1.6, y=-6.2, turn=-60, nod=0, mouth="line", lx=0, ly=0, hlz=2.2, hrz=2.2), *[(.0 + .26 * j, .26, dict(x=-1.6 - .55 * (j + 1), y=-6.2 - .32 * (j + 1), bob=.10 if j % 2 else -.02, lean=3 * (-1) ** j, fly=-.5 if j % 2 else .4, fry=.4 if j % 2 else -.5, flz=.25 if j % 2 else 0, frz=0 if j % 2 else .25), "soft") for j in range(5)], (1.45, .3, dict(yaw=62, fly=0, fry=0, flz=0, frz=0, lean=0, lx=.5, ly=-.1, brow=.5, tip=6)), *flap(["9:Alexander", "9:he", "9:says"], shut="line")], D1: [dict(LAZY, lid=.6, mouth="line")]}, cam=((2.2, -19.0, 5.0), (-3.0, -6.4, 3.6), 43, 2.4), sets=["street", "home"]),
 dict(at="9:want-.25", act={D1: [dict(LAZY, lid=.5, lx=-.3, ly=.5, mouth="line", nod=30), (.45, .3, dict(lid=.75, low=.5, mouth="smile", brow=.4)), (.85, .3, dict(lid=1.0, tip=6))]}, cam=((-1.6, -5.7, 7.0), (.1, -.35, 2.05), 66, .9), fx=shadow_out, sets=NEAR),
 dict(at="10", cam=((0, -13.5, 4.4), (0, 0, 2.9), 46, 1.6), to=((0, -12.6, 4.2), (0, 0, 2.9)), fx=rain, sets=["riches"]),
 dict(at="10:Except", act={D1: [dict(LAZY, lid=1.0, mouth="smile", tip=5), *[(.35 * j, .2, dict(flp=-30 if j % 2 else 6), "soft") for j in range(9)]]}, cam=((6.2, -14.8, 5.4), (.2, -1.3, 2.6), 44, 2.0), to=((5.4, -13.6, 5.0), (.2, -1.3, 2.6)), sets=["street", "home", "stick"]),
 dict(at="11", act={"you": [dict(y=.1, z=.1, lid=.4, ly=-.55, nod=14, mouth="line", hlk="rest", hlx=-.62, hly=-1.75, hlz=2.75, hrk="rest", hrx=.62, hry=-1.75, hrz=2.75), *[(.14 * j, .1, dict(hlz=2.75 + .10 * (j % 2), hrz=2.85 - .10 * (j % 2))) for j in range(5)], (.85, .22, dict(nod=0, ly=.45, lid=.12, brow=.7, mouth="line"))]}, cam=((-1.8, -12.8, 5.2), (0, -.4, 4.0), 50, 1.5), light="room", fx=desk_shadow, sets=["office", "shadow"]),
 dict(at="11:offers", act={"boss": [dict(x=.3, y=-5.6, turn=176, z=-.2, mouth="grin", lid=.3, brow=.5, ly=-.4, nod=10, hlk="grip", hlx=-.95, hly=-1.6, hlz=3.5, hrk="grip", hrx=.95, hry=-1.6, hrz=3.5), (.25, .3, dict(hly=-1.95, hry=-1.95, hlz=4.0, hrz=4.0)), (.7, .25, dict(tip=7, brow=.9))]}, cam=((.5, .9, 5.5), (.3, -5.6, 5.0), 40, 2.0), halo=((.3, -5.5, 5.9), 1.35, 40), sunset="window", light="roomback", sets=["office", "window", "gold"]),
 dict(at="11:check", act={"you": [dict(y=.1, z=.1, lid=.3, ly=.45, nod=-2, mouth="line", brow=.2, hlk="rest", hlx=-.8, hly=-1.6, hlz=2.75, hrk="rest", hrx=.8, hry=-1.6, hrz=2.75), (.25, .35, dict(lean=-13, x=-.60, tip=-14, lx=.55, brow=.8, browr=.2, lid=.15)), ("11:front", .3, dict(mouth="smile", lid=.4, low=.4)), ("blink", "11:standing")]}, cam=((-1.6, -12.4, 5.1), (-.75, -.4, 4.1), 50, 1.4), light="room", fx=desk_lean, sets=["office", "shadow"]),
 dict(at="11.end+.45", act={D1: [dict(LAZY, lid=.45, mouth="smile", lx=-.25, ly=.35, nod=34), (.6, .25, dict(lidr=1.0, lid=.45)), (1.0, .25, dict(lid=1.0, lidr=1.0, tip=7)), *[(1.0 + .3 * j, .2, dict(flp=-30 if j % 2 else 6), "soft") for j in range(9)]]}, cam=((-3.4, -13.6, 5.4), (.1, -1.6, 2.6), 47, 1.8), to=((-4.6, -17.6, 6.6), (.2, -.6, 3.4)), sets=["street", "home", "stick"]),
]
