"""The bake-off: run the same lines and shots through several voice, image and video models.

  python bakeoff/run.py --what voices|looks|motion|all [--channels davinci,diogenes] [--frames L3,L7] [--max-usd 12]
  python bakeoff/run.py --finalize <release-tag>      after the files are on a release: write catalog/bakeoff/<tag>.json

Keys come from the environment (GitHub secrets); a provider without a key is skipped:
  FAL_KEY (images and video)  ELEVENLABS_API_KEY  FISH_API_KEY  INWORLD_API_KEY

Each sample gets an id (V = voice, L = look, M = motion), a file in out/bakeoff/ and an estimated cost.
Errors are recorded and shown on the results page; one failing model never stops the others.
The run stops starting new paid generations once the estimated spend reaches --max-usd.
"""
import argparse, base64, json, os, re, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = json.loads((ROOT / "bakeoff" / "plan.json").read_text())
OUT = ROOT / "out" / "bakeoff"
CAT = ROOT / "catalog" / "bakeoff"
MYT = timezone(timedelta(hours=8))
LOCK = threading.Lock()
RESULTS, SPENT = [], [0.0]


def log(*a):
    print(*a, flush=True)


# ---------- plumbing ----------

def http(method, url, body=None, headers=None, raw=False, timeout=300, tries=3):
    data = json.dumps(body).encode() if isinstance(body, (dict, list)) else body
    h = {"Content-Type": "application/json"} if isinstance(body, (dict, list)) else {}
    h.update(headers or {})
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                b = r.read()
                return b if raw else (json.loads(b) if b[:1] in (b"{", b"[") else b)
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                time.sleep(8 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code}: {text[:400]}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < tries - 1:
                time.sleep(8 * (attempt + 1))
                continue
            raise RuntimeError(f"network: {e}")


def add(item):
    with LOCK:
        prefix = item["section"][0].upper()
        n = sum(1 for r in RESULTS if r["id"].startswith(prefix)) + 1
        item["id"] = f"{prefix}{n}"
        RESULTS.append(item)
        save()
    return item


def save():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(RESULTS, indent=1, ensure_ascii=False))


def spend(usd, max_usd):
    with LOCK:
        if SPENT[0] + usd > max_usd + 1e-9:
            return False
        SPENT[0] += usd
        return True


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]


# ---------- voices ----------

def eleven(channel, text, names):
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        return
    H = {"xi-api-key": key}
    try:
        voices = http("GET", "https://api.elevenlabs.io/v1/voices", headers=H)["voices"]
        models = [m["model_id"] for m in http("GET", "https://api.elevenlabs.io/v1/models", headers=H)
                  if m.get("can_do_text_to_speech", True)]
    except Exception as e:
        add({"section": "voices", "channel": channel, "provider": "ElevenLabs", "label": "setup", "error": str(e)})
        return
    model = next((m for want in PLAN["tts"]["elevenlabs"]["models_preferred"] for m in models if m == want), None) \
        or next((m for m in models if "v4" in m and "turbo" not in m and "flash" not in m), models[0] if models else "eleven_multilingual_v2")
    by_name = {v["name"].split(" ")[0].split("-")[0].strip().lower(): v for v in voices}
    usd = len(text) / 1000 * PLAN["tts"]["elevenlabs"]["usd_per_1k_chars"]
    for name in names:
        v = by_name.get(name.lower())
        item = {"section": "voices", "channel": channel, "provider": "ElevenLabs", "model": model,
                "label": f"ElevenLabs {name}", "voice": name, "usd": round(usd, 4)}
        if not v:
            add(item | {"error": f"voice '{name}' is not in this account's voice list"})
            continue
        item["voice_id"] = v["voice_id"]
        try:
            audio = http("POST", f"https://api.elevenlabs.io/v1/text-to-speech/{v['voice_id']}?output_format=mp3_44100_128",
                         {"text": text, "model_id": model}, headers=H, raw=True)
            item = add(item)
            f = OUT / f"{item['id']}_{channel}_elevenlabs-{slug(name)}.mp3"
            f.write_bytes(audio)
            item["file"] = f.name
            save()
        except Exception as e:
            add(item | {"error": str(e)})


