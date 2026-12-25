"""Reads a full pilot script in the voice that was picked. The picked pilot recording is the reference, so the
narrator stays the same man in every video (Qwen3-TTS Base, Apache 2.0, free, runs on GitHub).
python pilots/voice_full.py <channel> <refdir> <outdir>  -> <outdir>/full_<channel>_<take>_<section>.wav"""
import json, os, sys, time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

ch, refs, out = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(os.path.join(here, os.environ.get("SCRIPT", "full.json"))))[ch]
pilot = json.load(open(os.path.join(here, "scripts.json")))[ch]
ref_text = " ".join(pilot.get("say", {}).get(str(i), s) for i, s in enumerate(pilot["lines"]))
os.makedirs(out, exist_ok=True)


def spoken(line):
    for a, b in spec["say"].items():
        line = line.replace(a, b)
    return line


torch.set_num_threads(os.cpu_count())
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
prompt = model.create_voice_clone_prompt(ref_audio=os.path.join(refs, f"{ch}_{spec['voice']}.wav"), ref_text=ref_text)
for take in [int(os.environ["TAKE"])] if "TAKE" in os.environ else range(int(os.environ.get("TAKES", 2))):
    for i, (a, b) in enumerate(spec["sections"]):
        torch.manual_seed(11 + 100 * take + i)
        t0 = time.time()
        wavs, sr = model.generate_voice_clone(text=" ".join(map(spoken, spec["lines"][a:b])), language="English", voice_clone_prompt=prompt)
        sf.write(os.path.join(out, f"full_{ch}_{take}_{i}.wav"), wavs[0], sr)
        print(f"take {take} section {i}: {len(wavs[0]) / sr:.1f}s of speech in {time.time() - t0:.0f}s", flush=True)
