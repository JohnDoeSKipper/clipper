"""How the puppets of the ring and of Beethoven move, for nothing: real stop-motion. Every shot is one picture and one to three poses drawn from it by the picture model; each pose is held for some twelfths of a second.

python looks/moves.py <out.json> <ring|beethoven> [shots]      drawings for looks/draw.txt: one for every pose that is not home yet, of the shots whose first picture is there
looks/boxes.json: {"r02": {"*": [x0, y0, x1, y1], "hide": null}} = only this part of the first picture is drawn again (a third of the time, and the rest cannot change); "*" = for all poses of the shot, null = the whole picture
A shot: ({pose: what is different from the first picture}, "how long each pose stays, in twelfths of a second"). "-" is the first picture, a/b is halfway between a and b, the last one stays until the cut.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); IN = f"{HERE}/in"
SAME = "Exactly the same picture again: the same clay puppets, the same faces, the same clothes and things, the same camera, the same light, the same background, nothing else has moved. Only one thing is different: "
CLAY = " Handmade clay stop-motion, sharp, no text."
SHUT = "both his eyes are closed, the thick upper eyelids of skin-coloured clay cover the eyeballs completely"
left = lambda who: f"the small black pupils of {who} have moved all the way to the left edge of the eyeballs"
right = lambda who: f"the small black pupils of {who} have moved all the way to the right edge of the eyeballs"

RING = {
    "r01": ({"off": "the ring has come off the grey finger, the two orange fingers hold it a little higher, in the air above the tip"}, "-:4 -/off:1 -:3 off:1 off:20"),
    "r02": ({"left": left("the shepherd"), "right": right("the shepherd")}, "-:8 left:5 right:30"),
    "r03": ({"hop": "the four sheep and the shepherd have all hopped one step back from the crack"}, "-:8 -/hop:1 hop:30"),
    "r04": ({"us": "the sheep's small black pupils look straight at us"}, "-:5 us:30"),
    "r05": ({"bend": "the small shepherd has bent forward and looks into the small door with his head in front of it"}, "-:15 -/bend:1 bend:30"),
    "r06": ({"open": "the small door stands wide open, inside it is pitch black, and the fist is held a little away from it"}, "-:4 open:30"),
    "r07": ({"web": "a tiny brown spider hangs on a thin thread below the big nose"}, "-:14 web:30"),
    "r08": ({"fist": "the hand is closed to a fist around the ring"}, "-:6 -/fist:1 fist:30"),
    "r09": ({"left": left("the shepherd"), "right": right("the shepherd")}, "left:4 right:30"),
    "r10": ({"a": "the clay flames of the camp fire have another shape and lean to the left", "b": "the clay flames of the camp fire have another shape, higher and narrower"}, "-:2 a:2 b:2 -:2 a:2 b:2 -:2 a:2 b:2 -:2 a:2 b:2 -:2 a:2 b:2 -:2 a:2 b:2"),
    "r11": ({"side": "the ring has been turned a quarter of a circle, the green stone now sits at the side of the finger", "under": "the ring has been turned round, on top of the finger there is only the plain narrow gold band, the green stone cannot be seen any more"}, "-:5 side:4 under:30"),
    "r12": ({"half": "the four fingers are bent half way over the palm"}, "-:15 half:30"),
    "r13": ({"nod": "the old man's hand is lifted a little higher and he has turned his face to the round young man", "down": "both men look down at the empty place between them, their eyebrows raised high"}, "-:7 nod:9 -:6 down:30"),
    "r14": ({"jump": "the old man leans back in surprise, his eyebrows raised high", "slide": "the small black pupils of the man in the middle have moved to the left, to the old man"}, "-:2 jump:7 slide:30"),
    "r15": ({"shut": SHUT, "us": "his eyes are wide open and the pupils look straight at us", "grin": "his eyes are wide open, the pupils look straight at us, and one corner of his small mouth is raised a little"}, "-:7 shut:1 -:6 us:9 grin:30"),
    "r16": ({"side": "all pupils of all the men and all the sheep have moved to the right edge of the eyeballs"}, "-:14 side:30"),
    "r17": ({"far": "there are four more footprints in the sand, further up the path, right in front of the gate"}, "-:12 far:30"),
    "r18": ({"ajar": "the tall red door between the guards stands half open, behind it is darkness", "peek": "the tall red door between the guards stands wide open, behind it is darkness, and the pupils of the guard on the right look sideways at the door"}, "-:5 ajar:2 peek:30"),
    "r19": ({"flat": "the yellow curtain hangs straight and flat, and the queen's pupils look into the mirror"}, "flat:12 -:30"),
    "r20": ({"bend": "all candle flames are bent to the right, as if somebody had just walked past them"}, "-:4 bend:2 -/bend:2 bend:30"),
    "r21": ({"side": left("the king")}, "-:4 side:30"),
    "r22": ({"shut": SHUT, "slip": "the big gold crown has slipped down and sits crooked over one of his eyebrows"}, "-:8 shut:1 -:9 slip:30"),
    "r23": ({"look": "the pupils of the man in the middle look straight at us", "up": "the man in the middle looks up at the ceiling with his chin raised"}, "-:7 look:9 up:30"),
    "r24": ({"write": "his hand with the pen has moved a little further to the right on the scroll", "up": "he has lifted his head, his white eyebrows are raised, and he looks straight at us; his hand with the pen rests on the scroll"}, "-:3 write:3 -:3 write:5 up:30"),
    "r25": ({"lie": "the ring has fallen over and lies flat on the scroll"}, "-:6 lie:30"),
    "r26": ({"us": "he does not look at the ring any more, his pupils look straight at us", "grin": "one corner of his mouth is raised and one eyebrow is lifted"}, "-:10 grin:8 us:30"),
    "r27": ({"grin": "one corner of his mouth is raised and one eyebrow is lifted"}, "-:8 grin:30"),
    "r28": ({"look": "the two men look at each other out of the corners of their eyes: the pupils of the left man are at the right edge, the pupils of the right man at the left edge"}, "-:5 look:30"),
    "r29": ({"sink": "the two heaps of clothes have sunk down flat on the floor"}, "-:4 sink:30"),
    "r30": ({"down": "his eyes look down, the thick eyelids are half closed"}, "down:6 -:30"),
    "r31": ({"back": "the red car has rolled back a little and the long white scratch on the turquoise door is longer"}, "-:3 -/back:2 back:30"),
    "r32": ({"left": "his face and his pupils are turned to the left side of the picture", "low": "he has sunk down behind the wheel, only his hair and his eyes can be seen above it"}, "-:4 left:5 low:30"),
    "r33": ({"up": "the thumb has moved up to the upper edge of the screen"}, "-:3 up:2 -:3 up:2 -:3 up:30"),
    "r34": ({"wide": "his eyes are wide open, the pupils have moved to the sleeping woman, and he presses the phone flat against his chest"}, "-:9 wide:30"),
    "r35": ({"coins": "there are more coins in his open hand, and his pupils look down at them"}, "-:4 coins:30"),
    "r36": ({"fist": "the fingers are closed tightly around the coins, only two coins stick out between them"}, "-:16 -/fist:1 fist:30"),
    "r37": ({"step": "he has taken one more step: the other leg is in front now"}, "-:3 step:3 -:3 step:3 -:3 step:3"),
    "r38": ({"turn": "the pigeon has turned its head down to the scratch in the door"}, "turn:6 -:30"),
    "r39": ({"half": "the fingers are bent half way over the palm"}, "-:15 half:30"),
    "r40": ({"shut": "the eyes of all the people are closed, the thick upper eyelids cover the eyeballs completely", "side": "all the people have moved their pupils to the right edge of their eyeballs"}, "-:9 shut:1 -:8 side:30"),
    "r41": ({"left": "his face and his pupils are turned to the left side of the picture", "down": "he looks down at his hands under the table, the thick eyelids half closed"}, "-:4 left:6 down:30"),
    "r42": ({"back": "the hand is turned round, so that we see the back of the hand and the fingernails"}, "-:18 back:12 -:30"),
}

BEETHOVEN = {
    "b01": ({"down": "the hand is lower and the white stick points down to the left", "side": "the white stick points far to the right"}, "-:3 down:3 -:3 side:3 -:2 down:30"),
    "b02": ({"left": "both his arms are swung to the left side of the picture", "low": "both his arms are down in front of his belly, the hands close together"}, "left:3 low:2 -:3 low:2 left:3 low:2 -:30"),
    "b03": ({"bow": "the four bows of the violins are pulled further down", "us": "the musician in the middle looks straight at us, the others still look to the left"}, "-:3 bow:3 -:3 bow:3 -:3 us:5 bow:30"),
    "b04": ({"shut": SHUT, "frown": "his thick dark eyebrows are pulled down low over his eyes"}, "-:7 shut:1 -:5 frown:30"),
    "b05": ({"next": "the hand with the feather has moved further to the right, and there is one more black note on the sheet"}, "-:4 next:5 -/next:1 next:30"),
    "b06": ({"bow": "the violin bow has moved further down", "look": "his pupil has moved to the trumpet and one eyebrow is raised"}, "-:3 bow:3 -:3 bow:3 -:3 look:30"),
    "b07": ({"walk": "the little people have each gone one step further towards the door, and the red carriage has rolled forward a little"}, "-:5 walk:5 -:0 walk:30"),
    "b08": ({"up": "he has lifted his flat hand high above the pile of music", "shrink": "the thin man with the lilac coat has lowered his head between his shoulders and closed his eyes"}, "-:4 up:4 -:5 up:3 shrink:30"),
    "b09": ({"glow": "more candles of the chandelier are burning, and it is a little brighter"}, "-:8 glow:30"),
    "b10": ({"us": "all of them have turned their pupils to us, as if somebody had caught them"}, "-:20 us:30"),
    "b11": ({"eye": "his finger now points at his own eye, and the eye is wide open"}, "-:8 eye:30"),
    "b12": ({"swing": "both arms of the man in front are swung to the left", "sign": "the man behind him has lifted his finger higher"}, "-:3 swing:3 sign:3 swing:3 -:3 swing:3 sign:3 swing:3 -:30"),
    "b14": ({"up": "his head is lifted a little and his pupils look up at us", "low": "he is bent down lower, his forehead nearly touches the floor"}, "-:4 low:8 up:30"),
    "b15": ({"half": "the big page stands straight up in the air, half turned", "flat": "the big page has been turned and lies flat on the other side"}, "-:5 half:2 flat:30"),
    "b16": ({"off": "the bow is lifted off the strings and hangs in the air above the violin"}, "-:3 -/off:1 off:30"),
    "b17": ({"arm": "the green arm with the white stick is on the other side of the picture", "shoes": "two of the musicians look down at their shoes"}, "-:3 arm:3 -:3 arm:3 shoes:30"),
    "b18": ({"left": "the small man on the box has swung both arms to the left", "low": "the small man on the box has let both arms down"}, "-:4 left:4 low:3 left:4 -:4 low:3 left:4 -:30"),
    "b19": ({"wave": "his head is tilted to the other side and the hand with the white stick has moved to the left"}, "-:9 -/wave:1 wave:30"),
    "b20": ({"jump": "all the people have jumped up a little and their arms are stretched higher", "clap": "all the people hold their hands together above their heads"}, "-:2 jump:3 clap:2 jump:3 -:2 jump:3 clap:2 jump:3 -:2 jump:3 clap:2 jump:3 -:3"),
    "b21": ({"shut": "all three mouths are closed", "fist": "the officer has lifted his fist high and all mouths are open even wider"}, "-:3 shut:2 fist:3 shut:2 -:3 fist:30"),
    "b22": ({"lick": "he has put one finger to his mouth to lick it", "crowd": "the people far behind have all lifted their arms higher"}, "-:3 crowd:3 -:3 crowd:3 lick:30"),
    "b23": ({"side": "her pupils have moved to the other side", "brave": "her mouth is closed, her eyebrows are pulled together, she has made up her mind"}, "-:9 side:7 brave:30"),
    "b24": ({"step": "the small lilac shoes have come one step closer to the big black shoes"}, "-:4 -/step:1 step:30"),
    "b25": ({"tug": "the green sleeve is pulled further to the right and folded, the two fingers hold it tightly"}, "-:4 tug:3 -:3 tug:30"),
    "b26": ({"us": "his face and his pupils have turned to us, he looks confused"}, "-:9 -/us:1 us:30"),
    "b27": ({"wide": "his eyebrows are raised even higher, his mouth is open, and a small shining clay tear hangs below one eye", "side": "his pupils have moved to the left"}, "-:9 side:7 -:4 wide:30"),
    "b28": ({"high": "all the hats have flown higher and are turned over", "low": "all the hats are lower, some of them upside down"}, "low:3 -:4 high:7 -:4 low:30"),
    "b29": ({"flap": "all the handkerchiefs are blown to the other side"}, "-:3 flap:3 -:3 flap:3 -:3 flap:3 -:3 flap:3 -:3"),
    "b30": ({"flap": "all the white handkerchiefs are held higher and on the other side"}, "-:3 flap:3 -:3 flap:3 -:3 flap:3 -:3 flap:3"),
    "b31": ({"flap": "all the white handkerchiefs in the theatre are held higher and on the other side", "bow": "the small man in front has bent his back to bow"}, "-:3 flap:3 -:3 flap:3 -:3 bow:30"),
    "b32": ({"sink": "her head has sunk down to the side"}, "-:6 sink:6 -:2 sink:30"),
    "b33": ({"comb": "the hand with the comb is lower, at the end of the hair"}, "-:4 comb:3 -:4 comb:30"),
    "b34": ({"mop": "the mop is pushed to the other side"}, "-:5 mop:5 -:5 mop:5 -:30"),
    "b35": ({"up": "she has lifted her head and listens, her pupils look to the side"}, "-:8 up:14 -:30"),
    "b36": ({"plate": "her elbows are lifted, and there is one more plate on top of the pile"}, "-:4 -/plate:2 -:4 -/plate:2 -:5 plate:30"),
    "b37": ({"look": "the boy looks up at the man, and the man looks down at the boy"}, "-:9 look:10 -:30"),
    "b38": ({"nod": "his chin is a little lower and his eyes look down at the handkerchief"}, "-:6 nod:4 -:30"),
    "b39": ({"tug": "the lilac sleeve is pulled further to the side and folded, the two fingers hold it tightly"}, "-:3 tug:2 -:2 tug:30"),
    "b40": ({"shut": "both her eyes are closed, the thick upper eyelids of skin-coloured clay cover the eyeballs completely", "smile": "her eyebrows are raised and both corners of her small mouth go up in a tiny warm smile"}, "-:12 shut:1 -:7 smile:30"),
}

# the same set-up comes back later in the film: how it goes on (the key is the place in the script, as in looks/bright.py AGAIN)
AGAIN = {
    "2:and": "left:7 right:7 -:30", "4:as": "nod:8 -:4 down:30", "5:": "under:5 side:4 -:30", "5:He#2": "-:4 side:3 under:30", "5:Gone": "down:30", "9:It#2": "up:30",
    "3:Look#2": "eye:30", "4:throws": "low:4 -:30", "9:So": "side:8 wide:30", "11:so": "up:9 -:30",
}
def pic(shot): p = f"{HERE}/../pilots/seven_cut.json"; return (json.load(open(p)) if os.path.exists(p) else {}).get(shot, {}).get("pic", f"{shot}_1")
def box(shot, pose):
    p = f"{HERE}/boxes.json"; b = (json.load(open(p)) if os.path.exists(p) else {}).get(shot, {}); return b.get(pose, b.get("*"))
def jobs(film, only=(), seed=0):
    import cv2; o = []; os.makedirs(f"{HERE}/crops", exist_ok=True)
    for i, (k, (P, plan)) in enumerate(film.items()):
        base = pic(k)
        if (only and k not in only) or not os.path.exists(f"{IN}/pic_{base}.jpg"): continue
        used = {x for t in plan.split() for x in t.split(":")[0].split("/")} - {"-"}; assert used <= set(P), (k, used)
        for n, (name, text) in enumerate(P.items()):
            i_ = f"{base}_{name}"
            if name not in used or (os.path.exists(f"{IN}/pic_{i_}.jpg") and not only): continue
            r, w, h, b = f"looks/in/pic_{base}.jpg", 704, 1280, box(k, name)
            if b: x0, y0, x1, y1 = b; w, h = x1 - x0, y1 - y0; assert w % 32 == 0 and h % 32 == 0, (k, name, w, h); r = f"looks/crops/{base}_{x0}_{y0}_{x1}_{y1}.png"; cv2.imwrite(f"{HERE}/../{r}", cv2.imread(f"{IN}/pic_{base}.jpg")[y0:y1, x0:x1])
            o.append({"id": i_, "prompt": SAME + text + "." + CLAY, "w": w, "h": h, "seed": 9600 + 10 * i + n + 500 * seed, "refs": [r]})
    return o
if __name__ == "__main__":
    out, film, *only = sys.argv[1:]; J = jobs(dict(ring=RING, beethoven=BEETHOVEN)[film], only, int(os.environ.get("SEED", 0))); json.dump(J, open(out, "w"), indent=1); print(len(J), "poses,", round(sum(j["w"] * j["h"] for j in J) / 704 / 1280, 1), "whole pictures of work")
