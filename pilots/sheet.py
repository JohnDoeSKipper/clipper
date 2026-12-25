"""Contact sheet of stills: python pilots/sheet.py out.jpg columns width img..."""
import sys
from PIL import Image
out, cols, w, *fs = sys.argv[1:]
cols, w = int(cols), int(w)
ims = [Image.open(f).convert("RGB") for f in fs]
ims = [i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) for i in ims]
h = max(i.height for i in ims)
s = Image.new("RGB", (cols * w, h * -(-len(ims) // cols)))
for n, i in enumerate(ims):
    s.paste(i, (n % cols * w, n // cols * h))
s.save(out, quality=88)
