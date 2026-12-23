"""Compares ways to make a picture move. python looks/trial.py <sd-cli> <way> <picture id> <outdir>"""
import json, os, subprocess, sys, time, urllib.request
from huggingface_hub import hf_hub_download, list_repo_files
sd, way, pic, out = sys.argv[1:]; os.makedirs(out, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__))
def get(repo, want): return hf_hub_download(repo, next(x for w in want for x in list_repo_files(repo) if w.lower() in x.lower() and x.endswith((".gguf", ".safetensors"))))
TURBO, BASE, FAST = ("hum-ma/Wan2.2-TI2V-5B-Turbo-GGUF", ["Q8_0"]), ("QuantStack/Wan2.2-TI2V-5B-GGUF", ["Q8_0"]), ("Green-Sky/FastWan2.2-TI2V-5B-FullAttn-GGUF", ["Q8", "Q5"])
W = {"turbo4": (TURBO, 480, 832, 49, "--sampling-method euler --steps 4 --cfg-scale 1 --flow-shift 5"),
     "turbo8": (TURBO, 480, 832, 49, "--sampling-method euler --steps 8 --cfg-scale 1 --flow-shift 3"),
     "turbobig": (TURBO, 704, 1280, 33, "--sampling-method euler --steps 4 --cfg-scale 1 --flow-shift 5"),
     "fasteuler": (FAST, 480, 832, 49, "--sampling-method euler --steps 3 --cfg-scale 1 --sigmas 1,0.757,0.522,0"),
     "base": (BASE, 480, 832, 49, "--sampling-method euler --steps 16 --cfg-scale 4 --flow-shift 5")}
m, w, h, n, a = W[way]; look, k = pic.rsplit("_", 1); s = json.load(open(f"{HERE}/shots.json"))[look.split("_")[0]][int(k)]; L = json.load(open(f"{HERE}/looks.json"))[look]
subprocess.run(["gh", "release", "download", "pilot-assets", "--pattern", f"pic_{pic}.png", "--dir", out], check=True); urllib.request.urlretrieve("https://github.com/madebyollin/taehv/raw/main/safetensors/taew2_2.safetensors", "/tmp/tae.safetensors")
c = [sd, "-M", "vid_gen", "--diffusion-model", get(*m), "--t5xxl", get("city96/umt5-xxl-encoder-gguf", ["Q4_K_M"]), "--vae", get("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", ["wan2.2_vae"]), "--tae", "/tmp/tae.safetensors", *a.split(), "-p", f"{s['move'].replace('HERO', L.get('hero', 'the man'))} {L['move']}", "-n", "blurry, static, still picture, low quality, deformed, extra limbs, text", "-s", "5", "--fps", "24", "-i", f"{out}/pic_{pic}.png", "--diffusion-fa", "-W", str(w), "-H", str(h), "--video-frames", str(n), "-t", "4", "-o", f"{out}/t.avi"]
t = time.time(); r = subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); print("\n".join(r.stdout.splitlines()[-40:])); print("TIME", way, pic, round(time.time() - t), "s", r.returncode)
subprocess.run(["bash", "-c", f"cd {out} && ffmpeg -v error -y -i t.avi -c:v libx264 -crf 14 -pix_fmt yuv420p trial_{way}_{pic}.mp4 && gh release upload pilot-assets trial_{way}_{pic}.mp4 --clobber"], check=True)
