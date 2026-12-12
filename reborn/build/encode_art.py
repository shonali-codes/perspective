#!/usr/bin/env python3
"""Encode ../assets/source-art/*.jpg into imgs.json (key = file name), width 1040, JPEG q80, progressive.
Existing keys whose source file is not in source-art are kept as they are."""
import base64, io, json, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "..", "assets", "source-art")
imgs = json.load(open(os.path.join(HERE, "imgs.json")))
for f in sorted(os.listdir(SRC)):
    if not f.lower().endswith((".jpg", ".jpeg", ".png")): continue
    key = os.path.splitext(f)[0]
    if key in imgs and "--all" not in sys.argv: continue
    im = Image.open(os.path.join(SRC, f)).convert("RGB")
    im = im.resize((1040, round(im.height * 1040 / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=80, progressive=True, optimize=True)
    imgs[key] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    print(f"{key}: {len(b.getvalue())//1024} KB")
json.dump(imgs, open(os.path.join(HERE, "imgs.json"), "w"))
print("keys:", sorted(imgs))
