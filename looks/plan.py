"""Writes the picture jobs for the chosen looks. python looks/plan.py <jobs out> <look id> [look id ...]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); out, *ids = sys.argv[1:]; S = json.load(open(f"{HERE}/styles.json")); Q = json.load(open(f"{HERE}/shots.json"))
CAESAR = "young Julius Caesar, slim, clean-shaven, short dark hair, golden laurel wreath, white toga with a broad purple edge,"
OTIS = "Elisha Otis, a middle-aged inventor with a full dark beard, tall black top hat and black tail coat,"
J = []
for look in ids:
    ch = look.split("_")[0]; hero = {"dionysus": CAESAR, "daedalus": OTIS}.get(ch, "")
    for i, s in enumerate(Q[ch]):
        j = dict(id=f"{look}_{i}", w=576, h=1024, seed=11 + i, prompt=f"{s['img'].replace('HERO', hero, 1).replace('HERO', 'the same man')} {S[look]['style']} Vertical composition, main subject in the upper two thirds, no text, no watermark.")
        if s.get("ref"): j["refs"] = [f"looks/{s['ref']}.jpg"]
        J.append(j)
json.dump(J, open(out, "w"), indent=0); print(len(J), "pictures")
