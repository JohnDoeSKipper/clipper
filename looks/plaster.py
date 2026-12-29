"""The people of the daedalus films: white plaster figures that stand still like in a museum, while the camera, the focus and the light move (looks/glide.py).
One man, one girl, one machine: everybody follows the same reference picture in every shot (looks/puppet_hunt.jpg, puppet_girl.jpg, puppet_mach.jpg).
A shot: (id, where it starts in pilots/six.json, picture, who, how the camera moves). python looks/plaster.py <out.json> <seeds> [shots ...]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = " Still frame from a dark, elegant film for adults. Everything in the picture, people, skin, clothes, hair and things, is one finely modelled sculpture of smooth matte white plaster, like a figure in a museum, without any paint; the eyes are blank white plaster without pupils and without colour. The only colour in the whole picture is one thin deep red thread. The background is plain and almost black. Soft warm light from the left, a thin cool rim of light from behind, deep shadows, shallow depth of field, macro lens, quiet and serious. Vertical picture 9:16. No text, no letters, no watermark."
WHO = dict(hunt="a man of about forty with a long narrow face, high cheekbones, a full moustache that hangs down at the corners, a clean-shaven chin, thick wavy hair combed back from a high forehead, a white shirt with an open collar, rolled up sleeves and a plain buttoned waistcoat", girl="a girl of fifteen with a round face, smooth hair parted in the middle and tied in a low knot and a plain dress with a small collar", mach="a small early hand-cranked sewing machine from the 1830s with a flat base plate, one slim arm curved like a swan's neck, one needle bar and one big spoked hand wheel on its right side")
SAME = dict(hunt="exactly the same man as in image {n}: the same face, moustache, hair and clothes", girl="exactly the same girl as in image {n}: the same face, hair and dress", mach="exactly the same machine as in image {n}")
SHOTS = [
    ("p01", "8:", "At night {hunt} bends over a small table and works with a thin screwdriver on {mach}. A thin deep red thread hangs from its needle.", ["hunt", "mach"], "in"),
    ("p02", "8:in", "A narrow street of New York in the 1830s at night: high narrow brick houses with stairs, cobblestones, one single small window high up glows warm yellow. One man in a long coat stands small in the middle of the street, from behind, and looks up at the window.", [], "up"),
    ("p03", "8:It", "{mach} stands alone in front on a dark table, a thin deep red thread hangs from it. Behind it rises an enormous mountain of round coins of white plaster up to the top of the picture.", ["mach"], "back"),
    ("p04", "8:one", "Close-up from the front of {hunt}. His head fills the upper two thirds of the picture. He looks down at something small and bright that lies in front of him, light falls on his face from below.", ["hunt"], "in"),
    ("p05", "9:", "{hunt} on the left and {girl} on the right stand behind a small table and both look down at {mach}, which stands between them on the table. His hand lies on its arm.", ["hunt", "girl", "mach"], "side"),
    ("p06", "9:She", "=pic_pl_women.png", [], "in"),
    ("p07", "9:sewed", "=pic_pl_sewing.png", [], "side"),
    ("p08", "9:And", "{girl} looks up at a man who stands with his back to us, big and out of focus at the left edge of the picture. Her eyebrows are worried, her lips a little open. She holds a deep red thread between her fingers.", ["girl"], "focus"),
    ("p09", "9:happen", "Close-up from the front of {hunt}. His head fills the upper two thirds of the picture. His eyes are closed, his head is bowed.", ["hunt"], "in"),
    ("p10", "10:", "Two hands with rolled up shirt sleeves pull a heavy white cloth over {mach}; the left half of the machine is already covered. A thin deep red thread hangs out from under the cloth.", ["mach"], "in"),
    ("p11", "10:Another", "A rich man of fifty with a top hat, a smooth round chin, whiskers and a fine tailcoat stands proud, his thumbs in his waistcoat, in front of long rows of small sewing machines that get lost in the dark.", [], "back"),
    ("p12", "10:made", "Macro: round coins of white plaster fall in a stream into an open hand with a fine cuff; the hand is already full, some coins hang in the air above it.", [], "up"),
    ("p13", "11:", "=pic_pl_seam.png", [], "side"),
    ("p14", "11:He", "{hunt} stands in front of us in the dark and holds out both open hands to us: on his right palm stands {mach}, as small as a toy, on his left palm lies a round loaf of bread of white plaster with a cross cut into its crust. He looks at the bread.", ["hunt", "mach"], "focus"),
    ("p15", "11:and", "Macro: a round loaf of bread, sculpted from the same matte white plaster as the hand, with a cross cut into its crust, lies on an open palm of white plaster. The bread is white like everything else. Darkness behind.", [], "in"),
    ("p16", "11:And#2", "Macro: a hand of white plaster sets {mach} down on a dark table and lets go of it, the fingers are just opening above it.", ["mach"], "back"),
    ("p17", "11:down", "{mach} stands alone and small on a big empty dark table, a thin deep red thread runs from its needle over the table and out of the picture. Far behind it, out of focus, a man walks away into the dark.", ["mach"], "back")]
REFS = {p: f"looks/puppet_{p}.jpg" for p in WHO if os.path.exists(f"{HERE}/puppet_{p}.jpg")}

def words(s, follow):
    t = s[2]
    for n, p in enumerate(follow): t = t.replace("{" + p + "}", f"{WHO[p]} ({SAME[p].format(n=n + 1)})", 1)
    for p, d in WHO.items(): t = t.replace("{" + p + "}", d)
    return t[0].upper() + t[1:] + STYLE

if __name__ == "__main__":
    only = set(sys.argv[3:]); J = []
    for i, s in enumerate(SHOTS):
        if s[2].startswith("=") or (only and s[0] not in only): continue
        f = [p for p in s[3] if p in REFS]
        for n in map(int, sys.argv[2].split(",")): J.append({"id": f"{s[0]}_{n}", "prompt": words(s, f), "w": 704, "h": 1280, "seed": 9700 + 40 * n + i, **({"refs": [REFS[p] for p in f]} if f else {})})
    json.dump(J, open(sys.argv[1], "w"), indent=1); print(len(J), "drawings,", max(len(j["prompt"]) for j in J), "letters at most")
