import sys; sys.argv.append("x")
exec(open("looks/probe.py").read().split("P = ")[0])
P = "A small wooden artist's mannequin figure in a crimson cloak slowly raises the giant paint brush and turns its head toward the painting. Dust drifts through the window light. Handmade stop motion miniature, steady camera."
w = get("Green-Sky/FastWan2.2-TI2V-5B-FullAttn-GGUF", ["Q4_0", "Q4", "Q5", "q8"]); t5 = get("city96/umt5-xxl-encoder-gguf", ["Q4_K_M"]); vae = get("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", ["wan2.2_vae"])
import urllib.request; urllib.request.urlretrieve("https://github.com/madebyollin/taehv/raw/main/safetensors/taew2_2.safetensors", "tae.safetensors")
b = ["-M", "vid_gen", "--diffusion-model", w, "--t5xxl", t5, "--sampling-method", "lcm", "--steps", "3", "--cfg-scale", "1", "--sigmas", "1,0.757,0.522,0", "-p", P, "-s", "5", "--fps", "24", "-i", "out/start.png", "--diffusion-fa"]
run("wan 480x832x49 tae", b + ["--vae", vae, "--tae", "tae.safetensors", "-W", "480", "-H", "832", "--video-frames", "49", "-o", "out/wan49.avi"])
run("wan 480x832x49 vae", b + ["--vae", vae, "--vae-tiling", "-W", "480", "-H", "832", "--video-frames", "49", "-o", "out/wan49v.avi"])
