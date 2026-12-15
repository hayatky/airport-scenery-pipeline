# SPDX-License-Identifier: GPL-3.0-or-later
"""Dry-run a new airport without changing the checkout or installing SDKs."""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import UUID

import pytest
from PIL import Image

from targets.msfs2024.bundle import scene_xml
from targets.msfs2024.scaffold import project_xml
from targets.xplane12 import bundle as xp
from targets.xplane12.check_obj import BOUNDS, validate, validate_atlas
from targets.xplane12.scaffold import scaffold
from tools import inspect_asset, pipeline
from tools.bundle_inputs import placements
from tools.doctor import blender_path
from tools.pack_textures import pack


def cli(*args):
    return subprocess.check_output([sys.executable, *args], text=True)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def airport(tmp_path):
    init = ("tools/init_airport.py", "RORS", "--root", tmp_path)
    cli(*init, "--name", "Test", "--lat", "24.82", "--lon", "124.73", "--heading", "20")
    folder = tmp_path / "airports/RORS"
    paths = {}
    for name, options in (
        ("warehouse", ["--no-glass"]),
        ("terminal", ["--profile", "hero_terminal"]),
        ("jetway", []),
    ):
        cli(*init, "--add-asset", name, *options)
        paths[name] = folder / "scenery" / name / "manifest.json"
    terminal = read(paths["terminal"])
    terminal.pop("prefix")
    terminal.update(
        materials={"Wall": "T_Wall", "Glass": "T_Glass", "Lod3": "T_Far"},
        lod_materials={"2": ["Wall"]},
    )
    paths["terminal"].write_text(json.dumps(terminal))
    bridge = read(paths["jetway"])
    bridge["placement"]["xplane12_placement"] = {"heading": 42, "ground_offset_m": 0.25}
    bridge.update(
        instances=[
            {"lat": 24.81},
            {"lat": 24.83, "xplane12_placement": {"heading": 90}},
        ],
        replace_airport_jetways=True,
    )
    paths["jetway"].write_text(json.dumps(bridge))
    return paths


def test_airport(tmp_path, airport):
    flags = ("--root", tmp_path, "--airport", "RORS")
    cli("tools/pipeline.py", "check", *flags)
    plan = json.loads(cli("tools/pipeline.py", "plan", *flags))
    assert plan["airport"] == "RORS"
    assert {f["name"] for f in plan["facilities"]} == airport.keys()
    assert {t["id"] for t in plan["targets"]} == {"msfs2024", "xplane12"}
    for target in plan["targets"]:
        assert target["toolchain_status"] == "verified"
        assert target["toolchain_verified"] is True
        assert target["status"] == "planned"
        assert target["verified_in_sim"] is False
        assert {"verified_release", "scope"}.isdisjoint(target)
    guids = {UUID(f["guid"]) for f in plan["facilities"]}
    assert len(guids) == 3 and all(g.version == 4 for g in guids)
    path = airport["warehouse"]
    original = path.read_bytes()
    with pytest.raises(subprocess.CalledProcessError):
        cli(
            "tools/init_airport.py",
            "RORS",
            "--root",
            tmp_path,
            "--add-asset",
            "warehouse",
        )
    assert path.read_bytes() == original
    folder = tmp_path / "airports/RORS"
    for key, value in [
        ("asset", "rors_terminal"),
        ("guid", read(airport["terminal"])["guid"].lower()),
        ("guid", "invalid"),
        ("placement", None),
    ]:
        path.write_text(json.dumps(json.loads(original) | {key: value}))
        with pytest.raises(ValueError, match=key):
            pipeline.check_inputs(folder, read(folder / "airport.json"))
    cfg = dict(
        assets={"model/RORS.blend": "0" * 64}, default_assets=["model/RORS.blend"]
    )
    with pytest.raises(ValueError, match=r"RORS\.blend"):
        pipeline.assets(folder, cfg, "verify", False)


