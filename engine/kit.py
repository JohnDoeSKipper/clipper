"""Tonight's posting kit, plus a page for every video ever made.

Runs from .github/workflows/kit.yml four times a day and after every render.
For each account in catalog/posting.json it takes the oldest finished video not
handed out yet, writes site/index.html with it, and records it in
catalog/posted.json. It also writes, for EVERY video on the Releases page:

  site/v/<id>/index.html   preview, save, caption, YouTube title, channel, date
  site/v/index.html        "All videos", newest first, grouped by channel

GitHub Pages then serves site/ at https://<owner>.github.io/clipper/

Pages allows 1 GB per site and 100 MB per file, and the videos together are far
bigger, so only some mp4s are copied into site/m/: tonight's first, then the
newest, up to BUDGET_MB. A page whose video is not on Pages saves it straight
from the release asset instead (still one tap).

  python engine/kit.py            build the site (and record tonight's videos as handed out)
  python engine/kit.py --dry-run  build it without recording anything
"""
import html, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from post import ROOT, CONFIG, LEDGER, MYT, REPO, gh_api, pick  # noqa: E402

SITE = ROOT / "site"
DRY = "--dry-run" in sys.argv
LABEL = {"paintings": "davinci decode", "philosophy": "diogenes decode"}
FILE_LIMIT = 95_000_000                                        # Pages: 100 MB per file, with margin
BUDGET = int(os.environ.get("KIT_BUDGET_MB", "850")) * 1_000_000  # Pages: 1 GB per site, with margin
e = html.escape


# ---------- data ----------

def spec_of(vid):
    for d in ("done", "review", "queue", "failed"):
        p = ROOT / "specs" / d / f"{vid}.json"
        if p.exists():
            return json.loads(p.read_text())
    return {}


def youtube_title(spec, caption):
    first = caption.split("\n")[0].split(". ")[0].strip().rstrip(".")
    t = spec.get("post", {}).get("youtube_title") or first or (spec.get("title") or "").title()
    t = t if len(t) <= 90 else t[:87].rsplit(" ", 1)[0] + "…"
    return t + " #Shorts"


def release_videos():
    """Every mp4 on the Releases page, one entry per video id (the newest release wins;
    earlier versions of a remade video are kept in "older")."""
    found, page = [], 1
    while True:
        rels = gh_api(f"releases?per_page=50&page={page}")
        if not rels:
            break
        for r in rels:
            if not r["tag_name"].startswith("videos-") or r.get("draft"):
                continue
            assets = {a["name"]: a for a in r["assets"]}
            for name, a in assets.items():
                if name.endswith(".mp4"):
                    vid = name[:-4]
                    txt = assets.get(vid + ".txt")
                    found.append({"id": vid, "date": r["tag_name"][7:], "tag": r["tag_name"],
                                  "url": a["browser_download_url"], "size": a["size"],
                                  "updated": a.get("updated_at", ""),
                                  "txt": txt["browser_download_url"] if txt else None})
        if len(rels) < 50:
            break
        page += 1
    videos = {}
    for v in sorted(found, key=lambda v: (v["date"], v["updated"])):
        prev = videos.get(v["id"])
        v["older"] = (prev["older"] + [prev]) if prev else []
        videos[v["id"]] = v
    return len(found), videos


