"""What is still missing, as one order for GitHub: repairs (looks/mend.json) and poses (looks/moves.py) of the named shots that are neither home nor ordered before.
python looks/order.py <set, e.g. set108> <machines> [shots]      writes looks/<set>.json and looks/draw.txt; the push starts it. AGAIN=1 orders poses once more (another seed)."""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); IN = f"{HERE}/in"; sys.path.insert(0, HERE)
from moves import RING, BEETHOVEN, jobs, SAME, CLAY
from mend import crop
def repairs():
    o = []
    for i, m in enumerate(json.load(open(f"{HERE}/mend.json"))):
        if os.path.exists(f"{IN}/pic_mend_{m['new']}.jpg") or not os.path.exists(f"{IN}/pic_{m['old']}.jpg"): continue
        r, w, h = crop(m["old"], m["box"]); o.append({"id": f"mend_{m['new']}", "prompt": SAME + m["text"] + "." + CLAY, "w": w, "h": h, "seed": 9900 + i, "refs": [r]})
    return o
if __name__ == "__main__":
    name, n, *shots = sys.argv[1:]; n = int(n); again = int(os.environ.get("AGAIN", 0)); old = set()
    if not again: old = {j["id"] for f in glob.glob(f"{HERE}/set*.json") if os.path.basename(f) != f"{name}.json" for j in json.load(open(f))}
    J = repairs() + [j for f in (RING, BEETHOVEN) for j in (jobs(f, [s for s in shots if s in f], again) if any(s in f for s in shots) else [])]
    J = [j for j in J if j["id"] not in old and (again or not os.path.exists(f"{IN}/pic_{j['id']}.jpg"))]; J.sort(key=lambda j: -j["w"] * j["h"]); n = min(n, len(J))
    J = [j for i in range(0, len(J), n) for j in (J[i:i + n] if i // n % 2 == 0 else ([None] * (n - len(J[i:i + n])) + J[i:i + n][::-1]))]; work = [sum(j["w"] * j["h"] for j in J[i::n] if j) / 704 / 1280 for i in range(n)]
    J = [j for j in J if j]; json.dump(J, open(f"{HERE}/{name}.json", "w"), indent=1); open(f"{HERE}/draw.txt", "w").write(f"{name} klein {n}\n"); print(len(J), "drawings on", n, "machines, whole pictures of work each:", " ".join(f"{w:.1f}" for w in work), "|", " ".join(j["id"] for j in J))
