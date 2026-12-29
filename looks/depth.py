"""How far away everything in a picture is, for slow camera moves around things that stand still. Depth Anything V2 Small (Apache 2.0) on a processor.
python looks/depth.py <outdir> <picture> ...    -> <outdir>/dep_<name>.png (16 bit, white = near)"""
import os, sys
import cv2, numpy as np, torch
from PIL import Image
from transformers import pipeline
out, *pics = sys.argv[1:]; os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count())
p = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
for f in pics:
    x = Image.open(f).convert("RGB"); w, h = x.size; acc = np.zeros((h, w), np.float32)
    for flip in (0, 1):      # looked at twice, once in a mirror: calmer edges
        y = x.transpose(Image.FLIP_LEFT_RIGHT) if flip else x; d = p(y)["predicted_depth"].squeeze().numpy().astype(np.float32); d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC); d = (d - d.min()) / (np.ptp(d) + 1e-9); acc += d[:, ::-1] if flip else d
    n = os.path.basename(f).rsplit(".", 1)[0].replace("pic_", ""); cv2.imwrite(f"{out}/dep_{n}.png", (acc / 2 * 65535).astype(np.uint16)); print(n, x.size, flush=True)