def fetch(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def download(url, dest, tries=4):
    tmp = dest.with_suffix(".part")
    for i in range(tries):
        try:
            urllib.request.urlretrieve(url, tmp)
            tmp.replace(dest)
            return True
        except Exception as ex:
            print(f"download {dest.name} failed ({ex}); try {i + 1}/{tries}")
            time.sleep(5 * (i + 1))
    return False


def choose_hosted(videos, tonight):
    """Which mp4s go on Pages: tonight's first, then the newest, within the budget."""
    order = [videos[v] for v in tonight if v in videos]
    order += sorted((v for v in videos.values() if v["id"] not in tonight),
                    key=lambda v: (v["date"], v["updated"], v["id"]), reverse=True)
    hosted, total = [], 0
    for v in order:
        if v["size"] <= FILE_LIMIT and total + v["size"] <= BUDGET:
            hosted.append(v["id"])
            total += v["size"]
    return hosted


# ---------- html ----------

CSS = """
*{box-sizing:border-box}
body{margin:0;font:17px/1.45 -apple-system,system-ui,sans-serif;background:#111;color:#eee}
main{max-width:520px;margin:auto;padding:16px}
a{color:#4da3ff}
h1{font-size:23px;margin:8px 0 4px;line-height:1.25}h2{font-size:19px;margin:0 0 10px}
.sub{color:#999;margin:0 0 16px}
section{background:#1c1c1e;border-radius:14px;padding:14px;margin:0 0 18px}
video{display:block;width:100%;max-height:62vh;border-radius:10px;background:#000;margin-bottom:10px}
button,.btn{display:block;width:100%;padding:14px;margin:10px 0;border:0;border-radius:12px;background:#2c2c2e;color:#eee;font-size:17px;text-align:center;text-decoration:none;font-family:inherit;cursor:pointer}
button.big,.btn.big{background:#0a84ff;color:#fff;font-weight:600;padding:17px;font-size:18px}
button.nav,.btn.nav{background:#2c2c2e;color:#fff;font-weight:600}
textarea,input[readonly]{width:100%;background:#000;color:#ccc;border:1px solid #333;border-radius:8px;padding:8px;font-size:14px;font-family:inherit}
.checks{display:flex;gap:16px;flex-wrap:wrap;margin-top:12px}.checks label{font-size:15px;display:flex;align-items:center;gap:6px}
input[type=checkbox]{width:24px;height:24px;margin:0;flex:none;accent-color:#30d158}
.posted{display:flex;align-items:center;gap:10px;padding:12px;margin:10px 0 0;background:#2c2c2e;border-radius:12px;font-size:17px;font-weight:600}
.none{color:#aaa}.small{color:#888;font-size:13px;margin:10px 0 0}.note{color:#aaa;font-size:14px;margin:4px 0 8px}
.row{display:flex;align-items:center;gap:12px;padding:12px 0;border-top:1px solid #2c2c2e}
.row:first-of-type{border-top:0}
.row a{flex:1;text-decoration:none;color:#eee;min-height:44px;display:flex;flex-direction:column;justify-content:center}
.row a b{font-weight:600;font-size:16px}.row a span{color:#888;font-size:13px}
.row label{display:flex;flex-direction:column;align-items:center;font-size:11px;color:#888;gap:3px;min-width:52px;padding:4px}
.row.done a b{color:#8e8e93}
"""

JS = """
function copy(id,b){var el=document.getElementById(id);var t=el.value;
 (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).catch(function(){el.select();document.execCommand('copy')});
 var o=b.textContent;b.textContent='Copied ✓';setTimeout(function(){b.textContent=o},1500)}
async function saveVideo(u,n,btn){var o=btn&&btn.textContent;if(btn)btn.textContent='Preparing video…';
 try{var r=await fetch(u);var b=await r.blob();
 var f=new File([b],n,{type:'video/mp4'});
 if(navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f]});return}}catch(e){if(e.name==='AbortError')return}
 finally{if(btn)btn.textContent=o}
 var a=document.createElement('a');a.href=u;a.download=n;document.body.appendChild(a);a.click();a.remove()}
function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
function tally(){var all=document.querySelectorAll('input[data-posted]'),n=0;
 all.forEach(function(c){if(c.checked)n++;var r=c.closest('.row');if(r)r.classList.toggle('done',c.checked)});
 var t=document.getElementById('tally');if(t)t.textContent=n+' of '+all.length+' ticked as posted on this phone'}
document.querySelectorAll('input[data-k]').forEach(function(c){
 c.checked=store(c.dataset.k)==='1';
 c.onchange=function(){store(c.dataset.k,c.checked?'1':'0');tally()}});
tally();
"""


def page(title, body, base):
    return f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<meta name=color-scheme content=dark>
<title>{e(title)} · CLIPPER</title>
<style>{CSS}</style></head><body><main>
{body}
</main><script>{JS}</script></body></html>"""


def media(v, hosted, base):
    """(src for <video>, save button html) for a video, relative to a page at depth `base`."""
    vid = v["id"]
    if vid in hosted:
        src = f"{base}m/{vid}.mp4"
        save = f"""<button class=big onclick="saveVideo('{src}','{vid}.mp4',this)">{{n}}Save video to phone</button>"""
    else:
        src = v["url"]
        save = (f"""<a class="btn big" href="{e(v['url'])}">{{n}}Save video to phone</a>"""
                """<p class=note>Older video, saved from the Releases page. On iPhone it lands in Files → Downloads: open it there, tap Share → Save Video.</p>""")
    return src, save


def posted_box(vid, text="Posted"):
    return f'<label class=posted><input type=checkbox data-posted data-k="posted:{e(vid)}"> {text}</label>'


def video_page(v, info, hosted, handed):
    vid = v["id"]
    src, save = media(v, hosted, "../../")
    older = "".join(f'<li><a href="{e(o["url"])}">Version made {e(o["date"])}</a></li>' for o in reversed(v["older"]))
    older = f'<p class=small>Earlier versions (this video was remade):</p><ul class=small>{older}</ul>' if older else ""
    when = f" · in the kit on {e(handed)}" if handed else ""
    cap = info["caption"] or "(No caption file was published with this video.)"
    body = f"""<p class=small><a href="../">← All videos</a> · <a href="../../">Tonight's posts</a></p>
<h1>{e(info['title'])}</h1>
<p class=sub>{e(info['channel_name'])} · made {e(v['date'])}{when}</p>
<section>
<video src="{e(src)}#t=0.5" controls playsinline preload="metadata"></video>
{save.format(n="")}
<button class=big onclick="copy('cap', this)">Copy caption</button>
<textarea id=cap readonly rows=7>{e(cap)}</textarea>
<button onclick="copy('yt', this)">Copy YouTube title</button>
<input id=yt readonly value="{e(info['yt'])}">
{posted_box(vid, "Posted (ticked on this phone)")}
</section>
{older}
<p class=small>{e(vid)} · <a href="https://github.com/{REPO}/releases/tag/{e(v['tag'])}">release {e(v['tag'])}</a></p>"""
    return page(info["title"], body, "../../")


def index_page(videos, infos, now):
    groups = {}
    for v in videos.values():
        groups.setdefault(infos[v["id"]]["channel"] or "other", []).append(v)
    known = [c for c in LABEL if c in groups] + sorted(c for c in groups if c not in LABEL)
    parts = []
    for c in known:
        rows = sorted(groups[c], key=lambda v: (v["date"], v["updated"], v["id"]), reverse=True)
        items = "".join(f"""<div class=row><a href="{e(v['id'])}/"><b>{e(infos[v['id']]['title'])}</b><span>made {e(v['date'])} · {e(v['id'])}</span></a>
<label><input type=checkbox data-posted data-k="posted:{e(v['id'])}">Posted</label></div>""" for v in rows)
        name = LABEL.get(c, c.title())
        parts.append(f"<section><h2>{e(name)} <span class=small>({len(rows)})</span></h2>{items}</section>")
    body = f"""<p class=small><a href="../">← Tonight's posts</a></p>
<h1>All videos</h1>
<p class=sub>{len(videos)} videos, newest first · <span id=tally></span></p>
{''.join(parts)}
<p class=small>Updated {e(now.strftime('%d %b %Y %H:%M'))} Malaysia time. Ticks are saved in this phone's browser only.</p>"""
    return page("All videos", body, "../")


def card(acc, v, info, hosted, today):
    name = LABEL.get(acc["name"], acc["name"].title())
    if not v:
        return f"""<section><h2>{name}</h2><p class=none>Nothing new tonight. Approve a script on GitHub to make the next video.</p></section>"""
    vid = v["id"]
    src, save = media(v, hosted, "")
    k = f"{today}-{vid}"
    boxes = "".join(f'<label><input type=checkbox data-k="{k}-{p}"> {p}</label>' for p in ("Instagram + Facebook", "TikTok", "YouTube"))
    return f"""<section>
<h2>{name}</h2>
<video src="{e(src)}#t=0.5" controls playsinline preload="metadata"></video>
{save.format(n="1 · ")}
<button class=big onclick="copy('cap-{vid}', this)">2 · Copy caption</button>
<textarea id="cap-{vid}" readonly rows=6>{e(info['caption'])}</textarea>
<button onclick="copy('yt-{vid}', this)">YouTube title · copy</button>
<input id="yt-{vid}" readonly value="{e(info['yt'])}">
<div class=checks>{boxes}</div>
<p class=small>{e(vid)} · made {e(v['date'])} · <a href="v/{e(vid)}/">its own page</a></p>
</section>"""


def tonight_page(cards, now):
    body = f"""<h1>Tonight's posts</h1><p class=sub>{e(now.strftime('%A %d %B %Y'))} · post at 8:00 pm</p>
<a class="btn nav" href="v/">All videos →</a>
{''.join(cards)}
<p class=small>Every video ever made: <a href="v/">All videos</a> · <a href="https://github.com/{REPO}/releases">Releases page</a></p>"""
    return page("Tonight's posts", body, "")


# ---------- build ----------

BAKEOFF_CSS = """
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}.grid img,.grid video{width:100%;border-radius:8px;display:block;background:#000}
.tag{display:inline-block;background:#0a84ff;color:#fff;font-weight:700;border-radius:6px;padding:1px 7px;margin-right:6px;font-size:14px}
.item{margin:0 0 12px}.item p{margin:4px 0 0;font-size:13px;color:#aaa}.err{color:#ff6961;font-size:13px}
audio{width:100%;margin:6px 0 2px}h3{font-size:16px;margin:16px 0 8px;color:#ddd}
"""


def bakeoff_page():
    """site/bakeoff/: every bake-off run (bakeoff/run.py), newest first, with players, prices and ids."""
    runs = [json.loads(f.read_text()) for f in sorted((ROOT / "catalog" / "bakeoff").glob("bakeoff-*.json"), reverse=True)]
    if not runs:
        return
    names = {k: v["name"] for k, v in json.loads((ROOT / "bakeoff" / "plan.json").read_text())["channels"].items()}

    def item(r):
        head = f'<span class=tag>{e(r["id"])}</span><b>{e(r.get("label", ""))}</b>'
        cost = f' · about ${r["usd"]:.3f}' if r.get("usd") else ""
        if r.get("error") or not r.get("url"):
            return f'<div class=item>{head}<p class=err>{e(str(r.get("error", "no file"))[:220])}</p></div>'
        if r["section"] == "voices":
            per = f' · about ${r["usd"]:.3f} for these ~45 s' if r.get("usd") else ""
            return (f'<div class=item>{head}<audio controls preload=none src="{e(r["url"])}"></audio>'
                    f'<p>{e(r.get("provider", ""))} · {e(r.get("model", ""))}{per}</p></div>')
        tagname = "img" if r["section"] == "looks" else "video"
        el = (f'<img loading=lazy src="{e(r["url"])}">' if tagname == "img"
              else f'<video controls playsinline preload=none src="{e(r["url"])}"></video>')
        return f'<div class=item>{el}<p>{head}{cost}</p></div>'

    body = ["<h1>Bake-off</h1><p class=sub>Same lines, same scenes, different tools. Pick by ear and eye, "
            "then tell Claude your picks by their ids (for example <i>davinci: V2, L5, M3</i>). "
            "Costs are estimates per sample.</p>"]
    for run in runs:
        items = run["items"]
        body.append(f'<section><h2>{e(run["tag"])}</h2><p class=note>Made {e(run["made"])} · about ${run.get("spent_usd", 0):.2f} on images and video</p>')
        for ch in dict.fromkeys(r["channel"] for r in items):
            mine = [r for r in items if r["channel"] == ch]
            body.append(f'<h3>{e(names.get(ch, ch))}</h3>')
            voices = [r for r in mine if r["section"] == "voices"]
            if voices:
                body.append("".join(item(r) for r in voices))
            for sec in ("looks", "motion"):
                rs = [r for r in mine if r["section"] == sec]
                for style in dict.fromkeys(r.get("style") for r in rs):
                    group = [r for r in rs if r.get("style") == style]
                    title = group[0].get("style_name") or f"style {style}"
                    body.append(f'<p class=note>{"Looks" if sec == "looks" else "Motion"} · style {e(str(style))}: {e(title)}</p>'
                                f'<div class=grid>{"".join(item(r) for r in group)}</div>')
        body.append("</section>")
    d = SITE / "bakeoff"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page("Bake-off", "\n".join(body), "../").replace("</style>", BAKEOFF_CSS + "</style>"))


