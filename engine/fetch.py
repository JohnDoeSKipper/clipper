"""Everything that touches the network: models, piano samples, scores, paintings and photos.
Runs on GitHub's servers (open internet). Nothing here needs an API key."""
import json, os, re, subprocess, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
UA = {"User-Agent": "clipper-pipeline/1.0 (https://github.com/" + os.environ.get("GITHUB_REPOSITORY", "JohnDoeSKipper/clipper") + "; educational short videos) python-urllib"}
# Wikimedia only serves these thumbnail widths freely; any other width is heavily rate-limited
def sized(url, w):
    return re.sub(r"/\d+px-", f"/{w}px-", url)
OK_LICENCES = ("public domain", "pd", "cc0", "cc by", "cc-by", "no restrictions")


def headers_for(url):
    """The Art Institute of Chicago asks programs to say who they are in a header of its own, and refuses pictures without it."""
    return {**UA, "AIC-User-Agent": UA["User-Agent"]} if ".artic.edu/" in url else UA


def get(url, dest=None, timeout=120):
    import time, urllib.error
    req = urllib.request.Request(url, headers=headers_for(url))
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            break
        except urllib.error.HTTPError as e:            # Wikimedia throttles busy servers: wait and try again
            if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
            time.sleep(8 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError):
            if attempt == 4:
                raise
            time.sleep(8 * (attempt + 1))
    if dest:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest + ".part", "wb") as f:
            f.write(data)
        os.replace(dest + ".part", dest)
        return dest
    return data


def need(path, url):
    if not (os.path.exists(path) and os.path.getsize(path) > 1000):
        print("download", os.path.relpath(path, ROOT), flush=True)
        get(url, path, timeout=900)
    return path


# ---------------------------------------------------------------- fixed assets
def ensure_models():
    m = os.path.join(CACHE, "models")
    rel = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
    need(os.path.join(m, "kokoro-v1.0.onnx"), rel + "kokoro-v1.0.onnx")
    need(os.path.join(m, "voices-v1.0.bin"), rel + "voices-v1.0.bin")
    pk = os.path.join(m, "parakeet")
    if not os.path.exists(os.path.join(pk, "tokens.txt")):
        tar = need(os.path.join(m, "parakeet.tar.bz2"),
                   "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2")
        subprocess.check_call(["tar", "xjf", tar, "-C", m])
        os.rename(os.path.join(m, "sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"), pk)
        os.remove(tar)


def ensure_piano():
    d = os.path.join(CACHE, "piano48")
    base = "https://raw.githubusercontent.com/sfzinstruments/SalamanderGrandPiano/master/Samples/"
    names = ["A0"] + [f"{n}{o}" for o in range(1, 8) for n in ("C", "D#", "F#", "A")] + ["C8"]
    for n in names:
        for v in (2, 5, 8, 11):
            f = f"{n}v{v}.flac"
            need(os.path.join(d, f), base + urllib.parse.quote(f))


def ensure_countries():
    need(os.path.join(CACHE, "countries.geojson"),
         "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson")


def ensure_score(entry):
    """Compile a Mutopia LilyPond score to MIDI once. entry comes from catalog/music.json."""
    d = os.path.join(CACHE, "scores")
    midi = os.path.join(d, entry["id"] + ".midi")
    if os.path.exists(midi):
        return midi
    import lilypond
    bindir = os.path.dirname(str(lilypond.executable()))
    ly = need(os.path.join(d, entry["id"] + ".ly"),
              "https://raw.githubusercontent.com/MutopiaProject/MutopiaProject/master/" + urllib.parse.quote(entry["ly"]))
    for inc in entry.get("includes", []):
        need(os.path.join(d, os.path.basename(inc)),
             "https://raw.githubusercontent.com/MutopiaProject/MutopiaProject/master/" + urllib.parse.quote(inc))
    subprocess.run([os.path.join(bindir, "convert-ly"), "-e", ly], cwd=d, capture_output=True)
    subprocess.run([os.path.join(bindir, "lilypond"), "-dno-print-pages", "-o", entry["id"], os.path.basename(ly)],
                   cwd=d, capture_output=True, timeout=600)
    for ext in (".midi", ".mid"):
        if os.path.exists(os.path.join(d, entry["id"] + ext)):
            os.replace(os.path.join(d, entry["id"] + ext), midi)
            return midi
    raise RuntimeError("score did not compile: " + entry["id"])


