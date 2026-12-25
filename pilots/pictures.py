"""Finds public-domain pictures on Wikimedia Commons for the pilots.
python pilots/pictures.py <outdir> [list.json] [part] [parts]   writes name_0.jpg ... and found.json
The list is {name: search words, or a "File:..." title, or several of those, best first}. Titles are safer: the search is often too busy.
Each machine takes one part of the list, and what is found is kept even when something else is missing."""
import json, os, sys, time, urllib.parse, urllib.request
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
UA = {"User-Agent": "educational-picture-fetch/1.0"}
def get(u, tries=4):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=45).read()
        except Exception as e: print("retry", e, u[:140], flush=True); time.sleep(5 * (k + 1))
found = {}; LIST = sys.argv[2] if len(sys.argv) > 2 else "pictures-full.json"; part, parts = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
items = list(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), LIST))).items())[part::parts]
for name, qs in items:
    for q in [qs] if isinstance(qs, str) else qs:
        if name + "_0" in found: break                      # an earlier title already gave a picture
        p = dict(action="query", format="json", titles=q, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=3840) if q.startswith("File:") else dict(action="query", format="json", generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=4, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1920)
        for k in range(4):   # Commons sometimes answers "too busy"
            r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)) or b"{}")
            if r.get("query"): break
            print(name, str(r)[:200], flush=True); time.sleep(5 * (k + 1))
        for i, pg in enumerate(sorted(r.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 0))):
            if not pg.get("imageinfo"): continue
            ii = pg["imageinfo"][0]; b = get(ii.get("thumburl") or ii["url"], 3) or get(ii["url"], 2)
            if not b: continue
            open(os.path.join(out, f"{name}_{i}.jpg"), "wb").write(b)
            found[f"{name}_{i}"] = dict(title=pg["title"], page=ii["descriptionurl"], size=[ii["width"], ii["height"]], licence=ii["extmetadata"].get("LicenseShortName", {}).get("value")); print(name, i, pg["title"], len(b), flush=True)
            time.sleep(.5)
        json.dump(found, open(os.path.join(out, "found.json" if parts == 1 else f"found_{part}.json"), "w"), indent=1)
