"""How clearly the voice stands in front of the music and the sounds, for every line of a film.
SET=five python pilots/clear.py <channel> <film.mp4 or soundtrack.wav>        needs: pip install pystoi
1.00 = nothing but the voice. The films of the four channels keep every line at .90 or more, and .95 on average."""
import json, os, subprocess, sys
import numpy as np
from pystoi import stoi
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 16000; SET = os.environ.get("SET", "five")

def load(path): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4")

def lines(channel, film):
    """(how clear, number of the line, when it starts, its first words) for every line"""
    story = json.load(open(f"{HERE}/work/{channel}_{SET}.json")); voice, mix = load(f"{HERE}/work/{channel}_{SET}.flac"), load(film); n = min(len(voice), len(mix)); voice, mix = voice[:n], mix[:n]
    size = 1 << int(np.ceil(np.log2(2 * n))); match = np.fft.irfft(np.fft.rfft(mix, size) * np.conj(np.fft.rfft(voice, size)), size); late = int(np.argmax(match)); voice = np.roll(voice, late - size if late > size // 2 else late)      # the film may start a few samples later
    for i, l in enumerate(story["lines"]):
        a, b = int(l["start"] * SR), int(l["end"] * SR)
        if b - a > .8 * SR: yield float(stoi(voice[a:b], mix[a:b], SR)), i, l["start"], " ".join(w[0] for w in l["words"][:6])

if __name__ == "__main__":
    found = list(lines(*sys.argv[1:3])); mean = np.mean([x[0] for x in found])
    for c, i, t, words in found: print(f"{c:.3f}  line {i:2d}  {t:5.1f} s  {words} ...{'   <- the music covers it' if c < .90 else ''}")
    print(f"{mean:.3f} on average", "" if mean >= .95 and min(found)[0] >= .90 else "(too little: raise DUCK in pilots/mix4.py)")
