"""Stand-in word timings for drawing the scenes before the voice is ready: python pilots/draft_timing.py <channel>"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); ch = sys.argv[1]
s = json.load(open(os.path.join(H, "full.json")))[ch]; t = .45; L = []
for l in s["lines"]:
    ws = []
    for w in l.split():
        d = .16 + .045 * len(w); ws.append([w, round(t, 3), round(t + d, 3)]); t += d + (.35 if w[-1] in ".?!\"" else .15 if w[-1] in ",:" else .02)
    L.append(dict(words=ws, start=ws[0][1], end=ws[-1][2])); t += .15
json.dump(dict(total=round(t + 2.9, 2), hook=s["hook"], lines=L), open(os.path.join(H, "work", ch + "_full.json"), "w")); print(ch, round(t + 2.9, 1))
