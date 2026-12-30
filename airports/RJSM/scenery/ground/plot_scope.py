# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the current planning scope from authored inputs. No simulator data."""

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from plot_layout import ROOT, project


def read(name):
    return json.loads((ROOT / name).read_text())


def render():
    data = read("layout.json")
    g = data["ground"]
    t = data["terminal"]
    a = math.radians(t["heading_deg"])
    c, s = math.cos(a), math.sin(a)
    x0, y0, _ = t["origin_enu_m"]

    def en(u, v):
        return x0 + c * u + s * v, y0 - s * u + c * v

    ink = "#17324a"
    paper = "#f6f8f5"
    amber = "#cb8228"
    teal = "#007878"
    blue = "#8cb9ce"
    gray = "#8499a1"
    bg = "#e5ede4"
    im = Image.new("RGB", (1800, 2010), paper)
    d = ImageDraw.Draw(im)

    def label(x, y, msg, size=24, col=ink, anchor="mm"):
        d.text((x, y), msg, font=ImageFont.load_default(size), fill=col, anchor=anchor)

    def line(points, col, w):
        d.line(points, fill=col, width=w, joint="curve")

    def area(points, col):
        d.polygon(points, fill=col)

    def world(p):
        return (610 + (p[0] + 300) * 0.222, 367 - p[1] * 0.222)

    def zoom(p):
        return (908 + (p[0] - x0) * 3.55, 1120 - (p[1] - y0) * 3.55)

    def local(u, v):
        return zoom(en(u, v))

    def rect(x, y, w, h, col):
        area(
            [
                local(x + i * w / 2, y + j * h / 2)
                for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ],
            col,
        )

    d.rectangle((0, 0, 1800, 78), fill=ink)
    label(
        36,
        39,
        "RJSM    /    MISAWA     +     2026-12-30     /     Planning scope",
        35,
        "white",
        "lm",
    )
    label(1760, 39, "NORTH UP     /     NOT FOR NAVIGATION", 21, "white", "rm")
    d.rectangle((28, 98, 1152, 610), fill=bg)
    for r in g["context"]:
        area(
            [world(p) for p in r["xy"]],
            {"woods": "#abc9ac", "lake": "#acd5e7"}.get(r["id"], "#c7d5cd"),
        )
    for r in g["taxiways"]:
        line([world(p) for p in r["xy"]], gray, 4)
    line(
        [world(project(data["origin"], *g["runway"][k][:2])) for k in ("10", "28")],
        ink,
        10,
    )
    for x, y, txt in [
        (300, 232, "Woods"),
        (605, 197, "North roofs"),
        (567, 487, "South hangars"),
        (620, 329, "10  /  28     Keep default"),
        (774, 563, "Civil area"),
        (950, 440, "SR01"),
    ]:
        label(x, y, txt, 21)
    line([(838, 562), (970, 545)], ink, 2)
    d.rectangle([world((1390, -486)), world((1900, -1010))], outline=teal, width=4)
    d.ellipse((1045, 452, 1059, 466), fill=amber)
    line([(990, 440), (1052, 459)], amber, 2)
    line([(68, 575), (290, 575)], ink, 5)
    label(180, 546, "1 km", 19)
    label(1195, 145, "01    Airfield context", 33, ink, "lm")
    for j, (col, title, info) in enumerate(
        [
            (gray, "Keep default", "Runway, taxiways, parking starts"),
            (teal, "Terminal study", "XP entry   /   MSFS native45"),
            (blue, "Surface alternatives", "XP retains P1   /   MSFS tests MS01"),
            (amber, "Optional studies", "Annexes, bus stop, distant roof"),
        ]
    ):
        y = 221 + j * 102
        d.rectangle((1198, y - 12, 1226, y + 16), fill=col)
        label(1248, y, title, 26, ink, "lm")
        label(1248, y + 37, info, 21, ink, "lm")
    d.rectangle((28, 632, 1772, 1925), fill=bg)
    label(60, 674, "02    Civil frontage     /     Study area", 30, ink, "lm")
    line([local(-96, 50), local(84, 50)], gray, 2)
    rect(-6, 76, 180, 90, "#ccd7d8")
    rect(-58, 84, 64, 64, "#edcc99")
    rect(-54, 40, 42, 12, amber)
    label(*local(-58, 104), "West", 20)
    label(*local(-54, 40), "Service", 18, "white")
    label(*local(30, 102), "AP01   /   trials on west side", 20)
    for stand, x in g["apron"]["stands_local_x_m"].items():
        label(*local(x, 70), stand, 26)
    for r in g["roads"][:1]:
        line([zoom(p) for p in r["xy"]], gray, round(r["width_m"] * 3.55))
    area([zoom(p) for p in g["parking"][0]["xy"]], blue)
    for path, width in [
        ([(-21, -91), (-19, -127), (-13, -162), (-5, -205)], 9),
        ([(-65, -221), (-28, -212), (-5, -205), (185, -113)], 12),
    ]:
        line([local(*p) for p in path], gray, round(width * 3.55))

    def p2(u, v):
        angle = math.radians(25)
        return local(
            60 + u * math.cos(angle) - v * math.sin(angle),
            -157 + u * math.sin(angle) + v * math.cos(angle),
        )

    area(
        [
            p2(*p)
            for p in [
                (0, 0),
                (116, 0),
                (116, 57),
                (108, 64),
                (18, 64),
                (18, 55),
                (0, 55),
            ]
        ],
        blue,
    )
    for u in range(7, 111, 17):
        line([p2(u, 8), p2(u, 52)], "#c2dbe4", 16)
    for v in (8, 52):
        line([p2(4, v), p2(111, v)], "#c2dbe4", 18)
    line([p2(36, 8), p2(36, -13)], teal, 27)
    label(*p2(57, 30), "P2   /   A01", 25)
    label(*local(-49, -57), "P1", 30)
    rect(0, 0, 50, 30, teal)
    rect(0, -18, 66, 6, teal)
    label(*local(0, 0), "Terminal", 25, "white")
    for model, (x, y, w, h, _) in read("scenery/annexes/dimensions.json").items():
        rect(x, y, w, h, amber)
        label(
            *local(x, y),
            dict(
                Cargo="Cargo",
                Office="Office",
                Service="S",
                SmallGarage="G",
                WestGarage="WG",
                WestUtility="U",
            )[model],
            19,
            "white",
        )
    rect(*read("scenery/forecourt/dimensions.json")["BusRoof"][:4], amber)
    label(*local(45, -9), "Bus", 19)
    label(*local(-140, 43), "Annex C   /   West", 22)
    label(*local(111, 27), "Annex C   /   East", 22)
    label(*local(-105, -130), "P1 and P2 connect via the public road", 23)
    label(*local(116, -172), "P2 gate", 21)
    line([local(93, -149), local(105, -166)], ink, 2)
    line([(82, 1720), (437, 1720)], ink, 6)
    label(260, 1684, "100 m", 21)
    label(
        44,
        1964,
        "U  Utility      WG  West garage      G  Small garage      S  Service       /       Estimates from GSI, AIP Japan, TCAB and authored studies. No exclusions shown.",
        20,
        ink,
        "lm",
    )
    return im


if __name__ == "__main__":
    out = Path(sys.argv[1])
    with out.open("xb") as f:
        render().save(f, format="PNG")
