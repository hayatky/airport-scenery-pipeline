# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare a scale override with MS05, keeping the lane footprint unchanged."""

import argparse
import json
import shutil
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from shapely import Point

from airports.RJSM.export_trials.msfs.ms05 import BASE, SCENE, region
from airports.RJSM.export_trials.msfs.parking import footprint
from airports.RJSM.export_trials.shared import digest, require_hash, sums

HERE = Path(__file__).parent
PINS = {
    "target": "ac75e8b6632481acc452ad8319488ef563f3f762ab1f3236e0c72624d416466c",
    "control": "2b07ba2df12623ef4ae5389c9047f4189fe89d142d1f5e3d7ce64e497d0add2f",
}
SCALE = "{6A043F59-E6F2-4117-A2E4-D510E7317C29}"


def serialize(element):
    ET.indent(element, level=1)
    return b"  " + ET.tostring(element) + b"\n"


def build(base, previous, inputs, out, mode):
    if not __debug__:
        raise RuntimeError("Checks required")
    require_hash(base / "candidate.zip", BASE)
    require_hash(
        previous / "placement.xml",
        "118477079ff4e80204b7470d4855d4b0f8ba50736ea6be002780423ed329488c",
    )
    with (
        tempfile.TemporaryDirectory() as tmp,
        zipfile.ZipFile(base / "candidate.zip") as z,
    ):
        src = z.read(SCENE)
        shapes = {
            k: footprint(Path(z.extract(f"projected/{k}.glb", tmp)))
            for k in ["TerminalDrive_asphalt", "DrivePaint_white", "Verge_grass"]
        }
    report = {"mode": mode, "polygons": {}}
    diagnosis = json.loads((inputs / "diagnosis.json").read_text())
    extra = b""
    rows = ["target", "control"] if mode == "diagnostic" else ["target"]
    seen = set()
    for key in rows:
        path = inputs / (key + ".json")
        require_hash(path, PINS[key])
        (row,) = json.loads(path.read_text())
        assert all(row[k] == diagnosis[key][k] for k in row)
        mesh = "TerminalDrive_asphalt" if key == "target" else "Verge_grass"
        polygon, area = region(row, shapes[mesh])
        if key == "target":
            assert (
                src.replace(b"</FSData>", serialize(polygon) + b"</FSData>")
                == (previous / "placement.xml").read_bytes()
            )
            assert area.distance(shapes["DrivePaint_white"]) > 0.887
        else:
            assert area.disjoint(shapes["TerminalDrive_asphalt"])
        assert abs(area.area - 3.52) < 0.0001
        uid = polygon[0].get("value")
        assert uid not in seen and uid.encode() not in src
        seen.add(uid)
        clearance = {
            item["name"]: area.distance(Point(item["xy"])) - item["estimated_error_m"]
            for item in diagnosis["protect"]
            if "xy" in item
        }
        assert len(clearance) >= 2 and min(clearance.values()) > 0
        polygon.insert(
            1,
            ET.Element(
                "Attribute",
                name="VegetationScale",
                guid=SCALE,
                type="UINT32",
                value="0",
            ),
        )
        extra += serialize(polygon)
        report["polygons"][key] = {
            "mesh": mesh,
            "area_m2": area.area,
            "edge_m": area.distance(shapes[mesh].boundary),
            "white_m": area.distance(shapes["DrivePaint_white"]),
            "protected_margin_m": clearance,
            "guid": uid,
        }
    xml = src.replace(b"</FSData>", extra + b"</FSData>")
    assert len(ET.fromstring(xml).findall("Polygon")) == 1 + len(rows)
    out.mkdir()
    (out / "placement.xml").write_bytes(xml)
    h = digest(out / "placement.xml")
    (out / "inspection.json").write_text(json.dumps(report, indent=2) + "\n")
    for key in rows:
        shutil.copyfile(inputs / (key + ".json"), out / (key + ".json"))
    if mode == "diagnostic":
        shutil.copyfile(inputs / "diagnosis.json", out / "diagnosis.json")
    for script in ["clone_ms05.py", "clone_ms06.py"]:
        shutil.copyfile(HERE / script, out / script)
    guide = (
        (HERE / "ms06.md")
        .read_text()
        .replace("HASH_HERE", h)
        .replace("MODE_HERE", mode)
    )
    msg = (
        "診断専用。車線と到着緑地の2面。常用不可。"
        if mode == "diagnostic"
        else "対照なし。車線の1面のみ。別途指示があるまで起動しない。"
    )
    (out / "windows.md").write_text(msg + "\n\n" + guide)
    sums(out)
    (out / "READY").write_text(h + "\n")
    print(mode, h, report)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    for k in ("base", "previous", "inputs", "out"):
        cli.add_argument(k, type=Path)
    cli.add_argument("--mode", required=True, choices=["diagnostic", "target"])
    build(**vars(cli.parse_args()))
