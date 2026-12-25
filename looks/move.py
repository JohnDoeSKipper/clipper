"""Makes pictures move with a free model on GitHub's processors. python looks/move.py <sd-cli> <shard/shards> <outdir> <look id> [look id ...]
Each shot starts from its picture (pic_<look>_<n>.png on the pilot-assets release) and comes back as clip_<look>_<n>.mp4, 1080 wide.
A look id may name single shots, as in diogenes_ember:3,5"""
import json, os, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sd, *rest = sys.argv[1:]; ids = rest if sd == "count" else rest[2:]   # "count" only says how many shots there are
S = json.load(open(f"{HERE}/shots2.json")); S.update(json.load(open(f"{HERE}/shots4.json"))); K = json.load(open(f"{HERE}/newstyles.json"))
J = [(l.split(":")[0], k, s) for l in ids for k, s in enumerate(S.get(l.split(":")[0]) or S[l.split("_")[0]]) if ":" not in l or str(k) in l.split(":")[1].split(",")]
if sd == "count": print(len(J)); sys.exit()
from huggingface_hub import hf_hub_download, list_repo_files
shard, out = rest[:2]; i, n = map(int, shard.split("/")); os.makedirs(out, exist_ok=True)
cost = lambda j: 1.75 * j[2]["frames"] ** 1.35 / 33 ** .35; load = [0.] * n; mine = []   # minutes, roughly; long shots first, each to the machine with the least to do
for j in sorted(J, key=lambda j: -cost(j)):
    k = load.index(min(load)); load[k] += cost(j)
    if k == i: mine.append(j)
J = mine
def get(repo, want): return hf_hub_download(repo, next(x for w in want for x in list_repo_files(repo) if w.lower() in x.lower() and x.endswith((".gguf", ".safetensors"))))
if not J: sys.exit()
w = get("hum-ma/Wan2.2-TI2V-5B-Turbo-GGUF", ["Q8_0"]); t5 = get("city96/umt5-xxl-encoder-gguf", ["Q4_K_M"]); vae = get("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", ["wan2.2_vae"])
for n in range(6):   # a busy server gets a few more tries
    try: urllib.request.urlretrieve("https://github.com/madebyollin/taehv/raw/main/safetensors/taew2_2.safetensors", "/tmp/tae.safetensors"); break
    except OSError as e: print(e, flush=True); time.sleep(20 * (n + 1))
def larger(a, b):   # every frame drawn again at full phone width, so that lines stay crisp
    import cv2; from upscale import up; c = cv2.VideoCapture(a); p = None
    while True:
        ok, f = c.read()
        if not ok: break
        g = up(f)
        if p is None: p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{g.shape[1]}x{g.shape[0]}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "13", "-pix_fmt", "yuv420p", b], stdin=subprocess.PIPE)
        p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait()
for look, k, s in J:
    t = time.time(); a = f"{look}_{k}"; h = K[look]; src = f"pic_{look}_{h.get('use', {}).get(str(k), k)}.png"; pic = f"{out}/{src}"   # "use" names a better drawing of the same shot
    fixed = f"{HERE}/pics/{src[:-4]}.jpg"   # a drawing touched up by hand is kept in the repository
    if os.path.exists(fixed): pic = fixed
    while pic != fixed and subprocess.run(["gh", "release", "download", "pilot-assets", "--pattern", src, "--dir", out, "--clobber"]).returncode and time.time() - t < 3600: time.sleep(60)
    p = f"{h.get('moves', {}).get(str(k), s['move'])} {h['move']}"; seed = h.get("move_seeds", {}).get(str(k), 5 + k)
    r = subprocess.run([sd, "-M", "vid_gen", "--diffusion-model", w, "--t5xxl", t5, "--vae", vae, "--tae", "/tmp/tae.safetensors", "--sampling-method", "euler", "--steps", "4", "--cfg-scale", "1", "--flow-shift", "5", "-p", p, "-s", str(seed), "--fps", "24", "-i", pic, "--diffusion-fa", "-W", "704", "-H", "1280", "--video-frames", str(s["frames"]), "-t", str(os.cpu_count()), "-o", f"{out}/{a}.avi"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); t1 = time.time()
    if r.returncode: print(a, "FAILED", r.stdout[-1500:], flush=True); continue
    larger(f"{out}/{a}.avi", f"{out}/clip_{a}.mp4"); print(a, "moved in", round(t1 - t), "s, enlarged in", round(time.time() - t1), "s", flush=True)
    subprocess.run(["gh", "release", "upload", "pilot-assets", f"{out}/clip_{a}.mp4", "--clobber"])