def fish(channel, text, queries):
    key = os.environ.get("FISH_API_KEY", "").strip()
    if not key:
        return
    H = {"Authorization": "Bearer " + key}
    usd = len(text.encode()) / 1e6 * PLAN["tts"]["fish"]["usd_per_1m_bytes"]
    seen = set()
    for q in queries:
        try:
            res = http("GET", "https://api.fish.audio/model?" + urllib.parse.urlencode(
                {"page_size": 10, "page_number": 1, "title": q, "language": "en", "sort_by": "score"}), headers=H)
            items = [m for m in res.get("items", []) if m.get("_id") not in seen]
        except Exception as e:
            add({"section": "voices", "channel": channel, "provider": "Fish Audio", "label": f"search '{q}'", "error": str(e)})
            continue
        if not items:
            add({"section": "voices", "channel": channel, "provider": "Fish Audio", "label": f"search '{q}'", "error": "no voice found"})
            continue
        m = items[0]
        seen.add(m["_id"])
        item = {"section": "voices", "channel": channel, "provider": "Fish Audio", "label": f"Fish {m.get('title', '')[:40]}",
                "voice": m.get("title"), "voice_id": m["_id"], "usd": round(usd, 4)}
        last = None
        for model in PLAN["tts"]["fish"]["models_preferred"]:
            try:
                audio = http("POST", "https://api.fish.audio/v1/tts",
                             {"text": text, "reference_id": m["_id"], "format": "mp3", "mp3_bitrate": 128,
                              "normalize": True, "latency": "normal"}, headers=H | {"model": model}, raw=True, tries=2)
                if len(audio) < 2000:
                    raise RuntimeError("empty audio")
                item = add(item | {"model": model})
                f = OUT / f"{item['id']}_{channel}_fish-{slug(m.get('title', 'voice'))}.mp3"
                f.write_bytes(audio)
                item["file"] = f.name
                save()
                last = None
                break
            except Exception as e:
                last = e
        if last:
            add(item | {"error": str(last)})


def inworld(channel, text, names):
    key = os.environ.get("INWORLD_API_KEY", "").strip()
    if not key:
        return
    H = {"Authorization": "Basic " + key}
    usd = len(text) / 1e6 * PLAN["tts"]["inworld"]["usd_per_1m_chars"]
    try:
        voices = http("GET", "https://api.inworld.ai/tts/v1/voices?filter=language%3Den", headers=H).get("voices", [])
        ids = {v.get("voiceId", v.get("displayName", "")).lower(): v.get("voiceId") for v in voices}
    except Exception as e:
        ids = {}
        log(f"inworld voice list: {e}")
    for name in names:
        vid = ids.get(name.lower(), name)
        item = {"section": "voices", "channel": channel, "provider": "Inworld", "label": f"Inworld {name}",
                "voice": name, "voice_id": vid, "usd": round(usd, 6)}
        last = None
        for model in PLAN["tts"]["inworld"]["models_preferred"]:
            try:
                res = http("POST", "https://api.inworld.ai/tts/v1/voice",
                           {"text": text, "voiceId": vid, "modelId": model,
                            "audioConfig": {"audioEncoding": "MP3", "sampleRateHertz": 44100}}, headers=H, tries=2)
                audio = base64.b64decode(res["audioContent"])
                item = add(item | {"model": model})
                f = OUT / f"{item['id']}_{channel}_inworld-{slug(name)}.mp3"
                f.write_bytes(audio)
                item["file"] = f.name
                save()
                last = None
                break
            except Exception as e:
                last = e
        if last:
            add(item | {"error": str(last)})


def run_voices(channels):
    for ch in channels:
        c = PLAN["channels"][ch]
        log(f"voices: {ch}")
        eleven(ch, c["voice_text"], c["voices"].get("elevenlabs", []))
        fish(ch, c["voice_text"], c["voices"].get("fish", []))
        inworld(ch, c["voice_text"], c["voices"].get("inworld", []))


# ---------- fal (images and video) ----------

SCHEMAS = {}


def fal_schema(model):
    """The model's input properties, read from fal's OpenAPI document (so renamed fields still work)."""
    if model in SCHEMAS:
        return SCHEMAS[model]
    props = {}
    try:
        doc = http("GET", "https://fal.ai/api/openapi/queue/openapi.json?" + urllib.parse.urlencode({"endpoint_id": model}), tries=2)
        post = next(p["post"] for p in doc.get("paths", {}).values() if "post" in p and "requestBody" in p["post"])
        ref = post["requestBody"]["content"]["application/json"]["schema"]["$ref"].split("/")[-1]
        props = doc["components"]["schemas"][ref].get("properties", {})
    except Exception as e:
        log(f"   (no schema for {model}: {e}; using the usual field names)")
    SCHEMAS[model] = props
    return props


def pick_enum(prop, wanted):
    vals = prop.get("enum") or (prop.get("anyOf") and [x for a in prop["anyOf"] for x in a.get("enum", [])]) or []
    for w in wanted:
        for v in vals:
            if str(v).lower() == str(w).lower():
                return v
    return None


