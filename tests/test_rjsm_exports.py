# SPDX-License-Identifier: GPL-3.0-or-later
"""RJSM output regressions using invented geometry and isolated metadata."""

import runpy
import sys
import xml.etree.ElementTree as ET
from types import SimpleNamespace

import pytest

from airports.RJSM.export_annexes import padded
from airports.RJSM.export_facade_check import inspect
from airports.RJSM.export_landside import bare_access, check_lods, select_furniture


def test_facade_precision_and_unrelated_vertex(tmp_path):
    # 141 + 0.375 is exactly representable, but both edges round to that value.
    x = 141.375
    start = (x, 40.5)
    narrow = (x - 0.000006, 40.49999, x + 0.000006, 40.50001)
    spec = {"targets": [{"fac": "test.fac", "start": start}], "boxes": [narrow]}
    tile = tmp_path / "tile.txt"
    text = """POLYGON_DEF test.fac
BEGIN_POLYGON 0 0 2
POLYGON_POINT 141.375 40.5
END_POLYGON
BEGIN_POLYGON 0 0 2
POLYGON_POINT 141.39 40.6
POLYGON_POINT 141.39 40.5
END_POLYGON
"""
    tile.write_text(text)
    with pytest.raises(ValueError):
        inspect(tile, spec)
    safe = padded([start], narrow)
    spec["boxes"] = [safe]
    inspect(tile, spec)
    # A second valid box must not mask a collapsed rectangle.
    with pytest.raises(ValueError):
        inspect(tile, dict(spec, boxes=[safe, narrow]))
    # Only a later vertex of the unrelated facade touches the rounded boundary.
    tile.write_text(text.replace("141.39 40.5", f"{safe[2] + 0.000001} 40.5"))
    with pytest.raises(ValueError, match="Unexpected vertex"):
        inspect(tile, spec)


def test_hidden_measurement_geometry_rejected(monkeypatch):
    objects = [SimpleNamespace(name="RJSM_Terminal_Walk_LOD0")]
    monkeypatch.setitem(
        sys.modules, "bpy", SimpleNamespace(data=SimpleNamespace(objects=objects))
    )
    monkeypatch.setattr(sys, "argv", ["blender"])
    runpy.run_module("airports.RJSM.export_guard")
    objects.append(
        SimpleNamespace(name="RJSM_Terminal_GaugeCanopy_LOD2", hide_viewport=True)
    )
    with pytest.raises(ValueError, match="Measurement-only"):
        runpy.run_module("airports.RJSM.export_guard")


def test_bare_access_preserves_lamp_and_portal():
    lines = [
        "OBJECT_DEF Tree.obj",
        "OBJECT_DEF Lamp.obj",
        "OBJECT_DEF Hedge.obj",
        "OBJECT_DEF P2Portal.obj",
        "OBJECT 0 1 2 3",
        "OBJECT 1 4 5 6",
        "OBJECT 2 7 8 9",
        "OBJECT 3 9 8 7",
    ]
    assert list(bare_access(lines)) == [
        "OBJECT_DEF Lamp.obj",
        "OBJECT_DEF P2Portal.obj",
        "OBJECT 0 4 5 6",
        "OBJECT 1 9 8 7",
    ]


def test_bare_missing_lamp_lod(tmp_path):
    asset = "RJSM_F02_Lamp"
    folder = tmp_path / asset
    folder.mkdir()
    doc = folder / "lamp.xml"
    doc.write_text(
        "<ModelInfo><LODS>"
        + "".join(f'<LOD ModelFile="{asset}_LOD{i}.gltf"/>' for i in range(4))
        + "</LODS></ModelInfo>"
    )
    rows = [dict(asset=asset, lod=i) for i in range(4)]
    check_lods(tmp_path, rows)
    with pytest.raises(ValueError, match="Lamp"):
        check_lods(tmp_path, rows[:2] + rows[3:])


def test_bare_access_requires_shared_lamp_but_not_removed_models():
    scene = ET.Element("FSData")
    rows = []
    for i, name in enumerate(("Tree", "Lamp", "Hedge")):
        rows.append(dict(asset=name, lon=i, lat=1, heading=0))
        obj = ET.SubElement(
            scene,
            "SceneryObject",
            lon=str(i),
            lat="1",
            heading="180",
            alt="0",
            altitudeIsAgl="TRUE",
        )
        ET.SubElement(obj, "LibraryObject", name=f"GUID-{i}")
    placements = list(
        select_furniture(rows, scene, {"GUID-1": "RJSM_F02_Lamp"}, True, set())
    )
    assert placements == [(rows[1], scene[1])]
    with pytest.raises(ValueError, match="Lamp"):
        list(select_furniture(rows, scene, {}, True, set()))


def test_base_overlay_private_references(monkeypatch):
    from pathlib import Path

    from airports.RJSM.export_trials.base05 import integrate

    monkeypatch.setattr(integrate.getpass, "getuser", lambda: "fictional_pilot")
    monkeypatch.setattr(Path, "home", lambda: Path("dummy_profile"))
    for sample in (
        "author FICTIONAL_PILOT",
        "saved by dummy_profile",
        "/Users/demo/scratch",
        "/home/demo/export",
        "/Volumes/mock/overlay",
        "D:/test/model",
        r"C:\Temp\mesh",
        r"\\sample-host\share\model",
        "file:///example/overlay",
    ):
        for encoding in ("utf-8", "utf-16le"):
            with pytest.raises(ValueError) as exc:
                integrate.check_payload(sample.encode(encoding))
            assert sample not in str(exc.value)
    integrate.check_payload(b"OBJECT_DEF objects/RJSM_B05MainArc_Opaque.obj")
