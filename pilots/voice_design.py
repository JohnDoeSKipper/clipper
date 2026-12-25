"""Free voice test: Qwen3-TTS VoiceDesign (Apache 2.0) reads a pilot script in a voice described in words.
No key, no real person's voice. Slow on a normal processor, so it runs on GitHub, one job per channel.
python pilots/voice_design.py <channel> <outdir>"""
import json, os, sys, time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

ch, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
spec = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts.json")))[ch]
say = spec.get("say", {})
text = " ".join(say.get(str(i), s) for i, s in enumerate(spec["lines"]))
torch.set_num_threads(os.cpu_count())
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu",
                                      dtype=torch.float32, attn_implementation="sdpa")
for vid, instruct in spec["voices"].items():
    path = os.path.join(out, f"{ch}_{vid}.wav")
    if os.path.exists(path):
        continue
    torch.manual_seed(7)
    t0 = time.time()
    wavs, sr = model.generate_voice_design(text=text, language="English", instruct=instruct)
    sf.write(path, wavs[0], sr)
    print(f"{path}: {len(wavs[0]) / sr:.1f}s of speech in {time.time() - t0:.0f}s", flush=True)
