# SPDX-License-Identifier: GPL-3.0-or-later
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID

import pytest
from PIL import Image

from airports.ROMY.scenery.tower.maps import (
    CELLS,
    SIZE,
    generate,
    light_console_surfaces,
    mask_msfs_emission,
)
from targets.msfs2024.scaffold import project_xml
from targets.xplane12.check_obj import BOUNDS, validate

SCENERY = Path("airports/ROMY/scenery")
CONFIG = json.loads((SCENERY / "tower/manifest.json").read_text())


def test_tower_manifest():
    guid = UUID(CONFIG["guid"])
    assert guid.version == 4
    assert guid == UUID("95C94AE4-48A2-4C56-B788-5DB063069B6C")
    assert (
        CONFIG["guid"]
        != json.loads((SCENERY / "smoke_test/manifest.json").read_text())["guid"]
    )
    assert CONFIG["min_size"] == [35, 18, 6, 0]
    assert CONFIG["msfs_night_emissive_scale"] == 12


def test_console_uv_preserves_instruments():
    def center(key):
        x, y, r, b = CELLS[key]
        return ((x + r) / (2 * SIZE), 1 - (y + b) / (2 * SIZE))

    keys = ("seat", "fascia", "frame", "screen", "lamp")
    loops = [SimpleNamespace(uv=center(k)) for k in keys]
    mesh = SimpleNamespace(
        uv_layers=SimpleNamespace(active=SimpleNamespace(data=loops))
    )
    light_console_surfaces(mesh)
    assert [loop.uv for loop in loops] == [center("console")] * 3 + [
        center("screen"),
        center("lamp"),
    ]


def test_atlas(tmp_path):
    prefix = CONFIG["prefix"]
    generate(tmp_path, prefix)
    cells = list(CELLS.items())
    for i, (_, (x, y, r, b)) in enumerate(cells):
        assert 0 <= x < r - 16 and r <= SIZE and 0 <= y < b - 16 and b <= SIZE
        for _, (u, v, s, t) in cells[:i]:
            assert x >= s or y >= t or r <= u or b <= v
    for role in ("BaseColor", "Normal", "AO", "Roughness", "Metallic", "Emissive"):
        with Image.open(tmp_path / f"{prefix}_{role}.png") as im:
            assert im.size == (2048, 2048)
            for name, (x, y, r, b) in cells:
                if role == "BaseColor":
                    alpha = im.crop((x, y, r, b)).getchannel("A").getextrema()
                    if name.startswith("glass"):
                        assert 0 < alpha[0] <= alpha[1] < 255
                    else:
                        assert alpha == (255, 255)
                if role == "Emissive" and name in {"screen", "lamp", "night", "red"}:
                    assert im.crop((x, y, r, b)).getbbox()
                if role == "Emissive" and name in {"wall", "window"}:
                    assert im.crop((x, y, r, b)).convert("RGB").getbbox() is None
    path = tmp_path / f"{prefix}_Emissive.png"
    mask_msfs_emission(path)
    with Image.open(path) as emission:
        assert emission.crop(CELLS["door"]).getbbox() is None
        for key in ("wall", "window", "roof", "frame"):
            assert emission.crop(CELLS[key]).getbbox() is None
        for key in ("cab_ceiling", "cab_floor", "console"):
            red, green, blue = emission.crop(CELLS[key]).getpixel((0, 0))
            assert red > green > blue > 40
        assert emission.getpixel((1550, 1970)) == (255, 51, 25)
        assert emission.getpixel((1750, 1800)) == (0, 0, 0)


