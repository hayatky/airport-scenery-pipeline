# SPDX-License-Identifier: GPL-3.0-or-later
import json
from itertools import combinations, pairwise
from pathlib import Path
from uuid import UUID

import pytest
from PIL import Image

from airports.ROMY.scenery.cargo import maps as cargo
from airports.ROMY.scenery.maintenance import maps as maintenance
from airports.ROMY.scenery.rescue import maps as rescue
from targets.xplane12.check_obj import BOUNDS, validate

ROOT = Path("airports/ROMY/scenery")
ASSETS = {"cargo": cargo, "rescue": rescue, "maintenance": maintenance}


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def test_guids():
    ids = {
        name: UUID(read(f"{name}/manifest.json")["guid"])
        for name in (*ASSETS, "tower", "terminal", "jetway", "annex", "smoke_test")
    }
    assert len(set(ids.values())) == 8
    assert all(ids[name].version == 4 for name in ids if name != "smoke_test")
    assert [str(ids[name]).upper() for name in ASSETS] == [
        "3C39AB1C-C763-412F-8B7B-BBB0FCE1B75E",
        "E1EE5543-EF5B-4993-9091-B64E1D1C94D5",
        "A5C78E0B-25AB-416F-A340-A9FCD0749BB0",
    ]


@pytest.mark.parametrize(
    ("name", "baseline", "delta", "lat", "lon"),
    [
        ("cargo", 161588, [-286, -7.5], 24.77829744, 125.29637195),
        ("rescue", 53068, [-341, 100.5], 24.77851366, 125.29519713),
        ("maintenance", 48084, [50, -6.5], 24.78068072, 125.29842730),
    ],
)
def test_placement_and_qa(name, baseline, delta, lat, lon):
    spec = read(f"{name}/spec.json")
    design = spec["design"]
    assert design["delta_xy_m"] == delta
    assert design["placement"] == dict(
        approximate=True, lat=lat, lon=lon, heading=308.385443
    )
    assert (
        design["placement"].items()
        <= read(f"{name}/manifest.json")["placement"].items()
    )
    qa = read(f"{name}/qa.json")
    assert (
        baseline
        == spec["baseline"]["triangles"]
        == qa["baseline_triangles"]
        == sum(o["triangles"] for o in spec["included"])
    )
    assert qa["lods"][0]["reduction_percent"] >= (97 if name == "cargo" else 91)
    for i, (row, limit) in enumerate(
        zip(qa["lods"], [15000, 5000, 1500, 200], strict=True)
    ):
        assert row["lod"] == i and row["passed"] and row["edit_passed"]
        assert (
            row["errors"]
            == row["warnings"]
            == row["degenerate_uv_meshes"]
            == row["boundary_edges"]
            == 0
        )
        assert row["materials"] == (2 if i < 3 else 1)
        assert (row["glass_triangles"] > 0) == (i < 3)
        assert 0 < row["triangles"] <= limit
        assert 0 < row["vertices"] <= row["gltf_vertices"] <= 3 * row["triangles"]
        assert row["reduction_percent"] == round(
            100 * (1 - row["triangles"] / baseline), 3
        )
    for key, change in [("jamb_width_m", 0.04), ("vent_min_x_m", 0.4)]:
        before, after = qa["edit"][key]
        assert after - before == pytest.approx(change, abs=1e-5)
    assert qa["edit"]["band_rgb"] == [87, 115, 139]


@pytest.mark.parametrize("name", ASSETS)
def test_maps(name, tmp_path):
    maps = ASSETS[name]
    maps.generate(tmp_path, "test")
    for (x, y, r, b), (u, v, s, t) in combinations(maps.CELLS.values(), 2):
        assert x >= s or y >= t or r <= u or b <= v
    for role in ("BaseColor", "Normal", "Roughness", "Metallic", "AO", "Emissive"):
        with Image.open(tmp_path / f"test_{role}.png") as im:
            assert im.size == (2048, 2048)
            for key, (x, y, r, b) in maps.CELLS.items():
                assert 0 <= x < r - 2 * maps.PAD < r <= maps.SIZE
                assert 0 <= y < b - 2 * maps.PAD < b <= maps.SIZE
                cell = im.crop((x, y, r, b))
                if role == "BaseColor":
                    lo, hi = cell.getchannel("A").getextrema()
                    if key == "glass":
                        assert 0 < lo <= hi < 255
                    else:
                        assert lo == hi == 255
                if role == "Emissive":
                    assert bool(cell.getbbox()) == (
                        key in {"lamp", "red", "sign", "night", "office"}
                    )


@pytest.mark.parametrize("name", ASSETS)
def test_obj_order(name, tmp_path):
    CELLS, SIZE = ASSETS[name].CELLS, ASSETS[name].SIZE
    for suffix in ("", "_NML", "_LIT"):
        (tmp_path / f"atlas{suffix}.png").touch()
    expected = [
        (row["triangles"], row["glass_triangles"])
        for row in read(f"{name}/qa.json")["lods"]
    ]
    x, y, r, b = CELLS["glass"]
    region = (x / SIZE, 1 - b / SIZE, r / SIZE, 1 - y / SIZE)
    rows = [
        "I",
        "800",
        "OBJ",
        "TEXTURE atlas.png",
        "TEXTURE_NORMAL atlas_NML.png",
        "TEXTURE_LIT atlas_LIT.png",
        "NORMAL_METALNESS",
        "GLOBAL_specular 1",
        f"POINT_COUNTS 2 0 0 {3 * sum(n for n, _ in expected)}",
        "VT 0 0 0 0 1 0 .15 .9",
        "VT 1 0 0 0 1 0 .75 .9",
    ]
    indices = []
    draws = []
    for (near, far), (n, g) in zip(pairwise(BOUNDS), expected, strict=True):
        draws.extend([f"ATTR_LOD {near} {far}", f"TRIS {len(indices)} {3 * n}"])
        indices.extend(["IDX 0"] * (3 * (n - g)) + ["IDX 1"] * (3 * g))

    def check():
        return validate(
            "\n".join(rows + indices + draws),
            tmp_path,
            "atlas",
            expected=expected,
            glass_region=region,
        )

    assert check() == [n for n, _ in expected]
    end = 3 * expected[0][0]
    indices[:end] = reversed(indices[:end])
    with pytest.raises(ValueError, match="draw order"):
        check()
