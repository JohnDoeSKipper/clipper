"""Small repairs of finished drawings: only a part of the picture is drawn again, everything else stays.
python looks/mend.py order <out.json>     drawings for looks/draw.txt from looks/mend.json: [{"new": "r27_2", "old": "r27_1", "box": [x0, y0, x1, y1], "text": "there is only one ring ..."}]
python looks/mend.py lay                  lays the parts that are home over the old pictures: looks/in/pic_<new>.jpg"""
import json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); IN = f"{HERE}/in"; sys.path.insert(0, HERE)

def crop(base, box):
    """the part of a finished picture that is drawn again, large enough for the picture model: (file, width, height)"""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; k = max(1., min(2., (420000 / (w * h)) ** .5)); W, H = round(w * k / 32) * 32, round(h * k / 32) * 32; os.makedirs(f"{HERE}/crops", exist_ok=True); r = f"looks/crops/{base}_{x0}_{y0}_{x1}_{y1}.png"
    c = cv2.imread(f"{IN}/pic_{base}.jpg")[y0:y1, x0:x1]; cv2.imwrite(f"{HERE}/../{r}", c if (W, H) == (w, h) else cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC)); return r, W, H

def paste(base, new, box):
    """(picture, how much of it is new) in the size of the first picture; the new part fades out towards the edge of the box"""
    from poses import settle
    h, w = base.shape[:2]
    if not box: return settle(base, new if new.shape[:2] == (h, w) else cv2.resize(new, (w, h), interpolation=cv2.INTER_AREA))
    x0, y0, x1, y1 = box; k, a = settle(base[y0:y1, x0:x1], new if new.shape[:2] == (y1 - y0, x1 - x0) else cv2.resize(new, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)); gx, gy = np.arange(x1 - x0), np.arange(y1 - y0)
    ex = np.minimum(np.where(x0 > 0, gx, 99), np.where(x1 < w, gx[::-1], 99)); ey = np.minimum(np.where(y0 > 0, gy, 99), np.where(y1 < h, gy[::-1], 99)); a = a * np.clip(np.minimum(ex[None], ey[:, None]) / 14, 0, 1).astype(np.float32); c, m = base.copy(), np.zeros((h, w), np.float32); c[y0:y1, x0:x1] = k; m[y0:y1, x0:x1] = a; return c, m

if __name__ == "__main__":
    M = json.load(open(f"{HERE}/mend.json"))
    if sys.argv[1] == "order":
        from moves import SAME, CLAY; J = []
        for i, m in enumerate(M):
            if os.path.exists(f"{IN}/pic_mend_{m['new']}.jpg") or not os.path.exists(f"{IN}/pic_{m['old']}.jpg"): continue
            r, W, H = crop(m["old"], m["box"]); J.append({"id": f"mend_{m['new']}", "prompt": SAME + m["text"] + "." + CLAY, "w": W, "h": H, "seed": 9900 + i, "refs": [r]})
        json.dump(J, open(sys.argv[2], "w"), indent=1); print(len(J), "repairs")
    else:
        for m in M:
            p, o = f"{IN}/pic_mend_{m['new']}.jpg", f"{IN}/pic_{m['new']}.jpg"
            if os.path.exists(p) and (not os.path.exists(o) or len(sys.argv) > 2):
                b = cv2.imread(f"{IN}/pic_{m['old']}.jpg"); c, a = paste(b, cv2.imread(p), m["box"]); a = a[..., None]; cv2.imwrite(o, np.rint(b * (1 - a) + c * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97]); print(m["new"], round(float(a.mean()), 3))
