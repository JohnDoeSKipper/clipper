"""Lists every Commons file for some search words with its size, and downloads the largest originals.
python pilots/find_big.py <outdir> <keep> <words> [words ...]"""
import json, os, re, sys, time, urllib.parse, urllib.request
out, keep, *qs = sys.argv[1:]; os.makedirs(out, exist_ok=True); UA = {"User-Agent": "educational-picture-fetch/1.0"}; F = {}
def get(u, tries=5):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
        except Exception as e: print("retry", e, u[:120], flush=True); time.sleep(4 * (k + 1))
for q in qs:
    base = dict(action="query", format="json", prop="imageinfo", iiprop="url|size|extmetadata")
    p = dict(base, generator="categorymembers", gcmtitle=q, gcmtype="file", gcmlimit=60) if q.startswith("Category:") else dict(base, generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=40)
    r = {}
    for k in range(5):
        r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)) or b"{}")
        if r.get("query") or "batchcomplete" in r: break
        time.sleep(5 * (k + 1))
    for pg in r.get("query", {}).get("pages", {}).values():
        if pg.get("imageinfo"): i = pg["imageinfo"][0]; F[pg["title"]] = dict(size=[i["width"], i["height"]], url=i["url"], bytes=i.get("size"), page=i["descriptionurl"], licence=i["extmetadata"].get("LicenseShortName", {}).get("value"))
L = sorted(F.items(), key=lambda x: -x[1]["size"][0] * x[1]["size"][1])
for t, i in L: print(i["size"], (i["bytes"] or 0) // 1000, "kB", t, i["licence"], flush=True)
json.dump(dict(L), open(f"{out}/list.json", "w"), indent=1); pat = re.compile(os.environ.get("WANT", ".")); n = 0
for t, i in L:
    if n >= int(keep): break
    if pat.search(t) and (i["bytes"] or 0) < 150e6:
        b = get(i["url"]); n += 1
        if b: open(f"{out}/{n}_{re.sub('[^A-Za-z0-9.]+', '_', t)[-70:]}", "wb").write(b)
