"""Pictures that move, free, on GitHub's processors: Wan2.2 5B Turbo (Apache 2.0) through stable-diffusion.cpp.
python looks/go.py <sd-cli> <jobs.json> <shard/shards> <outdir>
jobs: [{"id", "pic": a file here (looks/in/pic_<id>.jpg) or a picture on the pilot-assets release, "p": what happens, "frames": 33 (4n+1), "seed", "w": 704, "h": 1280, "steps": 4}]  -> looks/in/clip_<id>.mp4 on this branch, 24 pictures a second, 1080 wide"""
import json, os, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from huggingface_hub import hf_hub_download, list_repo_files
sd, jobs, shard, out = sys.argv[1:5]; i, n = map(int, shard.split("/")); os.makedirs(out, exist_ok=True); J = json.load(open(jobs))
load = [0.] * n; mine = []
for j in sorted(J, key=lambda j: -j.get("frames", 33) ** 1.35 * j.get("w", 704)):      # long ones first, each to the machine with the least to do
    k = load.index(min(load)); load[k] += j.get("frames", 33) ** 1.35 * j.get("w", 704); mine += [j] if k == i else []
def get(repo, want): return hf_hub_download(repo, next(x for w in want for x in list_repo_files(repo) if w.lower() in x.lower() and x.endswith((".gguf", ".safetensors"))))
if not mine: sys.exit()
w = get("hum-ma/Wan2.2-TI2V-5B-Turbo-GGUF", ["Q8_0"]); t5 = get("city96/umt5-xxl-encoder-gguf", ["Q4_K_M"]); vae = get("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", ["wan2.2_vae"])
for k in range(6):   # a busy server gets a few more tries
    try: urllib.request.urlretrieve("https://github.com/madebyollin/taehv/raw/main/safetensors/taew2_2.safetensors", "/tmp/tae.safetensors"); break
    except OSError as e: print(e, flush=True); time.sleep(20 * (k + 1))
def larger(a, b):   # every picture drawn again at full phone width, so that edges stay crisp
    import cv2; from upscale import up; c = cv2.VideoCapture(a); p = None
    while True:
        ok, f = c.read()
        if not ok: break
        g = up(f)
        if p is None: p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{g.shape[1]}x{g.shape[0]}", "-r", "24", "-i", "-", "-c:v", "libx265", "-x265-params", "log-level=error", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-tag:v", "hvc1", b], stdin=subprocess.PIPE)
        p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait()
for j in mine:
    t = time.time(); src = j["pic"]; pic = src if os.path.exists(src) else f"{out}/{src}"
    while pic != src and not os.path.exists(pic) and time.time() - t < 5400:            # the picture may still be on its way
        if subprocess.run(["gh", "release", "download", "pilot-assets", "--pattern", src, "--dir", out, "--clobber"], capture_output=True).returncode: time.sleep(45)
    r = subprocess.run([sd, "-M", "vid_gen", "--diffusion-model", w, "--t5xxl", t5, "--vae", vae, "--tae", "/tmp/tae.safetensors", "--sampling-method", "euler", "--steps", str(j.get("steps", 4)), "--cfg-scale", "1", "--flow-shift", "5", "-p", j["p"], "-s", str(j.get("seed", 5)), "--fps", "24", "-i", pic, "--diffusion-fa", "-W", str(j.get("w", 704)), "-H", str(j.get("h", 1280)), "--video-frames", str(j.get("frames", 33)), "-t", str(os.cpu_count()), "-o", f"{out}/{j['id']}.avi"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); t1 = time.time()
    if r.returncode: print(j["id"], "FAILED", r.stdout[-1500:], flush=True); continue
    larger(f"{out}/{j['id']}.avi", f"{out}/clip_{j['id']}.mp4"); print(j["id"], "moved in", round(t1 - t), "s, enlarged in", round(time.time() - t1), "s", flush=True)
    subprocess.run(["bash", "looks/keep.sh", f"{out}/clip_{j['id']}.mp4"])
