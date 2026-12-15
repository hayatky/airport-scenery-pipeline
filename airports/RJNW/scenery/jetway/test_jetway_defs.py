"""Offline checks on actual exports. Run as a script with a work directory."""

import json
import math
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.RJNW.scenery._common.atlas import trims
from airports.RJNW.scenery._common.workflow import assert_no_personal_paths
from airports.RJNW.scenery.jetway import export_msfs_movable as ms
from airports.RJNW.scenery.jetway import export_xp12_movable as xp
from targets.msfs2024.bundle import scene_xml
from tools.bundle_inputs import inputs

HERE = Path(__file__).resolve().parent


def check_obj(work, qa):
    folder = work / "xp12"
    data = (folder / xp.OBJ).read_text(encoding="utf-8")
    points = []
    indices = []
    refs = set()
    depth = 0
    active = False
    frames = []
    draws = []
    for row in data.splitlines():
        if not row:
            continue
        op, *args = row.split()
        if op == "VT":
            coords = tuple(map(float, args))
            assert len(coords) == 8 and all(map(math.isfinite, coords))
            assert abs(math.hypot(*coords[3:6]) - 1) < 0.001
            assert all(0 <= x <= 1 for x in coords[6:])
            points.append(coords)
        elif op in ("IDX10", "IDX"):
            assert len(args) == (10 if op == "IDX10" else 1)
            indices.extend(map(int, args))
        elif op == "ATTR_LOD":
            assert depth == 0 and not active
            draws.append([0, 0])
        elif op == "TRIS":
            assert not active
            start, count = map(int, args)
            draws[-1][0] += count // 3
            for i in range(start, start + count, 3):
                a, b, c = [points[j] for j in indices[i : i + 3]]
                u, v = a[-2:]
                if 0 < u < xp.GLASS[2] and 0.25 < v < 0.5:
                    draws[-1][1] += 1
                ab = [b[j] - a[j] for j in range(3)]
                ac = [c[j] - a[j] for j in range(3)]
                cross = [
                    ab[k - 2] * ac[k - 1] - ab[k - 1] * ac[k - 2] for k in range(3)
                ]
                assert math.hypot(*cross) > 1e-10
                assert sum(cross[k] * a[k + 3] for k in range(3)) < 0
        elif op == "ANIM_begin":
            assert not active
            depth += 1
        elif op == "ANIM_end":
            assert depth > 0 and not active
            depth -= 1
        elif op.startswith("ANIM_"):
            assert depth > 0
            if op == "ANIM_trans_begin":
                assert not active and args == [xp.REF + "tunnel_extension"]
                active = True
                frames = []
            elif op == "ANIM_trans_key":
                assert active
                frames.append(tuple(map(float, args)))
            elif op == "ANIM_trans_end":
                assert active and frames == [
                    (10.64, 0, 0, 0.18),
                    (11, 0, 0, 0),
                    (23, 0, 0, -6),
                ]
                active = False
            else:
                assert not active
                assert (op == "ANIM_rotate" and len(args) == 8) or (
                    op == "ANIM_trans" and len(args) in (6, 9)
                )
                assert all(
                    math.isfinite(float(x)) for x in args if not x.startswith(xp.REF)
                )
            if args and args[-1].startswith(xp.REF):
                refs.add(args[-1].removeprefix(xp.REF))
    assert depth == 0 and not active
    assert refs == set(
        [
            "base_rotation",
            "tunnel_pitch",
            "tunnel_extension",
            "cabin_rotation",
            "bogie_elevation",
            "bogie_rotation",
            "bogie_bogie_tilt",
            "wheel_left",
            "wheel_right",
            "stairs_angle",
            "stairs_bogie_angle",
        ]
    )
    assert xp.validate(
        data, folder, xp.BASE, expected=draws, glass_region=xp.GLASS
    ) == [lod["metrics"]["evaluated_triangles"] for lod in qa["lods"].values()]
    assert (folder / "1501.txt").read_text(
        encoding="utf-8"
    ).strip() == "1501 " + xp.VPATH
    assert f"EXPORT {xp.VPATH} {xp.OBJ}" in (folder / "library.txt").read_text(
        encoding="utf-8"
    )
    for suffix in ("", "_LIT", "_NML"):
        with Image.open(folder / (xp.BASE + suffix + ".png")) as im:
            assert im.size == (2048, 2048)
            if not suffix:
                assert im.getpixel((316, 1280))[3] == 52
    print("OBJ8", draws, len(refs), "DataRefs")


