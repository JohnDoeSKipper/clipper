"""New voices, free: VoxCPM2 (Apache 2.0) invents a voice from a description, then acts every line with its own direction.
python looks/voices.py <channel> <voice> <outdir>"""
import json, os, sys, time
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM
ch, v, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count())
C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stories.json")))[ch]; say = C.get("say", {})
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu"); sr = m.tts_model.sample_rate
def make(name, text, seed, **k):
    t = time.time(); torch.manual_seed(seed); np.random.seed(seed); w = np.asarray(m.generate(text=text, cfg_value=2.0, inference_timesteps=10, **k)).squeeze(); sf.write(f"{out}/{name}.wav", w, sr); print(name, round(len(w) / sr, 1), "s of speech in", round(time.time() - t), "s", flush=True)
ref_text = "Come closer. I want to tell you a story, and I promise you... you won't forget how it ends."
for s in (1, 2): make(f"{ch}_{v}_ref{s}", f"({C['voices'][v]}){ref_text}", 10 + s)
for i, (line, how) in enumerate(C["lines"]):
    for take in (0, 1): make(f"{ch}_{v}_{i}_{take}", f"({how}){say.get(str(i), line)}", 40 + take, reference_wav_path=f"{out}/{ch}_{v}_ref1.wav")
