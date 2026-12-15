# SPDX-License-Identifier: GPL-3.0-or-later
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from targets.msfs2024.bundle import bundle, scene_xml
from targets.xplane12.bundle import (
    airport_without_jetways,
    overlay,
    retain_airport_detail,
    verify,
)
from tools.bundle_inputs import inputs, texture_sets

ROOT = Path("airports/ROMY/scenery")
PAIRS = [(ROOT / name, ROOT / name / "manifest.json") for name in ("tower", "terminal")]


def test_local_airport_preserves_ground_and_neighbors(tmp_path):
    source = tmp_path / "apt.dat"
    airport = "1 149 0 0 ROMY Miyako\n100 runway\n110 apron\n1202 taxi\n"
    original = (
        "A\n1200 test\n\n1 0 0 0 RORS Other\n1500 other\n"
        + airport
        + "1500 active\n" * 3
        + "1300 gate\n1 0 0 0 NEXT Other\n99\n"
    )
    source.write_text(original)
    assert (
        airport_without_jetways(source)
        == "A\n1200 test\n\n" + airport + "1300 gate\n\n99\n"
    )
    assert source.read_text() == original
    source.write_text(original.replace("1500 active\n", "", 1))
    with pytest.raises(ValueError, match="jetway"):
        airport_without_jetways(source)


def test_global_overlay_keeps_only_unreplaced_romy_detail():
    lines = ["PROPERTY sim/exclude_obj 1/1/3/3", "OBJECT_DEF new.obj", "OBJECT 0 2 2 0"]
    global_lines = [
        "PROPERTY sim/filter/aptid RORS",
        "PROPERTY sim/filter/aptid ROMY",
        "OBJECT_DEF lib/light.obj",
        "OBJECT_DEF lib/AreaFlood_Medium.obj",
        "POLYGON_DEF lib/Jetways/bridge.fac",
        "POLYGON_DEF lib/apron.pol",
        "FILTER 0",
        "OBJECT 0 4 4 0",
        "FILTER 1",
        "OBJECT 0 2 2 0",
        "OBJECT 0 5 5 0",
        "OBJECT 1 2 2 90",
    ]
    for i in (0, 0, 0, 1):
        global_lines.extend(
            [f"BEGIN_POLYGON {i} 1 2", "POLYGON_POINT 2 2", "END_POLYGON"]
        )
    result = retain_airport_detail(lines, global_lines)
    assert [s for s in result if s.startswith("OBJECT ")] == [
        "OBJECT 0 2 2 0",
        "OBJECT 1 5 5 0",
        "OBJECT 2 2 2 90",
    ]
    assert [s for s in result if s.startswith("BEGIN_POLYGON ")] == [
        "BEGIN_POLYGON 1 1 2"
    ]


def test_combined_scene():
    models = inputs(PAIRS)
    assert models == inputs(reversed(PAIRS))
    scene = scene_xml(models)
    assert (
        scene.find("SceneryObject/LibraryObject").get("name")
        == "{9981AB89-81F9-4401-B71F-54441EEA7250}"
    )
    assert (
        scene.find("Airport/Tower/SceneryObject/LibraryObject").get("name")
        == "{95C94AE4-48A2-4C56-B788-5DB063069B6C}"
    )
    assert len(scene.findall("ExclusionRectangle")) == 2
    assert (
        len(
            {
                node.get("value")
                for node in scene.findall("Polygon/Attribute[@name='UniqueGUID']")
            }
        )
        == 2
    )
    assert scene.find("SceneryObject").get("lat") == "24.77936506"
    lat, lon, lines = overlay(models)
    assert (lat, lon) == (24, 125)
    for i, role in enumerate(("Roof", "Wall", "Trim", "Lod3", "Glass")):
        assert f"OBJECT_DEF objects/ROMY_Terminal_{role}.obj" in lines
        assert f"OBJECT {i} 125.29741767 24.77940184 308.385443" in lines
    facades = [
        tuple(map(float, line.split()[-1].split("/")))
        for line in lines
        if "exclude_fac" in line
    ]
    assert len(facades) == 7
    # Global Airports fence_Wall-2m_03 starts on the two sides of the curb.
    for lon, lat in ((125.297989624, 24.779568647), (125.297466049, 24.779001678)):
        assert any(w < lon < e and s < lat < n for w, s, e, n in facades)
    assert sum("exclude_obj" in line for line in lines) == 9


