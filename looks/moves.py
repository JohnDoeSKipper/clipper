"""How the puppets of the ring and of Beethoven move, for nothing: real stop-motion. Every shot is one picture and one to three poses drawn from it by the picture model; each pose is held for some twelfths of a second.

python looks/moves.py <out.json> <ring|beethoven> [shots]      drawings for looks/draw.txt: one for every pose of the shots whose first picture is chosen (pilots/seven_cut.json) or home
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
    "r15": ({"us": "his eyes are wide open and the pupils look straight at us", "grin": "his eyes are wide open, the pupils look straight at us, and one corner of his small mouth is raised a little"}, "-:14 us:9 grin:30"),
    "r16": ({"side": "all pupils of all the men and all the sheep have moved to the right edge of the eyeballs"}, "-:14 side:30"),
    "r17": ({"far": "there are four more footprints in the sand, further up the path, right in front of the gate"}, "-:12 far:30"),
    "r18": ({"ajar": "the tall red door between the guards stands half open, behind it is darkness", "peek": "the tall red door between the guards stands wide open, behind it is darkness, and the pupils of the guard on the right look sideways at the door"}, "-:5 ajar:2 peek:30"),
    "r19": ({"flat": "the yellow curtain hangs straight and flat, and the queen's pupils look into the mirror"}, "flat:12 -:30"),
    "r20": ({"bend": "all candle flames are bent to the right, as if somebody had just walked past them"}, "-:4 bend:2 -/bend:2 bend:30"),
    "r21": ({"side": left("the king")}, "-:4 side:30"),
    "r22": ({"slip": "the big gold crown has slipped down and sits crooked over one of his eyebrows"}, "-:16 slip:30"),
    "r23": ({"look": "the pupils of the man in the middle look straight at us", "up": "the man in the middle looks up at the ceiling with his chin raised"}, "-:7 look:9 up:30"),
    "r24": ({"up": "he has lifted his head, his white eyebrows are raised, and he looks straight at us; his hand with the pen rests on the scroll"}, "-:4 -/up:1 up:30"),
    "r25": ({"lie": "the ring has fallen over and lies flat on the scroll"}, "-:6 lie:30"),
    "r26": ({"grin": "one corner of his mouth is raised and one eyebrow is lifted"}, "-:12 grin:30"),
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
    "r40": ({"side": "all the people have moved their pupils to the right edge of their eyeballs"}, "-:17 side:30"),
    "r41": ({"left": "his face and his pupils are turned to the left side of the picture", "down": "he looks down at his hands under the table, the thick eyelids half closed"}, "-:4 left:6 down:30"),
    "r42": ({"back": "the hand is turned round, so that we see the back of the hand and the fingernails"}, "-:18 back:12 -:30"),
}