@pytest.mark.parametrize("smoke", [True, False])
def test_obj_draw_order(tmp_path, smoke):
    for suffix in ("", "_NML", "_LIT"):
        (tmp_path / f"atlas{suffix}.png").touch()
    expected = (
        [(120, 12), (96, 12), (84, 12), (36, 0)]
        if smoke
        else [(45, 24), (36, 24), (27, 24), (8, 0)]
    )
    options = {} if smoke else dict(expected=expected, glass_region=(0.5, 0.625, 1, 1))
    glass = ".9 .9" if smoke else ".6 .7"
    header = [
        "I",
        "800",
        "OBJ",
        "TEXTURE atlas.png",
        "TEXTURE_NORMAL atlas_NML.png",
        "TEXTURE_LIT atlas_LIT.png",
        "NORMAL_METALNESS",
        "GLOBAL_specular 1",
        f"POINT_COUNTS 2 0 0 {sum(n * 3 for n, _ in expected)}",
        "VT 0 0 0 0 1 0 .1 .1",
        f"VT 1 0 0 0 1 0 {glass}",
    ]
    indices = []
    draws = []
    for i, (n, g) in enumerate(expected):
        draws.extend(
            [f"ATTR_LOD {BOUNDS[i]} {BOUNDS[i + 1]}", f"TRIS {len(indices)} {3 * n}"]
        )
        indices.extend(["IDX 0"] * (3 * (n - g)) + ["IDX 1"] * (3 * g))
    data = "\n".join(header + indices + draws)
    assert validate(data, tmp_path, "atlas", **options) == [n for n, _ in expected]
    with pytest.raises(ValueError, match="draw order"):
        validate(
            data.replace("IDX 0\nIDX 1", "IDX 1\nIDX 0", 1),
            tmp_path,
            "atlas",
            **options,
        )


def test_tower_placement(tmp_path):
    project_xml(tmp_path, CONFIG)
    scene = ET.parse(tmp_path / "PackageSources/scene/placement.xml")
    airport = scene.find("Airport")
    assert airport.get("ident") == "ROMY"
    assert [child.tag for child in airport] == ["DeleteAirport", "Tower"]
    assert airport.find("DeleteAirport").attrib == {"deleteAllControlTowers": "TRUE"}
    obj = airport.find("Tower/SceneryObject")
    assert scene.findall(".//SceneryObject") == [obj]
    flags = {
        a.get("name")
        for a in scene.findall("Polygon/Attribute")
        if a.get("type") == "UINT8" and a.get("value") == "1"
    }
    assert flags == {
        "ExcludeOSMBuildings",
        "ExcludeMSBuildings",
        "ExcludeDetectedBuildings",
        "ExcludeTIN",
    }
    vertices = scene.findall("Polygon/Vertex")
    assert len(vertices) == 4
    for vertex, (along, landside) in zip(
        vertices, [(-41, -26.5), (35, -26.5), (35, 47.5), (-41, 47.5)], strict=True
    ):
        north = (float(vertex.get("lat")) - float(obj.get("lat"))) * 110770
        east = (float(vertex.get("lon")) - float(obj.get("lon"))) * 101130
        assert 0.784 * north + 0.621 * east == pytest.approx(along, abs=0.1)
        assert 0.784 * east - 0.621 * north == pytest.approx(landside, abs=0.1)
    assert CONFIG["placement"]["approximate"] is True
    assert [obj.get(k) for k in ("lat", "lon", "heading")] == [
        "24.78036334",
        "125.29806991",
        "128.385443",
    ]
    assert obj.find("LibraryObject").get("name") == "{" + CONFIG["guid"] + "}"
    box = scene.find("ExclusionRectangle")
    assert (
        box.get("excludeLibraryObjects")
        == box.get("excludeGenericBuildingObjects")
        == "TRUE"
    )
    assert "excludeBuildings" not in box.attrib
    for axis, key in (("latitude", "lat"), ("longitude", "lon")):
        coords = [float(v.get(key)) for v in vertices]
        assert float(box.get(axis + "Minimum")) == min(coords)
        assert float(box.get(axis + "Maximum")) == max(coords)
        assert min(coords) < float(obj.get(key)) < max(coords)