# ---------------------------------------------------------------- Wikimedia Commons
API = "https://commons.wikimedia.org/w/api.php"


def _strip(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()


def commons_search(query, limit=6, min_width=1000):
    """Files on Wikimedia Commons matching a search or an exact 'File:...' title, with licence details.
    Only freely reusable results are returned."""
    if query.lower().startswith("file:"):
        params = dict(action="query", titles=query, prop="imageinfo")
    else:
        params = dict(action="query", generator="search", gsrsearch=query + " filetype:bitmap", gsrnamespace=6, gsrlimit=limit * 3, prop="imageinfo")
    params.update(format="json", iiprop="url|size|mime|extmetadata", iiurlwidth=3840)
    import time
    for attempt in range(7):         # a busy search backend answers 200 with an "error" body: wait and try again
        data = json.loads(get(API + "?" + urllib.parse.urlencode(params)))
        if "error" not in data:
            break
        print("commons busy:", query, data["error"].get("code"), flush=True)
        time.sleep(15 * (attempt + 1))
    time.sleep(4)                    # pace searches so a big request does not trip the throttle
    pages = sorted((data.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 0))
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = _strip(meta.get("LicenseShortName", {}).get("value", ""))
        if not ii.get("url") or ii.get("width", 0) < min_width or ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if not any(k in lic.lower() for k in OK_LICENCES):
            continue
        artist = _strip(meta.get("Artist", {}).get("value", ""))[:80]
        free = any(k in lic.lower() for k in ("public domain", "pd", "cc0", "no restrictions"))
        out.append(dict(title=p["title"], url=ii.get("thumburl") or ii["url"], full=ii["url"], width=ii["width"], height=ii["height"],
                        licence=lic, artist=artist, credit="" if free else f"{artist} / {lic}",
                        desc=_strip(meta.get("ImageDescription", {}).get("value", ""))[:160]))
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------- museum collections (second source)
# The Met, the Art Institute of Chicago and the Cleveland Museum of Art give away their public-domain works as CC0:
# free for any use, no key, no credit required. Only works each museum itself marks as public domain / CC0 are returned.
_STOP = set("the and for with from into near painting paintings painted picture photo photograph portrait print drawing "
            "detail view image museum exterior interior artist work scene self van von der del".split())


def _words(text):
    import unicodedata
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z0-9]{3,}", text)


def _fits(query, name, *more):
    """Museum searches are loose (they answer almost anything): most of the telling words must really be in the record,
    and at least half of them in `name` (its title, artist and subject tags), not just mentioned in passing."""
    want = {w for w in _words(query) if w not in _STOP}
    named = want & set(_words(name))
    found = named | (want & set(_words(" ".join(m or "" for m in more))))
    return bool(want) and len(named) / len(want) >= 0.5 and len(found) / len(want) >= 0.6


def _museum_json(url):
    """One quick try: a museum that is down must never hold up a request (Commons stays the main source)."""
    req = urllib.request.Request(url, headers=headers_for(url))
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


def _pic(museum, title, artist, date, url, small, width, height, desc):
    return dict(title=f"{title} ({museum})", url=url, full=url, small=small, width=width, height=height, licence="CC0",
                artist=_strip(artist)[:80], credit="", desc=_strip(f"{date}. {desc}")[:160], source=museum)