def test_instances(tmp_path, airport):
    cfg = read(airport["jetway"])
    p = list(placements(cfg, "xplane12"))
    assert [(item["heading"], item["ground_offset_m"]) for item in p] == [
        (42, 0.25),
        (90, 0.25),
    ]
    cfg["placement"]["instances"] = cfg["instances"]
    with pytest.raises(ValueError, match="only once"):
        list(placements(cfg, "xplane12"))
    del cfg["instances"]
    assert [item["heading"] for item in placements(cfg, "xplane12")] == [42, 90]
    project_xml(tmp_path, cfg)
    scene = ET.parse(tmp_path / "PackageSources/scene/placement.xml")
    assert len(scene.findall("SceneryObject")) == 2
    with pytest.raises(ValueError, match="msfs_airport"):
        scene_xml([(tmp_path, cfg)])
    cfg["msfs_airport"] = dict(
        ident="RORS", name="Test", lat=24.82, lon=124.73, alt="0M"
    )
    scene = scene_xml([(tmp_path, cfg)])
    assert scene.find("Airport/DeleteAirport").attrib == {"deleteAllJetways": "TRUE"}
    assert scene.find("Airport/Tower") is None


def official_fixture(work, cfg):
    asset = cfg["asset"]
    src = work / "official" / asset
    src.mkdir(parents=True)
    packed = work / "packed/msfs2024"
    packed.mkdir(parents=True)
    sets = cfg.get("materials") or {"Opaque": cfg["prefix"]}
    for i in range(4):
        stem = f"{asset}_LOD{i}"
        (src / f"{stem}.bin").write_bytes(b"x")
        doc = dict(
            asset={
                "extensions": {
                    "ASOBO_normal_map_convention": {
                        "tangent_space_convention": "DirectX"
                    }
                }
            },
            buffers=[dict(uri=stem + ".bin", byteLength=1)],
            textures=[],
            images=[],
            materials=[],
            meshes=[],
        )
        roles = (
            [["Wall", "Glass"], ["Wall", "Glass"], ["Wall"], ["Lod3"]][i]
            if "materials" in cfg
            else ["Opaque"]
        )
        for role in roles:
            prefix = sets[role]
            (packed.parent / f"{prefix}.json").write_text('{"msfs_normal_y":"-Y"}')
            slots = {}
            for suffix in ("ALBD", "COMP", "NORM", "EMIS"):
                name = f"{prefix}_{suffix}.png"
                for folder in (packed, src):
                    (folder / name).write_text(name)
                (src / f"{name}.xml").write_text("<BitmapConfiguration/>")
                index = len(doc["images"])
                doc["textures"].append(dict(source=index))
                doc["images"].append(dict(uri=name))
                slots[suffix] = dict(index=index)
            doc["materials"].append(
                dict(
                    name=f"M_{asset}_{role}",
                    alphaMode="BLEND" if role == "Glass" else "OPAQUE",
                    extensions={"ASOBO_material_glass_v2": {}}
                    if role == "Glass"
                    else {},
                    pbrMetallicRoughness=dict(
                        baseColorTexture=slots["ALBD"],
                        metallicRoughnessTexture=slots["COMP"],
                    ),
                    occlusionTexture=slots["COMP"],
                    normalTexture=slots["NORM"],
                    emissiveTexture=slots["EMIS"],
                )
            )
        (src / f"{stem}.gltf").write_text(json.dumps(doc))


def test_msfs(tmp_path, airport):
    root = tmp_path / "out"
    args = []
    for name in ("warehouse", "terminal"):
        work = tmp_path / name
        official_fixture(work, read(airport[name]))
        args.extend(["--asset", work, airport[name]])
    cli(
        "-m",
        "targets.msfs2024.bundle",
        root,
        *args,
        "--package",
        "rors-test",
        "--title",
        "Test",
        "--creator",
        "Studio",
        "--version",
        "1.2.3",
    )
    definition = ET.parse(root / "PackageDefinitions/rors-test.xml")
    assert definition.getroot().get("Version") == "1.2.3"
    assert definition.findtext("ItemSettings/Title") == "Test"
    assert definition.findtext("ItemSettings/Creator") == "Studio"
    assert set(read(root / "staging.json")) == {"RORS_Warehouse", "RORS_Terminal"}


