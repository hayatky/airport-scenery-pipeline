# SPDX-License-Identifier: GPL-3.0-or-later
"""Render two north-up schematic plans from layout.json without external tiles."""

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
INK = "#122c40"
TEAL = "#006e71"
GOLD = "#f4bf4f"


def project(origin, lat, lon):
    """WGS84 differential at ARP, adequate for this schematic extent."""
    phi = math.radians(origin["lat"])
    e2 = 0.00669437999014
    w = math.sqrt(1 - e2 * math.sin(phi) ** 2)
    east = 6378137 * math.cos(phi) / w
    north = 6378137 * (1 - e2) / w**3
    return east * math.radians(lon - origin["lon"]), north * math.radians(
        lat - origin["lat"]
    )


def plan(data, detail):
    t = data["terminal"]
    g = data["ground"]
    x, y, _ = t["origin_enu_m"]
    theta = math.radians(t["heading_deg"])
    c, s = math.cos(theta), math.sin(theta)

    def local(u, v, *_):
        return x + c * u + s * v, y - s * u + c * v

    scale, cx, cy = (2.4, 1620, -731) if detail else (0.32, -310, 50)
    frame = Image.new("RGB", (1600, 1200), "#e7eee5")
    draw = ImageDraw.Draw(frame)

    def screen(p):
        return round(800 + (p[0] - cx) * scale), round(625 - (p[1] - cy) * scale)

    def label(p, text, size=20, color=INK):
        draw.text(
            screen(p),
            text,
            font=ImageFont.load_default(size),
            anchor="mm",
            fill=color,
            stroke_width=2,
            stroke_fill="#f9fbf6",
        )

    def line(points, width, color):
        draw.line(
            [screen(p) for p in points],
            fill=color,
            width=max(1, round(width * scale)),
            joint="curve",
        )

    def area(points, color, edge=None):
        draw.polygon([screen(p) for p in points], fill=color, outline=edge, width=2)

    def box(u, v, w, h, color, edge=None):
        area(
            [local(u, v), local(u + w, v), local(u + w, v + h), local(u, v + h)],
            color,
            edge,
        )

    for zone in g["context"]:
        area(
            zone["xy"],
            {"woods": "#adcca2", "lake": "#9fcadd"}.get(zone["id"], "#ced5cf"),
        )
    for taxi in g["taxiways"]:
        line(taxi["xy"], min(23, taxi["width_m"]), "#899ba5")
        line(taxi["xy"], 0.6, GOLD)
    r = g["runway"]
    ends = [project(data["origin"], *r[k][:2]) for k in ("10", "28")]
    line(ends, r["width_m"], INK)
    line(ends, 1, "white")
    for road in g["roads"]:
        line(road["xy"], road["width_m"], "#96a4ad")
        line(road["xy"], 0.35, "white")
    for lot in g["parking"]:
        area(lot["xy"], "#c2d5e3", "#6587a3")
    for block in g["frontage"]:
        area(block["xy"], "#82929a")
    a = g["apron"]
    area([local(*p) for p in a["pavement_local_m"]], "#d4d6d4")
    u, v = a["southwest_local_m"]
    box(u, v, a["width_m"], a["depth_m"], "#bdc7c9", "#758894")
    for stand, dx in a["stands_local_x_m"].items():
        line([local(dx, v + 8), local(dx, v + 100)], 1.0, GOLD)
        if detail:
            label(local(dx, v + 72), stand, 32)
    box(-t["width_m"] / 2, -t["depth_m"] / 2, t["width_m"], t["depth_m"], TEAL)
    j = t["jetway"]
    link = [local(*j[k]) for k in ("opening_local_m", "pivot_local_m")]
    line(link, 4, INK)
    draw.circle(screen(link[1]), max(3, round(3 * scale)), GOLD, outline=INK, width=2)
    if detail:
        for p, name in [
            ((1588, -777), "P1"),
            ((1696, -852), "P2"),
            ((1550, -549), "A8"),
            ((1644, -728), "Terminal"),
            ((1708, -688), "Link"),
            ((1644, -577), "180 x 130 m"),
            ((1501, -672), "Apron"),
            ((1551, -847), "Access"),
            ((1550, -725), "Curb"),
        ]:
            label(p, name, 23)
    else:
        for p, name in [
            ((-2380, 1020), "Lake Ogawara"),
            ((-1930, 470), "Woodland"),
            ((-600, 735), "North / roofscape"),
            ((-420, -482), "South / hangars"),
            ((1610, -1030), "Civil terminal"),
            ((-1620, 153), "10"),
            ((1635, -110), "28"),
            ((0, 105), "ARP"),
            ((1170, -475), "A"),
            ((-990, 425), "B"),
            ((1550, -1230), "Misawa city"),
        ]:
            label(p, name, 23)
        draw.circle(screen((0, 0)), 7, GOLD, outline=INK, width=2)
    draw.rectangle((0, 0, 1600, 106), INK)
    draw.text(
        (44, 26),
        "RJSM   /   MISAWA      +      "
        + ("02   Civil apron & access" if detail else "01   Airfield & landscape"),
        font=ImageFont.load_default(40),
        fill="white",
    )
    draw.text((1530, 26), "N", font=ImageFont.load_default(34), fill="white")
    draw.polygon([(1542, 124), (1529, 166), (1542, 158), (1555, 166)], fill=INK)
    draw.rectangle((0, 1120, 1600, 1200), "#f9fbf6")
    draw.text(
        (42, 1145),
        "Planning estimates   /   GSI, AIP Japan, TCAB   /   2026-12-30   /   Not for navigation",
        fill=INK,
        font=ImageFont.load_default(22),
    )
    length = 100 if detail else 1000
    draw.line([(1500 - length * scale, 1160), (1500, 1160)], fill=INK, width=6)
    draw.text((1510, 1146), f"{length} m", font=ImageFont.load_default(18), fill=INK)
    return frame


if __name__ == "__main__":
    data = json.loads((ROOT / "layout.json").read_text())
    output = Path(sys.argv[1])
    output.mkdir(exist_ok=False, parents=True)
    for detail, name in enumerate(("airfield", "civil")):
        plan(data, detail).save(output / f"{name}.png")
