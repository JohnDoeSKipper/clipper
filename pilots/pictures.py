"""Finds public-domain pictures on Wikimedia Commons for the pilots.
python pilots/pictures.py <outdir>  reads pilots/pictures-full.json: {name: search words}; writes name_0..2.jpg and found.json"""
import json, os, sys, time, urllib.parse, urllib.request
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
UA = {"User-Agent": "educational-picture-fetch/1.0"}
def get(u):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: print("retry", e); time.sleep(8 * (k + 1))
found = {}
LIST = sys.argv[2] if len(sys.argv) > 2 else "pictures-full.json"
jobs = [(name, q) for name, qs in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), LIST))).items() for q in ([qs] if isinstance(qs, str) else qs)]
for name, q in jobs:
    if name + "_0" in found: continue                       # an earlier title already gave a picture
    p = dict(action="query", format="json", titles=q, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=3840) if q.startswith("File:") else dict(action="query", format="json", generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=4, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=2560)
    for k in range(5):   # Commons sometimes answers "too busy"
        r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)) or b"{}")
        if r.get("query"): break
        print(name, str(r)[:200]); time.sleep(6 * (k + 1))
    for i, pg in enumerate(sorted(r.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 0))):
        if not pg.get("imageinfo"): continue
        ii = pg["imageinfo"][0]; b = get(ii.get("thumburl") or ii["url"])
        if not b: continue
        open(os.path.join(out, f"{name}_{i}.jpg"), "wb").write(b)
        found[f"{name}_{i}"] = dict(title=pg["title"], page=ii["descriptionurl"], size=[ii["width"], ii["height"]], licence=ii["extmetadata"].get("LicenseShortName", {}).get("value"))
        time.sleep(1)
json.dump(found, open(os.path.join(out, "found.json"), "w"), indent=1)
print(json.dumps(found, indent=1))