def test_instances_and_round_trip():
    models = inputs(PAIRS)
    config = models[0][1]
    config["instances"] = [{"lat": 24.77, "lon": 125.29}, {"lat": 24.78, "lon": 125.28}]
    scene = scene_xml(models)
    assert len(scene.findall("SceneryObject")) == 2
    assert len(scene.findall("Polygon")) == 2
    _, _, lines = overlay(models)
    instances = [
        f"OBJECT {i} {x} {y} 308.385443"
        for i in range(5)
        for x, y in [(125.29, 24.77), (125.28, 24.78)]
    ]
    assert lines[-11:] == [*instances, "OBJECT 5 125.29806991 24.78036334 308.385443"]
    verify(lines, lines[:-11] + lines[-11:][::-1])
    for invalid in (
        lines[:-1],
        [*lines, lines[-1]],
        [*lines[:-1], lines[-1].replace("OBJECT 5", "OBJECT 0")],
        [s for s in lines if "exclude_obj" not in s],
    ):
        with pytest.raises(ValueError):
            verify(lines, invalid)
    config["instances"][0]["lat"] = 25
    with pytest.raises(ValueError, match="tile"):
        overlay(models)


@pytest.mark.parametrize("field", ["asset", "prefix", "guid"])
def test_duplicate_identifiers(tmp_path, field):
    cfg, other = [json.loads(m.read_text()) for _, m in PAIRS]
    cfg[field] = (
        other["materials"]["Glass"] if field == "prefix" else other[field]
    ).lower()
    manifest = tmp_path / "duplicate.json"
    manifest.write_text(json.dumps(cfg))
    with pytest.raises(ValueError, match=r"(?i)duplicate"):
        inputs([PAIRS[1], (tmp_path, manifest)])


def test_bundle_writes_one_scene_source(tmp_path, monkeypatch):
    def stage_textures(work, cfg, library, *, official):
        texture = library / "texture"
        texture.mkdir(exist_ok=True)
        for _, prefix, _role in texture_sets(cfg):
            for suffix in ("ALBD", "COMP", "NORM", "EMIS"):
                (texture / f"{prefix}_{suffix}.png.xml").write_text(
                    "<BitmapConfiguration/>"
                )
        return {}

    monkeypatch.setattr("targets.msfs2024.bundle.stage_model", stage_textures)
    root = tmp_path / "project"
    bundle(root, PAIRS)
    (source,) = (root / "PackageSources/scene").glob("*.xml")
    scene = ET.parse(source)
    assert scene.find("Airport").get("name") == "Miyako"
    assert len(scene.findall("Polygon")) == 2
    assert len(scene.findall(".//LibraryObject")) == 2


