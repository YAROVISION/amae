import os
import sys
from PIL import Image

OUT_DIR = "/Volumes/Data/projects/amae/images/emotions"
os.makedirs(OUT_DIR, exist_ok=True)

# Usage: python3 save_webp.py slug1=src1 slug2=src2 ...
for arg in sys.argv[1:]:
    slug, src = arg.split("=", 1)
    img = Image.open(src).convert("RGB")
    img = img.resize((640, 640), Image.Resampling.LANCZOS)
    out = os.path.join(OUT_DIR, f"{slug}.webp")
    img.save(out, "WEBP", quality=82, method=6)
    print(f"Saved {out} ({os.path.getsize(out)//1024} KB)")
