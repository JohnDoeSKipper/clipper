"""How the puppets of the ring and of Beethoven move, for nothing: real stop-motion. Every shot is one picture and a few poses; each pose is held for some twelfths of a second.

python looks/moves.py <out.json> <ring|beethoven> [shots]      drawings for looks/draw.txt: one for every drawn pose that is not home yet, of the shots whose first picture is there
A pose is a sentence = the picture model draws the finished picture again with only this difference, or E(...) = only the eyes move, made by code (looks/eyes.py).
looks/boxes.json: {"r02": {"*": [x0, y0, x1, y1], "hide": null}} = only this part of the first picture is drawn again (a third of the time, and the rest cannot change); "*" = for all poses of the shot, null = the whole picture
A shot: ({pose: what is different from the first picture}, "how long each pose stays, in twelfths of a second"). "-" is the first picture, a/b is halfway between a and b, a+b both at once, the last one stays until the cut.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); IN = f"{HERE}/in"
SAME = "Exactly the same picture again: the same clay puppets, the same faces, the same clothes and things, the same camera, the same light, the same background, nothing else has moved. Only one thing is different: "
SAME_T = "Exactly the same picture again: the same clay things, the same shapes and colours, the same camera, the same light, the same background, nothing else has moved. There is no face, no doll and no person in the picture. Only one thing is different: "      # for pictures without a face: with the words above, the model puts puppets into them
CLAY = " Handmade clay stop-motion, sharp, no text."
def E(x=None, y=None, lid=0, who=None, tilt=0, dx=0, dy=0):
    """the eyes: x -1 = far left, 1 = far right, y -1 = up, 1 = down, None = as they are; lid 0 = open, 1 = shut; who = which eyes (numbers from looks/eyes.json); tilt, dx, dy = the head leans and moves a little with them"""
    return {"look": [x, y] if (x, y) != (None, None) else None, "lid": lid, "who": who, "tilt": tilt, "dx": dx, "dy": dy}

PRINTS = [[(175, 1000), (200, 972), (245, 953), (284, 955), (304, 978), (324, 996), (322, 1030), (300, 1042), (312, 1075), (316, 1110), (300, 1152), (262, 1184), (225, 1186), (203, 1150), (183, 1080), (174, 1030)], [(370, 960), (393, 933), (440, 928), (482, 943), (508, 985), (512, 1040), (508, 1090), (487, 1134), (450, 1154), (420, 1142), (386, 1095), (382, 1060), (398, 1040), (376, 1000)], [(302, 838), (318, 808), (355, 793), (397, 798), (416, 830), (408, 862), (386, 888), (345, 896), (320, 877), (314, 855)], [(314, 740), (333, 723), (365, 718), (398, 733), (401, 755), (387, 778), (355, 785), (333, 772)], [(316, 690), (333, 674), (365, 671), (387, 688), (379, 704), (345, 714), (323, 706)]]      # outlines of the footprints in r17
HAND_24 = [[(38, 655), (52, 648), (205, 818), (262, 850), (302, 868), (302, 890), (322, 935), (348, 985), (338, 988), (300, 962), (262, 985), (180, 990), (140, 962), (134, 915), (160, 862), (190, 842)]]      # the hand and the pen in r24
PEOPLE_20 = [(83, 315, 40), (170, 308, 40), (258, 318, 40), (362, 305, 42), (475, 335, 40), (550, 305, 36), (625, 310, 40), (65, 535, 40), (145, 515, 42), (253, 520, 42), (355, 520, 42), (465, 525, 44), (565, 520, 42), (650, 535, 38), (85, 725, 36), (165, 715, 36), (245, 715, 36), (352, 710, 40), (455, 715, 38), (540, 715, 38), (635, 730, 36), (55, 785, 32), (245, 785, 34), (455, 780, 36), (665, 790, 34), (20, 830, 44), (140, 830, 40), (240, 845, 46), (355, 810, 44), (480, 835, 42), (585, 835, 40), (700, 845, 44), (100, 915, 66), (355, 910, 66), (605, 915, 66)]      # heads in b20: x, y, how big with their arms
PEOPLE_30 = [(80, 305, 30), (145, 295, 30), (205, 305, 30), (280, 305, 30), (350, 310, 28), (400, 300, 28), (455, 305, 30), (517, 303, 30), (580, 298, 32), (640, 300, 28), (25, 395, 36), (95, 385, 38), (185, 385, 38), (278, 390, 36), (360, 390, 36), (430, 395, 34), (510, 385, 40), (582, 395, 36), (660, 400, 40), (45, 630, 46), (125, 635, 44), (215, 635, 44), (355, 610, 54), (478, 630, 48), (570, 640, 44), (660, 650, 44), (125, 845, 28), (215, 840, 28), (480, 855, 30), (620, 850, 28), (60, 890, 42), (165, 890, 42), (275, 885, 38), (560, 885, 50), (655, 900, 44), (85, 945, 42), (170, 960, 40), (255, 950, 42), (360, 920, 50), (455, 935, 42), (55, 1075, 46), (160, 1085, 46), (258, 1080, 46), (357, 1085, 44), (463, 1085, 48), (562, 1080, 46), (662, 1060, 46)]
CLOTHS_30 = [(95, 292, 16), (170, 285, 18), (228, 285, 16), (305, 285, 16), (420, 285, 16), (475, 285, 18), (538, 285, 18), (118, 360, 18), (157, 373, 16), (222, 362, 18), (328, 370, 14), (455, 370, 18), (540, 368, 16), (633, 370, 18), (80, 605, 18), (160, 600, 18), (240, 588, 18), (402, 590, 20), (518, 595, 20), (690, 605, 16), (97, 857, 18), (20, 905, 18), (202, 862, 18), (225, 890, 14), (117, 915, 16), (322, 950, 18), (405, 847, 18), (425, 928, 16), (500, 895, 16), (30, 1040, 18), (137, 1045, 20), (193, 1055, 16), (237, 1045, 20), (306, 1052, 18), (428, 1045, 18), (545, 1040, 20), (588, 1040, 14), (645, 1030, 20)]
PEOPLE_31 = [(45, 600, 40), (110, 660, 46), (195, 640, 44), (165, 580, 34), (30, 690, 44), (190, 750, 40), (490, 580, 36), (575, 610, 38), (595, 670, 46), (660, 600, 40), (690, 650, 40), (625, 760, 44)]
CLOTHS_31 = [(15, 540, 28), (78, 520, 28), (158, 515, 28), (210, 520, 24), (115, 580, 28), (232, 605, 28), (22, 620, 24), (90, 762, 28), (575, 525, 28), (652, 535, 28), (605, 575, 18), (478, 605, 24), (525, 645, 28), (562, 742, 28)]
MAN_31 = [(210, 470), (214, 560), (262, 600), (205, 690), (140, 900), (150, 970), (240, 1010), (240, 1110), (470, 1110), (470, 1010), (545, 970), (560, 890), (500, 690), (460, 600), (495, 560), (498, 470)]      # the man in front in b31
def T(do, **k):
    """a small thing that moves by code (looks/tricks.py)"""
    return {"do": do, **k}

RING = {
    "r01": ({"off": "the ring has come off the grey finger, the two orange fingers hold it a little higher, in the air above the tip"}, "-:5 -/off:1 -:3 off:1 off:20"),
    "r02": ({"left": E(-.85, .1), "right": E(.85, .1), "down": E(0, .8, .25), "half": E(.4, .6, .5), "shut": E(lid=1)}, "-:4 left:5 right:5 shut:1 -:30"),
    "r03": ({"hop": "the three sheep and the shepherd have all hopped one step away from the black crack"}, "-:7 -/hop:1 hop:30"),
    "r04": ({"down": E(0, .85), "shut": E(lid=1)}, "-:3 down:5 shut:1 -:30"),
    "r05": ({"door": E(-.75, .8), "shut": E(lid=1), "scratch": "the fingers of his raised hand have moved a little higher into his hair", "bend": "he has bent forward and down to the left, his face is now right in front of the small square door in the belly of the horse and he looks into it, both hands rest on his knees"}, "-:4 scratch:2 -:2 scratch:2 -:2 shut:1 door:30"),
    "r06": ({"open": "the small door stands wide open, inside it is pitch black, and the fist is held a little away from it"}, "-:4 open:30"),
    "r07": ({"web": "a small round brown clay spider with eight legs sits in the middle of the cobweb"}, "-:14 web:30"),
    "r08": ({"fist": "the hand is closed to a fist around the ring"}, "-:5 -/fist:1 fist:30"),
    "r09": ({"left": E(-.85, 0, 0, [0, 1]), "right": E(.85, 0, 0, [0, 1]), "blink": E(lid=1, who=[3])}, "left:5 right:5 right+blink:1 right:30"),
    "r10": ({"a": "the clay flames of the camp fire have another shape and lean to the left", "b": "the clay flames of the camp fire have another shape, higher and narrower"}, "-:2 a:2 b:2 -:2 a:2 b:2 -:2 a:2 b:2 -:2 a:2 b:2 -:2 a:2 b:2 -:2 a:2 b:2"),
    "r11": ({"side": "the ring has been turned a quarter of a circle, the green stone now sits at the side of the finger", "under": "the ring has been turned round, on top of the finger there is only the plain narrow gold band, the green stone cannot be seen any more"}, "-:5 side:4 under:30"),
    "r12": ({"half": "the four fingers are bent half way over the palm"}, "-:14 half:30"),
    "r13": ({"nod": "the old man's pointing hand in front is lifted higher and its finger points up", "down": E(0, .85, .2), "us": E(0, 0)}, "-:5 nod:7 -:30"),
    "r14": ({"jump": "the old man leans back in surprise, his eyebrows raised high", "slide": E(-.85, 0), "shut": E(lid=1)}, "-:2 jump:9 -:30"),
    "r15": ({"shut": E(lid=1), "half": E(lid=.55), "side": E(.85, 0, .2, tilt=2), "us": E(0, 0, .3), "grin": "one corner of his small mouth is raised a little to a tiny crooked smile"}, "-:7 half:1 shut:1 half:1 side:7 us:5 grin+us:30"),
    "r16": ({"side": E(.85, 0), "down": E(0, .8), "shut": E(lid=1)}, "-:8 side:9 shut:1 -:30"),
    "r17": ({f"p{n}": T("appear", places=PRINTS, n=n, grain=(352, 1050)) for n in range(5)}, "p0:3 p1:3 p2:3 p3:3 p4:3 -:30"),
    "r18": ({"ajar": "the red door stands half open, behind it is darkness", "wide": "the red door stands wide open, both wings are turned to the inside, behind the door frame is only darkness", "left": E(.8, 0, 0, [0, 1]), "right": E(-.8, 0, 0, [2, 3]), "both": E(None, None)}, "-:3 ajar:2 wide:5 wide+left:4 wide+right:30"),
    "r19": ({"side": E(.9, 0, tilt=2, dx=.05), "shut": E(lid=1), "bulge": "the yellow curtain has a big bulge, as if somebody stood behind it"}, "-:6 shut:1 -:3 side:7 bulge+side:30"),
    "r20": ({n: T("lean", flames=[(65, 545, 613, 13), (183, 551, 606, 14), (683, 559, 622, 13)], by=by) for n, by in dict(a=(22, 0, 0), b=(10, 24, 0), c=(-6, 8, 0), d=(0, -5, 20), e=(0, 0, 16)).items()}, "-:1 a:2 b:2 c:2 d:2 e:1 -:30"),
    "r21": ({"side": E(-.9, 0)}, "-:3 side:30"),
    "r22": ({"shut": E(lid=1), "side": E(.85, .1), "us": E(0, .3), "slip": "the big gold crown has slipped down and sits crooked over one of his eyebrows"}, "-:6 side:6 shut:1 us:7 slip:30"),
    "r23": ({"up": E(0, -.9), "side": E(.6, 0), "down": E(0, .8)}, "-:6 up:7 side:30"),
    "r24": ({"write": T("nudge", parts=[HAND_24], by=[(145, 950, 2.4, -7, 3)]), "write2": T("nudge", parts=[HAND_24], by=[(145, 950, -1.6, 8, 1)]), "down": "his head is bent and he looks down at the scroll", "turn": "his head is turned to the left", "shut": E(lid=1)}, "down:2 down+write:2 down+write2:2 down+write:2 down:2 down+write2:2 down:3 -:8 shut:1 -:5 turn:30"),
    "r25": ({n: T("roll", thing=[(361 + 107 * math.cos(t / 36 * math.pi), 668 + 114 * math.sin(t / 36 * math.pi)) for t in range(72)], foot=(361, 781), by=by, r=113) for n, by in dict(a=-16, b=13, c=-7, d=3).items()}, "-:2 a:2 b:2 c:2 d:1 -:30"),
    "r26": ({"look": E(-.4, .85, .2, tilt=-1.5, dy=.04), "us": E(0, 0, .3), "shut": E(lid=1), "grin": "one corner of his mouth is raised in a small crooked smile"}, "look:8 us:5 shut:1 us:3 grin+us:30"),
    "r27": ({"look": E(-.4, .85, .2, tilt=-1.5, dy=.04), "us": E(0, 0, .25), "grin": "one corner of his mouth is raised in a small crooked smile"}, "look:6 us:4 grin+us:30"),
    "r28": ({"look": E(.85, 0, 0, [0, 1]), "back": E(-.85, 0, 0, [2, 3])}, "-:3 look:3 look+back:30"),
    "r29": ({n: T("sink", heaps=[(34, 346, 768, 996), (358, 682, 772, 994)], k=k, up=up, ground=[(-9, 846), (70, 786), (180, 762), (694, 758), (694, 1008), (-9, 1008)], corner=[(0, 799), (350, 796), (703, 789)]) for n, k, up in (("a", (1.35, 1.4), (520, 430)), ("b", (1.3, 1.35), (190, 120)), ("c", (.8, .78), (0, 0)), ("d", (1.1, 1.08), (0, 0)))}, "a:1 b:1 c:2 d:2 -:30"),
    "r30": ({"down": E(0, .8, .45), "shut": E(lid=1), "side": E(.8, .1)}, "down:7 shut:1 -:5 side:30"),
    "r31": ({"back": "the red car has rolled away to the left, there is a gap between the two cars now, and only half of the red car can be seen"}, "-:7 -/back:1 back:30"),
    "r32": ({"us": E(-.3, 0), "shut": E(lid=1), "low": "he has slid far down in his seat: only his hair, his eyebrows and his eyes can still be seen above the lower edge of the car window, his hands still hold the wheel"}, "-:2 us:5 shut:1 -:1 low:30"),
    "r33": ({"up": "the thumb has moved up to the upper edge of the screen"}, "-:3 up:2 -:3 up:2 -:3 up:30"),
    "r34": ({"down": E(.25, .9, .25, dy=.05), "side": E(.9, .3, tilt=2), "shut": E(lid=1)}, "down:7 side:6 shut:1 down:30"),
    "r35": ({"coins": E(.6, .85, .1, [0, 1]), "sees": E(-.35, .7, 0, [2, 3], dy=.03), "away": E(.75, -.55, .15, [2, 3], tilt=3)}, "coins:3 coins+sees:4 coins+away:30"),
    "r36": ({"fist": "the fingers are closed tightly around the coins, only two coins stick out between them"}, "-:14 -/fist:1 fist:30"),
    "r37": ({"step": "he has taken the next step: his left foot stands on the ground now, and his right foot is lifted behind him, so that we see its sole", "far": "he has walked further away from us, he is smaller now and stands higher up in the picture"}, "-:4 step:4 -:4 step:3 far:30"),
    "r38": ({"turn": E(None, .85, tilt=3, dy=.08)}, "-:3 turn:6 -:30"),
    "r39": ({"half": "the fingers are bent half way over the palm"}, "-:14 half:30"),
    "r40": ({"left": E(-.9, .1, 0, [2, 3], tilt=-1.5), "right": E(.9, .1, 0, [2, 3], tilt=1.5), "shut": E(lid=1, who=[2, 3])}, "-:8 left:6 -:5 shut:1 -:30"),
    "r41": ({"left": E(-.85, 0, .2, tilt=-2), "down": E(0, .8, .4, dy=.05), "shut": E(lid=1)}, "-:4 left:6 shut:1 down:30"),
    "r42": ({"back": "the hand is turned round, so that we see the back of the hand and the fingernails"}, "-:18 back:12 -:30"),
}

BEETHOVEN = {
    "b01": ({"down": "the hand is lower and the white stick points down to the left", "side": "the white stick points far to the right"}, "-:3 down:3 -:3 side:3 -:2 down:30"),
    "b02": ({"left": "both his arms are swung to the left side of the picture", "low": "both his arms are down in front of his belly, the hands close together"}, "left:3 low:2 -:3 low:2 left:3 low:2 -:30"),
    "b03": ({"bow": "the bows of the violins are pulled further down", "left": E(-.6, 0), "right": E(.7, 0), "down": E(0, .8)}, "-:3 bow:3 -:3 bow:3 left:7 right:30"),
    "b04": ({"half": E(lid=.55), "shut": E(lid=1), "side": E(.85, 0, .36, tilt=2.5, dx=.03), "us": E(0, 0, .34)}, "-:6 half:1 shut:1 half:1 side:7 us:30"),
    "b05": ({"next": "the hand with the feather has moved further to the right, and there is one more black note on the sheet"}, "-:4 next:5 -/next:1 next:30"),
    "b06": ({"bow": "the violin bow has moved further down", "look": E(.85, 0)}, "-:3 bow:3 -:3 bow:3 -:3 bow:3 look:30"),
    "b07": ({"walk": "the people have each gone one step further up the stairs, and the carriage has rolled forward a little"}, "-:5 walk:5 -:0 walk:30"),
    "b08": ({"up": "he has lifted the flat hand on the left off the music: this hand hangs in the air now, as high as his cream scarf, with the palm down, and the top sheet of music below it lies free", "blink": E(lid=1, who=[2, 3]), "help": E(.05, .1, who=[2, 3])}, "-:3 up:3 blink:2 -:3 up:3 blink:1 -:30"),
    "b09": ({f"c{n}": T("candles", flames=[(393, 247, 283, 11), (302, 248, 282, 10), (264, 271, 299, 10), (442, 270, 299, 10), (337, 281, 312, 8)], n=n, torch=(330, 760, 520), dark=.6) for n in range(5)}, "c0:3 c1:2 c2:2 c3:2 c4:2 -:30"),
    "b10": ({"side": E(.9, -.1, .1, [0, 1]), "they": E(.7, .4, 0, [2, 3, 4]), "shut": E(lid=1, who=[0, 1])}, "-:9 shut:1 side:8 -:30"),
    "b11": ({"eye": "his finger now points at his own eye, and the eye is wide open"}, "-:8 eye:30"),
    "b12": ({"swing": "both arms of the man in front are swung over to the left side", "sign": "the man behind has bent his raised finger, his hand is a little lower", "him": E(-.75, .5, 0, [0, 1]), "us": E(0, 0, .25, [0, 1])}, "-:3 swing:3 sign:3 swing:3 him:5 swing+him:3 sign+him:3 swing+us:3 us:3 sign+us:3 swing+us:30"),
    "b14": ({"us": E(0, 0, .3), "side": E(.85, 0, .3), "shut": E(lid=1), "low": "he is bent down lower, his forehead nearly touches the floor"}, "-:3 low:6 -:3 us:30"),
    "b15": ({"half": "the big page stands straight up in the air, half turned", "flat": "the big page has been turned and lies flat on the other side"}, "-:5 half:2 flat:30"),
    "b16": ({"off": "the bow is lifted off the strings and hangs in the air above the violin"}, "-:3 -/off:1 off:30"),
    "b17": ({"left": "the man in front has swung both his arms over to the left side of the picture, both hands are on the left now", "low": "the man in front has both his arms down in front of his belly, the two fists close together"}, "-:3 low:2 left:3 low:2 -:3 low:2 left:30"),
    "b18": ({"left": "the small man on the box has swung both arms to the left", "low": "the small man on the box has let both arms down"}, "-:4 left:4 low:3 left:4 -:4 low:3 left:4 -:30"),
    "b19": ({"shut": E(lid=1), "lean": E(lid=1, tilt=3, dx=.05), "back": E(lid=1, tilt=-3, dx=-.05), "wave": "the hand with the white baton is a little higher and further to the left"}, "shut:4 wave+lean:5 shut:3 wave+back:5 wave+lean:30"),
    "b20": ({n: T("crowd", people=PEOPLE_20, step=i) for i, n in enumerate("abcd")}, "a:2 b:2 c:2 d:2 " * 8 + "a:9"),
    "b21": ({"shut": "all three mouths are closed", "fist": "the officer on the left has lifted one fist high above his cap"}, "-:3 shut:2 fist:4 shut:2 fist:30"),
    "b22": ({"read": E(-.5, .8, .3), "on": E(.35, .85, .3), "crowd": "all the little people far behind have lifted their arms higher", "finger": "his pointing finger has moved further to the right along the line of notes"}, "read:3 crowd+read:3 read:3 crowd+on:3 on:3 crowd+finger+on:3 finger+on:3 crowd+finger+on:30"),
    "b23": ({"left": E(-.85, 0), "right": E(.85, .1, tilt=2.5), "shut": E(lid=1), "us": E(0, 0)}, "-:6 left:6 right:6 shut:1 us:30"),
    "b24": ({"bare": "the lilac dress and the lilac shoes are gone: on the left there is only the empty wooden floor and the red curtain behind it", **{f"w{i}": T("come", empty="b24_2_bare", dx=dx, dy=dy) for i, (dx, dy) in enumerate(((-300, 0), (-225, -8), (-150, 0), (-90, -8), (-40, 0), (-12, -6)))}}, "bare:0 w0:2 w1:2 w2:2 w3:2 w4:1 w5:1 -:30"),
    "b25": ({"up": E(-.6, -.8, 0, None, tilt=-2), "sleeve": E(-.7, .7, .2), "tug": "she has pulled the green sleeve further towards herself, it is folded"}, "sleeve:4 tug+sleeve:4 sleeve:2 tug+up:30"),
    "b26": ({"us": E(0, 0), "side": E(.85, 0), "shut": E(lid=1)}, "-:6 side:5 shut:1 us:30"),
    "b27": ({"side": E(-.85, 0), "right": E(.85, 0), "us": E(0, 0), "shut": E(lid=1), "tear": "one single small round drop of clear clay water, a tear, hangs on the skin directly below the eyeball on the left", "low": "one single small round drop of clear clay water, a tear, has rolled down over the cheek on the left and hangs beside the corner of the mouth"}, "-:6 side:7 right:7 shut:1 us:9 tear+us:30"),
    "b28": ({**{n: T("crowd", people=PEOPLE_20, step=i) for i, n in enumerate("abcd")}, **{f"h{n}": T("fly", step=n) for n in range(24)}}, " ".join(f"{'abcd'[n // 2 % 4]}+h{n}:1" for n in range(23)) + " d+h23:30"),
    "b29": ({"flap": "all the handkerchiefs are blown to the other side"}, "-:3 flap:3 -:3 flap:3 -:3 flap:3 -:3 flap:3 -:3"),
    "b30": ({n: T("crowd", people=PEOPLE_30, cloths=CLOTHS_30, step=i, high=11) for i, n in enumerate("abcd")}, "a:2 b:2 c:2 d:2 " * 2 + "a:9"),
    "b31": ({n: T("crowd", people=PEOPLE_31, cloths=CLOTHS_31, still=[MAN_31, [(-9, 735), (60, 742), (92, 800), (88, 880), (104, 960), (104, 1010), (80, 1100), (-9, 1100)], [(713, 745), (640, 768), (630, 830), (640, 885), (612, 1000), (640, 1100), (713, 1100)]], step=i, high=10, wide=10) for i, n in enumerate("abcd")}, "a:2 b:2 c:2 d:2 " * 5 + "a:9"),
    "b32": ({"shut": "her heavy eyelids have come down all the way: both her eyes are completely closed now, no white and no black pupil can be seen any more", "lean": E(None, None, 0, [0, 1], tilt=4, dy=.06), "kid": E(-.6, -.8, 0, [2, 3])}, "-:4 shut:3 shut+lean:4 shut+lean+kid:30"),
    "b33": ({"fix": T("nudge", parts=[[[(276, 690), (300, 676), (345, 690), (345, 750), (300, 752), (278, 730)], [(336, 700), (352, 672), (385, 668), (410, 690), (440, 676), (480, 676), (505, 700), (505, 740), (478, 762), (440, 755), (420, 720), (400, 745), (370, 754), (342, 738)]]], by=[(420, 712, 3.2, 0, -4)], fall=30), "stroke": T("nudge", parts=[[(390, 600), (398, 566), (425, 552), (460, 562), (470, 590), (440, 598)]], by=[(430, 580, 0, 15, 3)], fall=26), "up": E(-.4, -.8, 0, [2, 3], tilt=-2)}, "-:2 fix:3 -:2 stroke:3 up:3 stroke+up:30"),
    "b34": ({"mop": "she has pulled the broom back: its wooden handle points straight down now and its brush stands on the floor right beside her shoe", "boots": "two big muddy brown rubber boots with blue trouser legs stand in the front of the picture on the right, seen from close up and cut off by the upper edge, and behind them lies a row of brown muddy footprints on the clean turquoise floor", "broom": E(-.5, .7), "look": E(.75, .6)}, "broom:4 mop+broom:4 broom:4 mop+broom:4 boots+broom:3 boots+look:30"),
    "b35": ({"side": E(.8, .2), "down": E(0, .75, .35), "shut": E(lid=1), "lean": E(None, None, 0, None, tilt=3)}, "-:3 side:30"),
    "b36": ({"plate": "her right hand has lifted the red plate a little higher out of the sink"}, "-:5 plate:4 -:5 plate:4 -:5 plate:4 -:30"),
    "b37": ({"up": E(.5, -.8, 0, [0, 1]), "down": E(-.5, .8, .2, [2, 3]), "shut": E(lid=1)}, "-:6 up:6 up+down:12 shut:1 -:30"),
    "b38": ({"down": E(0, .92, .62), "shut": E(lid=1)}, "-:5 down:6 shut:1 -:30"),
    "b39": ({"up": E(.6, -.8), "sleeve": E(.7, .6, .2), "tug": "he has pulled the lilac sleeve further towards himself, it is folded"}, "sleeve:3 tug+up:30"),
    "b40": ({"flat": "her mouth is one short thin straight line, she does not smile", "shut": E(lid=1), "lean": E(None, None, 0, None, tilt=-2.5)}, "flat:8 flat+shut:1 flat:6 -:10 shut:1 -:4 lean:30"),
}

# the same set-up comes back later in the film: how it goes on (the key is the place in the script, as in looks/bright.py AGAIN)
AGAIN = {
    "2:and": "down:7 half:1 right:6 -:30", "4:as": "nod:8 -:4 down:30", "5:": "under:5 side:4 -:30", "5:He#2": "-:4 side:3 under:30", "5:Gone": "down:8 us:30", "9:It#2": "down:9 shut:1 -:30",
    "1:a": "door:5 bend:30", "8:wearing": "us:6 slip:30", "9:2,400": "down:3 down+write:2 down+write2:2 down:2 down+write:3 down+write2:2 down:2 down+write:2 down+write2:3 down:30", "13:in": "-:4 -/fist:1 fist:30",
    "2:new": "up:3 blink:2 -:4 help:30", "2:musicians": "-:5 they:7 -:30", "6:with": "left:4 low:3 left:4 -:4 low:3 left:4 -:30", "7:whole": "c:2 d:2 a:2 b:2 " * 3 + "c:9", "9:that": "b:2 c:2 d:2 a:2 " * 2 + "b:9", "9:he": "side:6 right:6 shut:1 us:30", "12:standing": "-:4 plate:4 -:4 plate:4 -:30", "12:everyone": "up+down:12 shut:1 -:30",
    "3:Look#2": "eye:30", "4:throws": "low:4 -:30", "9:So": "side:5 right:5 us:4 tear+us:6 low+us:30", "11:so": "side:6 shut:1 down:12 down+lean:30",
}
def pic(shot): p = f"{HERE}/../pilots/seven_cut.json"; return (json.load(open(p)) if os.path.exists(p) else {}).get(shot, {}).get("pic", f"{shot}_1")
def box(shot, pose):
    p = f"{HERE}/boxes.json"; b = (json.load(open(p)) if os.path.exists(p) else {}).get(shot, {}); return b.get(pose, b.get("*"))
def only(shot, pose, size):
    """looks/boxes.json "only": {"*" or pose: [x0, y0, x1, y1]}: nothing outside this part of the picture is taken from the new drawing"""
    p = f"{HERE}/boxes.json"; b = (json.load(open(p)) if os.path.exists(p) else {}).get(shot, {}).get("only", {}); b = b.get(pose, b.get("*"))
    if not b: return 1.
    import numpy as np, cv2; m = np.zeros(size, np.float32); m[b[1]:b[3], b[0]:b[2]] = 1; return cv2.GaussianBlur(m, (0, 0), 1.5)
def jobs(film, only=(), seed=0):
    import bright; back = {}; o = []; empty = {s[0] for s in bright.RING_FILM + bright.BEETHOVEN_FILM if bright.NOBODY in s[2] or "No face" in s[2] or (not s[3] and s[5] in ("thing", "hand") and "sheep" not in s[2])}
    for a, x in bright.AGAIN + bright.AGAIN_B: back[x[1:].partition("@")[0]] = back.get(x[1:].partition("@")[0], "") + " " + AGAIN[a]      # what a shot does when it comes back
    for i, (k, (P, plan)) in enumerate(film.items()):
        base = pic(k)
        if (only and k not in only) or not os.path.exists(f"{IN}/pic_{base}.jpg"): continue
        used = {x for t in (plan + back.get(k, "")).split() for y in t.split(":")[0].split("/") for x in y.split("+")} - {"-"}; assert used <= set(P), (k, used)
        for n, (name, text) in enumerate(P.items()):
            i_ = f"{base}_{name}"
            if not isinstance(text, str) or name not in used or (os.path.exists(f"{IN}/pic_{i_}.jpg") and not only): continue
            r, w, h, b = f"looks/in/pic_{base}.jpg", 704, 1280, box(k, name)
            if b: from mend import crop; r, w, h = crop(base, b)
            o.append({"id": i_, "prompt": (SAME_T if k in empty else SAME) + text + "." + CLAY, "w": w, "h": h, "seed": 9600 + 10 * i + n + 500 * seed, "refs": [r]})
    return o
if __name__ == "__main__":
    out, film, *only = sys.argv[1:]; J = jobs(dict(ring=RING, beethoven=BEETHOVEN)[film], only, int(os.environ.get("SEED", 0))); json.dump(J, open(out, "w"), indent=1); print(len(J), "poses,", round(sum(j["w"] * j["h"] for j in J) / 704 / 1280, 1), "whole pictures of work")
