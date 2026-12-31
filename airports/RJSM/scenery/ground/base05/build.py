# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate a selectable, non-repeating southern forecourt overlay, never install it."""

import argparse
import json
import math
import random
import shutil
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

home = Path(__file__).resolve().parents[3]
repo = home.parents[1]
sys.path.insert(0, str(repo))
from airports.RJSM.scenery.ground.verify import check_model  # noqa: E402
from targets.msfs2024.scaffold import add_object, write_model, write_project, write_xml  # noqa: E402
from tools.pack_textures import pack  # noqa: E402

cli = argparse.ArgumentParser()
cli.add_argument("dest", type=Path)
cli.add_argument(
    "--blender", default="/Applications/Blender.app/Contents/MacOS/Blender"
)
cli.add_argument("--dsftool", type=Path, required=True)
args = cli.parse_args()
root = args.dest.resolve()
root.mkdir(parents=True, exist_ok=False)
source = json.loads((home / "layout.json").read_text())
origin = source["origin"]
name = "SouthTone"
asset = "RJSM_B05_" + name
tex = root / "textures"
tex.mkdir()
# Public imagery motivates the tonal variation only. No samples from imagery.

rng = random.Random(517)
size = (1024, 512)


def noise(w, h):
    return Image.frombytes("L", (w, h), rng.randbytes(w * h)).resize(
        size, Image.Resampling.BICUBIC
    )


fine = noise(*size)
cloud = noise(14, 8)
grain = Image.blend(noise(128, 64), fine, 0.48)
tone = Image.blend(grain, cloud, 0.42)
mask = Image.new("L", size, 0)
draw = ImageDraw.Draw(mask)
for j in range(5):
    for i in range(10):
        x, y = i * 106 - 27, j * 107 - 9
        draw.rectangle((x, y, x + 105, y + 106), fill=rng.randint(22, 60))

mask = mask.filter(ImageFilter.GaussianBlur(2))
falloff = Image.new("L", size)
falloff.putdata(
    [
        round(255 * min(1, max(0, (min(x, 1023 - x, y, 511 - y) - 6) / 83)) ** 1.25)
        for y in range(512)
        for x in range(1024)
    ]
)
alpha = ImageChops.multiply(
    falloff, Image.blend(mask, tone.point(lambda v: v / 3), 0.42)
)
base = Image.merge(
    "RGBA",
    [
        *[tone.point(lambda v, b=b: b + (v - 128) * 0.23) for b in (130, 124, 121)],
        alpha,
    ],
)
base.save(tex / f"{name}_BaseColor.png")
grain.point(lambda v: 201 + (v - 128) * 0.12).save(tex / f"{name}_Roughness.png")
Image.merge(
    "RGB",
    [n.point(lambda v: 128 + (v - 128) * 0.04) for n in (fine, noise(*size))]
    + [Image.new("L", size, 255)],
).save(tex / f"{name}_Normal.png")
# Same rotation as MainArc. Keep clear of the transverse line and the roof.
xy = [[-28, 55], [28, 55], [28, 83], [-28, 83]]


def enu(x, y):
    a = math.radians(5)
    return (
        222 + x * math.cos(a) + y * math.sin(a),
        -452 - x * math.sin(a) + y * math.cos(a),
    )


def ll(e, n):
    return [round(origin["lon"] + e / 84512, 10), round(origin["lat"] + n / 111048, 10)]


lon, lat = ll(*enu(0, 0))
ring = [ll(*enu(*v)) for v in xy]
row = dict(
    name=name,
    asset=asset,
    layer=name,
    guid=str(uuid.uuid5(uuid.NAMESPACE_URL, "RJSM/base05/" + name)),
    priority=1,
    enabled=False,
    lat=lat,
    lon=lon,
    heading=5,
    material=name,
    min_size=[0],
    xy=xy,
    lonlat=ring,
    triangles=2,
    max_alpha=alpha.getextrema()[1],
)
(root / "layers.json").write_text(json.dumps([row], indent=2))


