"""Joins the filmed pictures of a 3D story with its captions. Sound comes after that, from mix4.py.
python pilots/join4.py <clay|planet|lock> <channel> <folder with f_00000.jpg ...> <out.mp4>      python pilots/join4.py ... <out.jpg> <seconds ...>
SET=five: the films of round five (smooth clay, white model): 30 pictures a second, captions from captions_five.json"""
import json, os, subprocess, sys
import cv2, numpy as np, skia
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; SET = os.environ.get("SET", "four")
LOOKS = dict(clay=dict(fps=12, font="Caprasimo", size=88, fill="#ffd149", y=1450, line=1.10, shade=("#24130a", .80, 15, 6), brand=("#fff3d6", .80, 128, 34)),
             planet=dict(fps=24, font="Fredoka-700", size=98, fill="#27325f", y=372, line=1.06, shade=None, brand=("#27325f", .55, 196, 36), move={"Dinner.": (-50, -76)}),      # move: a caption that would stand in front of something dark goes there instead
             lock=dict(fps=24, font="Nunito-900", size=88, fill="#232a3d", y=1500, line=1.12, shade=None, brand=("#232a3d", .55, 150, 34)))
# one line of the voice = one line here; | is where the next caption comes, / is a new line in the same caption
WORDS = dict(diogenes=["An old man|is sleeping|in the sun.", "He owns a cloak,|a stick,|and a big/clay jar.|The jar/is his house.", "Then a shadow|falls across|his face.", "It’s Alexander.|Twenty years old,|already a king,|and about to take|the rest/of the world.", "The whole city|has come out|to bow to him.|Only this old man|stayed in bed.", "Alexander smiles.|“Ask me for|anything/you want.”", "He could ask|for a palace.", "“Yes,”|says Diogenes.|“Move.|You’re/in my sun.”", "The soldiers|burst out laughing.|Alexander doesn’t.", "“If I were not|Alexander,”|he says,|“I’d want to be|Diogenes.”", "He could buy|anyone/in the world.|Except the man|who already|had enough.", "So when somebody|offers you|everything…|check what|they’re standing|in front of."],
             dionysus=["The most powerful|man in Europe|is running|for his life.", "From rabbits.", "July, 1807.|Napoleon has|just beaten Russia.|To celebrate,|his chief of staff|plans/a rabbit hunt.", "Hundreds|of rabbits.|The cages open.", "And not one|of them|runs away.|They run…|at him.", "The generals laugh.|Until the rabbits|reach his boots.|His legs.|His coat.", "He swings|his whip.|So they split|in two,|and come at him|from both sides.", "That’s his own|battle plan.", "He dives|into his carriage.|They jump in|after him.", "But these weren’t|wild rabbits.|They came|from a farm.", "And to a farm rabbit,|a man walking|across a field|means only|one thing.", "Dinner.", "Nobody was|attacking|the emperor.|He was just late|with the lettuce."],
             daedalus=["Every time you|turn your key,|five little pins|move.", "Here’s your/front door lock,|cut in half.", "This round part|wants to turn.|The pins|won’t let it.", "Look closely.|Every pin|is cut in two.|And every cut sits|at a different/height.", "The wrong key|pushes some cuts/too high,|and leaves some/too low.|Stuck.", "The right key|lifts each pin,|just enough…|until all the cuts|line up.", "One straight line.|And it turns.", "That’s the/whole secret.|And it may be|four thousand/years old.", "The first ones|were made/of wood.|Some keys were|as long as/your arm.", "Same idea.|Smaller pocket."])

if SET != "four": WORDS = json.load(open(f"{HERE}/captions_{SET}.json")); [k.update(fps=30) for k in LOOKS.values()]; LOOKS["clay"].update(ring=8, tight=.85)

def captions(channel):
    """[(from, to, [lines])], from the times of the spoken words"""
    S = json.load(open(f"{HERE}/work/{channel}_{SET}.json")); out = []
    for l, text in zip(S["lines"], WORDS[channel]):
        i = 0; n = sum(len(c.replace("/", " ").split()) for c in text.split("|")); assert n == len(l["words"]), (text, n, len(l["words"]))
        for c in text.split("|"): k = len(c.replace("/", " ").split()); out.append([l["words"][i][1] - .06, l["words"][i + k - 1][2], c.split("/")]); i += k
    for a, b in zip(out, out[1:]): a[1] = b[0] if b[0] - a[1] < .75 else a[1] + .45
    out[-1][1] += .55; return out, S["total"]

