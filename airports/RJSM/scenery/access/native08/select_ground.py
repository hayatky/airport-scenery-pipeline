# /// script
# dependencies = ["numpy", "shapely>=2.1","pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Make placement selections only. No SDK or simulation changes."""

import hashlib
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shapely import Point, box, union_all

sys.path.insert(0, str(Path(__file__).resolve().parents[5]))

from airports.RJSM.export_ms_integration import image_names
from airports.RJSM.export_trials.msfs.parking import footprint

root = Path(__file__).resolve().parents[3]
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
full = root / "work/export/ms04-round2/full/input"
src = root / "work/forecourt/ms04/final"


def load(path):
    return json.loads(path.read_text())


def save(path, x):
    path.write_text(json.dumps(x, indent=2) + "\n")


scene = Path("project/PackageSources/scene/placement.xml")
assert (
    hashlib.sha256((full / scene).read_bytes()).hexdigest()
    == "4c966863dd8fae4c5f69a94789ece0aa7b62641a161767a78e719ef09a9adf61"
)
rows = load(full / "projected.json")
items = load(full / "furniture.json")
group = ["p1", "access", "p2-native"]
for key in ["projected", "furniture"]:
    assert [x for g in group for x in load(src / g / "msfs" / (key + ".json"))] == load(
        full / (key + ".json")
    )
shapes = {r["name"]: footprint(full / "projected" / (r["name"] + ".glb")) for r in rows}
road = {"TerminalDrive_asphalt", "DriveDrain_gutter", "DrivePaint_white"}
off = {(-26, -111), (-22, -145), (-16, -177)}


def pos(i):
    return i["x"], i["y"]


lamp = "{2FD15761-AEA0-53A7-BC49-FF03CC503D5C}"


def key(x):
    return float(x.get("lon")), float(x.get("lat"))


def xy(x):
    return x["lon"], x["lat"]


for yards, p2 in [(True, False), (True, True), (False, False), (False, True)]:
    dest = out / (("yards-" if yards else "only-") + ("p1-p2" if p2 else "p1"))
    dest.mkdir()
    keep = [r for r in rows[: 41 if p2 else 36] if r["name"] not in road]
    furniture = [
        i
        for i in items[: 234 if p2 else 233]
        if not (i["asset"] == "Lamp" and pos(i) in off)
    ]
    omitted = off if yards else set(map(pos, items[227:233]))
    if not yards:
        keep = [r for r in keep if r not in rows[27:36]]
        furniture = [i for i in furniture if i not in items[227:233]]
    lights = [i for i in furniture if i["asset"] == "Lamp"]
    assert len(set(map(pos, lights))) == len(lights) == 6 + 3 * yards
    tree = ET.parse(full / scene)
    doc = tree.getroot()
    cut = []
    for node in list(doc):
        if node.tag == "ProjectedMesh":
            r = next(r for r in rows if r["asset"] == node.get("displayName"))
            assert (
                node.find("SceneryObject/LibraryObject").get("name").strip("{}").lower()
                == r["guid"]
            )
            if r not in keep:
                doc.remove(node)
                cut.append([r["asset"], r["guid"]])
        if node.tag == "SceneryObject":
            guid = node.find("LibraryObject").get("name")
            if guid == lamp and key(node) not in set(map(xy, lights)):
                assert key(node) in {xy(i) for i in items if pos(i) in omitted}
                doc.remove(node)
            elif not p2 and key(node) == xy(items[-1]):
                cut.append(["P2Portal", guid])
                doc.remove(node)
    assert len(doc.findall("ProjectedMesh")) == len(keep) == 27 + 6 * yards + 5 * p2
    assert (
        len(doc.findall("SceneryObject")) == len(furniture) + 1 == 228 + 3 * yards + p2
    )
    assert {
        key(n)
        for n in doc.findall("SceneryObject")
        if n.find("LibraryObject").get("name") == lamp
    } == set(map(xy, lights))
    assert len(doc.findall("Polygon")) == 1
    rows3d = load(full / "street.json") if p2 else load(src / "p1/msfs/street.json")
    save(dest / "street.json", rows3d)
    assets = {r["asset"] for r in keep + rows3d}
    maps = set().union(*(image_names(r) for r in keep + rows3d))
    paths = [Path("projected") / (r["name"] + ".glb") for r in keep + rows3d] + [
        Path("maps") / m for m in sorted(maps)
    ]
    paths.extend(
        Path("project/PackageSources/modelLib") / k / (k + ".xml")
        for k in sorted(assets)
    )
    for path in paths:
        (dest / path).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(full / path, dest / path)
    print(dest, len(keep + rows3d), len(maps))
    assert len(list(doc.iter("SceneryObject"))) == len(keep) + len(furniture) + 1
    (dest / scene).parent.mkdir(parents=True)
    refs = {
        ET.parse(dest / path).getroot().get("guid").strip("{}").lower()
        for path in paths
        if path.suffix == ".xml"
    }
    assert {
        obj.get("name").strip("{}").lower() for obj in doc.iter("LibraryObject")
    } - refs == {
        doc.find("SceneryObject/LibraryObject").get("name").strip("{}").lower()
    }
    tree.write(dest / scene, encoding="utf-8", xml_declaration=True)
    save(dest / "projected.json", keep)
    save(dest / "furniture.json", furniture)
    save(
        dest / "selection.json",
        dict(
            remove_assets=cut,
            shared_guid_keep=lamp,
            remove_positions=[i for i in items if pos(i) in omitted],
            keep_lamps=lights,
            keep_assets=[r["asset"] for r in keep],
        ),
    )
