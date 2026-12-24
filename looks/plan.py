"""Writes the picture jobs for the chosen looks. python looks/plan.py <jobs out> <look id> [look id ...]   (look:0,2,5 draws only those shots; look:0,2,5:b draws them again as 0b, 2b, 5b, in the words of overrides "0b" where there are any)
A look id is <channel>_<style>: the story's shots come from shots2.json, the style from newstyles.json, and what a look needs said differently from overrides2.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); out, *ids = sys.argv[1:]; S, O, Q = (json.load(open(f"{HERE}/{f}.json")) for f in ("newstyles", "overrides2", "shots2"))
J = []
for look in ids:
    look, only, again = (look.split(":") + ["", ""])[:3]; st = S[look]; o = O.get(look, {})
    for i, s in enumerate(Q[look.split("_")[0]]):
        if only and str(i) not in only.split(","): continue
        words = o.get(f"{i}{again}", o.get(str(i), s["img"])); words, *refs = words if isinstance(words, list) else [words]   # a list is the words and the pictures to follow
        J.append(dict(id=f"{look}_{i}{again}", w=704, h=1280, seed=st.get("seeds", {}).get(f"{i}{again}", 11 + i + 100 * sum(map(ord, again))), prompt=f"{st['lead']} {words} {st['style']} Vertical composition, main subject in the upper two thirds, no text, no watermark.", **({"refs": refs} if refs else {})))
json.dump(J, open(out, "w"), indent=0); print(len(J), "pictures")
