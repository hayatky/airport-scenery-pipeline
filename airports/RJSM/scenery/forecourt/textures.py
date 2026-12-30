# /// script
# dependencies = ["numpy", "pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "ground"))
from rjsm_inputs import font_path  # noqa: E402

font = font_path()
root = Path(sys.argv[1])
rng = np.random.default_rng(32)
colors = [
    (220, 216, 201),
    (202, 198, 187),
    (157, 153, 141),
    (254, 252, 249),
    (63, 41, 39),
    (222, 219, 205),
    (175, 186, 190),
    (233, 223, 197),
    (72, 45, 39),
    (229, 226, 217),
    (132, 117, 95),
    (181, 93, 79),
    (202, 160, 142),
    (90, 71, 66),
    (224, 180, 158),
    (91, 85, 85),
]
maps = {
    k: Image.new("RGB", (1024, 1024))
    for k in ["BaseColor", "Roughness", "Metallic", "Normal", "Emissive"]
}
for t, c in enumerate(colors):
    x = t % 4 * 256
    y = t // 4 * 256
    grain = rng.normal(0, 3 if t < 10 else 8, (256, 256))
    if t in (5, 6):
        grain += np.sin(np.arange(256) * 1.57) * 9
    if t == 14:
        grain[28:234:48, :] += 18
        grain[38:243:48, :] -= 15

    def img(a):
        return Image.fromarray(np.clip(a, 0, 255).astype("uint8")).convert("RGB")

    dy, dx = np.gradient(grain)
    for k, v in dict(
        BaseColor=img(c + grain[:, :, None]),
        Roughness=img((156 if t < 10 else 205) + grain),
        Metallic=img(np.full_like(grain, 96 if t == 2 else 0)),
        Normal=img(np.stack([128 - dx, 128 + dy, 255 - np.abs(dx) * 0.1], axis=-1)),
        Emissive=Image.new("RGB", (256, 256), (238, 230, 211) if t == 3 else "black"),
    ).items():
        maps[k].paste(v, (x, y))
d = ImageDraw.Draw(maps["BaseColor"])
d.rounded_rectangle((38, 522, 218, 673), 9, fill="ivory")
d.rounded_rectangle((66, 537, 190, 650), 12, fill="#171819")
d.rounded_rectangle((76, 555, 180, 609), 6, fill="ivory")
d.rectangle((102, 543, 154, 548), fill="ivory")
for x in (86, 170):
    d.ellipse((x - 7, 621, x + 7, 635), fill="ivory")
    d.rectangle((x - 8, 643, x + 8, 661), fill="black")
for x, y, txt, size, col in [
    (128, 698, "バスのりば", 35, "white"),
    (128, 739, "B U S", 26, "white"),
    (384, 548, "三沢空港", 32, "#483328"),
]:
    d.text(
        (x, y),
        txt,
        font=ImageFont.truetype(str(font), size),
        anchor="mm",
        fill=col,
        stroke_width=1,
        stroke_fill=col,
    )
for j in range(12):
    d.rectangle((278, 574 + j * 14, 490, 576 + j * 14), fill="#8a8987")
for i in range(5):
    d.rectangle((278 + i * 53, 574, 280 + i * 53, 729), fill="#8a8987")
for j in range(11):
    for i in range(4):
        a = 285 + i * 53
        b = 579 + j * 14
        d.rectangle((a, b, a + int(rng.integers(10, 36)), b + 3), fill="#565455")
for j in range(4):
    d.rectangle(
        (793, 299 + j * 44, 985 - j % 2 * 18, 311 + j * 44),
        fill="#857667" if j else "#914c35",
    )
for n in json.loads((here / "dimensions.json").read_text()):
    folder = root / n / "textures"
    folder.mkdir(parents=True)
    for k, m in maps.items():
        m.save(folder / f"T_RJSM_{n}_Opaque_{k}.png")