lights = [i for i in items if i["asset"] == "Lamp" and pos(i) not in off]
print("lamp positions", list(map(pos, lights)))
for k, s in shapes.items():
    if k.endswith("_asphalt") or s.intersects(box(-37, -112, 0, -89)):
        print(k, tuple(round(x, 1) for x in s.bounds))
base = union_all(
    [shapes[k] for k in shapes if k.endswith("_asphalt") and k not in road]
)
for k, s in shapes.items():
    if k.endswith("_white") and k not in road:
        print(
            k,
            round(s.difference(base).area, 4),
            round(s.intersection(shapes["TerminalDrive_asphalt"]).area, 4),
        )
for i in lights:
    print(pos(i), round(Point(pos(i)).distance(base), 2))
print(
    "gate channel outside",
    shapes["GateChannel_gutter"].difference(shapes["P2Gate_asphalt"]).area,
)
for k, s in shapes.items():
    if k.endswith("_white") and k not in road:
        assert (
            s.difference(base).area < 0.001
            and s.intersection(shapes["TerminalDrive_asphalt"]).area < 0.001
        )
assert shapes["GateChannel_gutter"].difference(shapes["P2Gate_asphalt"]).area < 0.001
assert max(Point(pos(i)).distance(base) for i in lights) <= 2.01
print("staff to loop", shapes["StaffLot_asphalt"].distance(shapes["Loop_asphalt"]))
print("margin loop", shapes["P1Margin"].distance(shapes["Loop_asphalt"]))
f = root / "local-only/field-review/b47-round2/bridge"
sheet = Image.new("RGB", (1260, 780), "#102332")
d = ImageDraw.Draw(sheet)
for j, (name, x, y, scale, label) in enumerate(
    [
        ("P1all", -15, -105, 9, "P1 + staff spur"),
        ("P2road", 95, -148, 13, "P2 gate, optional"),
    ]
):
    photo = Image.open(f / (name + ".png")).convert("RGB").resize((630, 337))
    sheet.paste(photo, (630 * j, 45))
    d.text(
        (630 * j + 15, 10),
        "B47 / MS03   " + name + "   |   existing road",
        font=ImageFont.load_default(size=20),
    )
    panel = Image.new("RGB", (630, 337), "#263b43")
    pen = ImageDraw.Draw(panel)

    def coord(a, b, x=x, y=y, scale=scale):
        return (315 + (a - x) * scale, 168 - (b - y) * scale)

    for k in [
        "TerminalDrive_asphalt",
        "Loop_asphalt",
        "P1Margin",
        "StaffLot_asphalt",
        "P2Shoulders_gravel",
        "P2Aisles_asphalt",
        "P2Gate_asphalt",
        "GateChannel_gutter",
        "StaffPaint_white",
        "DrivePaint_white",
    ]:
        color = {
            "TerminalDrive_asphalt": "#844a44",
            "DrivePaint_white": "#fc9d7e",
            "P1Margin": "#998362",
            "P2Shoulders_gravel": "#998362",
            "GateChannel_gutter": "#d1cbaa",
            "StaffPaint_white": "white",
        }.get(k, "#538d88")
        s = shapes[k]
        for a in getattr(s, "geoms", [s]):
            pen.polygon([coord(*p) for p in a.exterior.coords], fill=color)
    for pt in off:
        a, b = coord(*pt)
        pen.line((a - 7, b - 7, a + 7, b + 7), fill="yellow", width=3)
        pen.line((a + 7, b - 7, a - 7, b + 7), fill="yellow", width=3)
    sheet.paste(panel, (630 * j, 425))
    d.text(
        (630 * j + 15, 390),
        label + "   |   local +Y up",
        font=ImageFont.load_default(size=19),
    )
d.text(
    (14, 730),
    "RED remove    X lamp out    TEAL keep    TAN shoulder    DARK default / extent unknown",
    font=ImageFont.load_default(size=18),
    stroke_width=2,
    stroke_fill="black",
)
sheet.save(root / "local-only/field-review/native08" / (out.name + ".jpg"), quality=94)
