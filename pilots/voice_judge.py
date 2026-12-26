"""Which reading sounds most like a real person? python pilots/voice_judge.py <texts: file pattern=key of try.json or words> <folder with .wav files>
UTMOS (the winner of the 2022 VoiceMOS challenge, MIT licence) guesses the mark listeners would give, 1 to 5; faster-whisper writes down what it hears; the missing words are counted."""
import glob, json, os, re, sys
import numpy as np, soundfile as sf, torch
from faster_whisper import WhisperModel
d = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(f"{H}/try.json")); mos = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True, skip_validation=True); W = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=os.cpu_count()); out = {}
norm = lambda s: re.sub(r"[^a-z' ]", " ", s.lower().replace("-", " ")).split()
def errors(a, b):
    D = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        E = [i]
        for j, y in enumerate(b, 1): E.append(min(D[j] + 1, E[-1] + 1, D[j - 1] + (x != y)))
        D = E
    return D[-1]
for f in sorted(glob.glob(f"{d}/*.wav")):
    x, sr = sf.read(f, dtype="float32"); x = x if x.ndim == 1 else x.mean(1); k = os.path.basename(f)[:-4]; m = []
    for a in range(0, max(1, len(x) - 3 * sr), 6 * sr): m.append(float(mos(torch.from_numpy(x[a:a + 8 * sr])[None], sr)))      # it was trained on single sentences
    import torchaudio; y = torchaudio.functional.resample(torch.from_numpy(x), sr, 16000).numpy(); seg, _ = W.transcribe(y, beam_size=5, language="en"); heard = " ".join(s.text for s in seg); g = k.split("_")[1]; want = T["text"][T["designs"][g][1]] if g in T["designs"] else ""; out[k] = dict(mos=round(float(np.mean(m)), 3), low=round(min(m), 3), wrong=errors(norm(want), norm(heard)) if want else -1, secs=round(len(x) / sr, 1), heard=heard); print(k, {a: b for a, b in out[k].items() if a != "heard"}, flush=True)
json.dump(out, open("judged.json", "w"), indent=1)
