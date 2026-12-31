# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path

from PIL import Image, ImageDraw

d = Path(sys.argv[1])
sheet = Image.new("RGB", (1000, 5 * 235))
for i, k in enumerate(
    ["angled", "near", "top", "end", "dusk", "sw", "lod0", "lod1", "lod2", "lod3"]
):
    im = Image.open(d / (k + ".png")).resize((500, 235))
    if k == "sw" and (d.parent / "RJSM_B05ContextCourt").exists():
        k = "N centered"
    ImageDraw.Draw(im).text(
        (8, 8), k, fill="white", stroke_width=1, stroke_fill="black"
    )
    sheet.paste(im, (500 * (i % 2), 235 * (i // 2)))
sheet.save(d.parent / "overview.jpg", quality=94)
