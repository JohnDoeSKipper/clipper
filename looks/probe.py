"""Which free models run on GitHub's own processors, and how long does each take?"""
import os, subprocess, time, sys
from huggingface_hub import list_repo_files, hf_hub_download
SD = sys.argv[1]; T = str(os.cpu_count()); os.makedirs("out", exist_ok=True)
def files(r):
    try: f = [x for x in list_repo_files(r)]; print(r, f, flush=True); return f
    except Exception as e: print("!!", r, e, flush=True); return []
def get(r, want):
    f = files(r); pick = next((x for w in want for x in f if w.lower() in x.lower() and x.endswith((".gguf", ".safetensors"))), None); t = time.time(); p = hf_hub_download(r, pick); print("GOT", pick, os.path.getsize(p) / 1e9, "GB", round(time.time() - t), "s", flush=True); return p
def run(name, a):
    t = time.time(); print("RUN", name, flush=True); r = subprocess.run([SD, *a, "-t", T], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); print("\n".join(r.stdout.splitlines()[-45:]), flush=True); print("TIME", name, round(time.time() - t), "s, code", r.returncode, flush=True)
P = "Photograph of a handmade miniature set: a small wooden artist's mannequin figure with ball joints and a smooth egg-shaped blank wooden head, wearing a tiny crimson velvet Renaissance cloak, stands on a paint-stained easel ledge holding a brush as tall as itself, in front of a huge half-finished oil painting. Warm window light, shallow depth of field, macro lens, visible wood grain, dust in the air."
qwen = get("unsloth/Qwen3-4B-GGUF", ["Q4_K_M"])
k = get("leejet/FLUX.2-klein-4B-GGUF", ["Q4_0"]); v2 = get("Comfy-Org/flux2-dev", ["vae"])
base = ["--diffusion-model", k, "--llm", qwen, "--vae", v2, "--cfg-scale", "1.0", "--steps", "4", "-p", P, "-s", "7"]
run("klein 576x1024", base + ["-W", "576", "-H", "1024", "-o", "out/klein.png"])
run("klein 720x1280", base + ["-W", "720", "-H", "1280", "-o", "out/klein720.png"])
run("klein edit", ["--diffusion-model", k, "--llm", qwen, "--vae", v2, "--cfg-scale", "1.0", "--steps", "4", "-s", "8", "-W", "576", "-H", "1024", "-r", "out/klein.png", "-p", "The same wooden mannequin in the same crimson cloak now sits alone at the foot of the easel, head bowed, at night, one candle lighting the scene.", "-o", "out/klein_edit.png"])
z = get("leejet/Z-Image-Turbo-GGUF", ["Q4_0", "Q4_K"]); v1 = get("Comfy-Org/z_image_turbo", ["vae"])
run("zimage 576x1024", ["--diffusion-model", z, "--llm", qwen, "--vae", v1, "--cfg-scale", "1.0", "--steps", "8", "-p", P, "-s", "7", "-W", "576", "-H", "1024", "-o", "out/zimage.png"])
