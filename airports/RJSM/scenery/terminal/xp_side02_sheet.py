import sys

from PIL import Image, ImageDraw

for name, views in [
    (
        "road",
        [
            "d-day",
            "low-day",
            "along-day",
            "road-day",
            "west-day",
            "d-night",
            "low-night",
            "d3-day",
        ],
    ),
    ("end", ["a-day", "b-day", "c-day", "reverse-day"]),
]:
    im = Image.new("RGB", (960, 294 * len(views)), (26, 30, 40))
    d = ImageDraw.Draw(im)
    for i, v in enumerate(views):
        for j, key in enumerate(["before", "after"]):
            x, y = j * 480, i * 294
            d.text(
                (x + 8, y + 4),
                ("input", "side02")[j] + "   /   " + v + "     QA plane Z -0.27 m",
                font_size=13,
            )
            im.paste(
                Image.open(f"{sys.argv[1]}-{key}/{v}.png").resize((480, 270)),
                (x, y + 24),
            )
    im.save(sys.argv[1] + "-" + name + ".jpg", quality=94)