def cleveland_search(query, limit, min_width):
    data = _museum_json("https://openaccess-api.clevelandart.org/api/artworks/?" + urllib.parse.urlencode(
        dict(q=query, cc0=1, has_image=1, limit=limit * 4)))
    out = []
    for a in data.get("data", []):
        im = a.get("images") or {}
        big, web = im.get("print") or im.get("web") or {}, im.get("web") or {}
        artist = "; ".join(c.get("description") or "" for c in a.get("creators") or [])
        desc = _strip(a.get("description") or a.get("tombstone"))
        if a.get("share_license_status") == "CC0" and big.get("url") and int(big.get("width") or 0) >= min_width \
                and _fits(query, f"{a.get('title')} {artist}", desc, a.get("type"), " ".join(a.get("culture") or [])):
            out.append(_pic("Cleveland Museum of Art", a["title"], artist, a.get("creation_date"), big["url"],
                            web.get("url") or big["url"], int(big["width"]), int(big.get("height") or 0), desc))
    return out[:limit]


def chicago_search(query, limit, min_width):
    data = _museum_json("https://api.artic.edu/api/v1/artworks/search?" + urllib.parse.urlencode({
        "q": query, "query[term][is_public_domain]": "true", "limit": limit * 4,
        "fields": "title,artist_display,date_display,image_id,is_public_domain,thumbnail,place_of_origin,short_description,artwork_type_title"}))
    iiif = (data.get("config") or {}).get("iiif_url") or "https://www.artic.edu/iiif/2"
    out = []
    for a in data.get("data", []):
        th = a.get("thumbnail") or {}
        w, h = int(th.get("width") or 0), int(th.get("height") or 0)
        if not (a.get("is_public_domain") and a.get("image_id") and w >= min_width):
            continue
        desc = a.get("short_description") or th.get("alt_text") or ""
        if not _fits(query, f"{a.get('title')} {a.get('artist_display')}", desc, a.get("place_of_origin"), a.get("artwork_type_title")):
            continue
        base = f"{iiif}/{a['image_id']}/full"
        url = f"{base}/{min(w, 1686)},/0/default.jpg"      # the largest size their server hands out without fuss
        w, h = _jpeg_size(url)
        if w < min_width:
            continue
        out.append(_pic("Art Institute of Chicago", a["title"], a.get("artist_display"), a.get("date_display"),
                        url, f"{base}/843,/0/default.jpg", w, h, desc))
        if len(out) >= limit:
            break
    return out


def met_search(query, limit, min_width):
    import time, urllib.error
    api = "https://collectionapi.metmuseum.org/public/collection/"      # search moved to v1.1 in 2026, objects stayed on v1
    ids = _museum_json(api + "v1.1/search?" + urllib.parse.urlencode(dict(hasImages="true", q=query, offset=0, limit=limit * 4))).get("objectIDs") or []
    out = []
    for i in ids[:limit * 4]:
        time.sleep(0.5)                  # the Met turns away anyone who asks too fast
        try:
            a = _museum_json(f"{api}v1/objects/{i}")
        except urllib.error.HTTPError as e:
            if e.code == 404:            # some ids in their own search no longer exist
                continue
            raise
        tags = " ".join(t.get("term") or "" for t in a.get("tags") or [])
        where = " ".join(a.get(k) or "" for k in ("culture", "period", "country", "city", "objectName", "medium"))
        if not (a.get("isPublicDomain") and a.get("primaryImage")
                and _fits(query, f"{a.get('title')} {a.get('artistDisplayName')} {tags}", where)):
            continue
        big = urllib.parse.quote(a["primaryImage"], safe=":/%")
        small = urllib.parse.quote(a.get("primaryImageSmall") or a["primaryImage"], safe=":/%")
        w, h = _jpeg_size(big)
        if w >= min_width:
            out.append(_pic("The Met", a["title"], a.get("artistDisplayName"), a.get("objectDate"), big, small, w, h, a.get("medium") or ""))
        if len(out) >= limit:
            break
    return out


