# SPDX-License-Identifier: GPL-3.0-or-later
import json
import xml.etree.ElementTree as ET
from itertools import combinations, pairwise
from pathlib import Path
from uuid import UUID

import pytest
from PIL import Image

from airports.ROMY.scenery.annex import maps as annex
from airports.ROMY.scenery.jetway import maps as jetway
from airports.ROMY.scenery.jetway import workflow
from targets.xplane12.check_obj import BOUNDS, validate

ROOT = Path("airports/ROMY/scenery")
ASSETS = {"jetway": jetway, "annex": annex}


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def test_fixed_guids_and_placements():
    guids = [
        UUID(read(f"{a}/manifest.json")["guid"])
        for a in (*ASSETS, "terminal", "tower", "smoke_test")
    ]
    assert len(set(guids)) == 5
    assert all(g.version == 4 for g in guids[:2])
    assert guids[:2] == [
        UUID("31012C4B-1756-426A-BE7E-026401287FB4"),
        UUID("F7F3DE52-797A-4EC5-BBFC-8DFC0A311391"),
    ]
    config = read("jetway/manifest.json")
    gates = read("jetway/spec.json")["design"]["gates"]
    terminal = read("terminal/spec.json")["design"]
    assert [g["gate"] for g in gates] == [3, 5, 6]
    assert (
        sorted(g["portal_world_m"][0] - terminal["center_world_m"][0] for g in gates)
        == terminal["portal_x_m"]
    )
    assert [
        {k: v for k, v in row.items() if k != "xplane12_placement"}
        for row in config["instances"]
    ] == [dict(gate=g["gate"], **g["placement"]) for g in gates]
    assert gates[1]["placement"].items() <= config["placement"].items()
    for g in gates:
        assert g["portal_world_m"][1] - terminal["center_world_m"][1] == 27
        assert g["placement"]["heading"] == pytest.approx(
            308.385443 + g["fixed_angle_deg"], abs=1e-6
        )
    office = read("annex/spec.json")["design"]
    assert office["delta_xy_m"] == [2, -13.5]
    assert (
        office["placement"].items() <= read("annex/manifest.json")["placement"].items()
    )


@pytest.mark.parametrize("name", ASSETS)
def test_qa(name):
    qa = read(f"{name}/qa.json")
    spec = read(f"{name}/spec.json")
    baseline = sum(o["triangles"] for o in spec["included"])
    assert (
        baseline == qa["baseline_triangles"] == (85684 if name == "jetway" else 47652)
    )
    copies = 3 if name == "jetway" else 1
    for i, (row, limit) in enumerate(
        zip(qa["lods"], [15000, 5000, 1500, 200], strict=True)
    ):
        assert row["passed"] and row["edit_passed"]
        assert row["errors"] == row["warnings"] == row["boundary_edges"] == 0
        assert row["materials"] == (2 if i < 3 else 1)
        assert (row["glass_triangles"] > 0) == (i < 3)
        assert 0 < row["triangles"] <= limit
        assert row["reduction_percent"] == round(
            100 * (1 - copies * row["triangles"] / baseline), 3
        )
    assert qa["lods"][0]["reduction_percent"] >= 90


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
def test_prepare_conversion(name, tmp_path, monkeypatch):
    # Substitute only Blender. Run both real scaffold CLIs and the texture packer.
    config = read(f"{name}/manifest.json")
    invoke = workflow.invoke

    def dispatch(*args):
        if args[0] != "blender":
            return invoke(*args)
        if "--output" in args:
            args[-1].write_text('{"passed":true,"warnings":[]}')
            return
        gltf = tmp_path / "gltf"
        gltf.mkdir()
        for i in range(4):
            stem = f"{config['asset']}_LOD{i}"
            (gltf / f"{stem}.bin").write_bytes(b"x")
            doc = dict(
                buffers=[dict(uri=stem + ".bin", byteLength=1)],
                materials=[
                    dict(
                        pbrMetallicRoughness=dict(
                            baseColorTexture=dict(index=0),
                            metallicRoughnessTexture=dict(index=1),
                        ),
                        normalTexture=dict(index=2),
                        emissiveTexture=dict(index=3),
                    )
                ],
                images=[{} for _ in range(4)],
                textures=[dict(source=j) for j in range(4)],
                meshes=[dict(primitives=[dict(attributes=dict(POSITION=0))])],
                accessors=[dict(count=3)],
            )
            (gltf / f"{stem}.gltf").write_text(json.dumps(doc))

    def tiny(folder, prefix):
        folder.mkdir()
        for role in ("BaseColor", "Normal", "Roughness", "Metallic", "AO", "Emissive"):
            Image.new("RGBA", (16, 16), "white").save(folder / f"{prefix}_{role}.png")

    monkeypatch.setattr(workflow, "invoke", dispatch)
    workflow.produce((ROOT / name).resolve(), tiny, "blender", tmp_path, False)
    xp = json.loads((tmp_path / "xplane12/placement.json").read_text(encoding="utf-8"))
    ms = ET.parse(tmp_path / "msfs2024/PackageSources/scene/placement.xml")
    assert UUID(ms.find(".//LibraryObject").get("name")) == UUID(config["guid"])
    assert float(ms.find(".//SceneryObject").get("heading")) == pytest.approx(
        (xp["heading"] + 180) % 360
    )
    for key in ("lat", "lon"):
        assert (
            float(ms.find(".//SceneryObject").get(key))
            == xp[key]
            == config["placement"][key]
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