def test_xplane(tmp_path, airport, monkeypatch):
    assert xp.dsf_tile(-0.1, -120.2) == Path("-10-130/-01-121.dsf")
    cfg = read(airport["jetway"])
    data = tmp_path / "global"
    dsf = data / "+20+120/+24+124.dsf"
    dsf.parent.mkdir(parents=True)
    (data / "apt.dat").write_text(
        "A\n1200 test\n1 0 0 0 RORS Test\n100 runway\n1500 bridge\n99\n"
    )
    dsf.write_text(
        "PROPERTY sim/filter/aptid RORS\nOBJECT_DEF light.obj\nPOLYGON_DEF lib/Jetways/test.fac\nFILTER 0\nOBJECT 0 124.7 24.8 0\nBEGIN_POLYGON 0 1 2\nEND_POLYGON\n"
    )
    src = tmp_path / "xplane12/Custom Scenery" / cfg["asset"] / "objects"
    src.mkdir(parents=True)
    (src / "RORS_Jetway.obj").touch()
    for suffix in ("", "_NML", "_LIT"):
        (src / f"{cfg['prefix']}{suffix}.png").touch()

    def copy(args, *, check):
        args[3].write_bytes(args[2].read_bytes())

    monkeypatch.setattr(xp.subprocess, "run", copy)
    xp.bundle(
        tmp_path / "out",
        [(tmp_path, airport["jetway"])],
        "DSFTool",
        data,
        icao="RORS",
        package_name="RORS_Test",
    )
    nav = tmp_path / "out/Custom Scenery/RORS_Test/Earth nav data"
    assert "1500" not in (nav / "apt.dat").read_text()
    assert (nav / "+20+120/+24+124.dsf").is_file()
    with pytest.raises(ValueError, match="jetway"):
        xp.airport_without_jetways(data / "apt.dat", "RORS", 2)


def test_maps_and_opaque_obj(tmp_path):
    Image.new("RGB", (8, 4), "white").save(tmp_path / "T_BaseColor.png")
    cli("tools/pack_textures.py", tmp_path, tmp_path, "T", "--fill-missing")
    for name, pixel in (
        ("COMP", (255, 178, 0)),
        ("NORM", (128, 127, 255)),
        ("EMIS", (0, 0, 0)),
    ):
        with Image.open(tmp_path / f"msfs2024/T_{name}.png") as image:
            assert image.size == (8, 4) and image.getpixel((0, 0)) == pixel
    rows = [
        "I",
        "800",
        "OBJ",
        "TEXTURE T.png",
        "TEXTURE_NORMAL T_NML.png",
        "TEXTURE_LIT T_LIT.png",
        "NORMAL_METALNESS",
        "GLOBAL_specular 1.0",
        "POINT_COUNTS 3 0 0 12",
    ]
    rows.extend(f"VT {x} 0 {y} 0 1 0 0.9 0.9" for x, y in [(0, 0), (1, 0), (0, 1)])
    rows.extend(f"IDX {i % 3}" for i in range(12))
    for i in range(4):
        rows.extend([f"ATTR_LOD {BOUNDS[i]} {BOUNDS[i + 1]}", f"TRIS {3 * i} 3"])
    assert (
        validate(
            "\n".join(rows),
            tmp_path / "xplane12",
            "T",
            expected=[(1, 0)] * 4,
            has_glass=False,
        )
        == [1] * 4
    )

    assert (
        validate_atlas("\n".join(rows), tmp_path / "xplane12", "T", [(1, 0)] * 4, [])
        == [1] * 4
    )
    with pytest.raises(ValueError, match="Glass UVs"):
        validate_atlas(
            "\n".join(rows), tmp_path / "xplane12", "T", [(1, 0)] * 4, [], True
        )


def test_strict_warnings(monkeypatch):
    metrics = dict(
        object_count=1,
        evaluated_triangles=2,
        evaluated_vertices=4,
        materials=["Wall"],
        valid_image_count=1,
    )
    monkeypatch.setattr(
        inspect_asset, "collect_blender_metrics", lambda **kwargs: metrics
    )
    monkeypatch.setattr(
        inspect_asset.asset_rules,
        "evaluate_asset_metrics",
        lambda *args, **kwargs: dict(
            passed=True,
            errors=[],
            warnings=[dict(rule="foundation_floating", message="above ground")],
        ),
    )
    assert inspect_asset.inspect([], [], "building", False)["passed"]
    assert not inspect_asset.inspect([], [], "building", True)["passed"]