def _jpeg_size(url):
    """The real size of a picture, from just the start of the file (the Met lists none; Chicago sometimes sends a smaller one)."""
    from PIL import ImageFile
    try:
        req = urllib.request.Request(url, headers=headers_for(url))
        parser = ImageFile.Parser()
        with urllib.request.urlopen(req, timeout=20) as r:
            for _ in range(64):
                chunk = r.read(16384)
                if not chunk:
                    break
                parser.feed(chunk)
                if parser.image:
                    return parser.image.size
    except Exception as e:
        print("size check failed:", url, e, flush=True)
    return (0, 0)


_refused = set()


def museum_search(query, limit=3, min_width=1000):
    """Up to `limit` CC0 works, taking turns between the museums. A museum that fails is skipped."""
    import urllib.error
    found = []
    for name, search in (("Cleveland", cleveland_search), ("Chicago", chicago_search), ("Met", met_search)):
        if name in _refused:
            continue
        try:
            found.append(search(query, limit, min_width))
        except Exception as e:
            print("museum skipped:", name, query, e, flush=True)
            if isinstance(e, urllib.error.HTTPError) and e.code in (403, 429):
                _refused.add(name)       # it said no: leave it alone for the rest of this run
    out = []
    for n in range(limit):
        out += [f[n] for f in found if len(f) > n]
    return out[:limit]


def find_pictures(query, limit=3, min_width=1000):
    """Wikimedia Commons first; the museums fill whatever it leaves empty. Start a search with "museum:" to ask only the museums."""
    if query.lower().startswith("museum:"):
        return museum_search(query[7:].strip(), limit, min_width)
    try:
        out = commons_search(query, limit=limit, min_width=min_width)
    except Exception as e:
        print("search failed:", query, e, flush=True)
        out = []
    if len(out) < limit and not query.lower().startswith("file:"):
        out += museum_search(query, limit - len(out), min_width)
    return out


