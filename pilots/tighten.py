"""A voice sample without its long pauses, as a reference for new readings: the reader takes over the pace of the sample as well as its sound.
python pilots/tighten.py <in.wav> <out.flac> [longest pause in seconds]"""
import sys
import numpy as np, soundfile as sf
a, sr = sf.read(sys.argv[1]); longest = float(sys.argv[3]) if len(sys.argv) > 3 else .24
n = int(sr * .01); f = len(a) // n; e = np.sqrt((a[:f * n].reshape(f, n) ** 2).mean(1)); loud = np.percentile(e, 95); quiet = e < loud * .035
keep, i = [], 0
while i < f:
    j = i
    while j < f and quiet[j] == quiet[i]: j += 1
    k = int(longest * 100)
    if quiet[i] and j - i > k: keep += [(i, i + k // 2), (j - (k - k // 2), j)]      # the middle of the pause goes
    else: keep.append((i, j))
    i = j
out = np.zeros(0); x = int(sr * .006); r = np.linspace(0, 1, x)
for p, q in keep:
    s = a[p * n:q * n].copy()
    if len(out) and len(s) > x: s[:x] = s[:x] * r + out[-x:] * (1 - r); out = out[:-x]
    out = np.concatenate([out, s])
sf.write(sys.argv[2], out, sr); print(sys.argv[2], round(len(a) / sr, 1), "->", round(len(out) / sr, 1), "s")
