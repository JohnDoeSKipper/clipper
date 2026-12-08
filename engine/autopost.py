"""Automatic posting through Upload-Post: TikTok, Instagram, Facebook and YouTube, at 8 pm Malaysia time.

Runs from .github/workflows/autopost.yml after each run of the evening kit, with a backup run at 7:35 pm.

  python engine/autopost.py             schedule tonight's videos (needs the UPLOAD_POST_API_KEY secret
                                        and "mode": "auto" in catalog/posting.json)
  python engine/autopost.py --dry-run   say what would be posted; change nothing
  python engine/autopost.py --check     look up how the posts of the last 3 days went (links or errors)

Which videos: tonight's videos are the ones the kit handed out today (catalog/posted.json,
"handed_out" == today), so the posting page and the automatic posts always agree. Each one is
uploaded once, with scheduled_date = 20:00 Malaysia time (or at once if that time has passed), and
an Idempotency-Key, so a repeated run can never post a video twice. What was sent is recorded in
catalog/autoposted.json (a separate file, so it never collides with the kit's commits).

Nothing here is secret except the API key. In catalog/posting.json each account names its
Upload-Post profile ("upload_post_user"); the social accounts themselves are connected once in the
Upload-Post dashboard (see the guide).
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from post import ROOT, CONFIG, LEDGER, MYT, ready_videos  # noqa: E402
from kit import spec_of, youtube_title  # noqa: E402

API = "https://api.upload-post.com/api"
RECORD = ROOT / "catalog" / "autoposted.json"
PAGES = "https://johndoeskipper.github.io/clipper"
DRY = "--dry-run" in sys.argv
CHECK = "--check" in sys.argv
CAPTION_LIMIT = 2150          # Instagram and TikTok captions: 2,200 characters, with margin


def log(*a):
    print(*a, flush=True)


def api_get(path, key, params):
    url = f"{API}/{path}?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Apikey " + key})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def split_txt(txt):
    """The .txt next to each video: caption, a blank line, hashtags, a blank line, 'Credits' and its lines."""
    body, _, credits = txt.partition("\n\nCredits\n")
    return body.strip(), credits.strip()


def texts(vid, txt):
    """(caption for Instagram/Facebook/TikTok, first comment or None, YouTube title, YouTube description)."""
    spec = spec_of(vid)
    body, credits = split_txt(txt)
    full = body + ("\n\nCredits\n" + credits if credits else "")
    yt = youtube_title(spec, body)
    if len(full) <= CAPTION_LIMIT:
        return full, None, yt, full
    # long picture credits: keep them in the first comment (Instagram, Facebook) and on the video's page
    short = body + f"\n\nCredits: {PAGES}/v/{vid}/"
    return short[:CAPTION_LIMIT], ("Credits\n" + credits)[:2000], yt, full[:4900]


def post_time(now):
    """Tonight at the posting time if it is still at least 5 minutes away, otherwise None (= post now)."""
    h, m = map(int, json.loads(CONFIG.read_text()).get("time", "20:00").split(":"))
    target = now.replace(hour=h, minute=m, second=0, microsecond=0)
    return target if target - now >= timedelta(minutes=5) else None


def upload(key, acc, up_cfg, vid, video_path, txt, when):
    caption, first_comment, yt_title, yt_desc = texts(vid, txt)
    platforms = acc.get("platforms_auto") or up_cfg.get("platforms", ["instagram", "facebook", "tiktok", "youtube"])
    ai = acc.get("ai_label", {})
    f = [("user", acc["upload_post_user"])] + [("platform[]", p) for p in platforms] + [
        ("title", yt_title), ("description", caption), ("external_id", vid),
        # TikTok
        ("tiktok_title", caption), ("privacy_level", "PUBLIC_TO_EVERYONE"),
        ("is_aigc", "true" if ai.get("tiktok", True) else "false"),
        # Instagram
        ("media_type", "REELS"), ("share_to_feed", "true"),
        ("is_ai_generated", "true" if ai.get("instagram", False) else "false"),
        # Facebook
        ("facebook_media_type", "REELS"), ("video_state", "PUBLISHED"),
        ("facebook_is_ai_generated", "true" if ai.get("facebook", False) else "false"),
        # YouTube
        ("youtube_title", yt_title), ("youtube_description", yt_desc), ("privacyStatus", "public"),
        ("categoryId", str(up_cfg.get("youtube_category", "27"))), ("selfDeclaredMadeForKids", "false"),
        ("containsSyntheticMedia", "true" if ai.get("youtube", False) else "false"),
    ]
    if acc.get("facebook_page_id"):
        f.append(("facebook_page_id", acc["facebook_page_id"]))
    if first_comment:
        f += [("instagram_first_comment", first_comment), ("facebook_first_comment", first_comment)]
    if when:
        f += [("scheduled_date", when.isoformat(timespec="seconds")), ("timezone", "Asia/Kuala_Lumpur")]
    else:
        f.append(("async_upload", "true"))
    cmd = ["curl", "-sS", "-X", "POST", f"{API}/upload", "--max-time", "900",
           "-H", "Authorization: Apikey " + key,
           "-H", f"Idempotency-Key: clipper-{vid}-{datetime.now(MYT):%Y%m%d}",
           "-w", "\n%{http_code}", "-F", f"video=@{video_path}"]
    for k, v in f:
        cmd += ["--form-string", f"{k}={v}"]      # text fields never treated as file paths
    for attempt in range(3):
        out = subprocess.run(cmd, capture_output=True, text=True)
        body, _, code = out.stdout.rpartition("\n")
        code = int(code) if code.isdigit() else 0
        if code in (200, 202):
            return json.loads(body), platforms
        page = facebook_page_from(body, acc)
        if page and ("facebook_page_id", page) not in f:
            # one Facebook login manages several Pages: take the one named like this channel and retry
            log(f"   Facebook Page chosen by name: {page} (put it in catalog/posting.json as facebook_page_id)")
            acc["facebook_page_id"] = page
            cmd += ["--form-string", f"facebook_page_id={page}"]
            f.append(("facebook_page_id", page))
            continue
        if code >= 500 or code == 0:
            log(f"   attempt {attempt + 1}: HTTP {code} {body[:200]} {out.stderr[:200]}; retrying")
            time.sleep(30 * (attempt + 1))
            continue
        raise RuntimeError(f"Upload-Post refused the upload (HTTP {code}): {body[:600]}")
    raise RuntimeError(f"Upload-Post kept failing (last HTTP {code}): {body[:300]} {out.stderr[:300]}")


def facebook_page_from(body, acc):
    """When several Facebook Pages are connected, Upload-Post answers with "available_pages";
    pick the one whose name contains this account's page_hint (for example "davinci")."""
    try:
        pages = json.loads(body).get("available_pages") or []
    except Exception:
        return None
    hint = (acc.get("facebook_page_hint") or acc["upload_post_user"].split("-")[0]).lower()
    for pg in pages:
        name = str(pg.get("name") or pg.get("page_name") or "").lower().replace(" ", "")
        if hint and hint in name:
            return str(pg.get("id") or pg.get("page_id"))
    return None


