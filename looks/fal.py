"""Orders pictures, clips, voices and music from the shop fal.ai and brings them home into looks/in/ on this branch.

    python looks/fal.py <jobs.json> <out folder> [--dry]        needs FAL_KEY (a GitHub secret); --dry only adds up the price

A job: {"id": "ring", "model": "minimax/h3-max/image-to-video", "input": {...}, "files": {"image_url": "looks/in/pic_ring.jpg"}, "usd": 0.40}
"files" are sent along: a path, or a list of paths. "usd" is what the job may cost (price list of the model's page).
Nothing is ordered when the jobs and everything ordered before (looks/spent.json) would cost more than the owner allowed: "cap" in looks/spent.json.
"""
import concurrent.futures as cf
import json
import os
import subprocess
import sys
import time
import urllib.request

KINDS = {"video": ("clip", "mp4"), "images": ("pic", "jpg"), "image": ("pic", "jpg"), "audio": ("snd", "mp3"), "audio_file": ("snd", "wav")}


def price(jobs):
    ledger = json.load(open("looks/spent.json"))
    before, now = sum(e["usd"] for e in ledger["orders"]), sum(j["usd"] for j in jobs)
    print(f"{len(jobs)} jobs for {now:.2f} US dollars, {before:.2f} spent before, allowed {ledger['cap']:.2f}")
    return before + now <= ledger["cap"] + 1e-9


def order(job, out):
    import fal_client
    send = dict(job["input"])
    for field, paths in job.get("files", {}).items():
        send[field] = [fal_client.upload_file(p) for p in paths] if isinstance(paths, list) else fal_client.upload_file(paths)
    start = time.time()
    answer = fal_client.subscribe(job["model"], arguments=send)
    field = next(f for f in KINDS if answer.get(f))
    found = answer[field] if isinstance(answer[field], list) else [answer[field]]
    kind, end = KINDS[field]
    made = []
    for n, item in enumerate(found):
        end = os.path.splitext(item["url"].split("?")[0])[1].lstrip(".") or end
        path = f"{out}/{kind}_{job['id']}{'' if len(found) == 1 else '_' + str(n)}.{end}"
        urllib.request.urlretrieve(item["url"], path)
        made.append(path)
    print(job["id"], job["model"], f"{time.time() - start:.0f} s, seed {answer.get('seed')}", flush=True)
    return made


def main():
    jobs, out = json.load(open(sys.argv[1])), sys.argv[2]
    if not price(jobs):
        sys.exit("More than the owner allowed. Nothing was ordered.")
    if "--dry" in sys.argv:
        return
    os.makedirs(out, exist_ok=True)
    failed = []
    with cf.ThreadPoolExecutor(4) as pool:
        running = {pool.submit(order, job, out): job for job in jobs}
        for done in cf.as_completed(running):
            job = running[done]
            try:
                subprocess.run(["bash", "looks/keep.sh", *done.result()], check=False)
            except Exception as error:      # one refused job must not lose the others
                failed.append(job["id"])
                print(job["id"], "failed:", str(error)[:600], flush=True)
    print("failed:", failed or "none")


if __name__ == "__main__":
    main()