def test_doctor():
    report = json.loads(cli("tools/doctor.py", "--json"))
    assert report["python"] and isinstance(report["gh_authenticated"], bool)
    assert str(Path.home()) not in json.dumps(report)


@pytest.mark.skipif(not blender_path(), reason="Blender unavailable")
def test_blender_smoke_and_anchors(tmp_path, airport):
    blender = [blender_path(), "-b", "--factory-startup", "--python-exit-code", "1"]
    cfg = read(airport["warehouse"])
    src = tmp_path / "source"
    src.mkdir()
    for role in ("BaseColor", "Normal", "Roughness", "Metallic", "Emissive"):
        Image.new("RGB", (8, 8), "white").save(src / f"{cfg['prefix']}_{role}.png")
    subprocess.run(
        [
            *blender,
            "--python",
            "tools/build_smoke_asset.py",
            "--",
            tmp_path,
            "--manifest",
            airport["warehouse"],
        ],
        check=True,
    )
    blend = tmp_path / "RORS_Warehouse.blend"
    report = tmp_path / "qa.json"
    subprocess.run(
        [
            *blender,
            blend,
            "--python",
            "tools/inspect_asset.py",
            "--",
            "--all-lods",
            "--profile-family",
            "building",
            "--strict-warnings",
            "--output",
            report,
        ],
        check=True,
    )
    qa = read(report)
    assert qa["passed"] and len(qa["lods"]) == 4
    for i, result in enumerate(qa["lods"].values()):
        assert result["profile"]["name"] == (
            "building" if not i else f"building_lod{i}"
        )
        metrics = result["metrics"]
        assert metrics["materials"] == ["M_RORS_Warehouse_Opaque"]
        assert not any(
            metrics[k]
            for k in (
                "nested_collection_objects",
                "unapplied_modifier_objects",
                "absolute_image_paths",
                "ngon_faces",
            )
        )
        assert metrics["unused_font_count"] >= 0

    pack(src, tmp_path / "packed", cfg["prefix"], fill_missing=True)
    cli("targets/msfs2024/scaffold.py", tmp_path, airport["warehouse"])
    assert all(read(tmp_path / "msfs2024/staging.json")["vertices"])

    # Replace the smoke meshes in memory with two perpendicular wings per LOD.
    cfg.pop("prefix")
    cfg["materials"] = {"Wall": "T_Wall", "Lod3": "T_Far"}
    for prefix in cfg["materials"].values():
        Image.new("RGB", (4, 4), "white").save(src / f"{prefix}_BaseColor.png")
        pack(src, tmp_path / "packed", prefix, fill_missing=True)
    scaffold(tmp_path, cfg)
    build = """
import bpy
from tools.build_smoke_asset import box
wall=bpy.data.materials.new("M_RORS_Warehouse_Wall")
far=bpy.data.materials.new("M_RORS_Warehouse_Lod3")
for i in range(4):
    col=bpy.data.collections[f"{i+1}0_LOD{i}"]
    for obj in list(col.objects):
        col.objects.unlink(obj)
    mat=far if i==3 else wall
    box(col,"East",(3,0,1),(8,2,3),mat)
    box(col,"North",(0,4,1),(2,6,3),mat)
"""
    subprocess.run(
        [
            *blender,
            blend,
            "--python-expr",
            f"import sys; sys.path.insert(0,{str(Path.cwd())!r})\n" + build,
            "--python",
            "targets/xplane12/export_obj.py",
        ],
        check=True,
    )
    objects = tmp_path / "xplane12/Custom Scenery/RORS_Warehouse/objects"
    rows = (objects / "RORS_Warehouse_Lod3.obj").read_text().splitlines()
    assert [line for line in rows if line.startswith("TRIS ")] == [
        "TRIS 0 6",
        "TRIS 6 6",
        "TRIS 12 6",
        "TRIS 18 72",
    ]
    vertices = [
        list(map(float, row.split()[1:])) for row in rows if row.startswith("VT ")
    ]
    assert all(v[1] == -0.5 and v[3:6] == [0, -1, 0] for v in vertices[:4])