class Text:
    def __init__(s, look): s.k = LOOKS[look]; s.face = skia.Typeface.MakeFromFile(f"{HERE}/fonts/{s.k['font']}.ttf"); s.mem = {}
    def draw(s, lines, scale=1.0, alpha=1.0, size=None, y=None, fill=None, shade=True):
        """a strip of the picture with the words on it: (top, colours, see-through)"""
        key = (tuple(lines), round(scale, 3), round(alpha, 2), size, y, fill, shade)
        if key in s.mem: return s.mem[key]
        k = s.k; q = size or k["size"]; f = skia.Font(s.face, q); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); wide = max(f.measureText(l) for l in lines)
        if wide > 960: q *= 960 / wide; f.setSize(q)
        lh = q * k["line"]; cy = y or k["y"]; h = int(lh * len(lines) + 120); top = int(cy - h / 2); sf = skia.Surface.MakeRasterN32Premul(W, h); c = sf.getCanvas(); c.translate(W / 2, h / 2); c.scale(scale, scale); m = f.getMetrics(); base = -(m.fAscent + m.fDescent) / 2; col = skia.Color4f.FromColor(skia.Color(*[int((fill or k["fill"])[i:i + 2], 16) for i in (1, 3, 5)]))
        for i, l in enumerate(lines):
            x = -f.measureText(l) / 2; yy = base + (i - (len(lines) - 1) / 2) * lh; b = skia.TextBlob(l, f)
            if k["shade"] and shade:
                sc, sa, blur, dy = k["shade"]; p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*[int(sc[j:j + 2], 16) / 255 for j in (1, 3, 5)], sa * alpha), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawTextBlob(b, x, yy + dy, p); p2 = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*[int(sc[j:j + 2], 16) / 255 for j in (1, 3, 5)], k.get("tight", .55) * alpha), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)); c.drawTextBlob(b, x, yy + 4, p2)
                if k.get("ring"): p3 = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=k["ring"], Color4f=skia.Color4f(*[int(sc[j:j + 2], 16) / 255 for j in (1, 3, 5)], .55 * alpha), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)); c.drawTextBlob(b, x, yy + 2, p3)      # a soft dark edge, for thin letters on white
            c.drawTextBlob(b, x, yy, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(col.fR, col.fG, col.fB, alpha)))
        a = sf.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType) if hasattr(sf, "toarray") else sf.makeImageSnapshot().toarray(); s.mem[key] = (top, a[:, :, :3].astype(np.uint16), 255 - a[:, :, 3:4].astype(np.uint16)); return s.mem[key]
def lay(im, strip):
    top, c, a = strip; y0, y1 = max(0, top), min(H, top + len(c)); p = im[y0:y1]; im[y0:y1] = np.minimum(255, c[y0 - top:y1 - top] + (p * a[y0 - top:y1 - top] + 127) // 255).astype(np.uint8)

LUT = np.clip(255 * (np.linspace(0, 1, 256) ** .80 * 1.05), 0, 255).astype(np.uint8)
def finish(im):
    """clay: brighter, warmer, a little more colour, as if the lamp was turned up"""
    k = .12 if im.shape[1] == W else .45; im = im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1 + k, cv2.GaussianBlur(im, (0, 0), 1.6), -k, 0); im = LUT[im]; g = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); return cv2.addWeighted(im, 1.22, g, -.22, 0)

INK = {}
def ink(look, folder, t, y):
    """the colour of one caption, the same from its first picture to its last: dark words, white ones only where they can be read better (contrast as in WCAG)"""
    k = LOOKS[look]
    if look != "lock": return k["fill"]
    if (t, y) not in INK:
        n = round(t * k["fps"]); f = next((f for f in (f"{folder}/f_{m:05d}.jpg" for m in range(n, -1, -1)) if os.path.exists(f)), None); im = cv2.imread(f); im = im if im.shape[1] == W else cv2.resize(im, (W, H)); a = (im[int(y) - 50:int(y) + 50, 240:840] / 255.0) ** 2.2; L = float((a * (.0722, .7152, .2126)).sum(-1).mean()); INK[t, y] = "#ffffff" if 1.05 / (L + .05) > (L + .05) / .075 else k["fill"]
    return INK[t, y]

def frame(look, channel, folder, n, tx, caps, total):
    k = LOOKS[look]; im = cv2.imread(f"{folder}/f_{n:05d}.jpg"); im = im[:, :, ::-1].copy(); t = n / k["fps"]
    if look == "clay": im = finish(im)
    elif im.shape[1] != W: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 1.4), -.45, 0)
    c, a, y, q = k["brand"]; name = [f"{channel} decode"]; end = caps[-1][1] + .10
    if t < end: lay(im, tx.draw(name, 1, a, q, y, c, False))
    for t0, t1, lines in caps:
        if t0 <= t < t1: p = min(1, (t - t0 + 1 / k["fps"]) / .125); e = 1 - (1 - p) ** 3; dx, dy = k.get("move", {}).get(lines[0], (0, 0)); top, col, see = tx.draw(lines, .88 + .12 * e, min(1, .35 + .65 * p), y=k["y"] + dy, fill=ink(look, folder, (t0 + min(t1, end)) / 2, k["y"] + dy)); lay(im, (top, np.roll(col, dx, 1), np.roll(see, dx, 1)))
    if t >= end: p = min(1, (t - end) / .4); e = 1 - (1 - p) ** 3; lay(im, tx.draw(name, .9 + .1 * e, p, k["size"] * 1.12, fill=ink(look, folder, end + .6, k["y"])))
    return im

if __name__ == "__main__":
    look, channel, folder, out, *ts = sys.argv[1:]; caps, total = captions(channel); tx = Text(look); fps = LOOKS[look]["fps"]
    if ts:
        I = [cv2.resize(frame(look, channel, folder, round(float(t) * fps), tx, caps, total), (W // 3, H // 3) if len(ts) > 1 else (W, H), interpolation=cv2.INTER_AREA) for t in ts]; c = min(5, len(I)); I += [np.zeros_like(I[0])] * (-len(I) % c); cv2.imwrite(out, np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)])[:, :, ::-1], [1, 90])
    else:
        N = round(total * fps); v = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"; ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(fps), "-i", "-", "-r", str(max(24, fps)), "-vf", v, "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE); last = None
        for n in range(N):
            if os.path.exists(f"{folder}/f_{n:05d}.jpg"): last = n
            ff.stdin.write(frame(look, channel, folder, last or 0, tx, caps, total).tobytes())
        ff.stdin.close(); ff.wait(); print(out, N, "pictures")
