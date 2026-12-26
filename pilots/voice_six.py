"""Reads a script in a voice that was chosen from the auditions (Qwen3-TTS Base, Apache 2.0, free, on GitHub's processors). The audition is the reference, so the narrator stays the same man in every film.
python pilots/voice_six.py <script.json> <channel> <reference.wav> <words of the reference> <take> <outdir>   -> <outdir>/vox_<channel>_<take>_<part>.wav"""
import json, os, sys, time
import soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
script, ch, ref, ref_text, take, out = sys.argv[1:7]; os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count()); take = int(take); P = json.load(open(script))[ch]
def spoken(l):
    for a, b in P.get("say", {}).items(): l = l.replace(a, b)
    return l
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32, attn_implementation="sdpa"); prompt = m.create_voice_clone_prompt(ref_audio=ref, ref_text=ref_text)
for i, (a, b) in enumerate(P["sections"]):
    t = time.time(); torch.manual_seed(500 + 37 * take + i); w, sr = m.generate_voice_clone(text=" ".join(map(spoken, P["lines"][a:b])), language="English", voice_clone_prompt=prompt)
    sf.write(f"{out}/vox_{ch}_{take}_{i}.wav", w[0], sr); print(ch, "take", take, "part", i, round(len(w[0]) / sr, 1), "s of speech in", round(time.time() - t), "s", flush=True)
