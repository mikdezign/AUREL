"""Convert renders to optimised WebP in public/img."""
import glob, os
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
dst = os.path.join(here, "..", "public", "img")
os.makedirs(dst, exist_ok=True)
for f in glob.glob(os.path.join(here, "out", "*.png")):
    name = os.path.basename(f)[:-4]
    try:
        im = Image.open(f); im.load()
    except Exception:
        continue
    im.save(os.path.join(dst, name + ".webp"), "WEBP", quality=84, method=6)
print(len(os.listdir(dst)), "images")