def schedule_tonight(cfg, key):
    now = datetime.now(MYT)
    today = now.strftime("%Y-%m-%d")
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    record = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    up_cfg = cfg.get("upload_post", {})
    when = post_time(now)
    report, failed, wrote = [], False, False
    items = {v[1]: v for v in ready_videos()}
    for acc in cfg["accounts"]:
        name = acc["name"]
        if not acc.get("upload_post_user"):
            report.append(f"- {name}: not connected to Upload-Post yet (no \"upload_post_user\" in catalog/posting.json).")
            continue
        handed = [v for v, r in ledger.get(name, {}).items() if r.get("handed_out") == today]
        if not handed:
            report.append(f"- {name}: the kit has not handed out a video today yet; nothing to post.")
            continue
        for vid in handed:
            if vid in record.get(name, {}):
                report.append(f"- {name}: {vid} is already scheduled ({record[name][vid].get('job_id') or record[name][vid].get('request_id')}).")
                continue
            if vid not in items:
                report.append(f"- {name}: {vid} has no video on the Releases page yet.")
                failed = True
                continue
            _, _, ch, mp4_url, txt_url = items[vid]
            if DRY or not key:
                why = "dry run" if DRY else "the UPLOAD_POST_API_KEY secret is not set"
                report.append(f"- {name}: would post {vid} to {acc['upload_post_user']} at {when or 'once (time passed)'} ({why}).")
                continue
            work = ROOT / "out" / "autopost"
            work.mkdir(parents=True, exist_ok=True)
            path = work / f"{vid}.mp4"
            urllib.request.urlretrieve(mp4_url, path)
            txt = urllib.request.urlopen(txt_url, timeout=60).read().decode().strip() if txt_url else ""
            try:
                res, platforms = upload(key, acc, up_cfg, vid, path, txt, when)
            except Exception as e:
                report.append(f"- {name}: {vid} FAILED: {e}")
                failed = True
                continue
            rec = {"channel": ch, "sent": now.isoformat(timespec="minutes"), "platforms": platforms,
                   "facebook_page_id": acc.get("facebook_page_id") or None,
                   "scheduled": when.isoformat(timespec="minutes") if when else "now"}
            for k in ("job_id", "request_id"):
                if res.get(k):
                    rec[k] = res[k]
            record.setdefault(name, {})[vid] = rec
            wrote = True
            report.append(f"- {name}: **{vid}** sent to Upload-Post for {', '.join(platforms)} "
                          f"({'at ' + when.strftime('%H:%M') if when else 'now'}).")
    if wrote:
        RECORD.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    return report, failed