def fal_input(model, prompt, image=None, seconds=None, negative=None):
    p = fal_schema(model)
    x = {"prompt": prompt}
    if image:
        key = next((k for k in ("image_url", "start_image_url", "first_frame_url", "image_urls") if k in p), "image_url")
        x[key] = [image] if key == "image_urls" else image
    if seconds and ("duration" in p or not p):
        prop = p.get("duration", {})
        vals = prop.get("enum") or []
        if vals:
            nums = sorted(vals, key=lambda v: float(re.sub(r"[^0-9.]", "", str(v)) or 0))
            x["duration"] = next((v for v in nums if float(re.sub(r"[^0-9.]", "", str(v)) or 0) >= seconds), nums[-1])
        else:
            x["duration"] = str(seconds) if prop.get("type") == "string" or not p else seconds
    if "aspect_ratio" in p:
        v = pick_enum(p["aspect_ratio"], ["9:16"])
        if v or not (p["aspect_ratio"].get("enum")):
            x["aspect_ratio"] = v or "9:16"
    elif "image_size" in p and not image:
        v = pick_enum(p["image_size"], ["portrait_16_9"])
        x["image_size"] = v or {"width": 1080, "height": 1920}
    if "resolution" in p:
        v = pick_enum(p["resolution"], ["768P", "768p", "720p", "720P", "1K"])
        if v:
            x["resolution"] = v
    if "num_images" in p:
        x["num_images"] = 1
    if "output_format" in p and pick_enum(p["output_format"], ["jpeg"]):
        x["output_format"] = "jpeg"
    if "generate_audio" in p:
        x["generate_audio"] = False
    if negative and "negative_prompt" in p:
        x["negative_prompt"] = negative
    return x


def fal_run(model, inp, timeout_s=1200):
    key = os.environ["FAL_KEY"].strip()
    H = {"Authorization": "Key " + key}
    sub = http("POST", f"https://queue.fal.run/{model}", inp, headers=H)
    status_url, response_url = sub["status_url"], sub["response_url"]
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        time.sleep(5)
        st = http("GET", status_url, headers=H)
        if st.get("status") == "COMPLETED":
            return http("GET", response_url, headers=H)
        if st.get("status") in ("FAILED", "ERROR"):
            raise RuntimeError(f"fal: {st}")
    raise RuntimeError("fal: timed out")


def download(url, path):
    path.write_bytes(http("GET", url, raw=True, timeout=600))


def run_looks(channels, max_usd):
    if not os.environ.get("FAL_KEY", "").strip():
        log("looks: no FAL_KEY, skipped")
        return
    jobs = []
    for ch in channels:
        for style, s in PLAN["channels"][ch]["styles"].items():
            for si, prompt in enumerate(s["shots"], 1):
                for m in PLAN["image_models"]:
                    jobs.append((ch, style, s["name"], si, prompt, m))

    def one(job):
        ch, style, sname, si, prompt, m = job
        item = {"section": "looks", "channel": ch, "style": style, "style_name": sname, "shot": si,
                "model": m["id"], "label": f"{m['label']} · style {style} · shot {si}", "usd": m["usd_per_image"],
                "prompt": prompt}
        if not spend(m["usd_per_image"], max_usd):
            return add(item | {"error": "skipped: budget reached", "usd": 0})
        t0 = time.time()
        try:
            res = fal_run(m["id"], fal_input(m["id"], prompt + " No text, no watermark.", negative=PLAN["negative"]))
            url = (res.get("images") or [res.get("image")])[0]["url"]
            item = add(item | {"fal_url": url, "secs": round(time.time() - t0)})
            f = OUT / f"{item['id']}_{ch}_{style}{si}_{slug(m['label'])}.jpg"
            download(url, f)
            item["file"] = f.name
            save()
        except Exception as e:
            add(item | {"error": str(e)})

    with ThreadPoolExecutor(2) as ex:
        list(ex.map(one, jobs))


