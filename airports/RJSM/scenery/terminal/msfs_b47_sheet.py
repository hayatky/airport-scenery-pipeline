import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

root = Path(sys.argv[1])
for kind, views in [
    ("witness", ["reception-day", "near-day", "oblique-day", "reception-night"]),
    ("sill", ["west-day", "east-day", "west-night", "east-night"]),
    ("clean", ["reception-day", "near-day", "reception-night", "west-day", "east-day"]),
]:
    panel = Image.new("RGB", (1280, len(views) * 392), (23, 32, 43))
    draw = ImageDraw.Draw(panel)
    for j, view in enumerate(views):
        for i, key in enumerate(["before", "after"]):
            src = "clean" if kind == "clean" else "witness"
            im = Image.open(root / f"{src}-{key}" / f"{view}.png").convert("RGB")
            suffix = "no proxy"
            if src == "witness":
                r, g, b = np.asarray(im).astype(float).transpose(2, 0, 1)
                n = int(((r > 110) & (r > 1.55 * g) & (r > 1.55 * b)).sum())
                print(view, key, n)
                assert n > 1000 if i == 0 else n < 10
                suffix = f"QA orange pixels {n} / 960 x 540"
            x, y = i * 640, j * 392
            draw.text(
                (x + 10, y + 8),
                f"B{46 + i}    {view}    {suffix}",
                fill="white",
                font_size=15,
            )
            panel.paste(im.resize((640, 360), Image.Resampling.LANCZOS), (x, y + 32))
    panel.save(root / (kind + ".jpg"), quality=95)
