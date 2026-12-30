# /// script
# dependencies = ["numpy>=2","shapely>=2.1","pillow>=12"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a separate MSFS vegetation test over one MS04 lane. No deployment."""

import json
import math
import sys
import xml.etree.ElementTree as et
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shapely import LineString, Point, Polygon, box

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root / "scenery/ground/ms04"))
from geometry import read  # noqa: E402

src, out = map(Path, sys.argv[1:])
template = src / "project"

road = read(src, "TerminalDrive_asphalt")
paint = read(src, "DrivePaint_white")
axis = LineString([(-21, -91), (-19, -127), (-13, -162), (-5, -205)])


# Stations measured from the north end. Positive offset toward west.
def xy(s, d):
    x, y = axis.interpolate(s).coords[0]
    return x - 35 * d / math.hypot(35, 6), y - 6 * d / math.hypot(35, 6)


for start in range(12, 95, 7):
    assert paint.contains(Point(axis.interpolate(start + 1.5)))
assert not paint.intersects(axis.interpolate(65.4))
shape = Polygon(
    [xy(s, d) for s, d in [(64.3, 2.5), (66.5, 2.5), (66.5, 0.9), (64.3, 0.9)]]
)
assert shape.exterior.is_ccw and road.contains(shape)
assert shape.distance(paint) > 0.83 and shape.distance(road.boundary) > 1.99
lamps = json.loads((src / "furniture.json").read_text())
clearance = min(shape.distance(Point(p["x"], p["y"])) for p in lamps)
assert clearance > 9
obj = et.parse(template / "PackageSources/scene/placement.xml").find(
    "./ProjectedMesh[@displayName='RJSM_A01_TerminalDrive_asphalt']/SceneryObject"
)
assert float(obj.get("heading")) == 185
assert (float(obj.get("lat")), float(obj.get("lon"))) == (40.696502, 141.387777)
assert LineString([xy(60, 0), xy(70, 0)]).distance(shape) > 0.899
assert LineString([xy(60, 3.55), xy(70, 3.55)]).distance(shape) > 1.049
out.mkdir(parents=True, exist_ok=False)
request = [dict(trunk_xy=xy(65.4, 1.7), boundary_xy=list(shape.exterior.coords)[:-1])]
(out / "request.json").write_text(json.dumps(request, indent=2) + "\n")
print(
    request, shape.area, shape.distance(paint), shape.distance(road.boundary), clearance
)
im = Image.new("RGB", (1050, 760), "#172531")
draw = ImageDraw.Draw(im)


def label(x, y, s, size=18, col="white"):
    draw.text((x, y), s, font=ImageFont.load_default(size=size), fill=col)


def plot(pt):
    x, y = pt
    return (270 + 16 * (x + 16), 338 - 16 * (y + 156))


frame = box(-32, -181, 0, -138)
for geometry, color in [(road, "#596672"), (paint, "#faf8e9"), (shape, "#ff9d30")]:
    clipped = geometry.intersection(frame)
    for piece in getattr(clipped, "geoms", [clipped]):
        draw.polygon(list(map(plot, piece.exterior.coords)), color)
for p in lamps:
    if frame.contains(Point(p["x"], p["y"])):
        x, y = plot((p["x"], p["y"]))
        draw.ellipse((x - 6, y - 6, x + 6, y + 6), "#ffea79")
        label(x - 112, y - 9, "Keep lamp", 16, "#ffea79")
x, y = plot(xy(65.4, 1.7))
draw.ellipse((x - 4, y - 4, x + 4, y + 4), "#172531")
draw.line([(x + 16, y), (514, y)], "#ff9d30", 2)
label(20, 12, "MS05   /   +Y up     |     5 m", 17)
draw.line([(215, 25), (295, 25)], "white", 3)
label(530, 42, "One trunk  /  MS04 access road", 26)
label(530, 92, "Southbound station 64.3 - 66.5 m")
label(530, 121, "West of centre 0.9 - 2.5 m")
label(530, 170, "Keep all roadside vegetation outside the patch", 17, "#8fd7bb")
label(530, 203, "No change to road, buildings, terrain or lights")
label(530, 310, "1.6 x 2.2 m    /    3.52 sq m", 26, "#ff9d30")
label(530, 356, "Estimated centre  (-15.717, -156.210) m")
label(530, 395, "Pavement edge 2.00 m   /   paint 0.89 m")
label(530, 427, "Nearest lamp 11.55 m")
label(530, 525, "South tree near outer line: retain", 21, "#8fd7bb")
label(530, 566, "Its exact root position is unknown.")
label(530, 647, "Test only. Vegetation response unverified.", 17)
im.save(out / "lane.png")
