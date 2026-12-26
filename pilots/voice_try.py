"""Voices invented from a description, free: Qwen3-TTS VoiceDesign (q) or VoxCPM2 (v), both Apache 2.0. No real person's voice.
python pilots/voice_try.py <design id> <outdir>   (designs and texts: pilots/try.json)"""
import json, os, sys, time
import numpy as np, soundfile as sf, torch
d, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count())
C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "try.json"))); kind, t, how = C["designs"][d]; text = C["text"][t]
if kind == "q":
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
    def make(s): torch.manual_seed(s); w, sr = m.generate_voice_design(text=text, language="English", instruct=how); return np.asarray(w[0]), sr
else:
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu")
    def make(s): torch.manual_seed(s); np.random.seed(s); return np.asarray(m.generate(text=f"({how}){text}", cfg_value=2.0, inference_timesteps=10)).squeeze(), m.tts_model.sample_rate
for s in range(1, 5):
    a = time.time(); w, sr = make(100 + s); sf.write(f"{out}/try_{d}_{s}.wav", w, sr); print(d, s, round(len(w) / sr, 1), "s of speech in", round(time.time() - a), "s", flush=True)
