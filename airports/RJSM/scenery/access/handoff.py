# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare isolated trials. F02 supplies shared furniture GUIDs on MSFS."""

import argparse
import json
import shutil
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ground"))
from rjsm_inputs import F02_PAYLOAD

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[3]))
from airports.RJSM.export_ground import xp  # noqa: E402
from airports.RJSM.scenery.ground.verify import check_model  # noqa: E402
from targets.msfs2024.scaffold import add_object, write_model, write_project, write_xml  # noqa: E402
from targets.xplane12.bundle import verify  # noqa: E402
from tools.pack_textures import pack  # noqa: E402

cli = argparse.ArgumentParser()
cli.add_argument("source", type=Path)
cli.add_argument("--dsftool", type=Path, required=True)
cli.add_argument("--public-road", action="store_true")
cli.add_argument(
    "--blender", default="/Applications/Blender.app/Contents/MacOS/Blender"
)
a = cli.parse_args()
src = a.source.resolve()
f = F02_PAYLOAD
dest = src / ("with-road" if a.public_road else "native-road")
out = dest / "payload"
out.mkdir(parents=True)


def read(p):
    return json.loads((src / p).read_text())


assert read("verify.json")["projected_glbs"] == len(read("projected.json"))
rows = {
    v["name"]: v
    for v in read("projected.json")
    if a.public_road or v["layer"] not in ("PublicRoad", "PublicPaint")
}
layers = sorted({r["layer"] for r in rows.values()})
places = read("furniture.json")
names = sorted({p["asset"] for p in places})
objects = [f"OBJECT_DEF objects/{k}.obj" for k in names]
for p in places:
    p.update(heading=p["local_y_true_deg"], enabled=True)
    objects.append(
        f"OBJECT {names.index(p['asset'])} {p['lon']} {p['lat']} {p['heading']}"
    )
# The common XP exporter takes its DSF header from xp/P1.txt. Stage the header only.
stage = dest / "input/xp"
stage.mkdir(parents=True)
for layer in layers:
    shutil.copytree(
        src / "xp" / layer,
        stage / layer,
        ignore=shutil.ignore_patterns("Earth nav data"),
    )
    shutil.copyfile(src / "xp" / (layer + ".txt"), stage / (layer + ".txt"))
(stage / "P1.txt").write_text(
    (stage / "TerminalDrive.txt").read_text().split("POLYGON_DEF")[0]
)
xp(out, a.dsftool.resolve(), rows, stage.parent, layers, "A01", objects)
verify(
    (dest / "overlay.txt").read_text().splitlines(),
    (dest / "decoded.txt").read_text().splitlines(),
)
obj = out / "xp/Custom Scenery/RJSM_Landside_A01/objects"
obj.mkdir()
shared = f / "xp/Custom Scenery/RJSM_Landside_F02/objects"
for name in [
    "Tree.obj",
    "Hedge.obj",
    "Lamp.obj",
    "Street.png",
    "Street_NML.png",
    "Street_LIT.png",
]:
    shutil.copyfile(shared / name, obj / name)
project = out / "project"
write_project(project, "rjsm-access-a01", "RJSM Access A01", creator="RJSM")
scene = ET.Element("FSData", version="9.0")
lib = project / "PackageSources/modelLib"
(out / "projected").mkdir()
(out / "maps").mkdir()
for mat in sorted({r["material"] for r in rows.values()} | {"Portal"}):
    pack(src / "textures", dest / "packed", mat, fill_missing=True)
    for suffix in ("ALBD", "COMP", "NORM"):
        key = mat + "_" + suffix + ".png"
        shutil.copyfile(
            dest / "packed/msfs2024" / key, out / "maps" / ("RJSM_A01_" + key)
        )
for path in (dest / "packed/xplane12").glob("Portal*.png"):
    shutil.copyfile(path, obj / path.name)


def blender(log, args):
    with (dest / log).open("w") as stream:
        subprocess.run(
            [a.blender, "-b", "--factory-startup", "--python-exit-code", "1", *args],
            check=True,
            stdout=stream,
            stderr=subprocess.STDOUT,
        )


blender("portal.log", [src / "projection.blend", "-P", here / "portal.py", "--", obj])
batches = read("mesh.json")["batches"]
for key, r in rows.items():
    r.update(
        enabled=True,
        heading=r["local_y_true_deg"],
        asset="RJSM_A01_" + key,
        min_size=[0],
    )
    path = src / "projected" / (key + ".glb")
    r["triangles"], r["vertices"] = check_model(path, len(batches[key]["triangles"]))
    shutil.copyfile(path, out / "projected" / path.name)
    write_model(lib, r)
    add_object(
        ET.SubElement(
            scene, "ProjectedMesh", priority=str(r["priority"]), displayName=r["asset"]
        ),
        r,
        r,
    )
portal = dict(
    asset="RJSM_A01_P2Portal",
    guid=str(uuid.uuid5(uuid.NAMESPACE_URL, "RJSM/access/P2Portal")),
    min_size=[35, 15, 5, 0],
)
write_model(lib, portal)
street = []
for i in range(4):
    key = f"P2Portal_LOD{i}"
    path = src / ((key if i else "P2Portal") + ".glb")
    n, _ = check_model(path)
    shutil.copyfile(path, out / "projected" / (key + ".glb"))
    street.append(
        dict(asset=portal["asset"], name=key, lod=i, material="Portal", triangles=n)
    )
for p in places:
    name = p["asset"]
    cfg = (
        portal
        if name == "P2Portal"
        else dict(guid=str(uuid.uuid5(uuid.NAMESPACE_URL, "RJSM/street/" + name)))
    )
    if name != "P2Portal":
        library = f / "project/PackageSources/modelLib" / ("RJSM_F02_" + name)
        assert cfg["guid"].lower() in next(library.glob("*.xml")).read_text().lower()
    add_object(scene, cfg, p)
write_xml(project / "PackageSources/scene/placement.xml", scene)
for filename, record in [
    ("projected", list(rows.values())),
    ("street", street),
    ("furniture", places),
]:
    (out / (filename + ".json")).write_text(json.dumps(record, indent=2))
shutil.copyfile(here.parents[1] / "export_projected.py", out / "export_projected.py")
shutil.copyfile(here.parents[3] / "targets/msfs2024/asobo.py", out / "asobo.py")
blender("probe.log", ["-P", out / "export_projected.py", "--", "--probe"])
print(
    "Validated projected layers, instances and portal LODs",
    len(rows),
    len(places),
    len(street),
)
