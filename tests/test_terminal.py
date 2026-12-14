# SPDX-License-Identifier: GPL-3.0-or-later
import json
from itertools import combinations, pairwise
from pathlib import Path
from uuid import UUID

import pytest
from PIL import Image, ImageChops

from airports.ROMY.scenery.terminal.maps import (
    BAKE_SIZE,
    CELLS,
    CHANNELS,
    PAD,
    SIGNS,
    SIZE,
    generate,
)
from airports.ROMY.scenery.tower import maps as tower
from targets.xplane12.check_obj import BOUNDS, validate
from tools.pack_textures import pack

ROOT = Path("airports/ROMY/scenery")


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def test_rollout():
    inventory = read("../references/inventory.json")
    plan = read("rollout.json")
    assert set(plan["layers"]) == {
        "custom_assets",
        "simulator_airport",
        "library_instancing",
    }
    assert set(plan["reference_only"]) == {"90"}
    assert not plan["reference_only"]["90"]["export"]
    all_ids = [k for layer in plan["layers"].values() for k in layer["collections"]]
    assert len(all_ids) == len(set(all_ids)) == plan["total_collections"] == 52
    assert set(all_ids) == set(inventory) | {"90"}
    assert plan["total_triangles"] == sum(o["triangles"] for o in inventory.values())
    for layer in plan["layers"].values():
        assert layer["count"] == len(layer["collections"])
        triangles = sum(
            (inventory | plan["reference_only"])[k]["triangles"]
            for k in layer["collections"]
        )
        assert triangles == layer["triangles"]
        assert round(100 * triangles / plan["total_triangles"], 3) == layer["percent"]


def test_terminal_manifest():
    config = read("terminal/manifest.json")
    guid = UUID(config["guid"])
    assert guid.version == 4
    assert guid == UUID("9981AB89-81F9-4401-B71F-54441EEA7250")
    assert guid not in {
        UUID(read(f"{name}/manifest.json")["guid"]) for name in ("smoke_test", "tower")
    }
    spec = read("terminal/spec.json")
    assert spec["design"]["placement"].items() <= config["placement"].items()
    assert config["placement"]["approximate"] is True
    inventory = read("../references/inventory.json")
    assert spec["baseline"]["triangles"] == sum(
        inventory[str(i)]["triangles"] for i in range(10, 15)
    )


def test_terminal_maps(tmp_path):
    for role in ("Roof", "Wall"):
        for key, (mode, value) in CHANNELS.items():
            Image.new(mode, (BAKE_SIZE, BAKE_SIZE), value).save(
                tmp_path / f"test_{role}_{key}.png"
            )
    generate(tmp_path, "test")
    for (x, y, r, b), (u, v, s, t) in combinations(CELLS.values(), 2):
        assert x >= s or y >= t or r <= u or b <= v
    assert BAKE_SIZE == 4096
    for role, side in {"Trim": 2048, "Glass": 512, "Lod3": 1024}.items():
        for channel in CHANNELS:
            with Image.open(tmp_path / f"test_{role}_{channel}.png") as image:
                assert image.size == (side, side)
                if role == "Trim" and channel == "Emissive":
                    for key, (x, y, r, b) in CELLS.items():
                        assert (
                            0 <= x < r - 2 * PAD < r <= SIZE
                            and 0 <= y < b - 2 * PAD < b <= SIZE
                        )
                        assert bool(image.crop((x, y, r, b)).getbbox()) == (
                            key in SIGNS
                            or key in {"lamp", "lobby", "entry", "night", "red"}
                        )
                if channel == "BaseColor":
                    assert image.getchannel("A").getextrema() == (
                        (42, 42) if role == "Glass" else (255, 255)
                    )
                if role == "Glass" and channel in {"Metallic", "Roughness"}:
                    assert image.getextrema() == (
                        (0, 0) if channel == "Metallic" else (26, 26)
                    )


def test_pack_independent_material_sizes(tmp_path):
    for prefix, side in (("roof", 64), ("glass", 8)):
        for key, (mode, value) in CHANNELS.items():
            Image.new(mode, (side, side), value).save(tmp_path / f"{prefix}_{key}.png")
        pack(tmp_path, tmp_path / "packed", prefix)
    for target, count in (("msfs2024", 4), ("xplane12", 3)):
        for prefix, side in (("roof", 64), ("glass", 8)):
            files = list((tmp_path / "packed" / target).glob(f"{prefix}*.png"))
            assert len(files) == count
            for path in files:
                with Image.open(path) as image:
                    assert image.size == (side, side)


def test_msfs_cab_emission(tmp_path):
    tower.generate(tmp_path, "cab")
    path = tmp_path / "cab_Emissive.png"
    with Image.open(path) as im:
        before = im.copy()
    tower.mask_msfs_emission(path)
    with Image.open(path) as im:
        for key, rect in tower.CELLS.items():
            cell = im.crop(rect)
            if key in {"lamp", "screen", "cab_floor", "cab_ceiling", "console"}:
                assert ImageChops.subtract(cell, before.crop(rect)).getbbox()
            elif key.startswith("glass") or key in {"door", "wall", "window"}:
                assert not cell.getbbox()
            elif key == "red":
                x, y, r, b = rect
                mask = ((x + r) // 2, y, r, (y + b) // 2)
                before.paste(0, mask)
                assert not ImageChops.difference(cell, before.crop(rect)).getbbox()
            else:
                assert not ImageChops.difference(cell, before.crop(rect)).getbbox()


def test_legacy_atlas_obj_order(tmp_path):
    for suffix in ("", "_NML", "_LIT"):
        (tmp_path / f"atlas{suffix}.png").touch()
    expected = [
        (row["triangles"], row["glass_triangles"])
        for row in read("terminal/qa.json")["lods"]
    ]
    region = (0.5, 0.78, 1, 1)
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


@pytest.mark.parametrize(
    ("role", "near", "far", "index"), [("Glass", 0, 500, 0), ("Lod3", 8000, 16000, 3)]
)
def test_part_obj_range(tmp_path, role, near, far, index):
    for suffix in ("", "_NML", "_LIT"):
        (tmp_path / f"part{suffix}.png").touch()
    data = f"""I
800
OBJ
TEXTURE part.png
TEXTURE_NORMAL part_NML.png
TEXTURE_LIT part_LIT.png
NORMAL_METALNESS
GLOBAL_specular 1
POINT_COUNTS 3 0 0 3
VT 0 0 0 0 1 0 0 0
VT 1 0 0 0 1 0 1 0
VT 0 0 1 0 1 0 0 1
IDX 0
IDX 1
IDX 2
ATTR_LOD {near} {far}
TRIS 0 3"""
    expected = [(0, 0)] * 4
    expected[index] = (1, int(role == "Glass"))
    if near:
        with pytest.raises(ValueError, match="initial LOD"):
            validate(data, tmp_path, "part", part=role, expected=expected)
        data = data.replace("ATTR_LOD", f"ATTR_LOD 0 {near}\nATTR_LOD")
        with pytest.raises(ValueError, match="initial LOD"):
            validate(
                data.replace(f"ATTR_LOD {near}", f"TRIS 0 3\nATTR_LOD {near}"),
                tmp_path,
                "part",
                part=role,
                expected=expected,
            )
    assert validate(data, tmp_path, "part", part=role, expected=expected)[index] == 1
    with pytest.raises(ValueError, match="LOD"):
        validate(
            data.replace(f" {far}\n", " 42\n"),
            tmp_path,
            "part",
            part=role,
            expected=expected,
        )
