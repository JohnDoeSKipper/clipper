"""Draws pictures with a free model on GitHub's processors. python looks/draw.py <sd-cli> <jobs.json> <shard/shards> <outdir> [klein|zimage]
jobs: [{"id", "prompt", "w", "h", "seed", "refs": [ids or files]}]. A ref that is an id is another picture of this set or of an earlier one. Every picture goes to looks/in/pic_<id>.jpg on this branch as soon as it is drawn."""
import json, os, subprocess, sys, time
from huggingface_hub import hf_hub_download, list_repo_files
from PIL import Image
sd, jobs, shard, out, *rest = sys.argv[1:]; model = rest[0] if rest else "klein"; os.makedirs(out, exist_ok=True); i, n = map(int, shard.split("/"))
J = [j for k, j in enumerate(json.load(open(jobs))) if k % n == i]
def get(repo, want): return hf_hub_download(repo, next(x for w in want for x in list_repo_files(repo) if w.lower() in x.lower() and x.endswith((".gguf", ".safetensors"))))
qwen = get("unsloth/Qwen3-4B-GGUF", ["Q4_K_M"])
base = ["--diffusion-model", get("leejet/FLUX.2-klein-4B-GGUF", ["Q8_0", "Q4_0"]), "--llm", qwen, "--vae", get("Comfy-Org/flux2-dev", ["flux2-vae"]), "--steps", "4"] if model == "klein" else ["--diffusion-model", get("leejet/Z-Image-Turbo-GGUF", ["Q8_0", "Q4_0"]), "--llm", qwen, "--vae", get("Comfy-Org/z_image_turbo", ["vae"]), "--steps", "8"]
for j in J:
    for r in j.get("refs", []):   # a picture that follows another one waits until that one is there
        t = time.time()
        if os.path.exists(f"looks/in/pic_{r}.jpg"): Image.open(f"looks/in/pic_{r}.jpg").save(f"{out}/pic_{r}.png")
        while not os.path.exists(r) and not r.startswith("looks/") and not os.path.exists(f"{out}/pic_{r}.png") and time.time() - t < 5400:
            if subprocess.run(["gh", "release", "download", "pilot-assets", "--pattern", f"pic_{r}.png", "--dir", out, "--clobber"], capture_output=True).returncode: time.sleep(45)
    t = time.time(); refs = [a for r in j.get("refs", []) if os.path.exists(r) or not r.startswith("looks/") for a in ("-r", r if os.path.exists(r) else f"{out}/pic_{r}.png")]
    r = subprocess.run([sd, *base, "--cfg-scale", "1.0", "--diffusion-fa", "-W", str(j.get("w", 720)), "-H", str(j.get("h", 1280)), "-s", str(j.get("seed", 7)), "-p", j["prompt"], *refs, "-t", str(os.cpu_count()), "-o", f"{out}/{j['id']}.png"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(j["id"], round(time.time() - t), "s", r.returncode, "" if r.returncode == 0 else r.stdout[-1500:], flush=True)
    if r.returncode == 0 and os.environ.get("GH_REPO"): os.replace(f"{out}/{j['id']}.png", f"{out}/pic_{j['id']}.png"); Image.open(f"{out}/pic_{j['id']}.png").convert("RGB").save(f"{out}/pic_{j['id']}.jpg", quality=95, subsampling=0); subprocess.run(["bash", "looks/keep.sh", f"{out}/pic_{j['id']}.jpg"])   # seen as soon as it is drawn