def run_motion(channels, frames, max_usd):
    if not os.environ.get("FAL_KEY", "").strip():
        log("motion: no FAL_KEY, skipped")
        return
    # this run's looks first, then earlier runs, newest first; an id like "L3" means the newest L3
    looks = [r for r in RESULTS + previous_results()
             if r.get("section") == "looks" and not r.get("error") and (r.get("url") or r.get("fal_url"))]
    if frames:
        chosen, taken = [], set()
        for r in looks:
            if r["id"] in frames and r["id"] not in taken:
                taken.add(r["id"])
                chosen.append(r)
        missing = frames - taken
        if missing:
            log(f"motion: no look with id {', '.join(sorted(missing))}")
    else:   # default: shot 1 of each style from the first model that worked
        chosen, seen = [], set()
        for r in looks:
            k = (r["channel"], r["style"])
            if r.get("shot") == 1 and r["channel"] in channels and k not in seen and not r.get("error"):
                seen.add(k)
                chosen.append(r)
    jobs = [(r, m) for r in chosen for m in PLAN["video_models"]]

    def one(job):
        r, m = job
        ch, style = r["channel"], r["style"]
        motion = PLAN["channels"][ch]["styles"][style]["motion"]
        usd = round(m["usd_per_second"] * m["seconds"], 3)
        item = {"section": "motion", "channel": ch, "style": style, "from": r["id"], "model": m["id"],
                "label": f"{m['label']} · from {r['id']}", "usd": usd, "prompt": motion}
        if not spend(usd, max_usd):
            return add(item | {"error": "skipped: budget reached", "usd": 0})
        image = r.get("url") or r.get("fal_url")      # the release copy lasts; fal's own link may expire
        t0 = time.time()
        try:
            res = fal_run(m["id"], fal_input(m["id"], motion, image=image, seconds=m["seconds"], negative=PLAN["negative"]))
            url = (res.get("video") or {}).get("url") or (res.get("videos") or [{}])[0].get("url")
            item = add(item | {"fal_url": url, "secs": round(time.time() - t0)})
            f = OUT / f"{item['id']}_{ch}_{style}_{slug(m['label'])}.mp4"
            download(url, f)
            item["file"] = f.name
            save()
        except Exception as e:
            add(item | {"error": str(e)})

    with ThreadPoolExecutor(2) as ex:
        list(ex.map(one, jobs))


def previous_results():
    """Samples of earlier runs, newest run first."""
    out = []
    for f in sorted(CAT.glob("bakeoff-*.json"), reverse=True):
        out += json.loads(f.read_text()).get("items", [])
    return out


# ---------- publishing ----------

def finalize(tag):
    """Write catalog/bakeoff/<tag>.json: every sample with its public URL on the release."""
    res = json.loads((OUT / "results.json").read_text()) if (OUT / "results.json").exists() else []
    repo = os.environ.get("GITHUB_REPOSITORY", "JohnDoeSKipper/clipper")
    for r in res:
        if r.get("file"):
            r["url"] = f"https://github.com/{repo}/releases/download/{tag}/{r['file']}"
    CAT.mkdir(parents=True, exist_ok=True)
    doc = {"tag": tag, "made": datetime.now(MYT).isoformat(timespec="minutes"),
           "spent_usd": round(sum(r.get("usd", 0) for r in res if r.get("file")), 3), "items": res}
    (CAT / f"{tag}.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    ok = sum(1 for r in res if r.get("file"))
    log(f"{tag}: {ok} samples, {len(res) - ok} errors, about ${doc['spent_usd']}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--what", default="voices")
    a.add_argument("--channels", default="all")
    a.add_argument("--frames", default="")
    a.add_argument("--max-usd", type=float, default=PLAN["max_usd_default"])
    a.add_argument("--finalize", default="")
    args = a.parse_args()
    if args.finalize:
        return finalize(args.finalize)
    channels = list(PLAN["channels"]) if args.channels in ("", "all") else [c.strip() for c in args.channels.split(",")]
    frames = {f.strip().upper() for f in args.frames.split(",") if f.strip()}
    OUT.mkdir(parents=True, exist_ok=True)
    what = args.what
    if what in ("voices", "all"):
        run_voices(channels)
    if what in ("looks", "all"):
        run_looks(channels, args.max_usd)
    if what in ("motion", "all"):
        run_motion(channels, frames, args.max_usd)
    ok = [r for r in RESULTS if r.get("file")]
    bad = [r for r in RESULTS if r.get("error")]
    log(f"done: {len(ok)} samples, {len(bad)} errors, estimated fal spend ${SPENT[0]:.2f}")
    for r in bad:
        log(f"  {r['id']} {r.get('label')}: {r['error'][:200]}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write(f"## Bake-off ({what})\n\n{len(ok)} samples, {len(bad)} errors, estimated spend ${SPENT[0]:.2f}\n\n"
                    + "\n".join(f"- {r['id']} {r.get('label')}: {r['error'][:200]}" for r in bad) + "\n")
    if not ok:
        sys.exit("no samples were made (check the keys and the errors above)")


if __name__ == "__main__":
    main()