def check_recent(cfg, key):
    """Ask Upload-Post how the posts of the last 3 days went; store links and errors."""
    record = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    cutoff = (datetime.now(MYT) - timedelta(days=3)).isoformat()
    report, failed, wrote = [], False, False
    for name, vids in record.items():
        for vid, rec in vids.items():
            if rec.get("sent", "") < cutoff or rec.get("result") == "done":
                continue
            q = {"job_id": rec["job_id"]} if rec.get("job_id") else {"request_id": rec.get("request_id", "")}
            try:
                st = api_get("uploadposts/status", key, q)
            except Exception as e:
                report.append(f"- {name}/{vid}: could not ask Upload-Post ({e})")
                continue
            res = st.get("results") or []
            links = {r.get("platform"): r.get("post_url") for r in res if r.get("success")}
            errors = {r.get("platform"): (r.get("message") or "failed")[:200] for r in res if r.get("success") is False}
            if links:
                rec["links"] = links
            if errors:
                rec["errors"] = errors
                failed = True
            if st.get("status") in ("completed", "failed"):
                rec["result"] = "done"
            wrote = True
            report.append(f"- {name}/{vid}: {st.get('status')}; posted: {', '.join(links) or 'none yet'}"
                          + (f"; FAILED: {errors}" if errors else ""))
    if wrote:
        RECORD.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    return report or ["- nothing to check"], failed


def main():
    cfg = json.loads(CONFIG.read_text())
    key = os.environ.get("UPLOAD_POST_API_KEY", "").strip()
    mode = cfg.get("mode", "manual")
    if mode != "auto" and not DRY:
        report, failed = [f"Automatic posting is off (catalog/posting.json \"mode\" is \"{mode}\"). Nothing sent."], False
    elif CHECK:
        report, failed = check_recent(cfg, key) if key else (["- no UPLOAD_POST_API_KEY secret"], False)
    else:
        report, failed = schedule_tonight(cfg, key)
    text = "\n".join(report)
    log(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(f"## Auto-post {'check ' if CHECK else ''}{datetime.now(MYT):%Y-%m-%d %H:%M} MYT\n\n{text}\n")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write("report<<EOF\n" + text + "\nEOF\n")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
