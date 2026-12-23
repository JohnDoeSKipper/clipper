"""Makes pictures move with a free model on GitHub's processors. python looks/move.py <sd-cli> <shard/shards> <outdir> <look id> [look id ...]
Each shot starts from its picture (pic_<look>_<n>.png on the pilot-assets release) and comes back as clip_<look>_<n>.mp4, 704 wide."""
import json, os, subprocess, sys, time, urllib.request
from huggingface_hub import hf_hub_download, list_repo_files
HERE = os.path.dirname(os.path.abspath(__file__)); sd, shard, out, *ids = sys.argv[1:]; i, n = map(int, shard.split("/")); os.makedirs(out, exist_ok=True)
S = json.load(open(f"{HERE}/shots.json")); K = json.load(open(f"{HERE}/looks.json"))
# an id may name one shot, as in diogenes_jarhead:3
J = [(l.split(":")[0], k, s) for l in ids for k, s in enumerate(S[l.split("_")[0]]) if ":" not in l or int(l.split(":")[1]) == k]
J = sorted(J, key=lambda j: -j[2]["frames"])[i::n]   # long shots first, so that every machine gets a fair share
def get(repo, want): return hf_hub_download(repo, next(x for w in want for x in list_repo_files(repo) if w.lower() in x.lower() and x.endswith((".gguf", ".safetensors"))))
if not J: sys.exit()
w = get("hum-ma/Wan2.2-TI2V-5B-Turbo-GGUF", ["Q8_0"]); t5 = get("city96/umt5-xxl-encoder-gguf", ["Q4_K_M"]); vae = get("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", ["wan2.2_vae"]); urllib.request.urlretrieve("https://github.com/madebyollin/taehv/raw/main/safetensors/taew2_2.safetensors", "/tmp/tae.safetensors")
for look, k, s in J:
    t = time.time(); a = f"{look}_{k}"; src = f"pic_{look}_{K[look].get('use', {}).get(str(k), k)}.png"; pic = f"{out}/{src}"   # "use" names a better drawing of the same shot
    while subprocess.run(["gh", "release", "download", "pilot-assets", "--pattern", src, "--dir", out, "--clobber"]).returncode and time.time() - t < 3600: time.sleep(60)
    h = K[look]; hero = h.get("hero", "the man"); p = h.get("moves", {}).get(str(k), s["move"]).replace("HERO", hero); p = f"{p} {h['move']}"
    r = subprocess.run([sd, "-M", "vid_gen", "--diffusion-model", w, "--t5xxl", t5, "--vae", vae, "--tae", "/tmp/tae.safetensors", "--sampling-method", "euler", "--steps", "4", "--cfg-scale", "1", "--flow-shift", "5", "-p", p, "-s", str(5 + k), "--fps", "24", "-i", pic, "--diffusion-fa", "-W", "704", "-H", "1280", "--video-frames", str(s["frames"]), "-t", str(os.cpu_count()), "-o", f"{out}/{a}.avi"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); t1 = time.time()
    if r.returncode: print(a, "FAILED", r.stdout[-1500:], flush=True); continue
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/{a}.avi", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", f"{out}/clip_{a}.mp4"], check=True); print(a, "moved in", round(t1 - t), "s", flush=True)
    subprocess.run(["gh", "release", "upload", "pilot-assets", f"{out}/clip_{a}.mp4", "--clobber"])