def test_all_facilities():
    names = ("tower", "terminal", "annex", "jetway", "cargo", "maintenance", "rescue")
    models = inputs([(ROOT / a, ROOT / a / "manifest.json") for a in names])
    scene = scene_xml(models)
    assert len(scene.findall(".//LibraryObject")) == 9
    assert len(scene.findall("Polygon")) == 5
    assert scene.find("Airport/DeleteAirport").attrib == {
        "deleteAllControlTowers": "TRUE",
        "deleteAllJetways": "TRUE",
    }
    boxes = scene.findall("ExclusionRectangle")
    assert len(boxes) == 5
    for box, polygon in zip(boxes, scene.findall("Polygon"), strict=True):
        assert polygon.get("version") == "0.5.0"
        ring = [
            (float(v.get("lon")), float(v.get("lat")))
            for v in polygon.findall("Vertex")
        ]
        assert (
            sum(
                x * y2 - x2 * y
                for (x, y), (x2, y2) in zip(ring, ring[1:] + ring[:1], strict=True)
            )
            > 0
        )
        for axis, key in (("latitude", "lat"), ("longitude", "lon")):
            values = [float(v.get(key)) for v in polygon.findall("Vertex")]
            assert float(box.get(axis + "Minimum")) <= min(values)
            assert float(box.get(axis + "Maximum")) >= max(values)
        assert {k for k, v in box.attrib.items() if v == "TRUE"} == {
            "excludeLibraryObjects",
            "excludeGenericBuildingObjects",
            "excludeSimPropContainer",
        }
    for obj in scene.iter("SceneryObject"):
        assert any(
            float(box.get("latitudeMinimum"))
            < float(obj.get("lat"))
            < float(box.get("latitudeMaximum"))
            and float(box.get("longitudeMinimum"))
            < float(obj.get("lon"))
            < float(box.get("longitudeMaximum"))
            for box in boxes
        )
    _, _, lines = overlay(models)
    assert sum(line.startswith("OBJECT ") for line in lines) == 13
    assert sum("exclude_fac" in line for line in lines) == 14
    assert sum("exclude_obj" in line for line in lines) == 10
    configs = {cfg["asset"]: cfg for _, cfg in models}
    assert sorted(float(o.get("heading")) for o in scene.iter("SceneryObject")) == [
        96.018827,
        125.205613,
        *([128.385443] * 7),
    ]
    terminal = configs["ROMY_Terminal"]["placement"]
    for gate in configs["ROMY_Jetway"]["instances"]:
        for axis in ("lat", "lon"):
            shift = terminal["xplane12_placement"][axis] - terminal[axis]
            assert gate["xplane12_placement"][axis] - gate[axis] == pytest.approx(
                shift, abs=1e-9
            )


def test_point_forest_exclusion_is_opt_in():
    garage = Path("airports/RJNW/scenery/garage")
    cfg = json.loads((garage / "manifest.json").read_text())
    _, _, lines = overlay([(garage, cfg)])
    assert "PROPERTY sim/exclude_for 136.95435/37.29482/136.95588/37.29576" in lines
    assert not any("exclude_for" in s for s in overlay(inputs(PAIRS))[2])
    inside = "POLYGON_POINT 136.955 37.295 8"
    outside = "POLYGON_POINT 136.956 37.295 9"

    def poly(index, param, *rings):
        return [
            f"BEGIN_POLYGON {index} {param} 3",
            *[s for ring in rings for s in ("BEGIN_WINDING", *ring, "END_WINDING")],
            "END_POLYGON",
        ]

    header = [
        "PROPERTY sim/filter/aptid RJNW",
        "OBJECT_DEF lib/AreaFlood.obj",
        "POLYGON_DEF trees.for",
        "POLYGON_DEF apron.pol",
        "POLYGON_DEF stripe.lin",
        "POLYGON_DEF lib/Jetways/x.fac",
        "FILTER 0",
        *poly(3, 1, [inside]),
    ]
    unchanged = [
        *poly(0, 22, [inside]),
        *poly(0, 256, [inside]),
        *poly(1, 512, [inside]),
        *poly(2, 512, [inside]),
    ]
    trees = [*poly(0, 534, [inside], [inside, outside]), *poly(0, 512, [inside])]
    source = [*header, "OBJECT 0 136.955 37.295 0", *unchanged, *trees]
    for enabled, expected in [(True, poly(0, 534, [outside])), (False, trees)]:
        result = retain_airport_detail(
            [s for s in lines if enabled or "exclude_for" not in s], source, "RJNW"
        )
        assert result[-len(unchanged + expected) :] == unchanged + expected
        assert any(
            s.startswith("OBJECT ") and s.endswith(" 136.955 37.295 0") for s in result
        )
