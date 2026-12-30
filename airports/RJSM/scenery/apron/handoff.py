# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare a chosen subset in a new folder. No installation or default scenery extraction."""

import argparse
import json
import math
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

here = Path(__file__).resolve().parent
home = here.parents[1]
sys.path.insert(0, str(here.parents[3]))
from airports.RJSM.scenery.ground.verify import check_model  # noqa: E402
from targets.msfs2024.scaffold import add_object, write_model, write_project, write_xml  # noqa: E402
from tools.pack_textures import pack  # noqa: E402

cli = argparse.ArgumentParser()
cli.add_argument("source", type=Path)
cli.add_argument("trial")
cli.add_argument("--dsftool", type=Path, required=True)
cli.add_argument(
    "--blender", default="/Applications/Blender.app/Contents/MacOS/Blender"
)
cli.add_argument("--enable", nargs="+", required=True)
args = cli.parse_args()
src = args.source.resolve()
allrows = json.loads((src / "layers.json").read_text())
if not args.trial.isalnum():
    cli.error("new trial name required")
rows = [v for v in allrows if v["name"] in args.enable]
if not rows or len(rows) != len(args.enable):
    cli.error("unknown or repeated layer")
assert all(not r["enabled"] for r in allrows)
assert len({r["guid"] for r in allrows}) == len(allrows)
dest = src / args.trial
dest.mkdir()
out = dest / "payload"
xp = out / "xp/Custom Scenery/RJSM_Apron_AP01"
nav = xp / "Earth nav data/+40+140"
nav.mkdir(parents=True)
project = out / "project"
write_project(project, "rjsm-apron-ap01", "RJSM Apron AP01", creator="RJSM")
scene = ET.Element("FSData", version="9.0")
(out / "projected").mkdir()
(out / "maps").mkdir()
header = [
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
]
body = []
for i, row in enumerate(rows):
    key = row["name"]
    path = src / "projected" / (key + ".glb")
    n, vertices = check_model(path, 2)
    assert n == 2 and vertices == 4
    with path.open("rb") as f:
        length = struct.unpack_from("<I", f.read(20), 12)[0]
        mat = json.loads(f.read(length))["materials"][0]
    assert mat["alphaMode"] == "BLEND"
    row.update(enabled=True, vertices=vertices)
    pack(src / "textures", dest / "packed", key, fill_missing=True)
    base = src / "textures" / f"{key}_BaseColor.png"
    alpha = Image.open(base).getchannel("A")
    assert alpha.getextrema() == (0, row["max_alpha"]) and row["max_alpha"] <= 110
    width, height = alpha.size
    for left, t, r, b in [
        (0, 0, width, 2),
        (0, height - 2, width, height),
        (0, 0, 2, height),
        (width - 2, 0, width, height),
    ]:
        assert not alpha.crop((left, t, r, b)).getbbox()
    # Do not introduce a surface type, exclusion, taxi route or light.
    shutil.copyfile(base, xp / f"{key}.png")
    (xp / f"{key}.pol").write_text(
        f"A\n850\nDRAPED_POLYGON\nTEXTURE {key}.png\nSCALE 1 1\nLAYER_GROUP taxiways {1 if key == 'West' else 2}\n"
    )
    header.append(f"POLYGON_DEF {key}.pol")
    body.extend([f"BEGIN_POLYGON {i} 65535 4", "BEGIN_WINDING"])
    for (lon, lat), (u, v) in zip(
        row["lonlat"], [(0, 0), (1, 0), (1, 1), (0, 1)], strict=True
    ):
        body.append(f"POLYGON_POINT {lon:.10f} {lat:.10f} {u} {v}")
    body.extend(["END_WINDING", "END_POLYGON"])
    for role in ("ALBD", "NORM", "COMP"):
        file = key + "_" + role + ".png"
        shutil.copyfile(
            dest / "packed/msfs2024" / file, out / "maps" / ("RJSM_AP01_" + file)
        )
    assert (
        Image.open(out / "maps" / f"RJSM_AP01_{key}_ALBD.png").getchannel("A").tobytes()
        == alpha.tobytes()
    )
    shutil.copyfile(path, out / "projected" / path.name)
    write_model(project / "PackageSources/modelLib", row)
    add_object(
        ET.SubElement(
            scene,
            "ProjectedMesh",
            priority=str(row["priority"]),
            displayName=row["asset"],
            drawOrder="MARKING",
        ),
        row,
        row,
    )
write_xml(project / "PackageSources/scene/placement.xml", scene)
(out / "projected.json").write_text(json.dumps(rows, indent=2))
text = dest / "overlay.txt"
text.write_text("\n".join(header + body) + "\n")
dsf = nav / "+40+141.dsf"
decoded = dest / "decoded.txt"
for op, a, b in [("--text2dsf", text, dsf), ("--dsf2text", dsf, decoded)]:
    subprocess.run([args.dsftool, op, a, b], check=True, capture_output=True)


def points(file):
    parts = file.read_text().split("BEGIN_POLYGON ")[1:]
    return {
        p.splitlines()[0]: [
            list(map(float, line.split()[1:]))
            for line in p.splitlines()
            if line.startswith("POLYGON_POINT ")
        ]
        for p in parts
    }


original, actual = points(text), points(decoded)
assert original.keys() == actual.keys() and len(actual) == len(rows)
errors = []
for k, ring in original.items():
    for (a, b, u, v), (x, y, s, t) in zip(ring, actual[k], strict=True):
        errors.append(math.hypot((a - x) * 84512, (b - y) * 111048))
        assert math.hypot(s - u, t - v) < 0.00003
assert max(errors) < 0.02
shutil.copyfile(here.parents[1] / "export_projected.py", out / "export_projected.py")
shutil.copyfile(here.parents[3] / "targets/msfs2024/asobo.py", out / "asobo.py")
with (dest / "probe.log").open("w") as stream:
    subprocess.run(
        [
            args.blender,
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "-P",
            out / "export_projected.py",
            "--",
            "--probe",
        ],
        stdout=stream,
        stderr=subprocess.STDOUT,
        check=True,
    )
report = dict(
    layers=args.enable,
    xp_max_m=max(errors),
    triangles=2 * len(rows),
    verified_in_sim=False,
)
print(report)
(dest / "report.json").write_text(json.dumps(report, indent=2))