def check_ms(work):
    model = work / "PackageSources/SimObjects/Landmarks/RJNW_Jetway/model"
    root = ET.parse(model / "RJNW_Jetway.xml").getroot()
    assert root.get("guid") == "{" + ms.CONFIG["guid"] + "}"
    assert root.find("Behaviors/Include").get("Path") == r"Asobo\Misc\SimObjects.xml"
    templates = {
        e.get("Name"): e.findtext("ANIM_NAME") for e in root.findall(".//UseTemplate")
    }
    assert templates == {"ASOBO_Jetway_" + a: a for a in ms.ACTIONS}
    chains = {
        e.get("Name"): (e.findtext("Start"), e.findtext("End"))
        for e in root.findall("IKChain")
    }
    assert chains == {
        "IK_MainHandle": ("Rotation_Base", "Pivot"),
        "IK_SecondaryHandle": ("Cabin_Rotation", "Contact"),
        "IK_WheelsGroundLock": ("Wheels_Support", "Wheels_Ground"),
    }
    required = set()
    for start, end in chains.values():
        while start != end:
            end = ms.BONES[end][0]
            required.add(end)
    assert required == {e.findtext("Node") for e in root.findall("IKConstraint")}
    for c in root.findall("IKConstraint"):
        assert c[1].tag in {"Heading", "Pitch", "Y", "Z"}
        assert float(c[1].get("min")) < float(c[1].get("max"))
    lods = root.findall("LODS/LOD")
    assert len(lods) == 4
    for lod in lods:
        d = json.loads((model / lod.get("ModelFile")).read_text(encoding="utf-8"))
        nodes = d["nodes"]
        by_name = {n["name"]: n for n in nodes}
        for name, (parent, head) in ms.BONES.items():
            n = by_name[name]
            if parent:
                assert n in [nodes[i] for i in by_name[parent]["children"]]
                dx, dy, dz = [
                    a - b for a, b in zip(head, ms.BONES[parent][1], strict=True)
                ]
                assert math.dist(n.get("translation", [0] * 3), (dx, dz, -dy)) < 0.0001
        assert all(
            "TANGENT" in p["attributes"] for m in d["meshes"] for p in m["primitives"]
        )
        assert len(d["skins"]) == 1
        assert set(templates.values()) == {a["name"] for a in d["animations"]}
        for a in d["animations"]:
            assert {nodes[c["target"]["node"]]["name"] for c in a["channels"]} == {
                ms.ACTIONS[a["name"]][0]
            }
            assert all(
                s.get("interpolation", "LINEAR") == "LINEAR" for s in a["samplers"]
            )
    airport = ET.parse(work / "jetway-airport.xml")
    bundled = scene_xml([(work, ms.CONFIG)]).findall("Airport/Jetway")
    assert float(airport.getroot().get("alt")) == 218.9
    for a, b, pier in zip(
        airport.findall("Jetway"),
        bundled,
        ms.CONFIG["placement"]["instances"],
        strict=True,
    ):
        heading = str((pier["heading"] + 180) % 360)
        assert int(a.get("parkingNumber")) == pier["msfs_parking"]
        for key in ("lat", "lon"):
            assert float(a[0].get(key)) == pier[key]
        assert a.attrib == b.attrib and a.get("gateName") == "GATE_SMALL"
        assert a[0].attrib == b[0].attrib and a[0].get("heading") == heading
    assert [g.get("parkingNumber") for g in airport.findall("Jetway")] == ["1", "2"]
    assert [
        n.get("containerTitle")
        for n in airport.findall("Jetway/SceneryObject/SimObject")
    ] == [ms.NAME] * 2
    print("MSFS", len(chains), "chains,", len(templates), "actions, four LODs")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    work = Path(sys.argv[1])
    inputs([(work, HERE / "manifest.json")], icao="RJNW")
    cfg = ms.CONFIG
    pivots = json.loads((HERE.parent / "coords.json").read_text(encoding="utf-8"))[
        "xplane12"
    ]["jetway_base_pivots"]
    for p, g in zip(pivots, cfg["placement"]["instances"], strict=True):
        assert p.items() <= g.items()
    qa = json.loads((work / "qa.json").read_text(encoding="utf-8"))
    assert (
        qa["passed"]
        and json.loads((work / "edit_test/qa.json").read_text(encoding="utf-8"))[
            "passed"
        ]
    )
    blends = set(work.rglob("*.blend"))
    assert len(blends) == 5
    for path in blends:
        assert_no_personal_paths(path)
    print("Personal paths: 0 in", len(blends), "files")
    with Image.open(work / "source/T_RJNW_Jetway_Opaque_Emissive.png") as emission:
        for cell in ("metal", "tile", "paint"):
            assert emission.crop(trims().cells[cell]).getbbox() is None, cell
    with Image.open(work / "source/T_RJNW_Jetway_Glass_Normal.png") as normal:
        assert normal.getextrema() == ((128, 128), (128, 128), (255, 255))
    check_obj(work, qa)
    check_ms(work)
