"""Original music for the look pilots: written here note by note, played by the free FluidR3 orchestra (MIT) through fluidsynth.
python looks/music.py <channel> <timing.json> <out.wav>   timing: {"lines":[{"start","end"}], "total"}"""
import json, os, random, subprocess, sys, tempfile
import mido
ch, tj, out = sys.argv[1:4]; T = json.load(open(tj)); L = [x["start"] for x in T["lines"]]; E = [x["end"] for x in T["lines"]]; total = T["total"]; R = random.Random(5)
SEC = 1000; ev = []   # one tick is a millisecond
chans = {}
def ins(name, prog, vol=90, pan=64, rev=70, drum=False):
    c = 9 if drum else [i for i in range(16) if i != 9][len([1 for n in chans.values() if n != 9])]; chans[name] = c
    if not drum: ev.append((0, 0, mido.Message("program_change", channel=c, program=prog)))
    for cc, v in ((7, vol), (10, pan), (91, rev)): ev.append((0, 1, mido.Message("control_change", channel=c, control=cc, value=v)))
def n(name, t, note, d, v=70):
    t += R.uniform(-.008, .012); v = max(1, min(127, int(v + R.uniform(-5, 5)))); c = chans[name]
    if t < total - .1: ev.append((max(0, t), 3, mido.Message("note_on", channel=c, note=note, velocity=v))); ev.append((min(total, t + d), 2, mido.Message("note_off", channel=c, note=note)))
def swell(name, a, b, v0, v1, steps=24):
    for i in range(steps + 1): ev.append((a + (b - a) * i / steps, 1, mido.Message("control_change", channel=chans[name], control=11, value=int(v0 + (v1 - v0) * i / steps))))
def chords(seq, bar, start=0):
    t = start; i = 0
    while t < total - .3: yield i, t, seq[i % len(seq)]; t += bar; i += 1
if ch == "davinci":   # harpsichord and cello, D minor, a quiet secret; strings open when the museum lights come on
    ins("harp", 6, 62, 50); ins("cello", 42, 92, 70); ins("str", 48, 60, 64, 90); ins("cel", 8, 50, 84, 90); ins("bass", 43, 70)
    S = [(38, 62, 65, 69), (36, 60, 64, 69), (34, 58, 62, 65), (33, 57, 61, 64)]; W = [(41, 65, 69, 72), (36, 64, 67, 72), (38, 62, 65, 69), (34, 58, 65, 70)]; bar = 2.8
    for i, t, c in chords(S, bar):
        big = L[6] - .3 <= t < L[7]; hush = L[3] - .2 <= t < L[6] - .3; c = W[i % 4] if big else c
        if not hush:
            for k, j in enumerate([1, 2, 3, 2, 1, 2, 3, 2]): n("harp", t + k * bar / 8, c[j] + (12 if k in (2, 6) else 0), .5, 52)
        n("cello", t, c[0] + 12, bar * .95, 62 if hush else 74); n("bass", t, c[0], bar * .9, 60)
        if big or hush:
            for q in c[1:]: n("str", t, q + (12 if big else 0), bar * 1.05, 70 if big else 46)
    swell("str", 0, L[6], 70, 84); swell("str", L[6], L[7] - .2, 88, 127); swell("str", L[7], total, 70, 30)
    for k, p in enumerate((86, 81, 77, 74)): n("cel", E[7] + .3 + k * .28, p, 1.6, 62)