def blender(log, *params):
    with (root / log).open("w") as out:
        subprocess.run(
            [
                args.blender,
                "-b",
                "--factory-startup",
                "-t",
                "4",
                "--python-exit-code",
                "1",
                *params,
            ],
            stdout=out,
            stderr=subprocess.STDOUT,
            check=True,
        )


ap = home / "scenery/apron"
blender("model.log", "-P", ap / "views.py", "--", root, "--models-only")
blender("qa.log", root / "projection.blend", "-P", ap / "inspect_apron.py")
assert check_model(root / "projected" / f"{name}.glb", 2) == (2, 4)
xp = root / "xp" / name
xp.mkdir(parents=True)
shutil.copyfile(tex / f"{name}_BaseColor.png", xp / f"{asset}.png")
(xp / f"{asset}.pol").write_text(
    f"A\n850\nDRAPED_POLYGON\nTEXTURE {asset}.png\nSCALE 1 1\nLAYER_GROUP taxiways 1\n"
)
lines = [
    "A",
    "800",
    "DSF2TEXT",
    "",
    "DIVISIONS 256",
    "PROPERTY sim/planet earth",
    "PROPERTY sim/overlay 1",
    "PROPERTY sim/west 141",
    "PROPERTY sim/east 142",
    "PROPERTY sim/south 40",
    "PROPERTY sim/north 41",
    f"POLYGON_DEF {asset}.pol",
    "BEGIN_POLYGON 0 65535 4",
    "BEGIN_WINDING",
]
uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
for (x, y), (u, v) in zip(ring, uv, strict=True):
    lines.append(f"POLYGON_POINT {x:.10f} {y:.10f} {u} {v}")
(xp / "overlay.txt").write_text("\n".join([*lines, "END_WINDING", "END_POLYGON", ""]))
for cmd, f, g in [
    ("--text2dsf", xp / "overlay.txt", root / "test.dsf"),
    ("--dsf2text", root / "test.dsf", root / "decoded.txt"),
]:
    subprocess.run([args.dsftool, cmd, f, g], check=True, capture_output=True)
decoded = [
    list(map(float, line.split()[1:]))
    for line in (root / "decoded.txt").read_text().splitlines()
    if line.startswith("POLYGON_POINT ")
]
errors = []
for (x, y, u, v), (a, b), (s, t) in zip(decoded, ring, uv, strict=True):
    errors.append(math.hypot((x - a) * 84512, (y - b) * 111048))
    assert math.hypot(s - u, t - v) < 0.00003
assert max(errors) < 0.02
ms = root / "msfs"
project = ms / "project"
write_project(project, "rjsm-b05-ground", "RJSM B05 Ground", creator="RJSM")
scene = ET.Element("FSData", version="1.0")
write_model(project / "PackageSources/modelLib", row)
add_object(
    ET.SubElement(
        scene, "ProjectedMesh", priority="1", displayName=asset, drawOrder="MARKING"
    ),
    row,
    row,
)
write_xml(project / "PackageSources/scene/placement.xml", scene)
shutil.copytree(root / "projected", ms / "projected")
(ms / "maps").mkdir()
pack(tex, root / "packed", name, fill_missing=True)
for suffix in ("ALBD", "COMP", "NORM"):
    shutil.copyfile(
        root / "packed/msfs2024" / f"{name}_{suffix}.png",
        ms / "maps" / f"{asset}_{suffix}.png",
    )
assert (
    Image.open(ms / "maps" / f"{asset}_ALBD.png").getchannel("A").tobytes()
    == alpha.tobytes()
)
(ms / "projected.json").write_text(json.dumps([row], indent=2))
exporter = (home / "export_projected.py").read_text()
prefix = 'startswith("RJSM_AP01_")'
assert exporter.count(prefix) == 1
(ms / "export_projected.py").write_text(
    exporter.replace(prefix, 'startswith(("RJSM_AP01_", "RJSM_B05_"))')
)
shutil.copyfile(repo / "targets/msfs2024/asobo.py", ms / "asobo.py")
blender("probe.log", "-P", ms / "export_projected.py", "--", "--probe")
shutil.move(ms / "probe", root / "probe")
print(
    asset,
    "XP error m",
    max(errors),
    "alpha",
    alpha.getextrema(),
    "SDK and simulator untested",
)