def main():
    cfg = json.loads(CONFIG.read_text())
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    now = datetime.now(MYT)
    today = now.strftime("%Y-%m-%d")

    # 1. tonight's videos (same choice as before)
    tonight, summary = [], []
    for acc in cfg["accounts"]:
        # videos already handed out today stay tonight's videos if the kit is rebuilt;
        # posting.json "tonight" {"YYYY-MM-DD": n} hands out n videos per account that night (default 1)
        n = int(cfg.get("tonight", {}).get(today, 1))
        done = ledger.get(acc["name"], {})
        again = [v for v, r in done.items() if r.get("handed_out") == today]
        items = []
        if again:
            from post import ready_videos
            items = [v for v in ready_videos() if v[1] in again]
        while len(items) < n:
            item = pick(acc, ledger)
            if not item:
                break
            ledger.setdefault(acc["name"], {})[item[1]] = {
                "channel": item[2], "handed_out": today, "at": now.isoformat(timespec="minutes")}
            items.append(item)
        tonight.append((acc, [it[1] for it in items]))
        summary.append(f"{acc['name']}: {', '.join(it[1] for it in items) if items else 'nothing new'}")
    tonight_ids = [vid for _, ids in tonight for vid in ids]

    # 2. every video on the Releases page
    n_assets, videos = release_videos()
    handed = {vid: r.get("handed_out") for acc in ledger.values() for vid, r in acc.items()}

    def info_of(v):
        spec = spec_of(v["id"])
        caption = fetch(v["txt"]).decode().strip() if v["txt"] else ""
        yt = youtube_title(spec, caption)
        ch = spec.get("channel")
        return v["id"], {"caption": caption, "yt": yt, "title": yt[:-len(" #Shorts")] or v["id"],
                         "channel": ch, "channel_name": LABEL.get(ch, (ch or "Other").title())}
    with ThreadPoolExecutor(8) as ex:
        infos = dict(ex.map(info_of, videos.values()))

    # 3. which mp4s live on Pages; copy them in
    if SITE.exists() and not DRY:
        import shutil
        shutil.rmtree(SITE)
    (SITE / "m").mkdir(parents=True, exist_ok=True)
    hosted = set(choose_hosted(videos, tonight_ids))
    for f in (SITE / "m").glob("*.mp4"):
        if f.stem not in hosted:
            f.unlink()
    todo = [v for vid, v in videos.items() if vid in hosted
            and not ((SITE / "m" / f"{vid}.mp4").exists() and (SITE / "m" / f"{vid}.mp4").stat().st_size == v["size"])]
    with ThreadPoolExecutor(4) as ex:
        ok = list(ex.map(lambda v: download(v["url"], SITE / "m" / f"{v['id']}.mp4"), todo))
    for v, good in zip(todo, ok):
        if not good:
            hosted.discard(v["id"])        # its pages fall back to the release asset

    # 4. pages
    cards = []
    for acc, ids in tonight:
        cards += [card(acc, videos[vid], infos[vid], hosted, today) for vid in ids if vid in videos] or [card(acc, None, None, hosted, today)]
    (SITE / "index.html").write_text(tonight_page(cards, now))
    for vid, v in videos.items():
        d = SITE / "v" / vid
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(video_page(v, infos[vid], hosted, handed.get(vid)))
    (SITE / "v" / "index.html").write_text(index_page(videos, infos, now))
    bakeoff_page()

    # 5. check: one page per video on the Releases page, and the site fits on Pages
    pages = sorted(p.parent.name for p in (SITE / "v").glob("*/index.html"))
    size = sum(p.stat().st_size for p in SITE.rglob("*") if p.is_file())
    big = [p.name for p in SITE.rglob("*") if p.is_file() and p.stat().st_size > FILE_LIMIT]
    print(f"Releases: {n_assets} mp4 files = {len(videos)} videos ({n_assets - len(videos)} earlier versions of remade videos); "
          f"video pages: {len(pages)}; mp4s on Pages: {len(hosted)}; site size {size / 1e6:.0f} MB")
    if pages != sorted(videos) or size > 1_000_000_000 or big:
        sys.exit(f"Site check failed: missing pages {sorted(set(videos) - set(pages))}, size {size}, too big {big}")

    if not DRY:
        LEDGER.write_text(json.dumps(ledger, indent=1, ensure_ascii=False) + "\n")
    print("; ".join(summary))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write("summary=" + "; ".join(summary) + "\n")
            f.write("ids=" + " ".join(vid for vid in tonight_ids if vid in videos) + "\n")


if __name__ == "__main__":
    main()