def run_request(path):
    """Phase 1 of a Paintings video. A request names a painting and things to look for; this downloads
    candidates and writes small previews into inbox/<id>/ for the writer to look at."""
    from PIL import Image, ImageDraw
    req = json.load(open(path))
    for item in req["items"]:
        d = os.path.join(ROOT, "inbox", item["id"])
        os.makedirs(d, exist_ok=True)
        meta = dict(id=item["id"], painting=None, inserts={})
        cands = commons_search(item["painting"], limit=3, min_width=1500) if item.get("painting") else []
        if item.get("painting") and not cands and item["painting"].lower().startswith("file:"):      # wrong title: search for its words instead
            cands = commons_search(item.get("painting_search") or re.sub(r"\.\w+$", "", item["painting"][5:]), limit=3, min_width=1500)
        if cands:
            best = next((c for c in cands if c["width"] >= 2000), cands[0])
            tmp = get(sized(best["url"], 960), os.path.join(CACHE, "tmp", item["id"] + "_p.jpg"))
            im = Image.open(tmp).convert("RGB")
            im.thumbnail((1024, 1024))
            im.save(os.path.join(d, "painting_preview.jpg"), quality=82)
            meta["painting"] = best
        sheet, cell = [], 380
        for key, query in item.get("look_for", {}).items():
            found = find_pictures(query)
            meta["inserts"][key] = found
            for n, c in enumerate(found):
                try:
                    tmp = get(c.get("small") or sized(c["url"], 500), os.path.join(CACHE, "tmp", f"{item['id']}_{key}_{n}.jpg"))
                    im = Image.open(tmp).convert("RGB")
                    im.thumbnail((cell, cell - 40))
                    sheet.append((f"{key} #{n}", im))
                except Exception as e:
                    print("preview failed", c["title"], e)
        if sheet:
            cols = 3
            rows = (len(sheet) + cols - 1) // cols
            canvas = Image.new("RGB", (cols * cell, rows * cell), "#111")
            dr = ImageDraw.Draw(canvas)
            for i, (label, im) in enumerate(sheet):
                x, y = (i % cols) * cell, (i // cols) * cell
                canvas.paste(im, (x + (cell - im.width) // 2, y + 30))
                dr.text((x + 8, y + 8), label, fill="#fff")
            canvas.save(os.path.join(d, "inserts_preview.jpg"), quality=78)
        json.dump(meta, open(os.path.join(d, "meta.json"), "w"), indent=1)
        print("inbox ready:", item["id"], "painting" if meta["painting"] else "NO PAINTING FOUND", {k: len(v) for k, v in meta["inserts"].items()})


def resolve_spec_assets(spec):
    """Phase 2: download the full-size files a spec points at (by inbox choice) just before rendering."""
    credits = []
    d = os.path.join(ROOT, "inbox", spec["id"])
    # the picture list lives in inbox/<id>/ until the first render, then is kept in specs/meta/<id>.json for remakes
    found = [q for q in (os.path.join(d, "meta.json"), os.path.join(ROOT, "specs", "meta", spec["id"] + ".json")) if os.path.exists(q)]
    meta = json.load(open(found[0])) if found else None
    if spec.get("channel") != "paintings":          # Philosophy: real photos shown as "photo" overlays
        for ov in spec.get("overlays", []):
            if ov.get("type") == "photo" and not os.path.exists(os.path.join(ROOT, ov.get("file", "__none__"))):
                if meta is None:
                    raise FileNotFoundError(f'no picture list for {spec["id"]}: push requests/{spec["id"]}.json first')
                key, n = ov["pick"]
                src = meta["inserts"][key][n]
                ov["file"] = os.path.relpath(get(sized(src["url"], 1280), os.path.join(CACHE, "img", f"{spec['id']}_{key}_{n}.jpg")), ROOT)
                if src.get("credit"):
                    ov.setdefault("credit", src["credit"])
                    credits.append(f'{ov.get("caption", key)}: {src["credit"]} (Wikimedia Commons)')
        return credits
    needs = not os.path.exists(os.path.join(ROOT, spec["painting"].get("file", "__none__"))) or any(
        e.get("type") == "insert" and e.get("kind") == "image" and not os.path.exists(os.path.join(ROOT, e.get("file", "__none__"))) for e in spec["timeline"])
    if needs and meta is None:
        raise FileNotFoundError(f'no picture list for {spec["id"]}: expected inbox/{spec["id"]}/meta.json or specs/meta/{spec["id"]}.json (push a request first)')
    p = spec["painting"]
    if not os.path.exists(os.path.join(ROOT, p.get("file", "__none__"))):
        src = meta["painting"]
        p["file"] = os.path.relpath(get(src["url"], os.path.join(CACHE, "img", spec["id"] + "_painting.jpg")), ROOT)
        if src.get("credit"):
            credits.append(f'Painting image: {src["credit"]}')
    for ev in spec["timeline"]:
        if ev.get("type") == "insert" and ev.get("kind") == "image" and not os.path.exists(os.path.join(ROOT, ev.get("file", "__none__"))):
            key, n = ev["pick"]
            src = meta["inserts"][key][n]
            ev["file"] = os.path.relpath(get(sized(src["url"], 1920), os.path.join(CACHE, "img", f"{spec['id']}_{key}_{n}.jpg")), ROOT)
            if src.get("credit"):
                ev.setdefault("credit", "Photo: " + src["credit"])
                credits.append(f'{ev.get("caption", key)}: {src["credit"]} (Wikimedia Commons)')
    return credits


if __name__ == "__main__":
    if sys.argv[1] == "request":
        for path in sys.argv[2:]:
            run_request(path)
    elif sys.argv[1] == "base":
        ensure_models(); ensure_piano(); ensure_countries()
