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
def pitch(name):   # median pitch, to keep a man's voice a man's voice
    x, _ = sf.read(f"{out}/{name}.wav"); o = []; n = int(.04 * sr)
    for i in range(0, len(x) - n, int(.05 * sr)):
        s = x[i:i + n]; s = s - s.mean(); f = np.fft.irfft(np.abs(np.fft.rfft(s, 2 * n)) ** 2); lo, hi = int(sr / 320), int(sr / 60); k = lo + int(np.argmax(f[lo:hi]))
        if f[k] > .5 * f[0] and f[0] > 1e-2: o.append(sr / k)
    return float(np.median(o or [999]))
ref_text = "Come closer. I want to tell you a story, and I promise you... you won't forget how it ends."; want = C.get("pitch", {}).get(v)
for s in range(1, 7 if want else 3): make(f"{ch}_{v}_ref{s}", f"({C['voices'][v]}){ref_text}", 10 + s)
ref = min(range(1, 7), key=lambda s: abs(np.log(pitch(f"{ch}_{v}_ref{s}") / want))) if want else 1; print("reference", ref, flush=True)
for i, (line, how) in enumerate(C["lines"]):
    good = 0
    for take in range(5 if want else 2):
        n = f"{ch}_{v}_{i}_{take}"; make(n, f"({'deep male voice, ' if want else ''}{how}){say.get(str(i), line)}", 40 + take, reference_wav_path=f"{out}/{ch}_{v}_ref{ref}.wav")
        if want: p = pitch(n); print("   pitch", round(p)); good += p < want * 1.45
        if good == 2: break