elif ch == "diogenes":   # low drone, lyre, frame drum like a heartbeat; opens into light at "the sky"
    ins("low", 49, 78, 64, 100); ins("vc", 42, 90, 56, 90); ins("lyre", 46, 80, 78, 90); ins("ney", 77, 66, 50, 110); ins("pad", 91, 60, 64, 110); ins("dr", 0, 84, drum=True); ins("choir", 52, 70, 64, 110)
    t = 0
    while t < total - .5:
        light = L[4] - .1 <= t < L[5] - .2
        for q in ((41, 53, 57, 60, 65) if light else (38, 45, 50)): n("low", t, q, 4.2, 74 if light else 60)
        if light:
            for q in (65, 69, 72, 77): n("choir", t, q, 4.2, 74)
        t += 4
    b = .92; i = 0; t = 1.0
    while t < L[7] - .3:
        if not (L[2] < t < L[3]) and not (L[4] - .4 < t < L[4] + .6): n("dr", t, 41 if i % 2 == 0 else 43, .4, (62 if i % 2 == 0 else 38) + (22 if L[3] < t < L[4] or L[6] < t < L[7] else 0))
        t += b * (.72 if L[3] < t < L[4] else 1); i += 1
    sc = [62, 65, 67, 69, 72, 74]
    for i in range(int((total - 2) / .46)):
        a = 1.6 + i * .46
        if L[3] < a < L[4] or a > L[7]: continue
        if i % 8 in (0, 3, 5, 6): n("lyre", a, sc[[0, 2, 4, 3, 1, 3, 5, 2][(i + i // 8) % 8]] + (12 if L[4] < a < L[5] else 0), 1.8, 58)
    for a, seq in ((L[1], (74, 72, 69)), (L[4] + .4, (77, 81, 84, 81)), (L[6], (74, 73, 69))):
        for k, p in enumerate(seq): n("ney", a + k * .8, p, .95, 70)
    n("vc", L[6], 37, L[7] - L[6], 84); n("vc", L[7], 38, total - L[7], 70); n("pad", L[7], 50, total - L[7], 60)
elif ch == "dionysus":   # sneaky pizzicato and bassoon, a swagger; the joke stops dead, then war drums, then nothing
    ins("piz", 45, 96, 50); ins("bsn", 70, 86, 78); ins("cb", 43, 90, 60); ins("mand", 24, 66, 90); ins("low", 48, 86, 64, 90); ins("brass", 57, 84, 70, 90); ins("timp", 47, 100, 60, 90); ins("dr", 0, 80, drum=True)
    b = .288; dark = L[6] + (E[6] - L[6]) * .42; prog = [(43, 67, 70, 74), (43, 67, 70, 74), (39, 63, 67, 70), (38, 66, 69, 72)]; mel = [79, 78, 79, 82, 81, 79, 78, 74]; t = 0; i = 0
    for q in (43, 55, 58, 62): n("low", 0, q, 1.3, 90)
    n("timp", 0, 43, 1, 105); n("brass", 0, 55, 1.1, 88); t = 1.44
    while t < dark:
        c = prog[(i // 8) % 4]; hush = L[5] - .1 < t < E[5] + .1 or L[2] - .15 < t < L[2] + .5
        if not hush:
            if i % 4 == 0: n("cb", t, c[0], .25, 78)
            if i % 4 == 2: n("cb", t, c[0] - 5 if c[0] > 40 else c[0] + 7, .25, 66)
            if i % 2: [n("piz", t, q, .2, 60) for q in c[1:3]]
            if (i // 16) % 2 and i % 2 == 0: n("bsn", t, mel[(i // 2) % 8] - 24, .3, 78)
            if (i // 32) % 2: n("mand", t, c[1 + i % 3] + 12, .3, 56)
            if i % 8 == 4: n("dr", t, 54, .2, 50)
        t += b; i += 1
    t = dark; i = 0
    while t < L[7] - .35: n("timp", t, 43 if i % 3 else 38, .5, 80 + min(40, i * 3)); n("dr", t, 41, .3, 84); t += .3; i += 1
    for q in (31, 43, 50, 55, 58): n("low", dark, q, L[7] - .35 - dark, 88)
    n("brass", dark + .2, 43, L[7] - .6 - dark, 92); swell("low", dark, L[7] - .35, 60, 127); n("low", E[7] + .5, 31, total - E[7] - .4, 70); n("timp", E[7] + .5, 31, 2, 112)
else:   # a clockwork waltz: xylophone, plucked bass, glockenspiel ticks; holds its breath when the rope is cut
    ins("xyl", 13, 74, 80); ins("mar", 12, 84, 50); ins("bass", 32, 92, 60); ins("glo", 9, 50, 94); ins("str", 48, 66, 64, 90); ins("piz", 45, 80, 44); ins("dr", 0, 66, drum=True); ins("tp", 59, 60, 70)
    b = .26; prog = [(48, 64, 67, 72), (45, 64, 69, 72), (41, 65, 69, 72), (43, 62, 67, 71)]; mel = [76, 79, 84, 83, 79, 76, 74, 79]; t = .1; i = 0
    while t < total - 1.4:
        c = prog[(i // 8) % 4]; still = L[3] - 1.3 < t < E[3] + .15
        if not still:
            if i % 4 == 0: n("bass", t, c[0], .3, 80)
            if i % 4 == 2: n("bass", t, c[0] + 7 - (12 if c[0] > 44 else 0), .3, 70)
            n("mar", t, c[1 + (i * 2) % 3], .25, 58); n("dr", t, 42 if i % 2 else 76, .1, 34)
            if (i // 16) % 2 and i % 2 == 0: n("xyl", t, mel[(i // 2) % 8], .3, 66)
            if i % 8 == 6: n("piz", t, c[2], .2, 66)
        elif i % 2 == 0: n("dr", t, 76, .1, 42)
        t += b; i += 1
    for k, q in enumerate((48, 55, 60, 64, 67)): n("str", L[7] - .1, q, E[7] - L[7], 70); n("str", E[7], q + (5 if k else -7) * 0, total - E[7] - .2, 66)
    swell("str", L[7] - .1, E[7], 50, 120)
    for q in (72, 76, 79, 84): n("glo", total - 1.2, q, 1.1, 70)
    n("bass", total - 1.2, 36, 1, 90)
mid = mido.MidiFile(ticks_per_beat=500); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000)); last = 0
for t, _, m in sorted(ev, key=lambda e: (e[0], e[1])): k = int(t * SEC); tr.append(m.copy(time=k - last)); last = k
f = tempfile.mktemp(".mid"); mid.save(f)
subprocess.check_call(["fluidsynth", "-ni", "-q", "-g", ".7", "-r", "48000", "-o", "synth.reverb.room-size=0.75", "-o", "synth.reverb.level=0.7", "-F", out, "/usr/share/sounds/sf2/FluidR3_GM.sf2", f]); print(out)
