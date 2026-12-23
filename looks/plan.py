"""Writes the picture jobs for the chosen looks. python looks/plan.py <jobs out> <look id> [look id ...]"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); out, *ids = sys.argv[1:]; S = json.load(open(f"{HERE}/styles.json")); O = json.load(open(f"{HERE}/overrides.json")); Q = json.load(open(f"{HERE}/shots.json"))
CAESAR = "young Julius Caesar, slim, clean-shaven, short dark hair, golden laurel wreath, white toga with a broad purple edge,"
OTIS = "Elisha Otis, a middle-aged inventor with a full dark beard, tall black top hat and black tail coat,"
# the people of a look are named in every shot, so that none turns up as an ordinary person
WHO = {"jarhead": {r"\bmen\b": "jar-headed men", r"\bman\b": "jar-headed man", r"on his face": "on his jar head"}, "mannequin": {r"\bmen\b": "wooden mannequin men", r"\bman\b": "wooden mannequin man", r"\bvisitors\b": "wooden mannequin visitors", r"\bchild\b": "wooden mannequin child"},
       "mosaic": {}, "marionette": {r"\bpirates\b": "pirate marionettes", r"\bpirate captain\b": "pirate captain marionette"}, "brassmen": {r"\bcrowd in 1850s clothes\b": "crowd of little brass people", r"\bworker\b": "brass worker", r"\bpassengers\b": "little brass passengers", r"\ba cheerful man\b": "a cheerful little brass man"}, "tintoy": {r"\bcrowd in 1850s clothes\b": "crowd of tin toy people", r"\bworker\b": "tin toy worker", r"\bpassengers\b": "tin toy passengers", r"\ba cheerful man\b": "a cheerful tin toy man"}}
HEROES = {"marionette": "a hand-carved marionette of young Julius Caesar, slim, clean-shaven, short dark hair, green laurel wreath, white tunic and toga with a broad purple edge,", "brassmen": "the inventor, a little brass clockwork man with a round brass face, engraved brass beard, tall brass top hat and long brown leather coat,", "tintoy": "the inventor, a tin toy man with a printed black beard, tall black top hat and printed black tail coat,"}
J = []
for look in ids:   # look:0,2,5 draws only those shots
    look, _, only = look.partition(":")
    ch = look.split("_")[0]; kind = look.split("_")[1]; hero = HEROES.get(kind) or {"dionysus": CAESAR, "daedalus": OTIS}.get(ch, "")
    for i, s in enumerate(Q[ch]):
        if only and str(i) not in only.split(","): continue
        img = O.get(look, {}).get(str(i), s["img"])
        for a, b in WHO.get(kind, {}).items(): img = re.sub(a, b, img) if str(i) not in O.get(look, {}) else img
        img = img.replace("HERO", hero, 1).replace("HERO", "the same man"); img = img[0].upper() + img[1:]
        j = dict(id=f"{look}_{i}", w=576, h=1024, seed=11 + i, prompt=f"{S[look].get('lead', '')} {img} {S[look]['style']} Vertical composition, main subject in the upper two thirds, no text, no watermark.".strip())
        if s.get("ref"): j["refs"] = [f"looks/{s['ref']}.jpg"]
        J.append(j)
json.dump(J, open(out, "w"), indent=0); print(len(J), "pictures")
