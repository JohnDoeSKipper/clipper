"""Writes the picture jobs for the chosen looks. python looks/plan.py <jobs out> <look id> [look id ...]   (look:0,2,5 draws only those shots)
A look id is <channel>_<style>: the story's shots come from shots2.json, the style from newstyles.json, and what a look needs said differently from overrides2.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); out, *ids = sys.argv[1:]; S, O, Q = (json.load(open(f"{HERE}/{f}.json")) for f in ("newstyles", "overrides2", "shots2"))
J = []
for look in ids:
    look, _, only = look.partition(":"); st = S[look]
    for i, s in enumerate(Q[look.split("_")[0]]):
        if only and str(i) not in only.split(","): continue
        J.append(dict(id=f"{look}_{i}", w=704, h=1280, seed=st.get("seeds", {}).get(str(i), 11 + i), prompt=f"{st['lead']} {O.get(look, {}).get(str(i), s['img'])} {st['style']} Vertical composition, main subject in the upper two thirds, no text, no watermark."))
json.dump(J, open(out, "w"), indent=0); print(len(J), "pictures")
