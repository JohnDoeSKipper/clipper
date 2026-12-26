"""Reads a script in a voice that was chosen from the auditions (VoxCPM2, Apache 2.0, free, on GitHub's processors). The audition is the reference, so the narrator stays the same man in every film.
python pilots/voice_vox.py <script.json> <channel> <reference.wav> <words of the reference> <take> <outdir>   -> <outdir>/vox_<channel>_<take>_<section>.wav"""
import json, os, sys, time
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM
script, ch, ref, ref_text, take, out = sys.argv[1:7]; os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count()); take = int(take); P = json.load(open(script))[ch]
def spoken(l):
    for a, b in P.get("say", {}).items(): l = l.replace(a, b)
    return l
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu"); sr = m.tts_model.sample_rate
for i, (a, b) in enumerate(P["sections"]):
    t = time.time(); s = 700 + 31 * take + i; torch.manual_seed(s); np.random.seed(s)
    w = np.asarray(m.generate(text=" ".join(map(spoken, P["lines"][a:b])), prompt_wav_path=ref, prompt_text=ref_text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10 + 5 * (take % 2))).squeeze()
    sf.write(f"{out}/vox_{ch}_{take}_{i}.wav", w, sr); print(ch, "take", take, "section", i, round(len(w) / sr, 1), "s of speech in", round(time.time() - t), "s", flush=True)
