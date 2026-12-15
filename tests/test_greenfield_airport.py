# SPDX-License-Identifier: GPL-3.0-or-later
"""Dry-run a new airport without changing the checkout or installing SDKs."""

import json
import math
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import UUID

import pytest
from PIL import Image

from targets.msfs2024.bundle import bundle as msfs_bundle
from targets.msfs2024.bundle import scene_xml
from targets.msfs2024.scaffold import project_xml
from targets.xplane12 import bundle as xp
from targets.xplane12.check_obj import BOUNDS, validate, validate_atlas
from targets.xplane12.scaffold import scaffold
from tools import inspect_asset, pipeline
from tools.bundle_inputs import inputs, placements, texture_sets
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
        lods = cfg.get("lod_materials", {})
        roles = lods[i] if isinstance(lods, list) else lods.get(str(i))
        if roles is None:
            roles = [r for r in sets if "Lod3" not in sets or (r == "Lod3") == (i == 3)]
        for role in roles:
            prefix = cfg["materials"][role] if "materials" in cfg else cfg["prefix"]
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


RJNW = Path("airports/RJNW")
POWER = RJNW / "scenery/power/manifest.json"


def test_rjnw_creator(tmp_path):
    cfg = read(POWER)
    definition = Path("PackageDefinitions") / (cfg["package"] + ".xml")
    for config, expected in [(cfg, "RJNW"), (dict(cfg, creator="Studio"), "Studio")]:
        project_xml(tmp_path, config)
        assert (
            ET.parse(tmp_path / definition).findtext("ItemSettings/Creator") == expected
        )

    official_fixture(tmp_path, cfg)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(dict(cfg, creator="Studio")))
    cli(
        "targets/msfs2024/scaffold.py",
        tmp_path,
        manifest,
        "--official",
        "--creator",
        "RJNW",
    )
    xml = ET.parse(tmp_path / "msfs2024" / definition)
    assert xml.findtext("ItemSettings/Creator") == "RJNW"
    root = tmp_path / "bundle"
    cli(
        "-m",
        "targets.msfs2024.bundle",
        root,
        "--asset",
        tmp_path,
        POWER,
        "--airport-config",
        RJNW / "airport.json",
        "--package",
        "rjnw-noto",
        "--title",
        "RJNW Noto Satoyama",
        "--creator",
        "RJNW",
    )
    xml = ET.parse(root / "PackageDefinitions/rjnw-noto.xml")
    assert xml.findtext("ItemSettings/Title") == "RJNW Noto Satoyama"
    assert xml.findtext("ItemSettings/Creator") == "RJNW"


@pytest.mark.parametrize(
    "sizes",
    [[35, 18, 6], [35, 18, 6, 1], [35, 6, 18, 0], [35, 18, True, 0], "3210", None],
)
def test_rjnw_invalid_lods(tmp_path, sizes):
    cfg = dict(read(POWER), min_size=sizes)
    with pytest.raises(ValueError, match="min_size"):
        project_xml(tmp_path, cfg)
    assert not (tmp_path / "Project.xml").exists()


def test_rjnw_cross_airport(tmp_path):
    pairs = [(tmp_path, POWER)]
    with pytest.raises(ValueError, match="ICAO"):
        xp.bundle(tmp_path / "out", pairs, "DSFTool", icao="ROMY")
    with pytest.raises(ValueError, match="ICAO"):
        inputs([*pairs, (tmp_path, Path("airports/ROMY/scenery/tower/manifest.json"))])
    cfg = read(POWER)
    cfg["placement"]["msfs2024_placement"] = {
        "msfs_control_tower_airport": {"ident": "ROMY"}
    }
    with pytest.raises(ValueError, match="ident"):
        project_xml(tmp_path, cfg)
    assert not (tmp_path / "out").exists()


def xplane_fixture(work, cfg):
    if settings := cfg.get("xplane12_movable_jetway"):
        src = work / settings.get("source_dir", "xp12")
        src.mkdir(parents=True)
        (src / settings["obj"]).write_text(
            "I\n800\nOBJ\nTEXTURE day.png\nTEXTURE_NORMAL 1 normal.png\nTEXTURE_LIT night.png\n"
        )
        for name in ("day.png", "normal.png", "night.png"):
            (src / name).write_text(name)
    else:
        src = work / "xplane12/Custom Scenery" / cfg["asset"] / "objects"
        src.mkdir(parents=True)
        for stem, prefix, _ in texture_sets(cfg):
            (src / f"{stem}.obj").touch()
            for suffix in ("", "_NML", "_LIT"):
                (src / f"{prefix}{suffix}.png").touch()
    return src


def global_airports_fixture(tmp_path, monkeypatch):
    apt = tmp_path / "apt.dat"
    apt.write_text(
        "A\n1200 test\n1 0 0 0 RJNW Noto\n100 runway\n1500 first\n1500 second\n99\n"
    )
    dsf = tmp_path / "+30+130/+37+136.dsf"
    dsf.parent.mkdir()
    dsf.write_text(
        "PROPERTY sim/filter/aptid RJNW\nOBJECT_DEF light.obj\n"
        "POLYGON_DEF lib/Jetways/Jetway_1_glass.fac\nFILTER 0\nOBJECT 0 136.95 37.29 0\n"
        + "BEGIN_POLYGON 0 1 2\nEND_POLYGON\n"
        * 2
    )

    def copy(args, *, check):
        args[3].write_bytes(args[2].read_bytes())

    monkeypatch.setattr(xp.subprocess, "run", copy)
    return apt, dsf


def simobject_fixture(work, cfg):
    asset = cfg["asset"]
    settings = cfg["msfs_movable_jetway"]
    src = work / settings["simobject_dir"]
    model = src / "model"
    model.mkdir(parents=True)
    (src / "sim.cfg").write_text(f"[fltsim.0]\ntitle={settings['container_title']}\n")
    (model / "model.cfg").write_text(f"[models]\nnormal={asset}.xml")
    (model / f"{asset}.xml").write_text("<ModelInfo><IKChain/></ModelInfo>")
    for lod in range(4):
        for ext in ("bin", "gltf"):
            (model / f"{asset}_LOD{lod}.{ext}").touch()
    texture = src / "texture"
    texture.mkdir()
    (texture / "color_ALBD.png").touch()
    (texture / "color_ALBD.png.xml").write_text("<BitmapConfiguration custom='1'/>")
    (texture / "bridge_Normal.png").touch()
    return src


@pytest.mark.parametrize("movable", [False, True])
def test_rjnw_two_jetways(tmp_path, monkeypatch, movable):
    cfg = read(RJNW / "scenery/jetway/manifest.json")
    cfg.pop("xplane12_movable_jetway", None)
    cfg["replace_airport_jetways"] = True
    if movable:
        cfg["xplane12_movable_jetway"] = {"obj": "bridge.obj"}
    src = xplane_fixture(tmp_path, cfg)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(cfg))
    apt, dsf = global_airports_fixture(tmp_path, monkeypatch)
    root = tmp_path / "out"
    xp.main(
        [
            str(root),
            "--asset",
            str(tmp_path),
            str(manifest),
            "--dsftool",
            "DSFTool",
            "--global-data",
            str(tmp_path),
            "--icao",
            "RJNW",
            "--package-name",
            "RJNW_Noto",
            "--expected-jetways",
            "2",
        ]
    )
    nav = root / "Custom Scenery/RJNW_Noto/Earth nav data"
    overlay = (nav / "+30+130/+37+136.dsf").read_text()
    assert "BEGIN_POLYGON" not in overlay
    rows = (nav / "apt.dat").read_text().splitlines()
    if movable:
        assert [r for r in rows if r.startswith("150")] == [
            "1500 first",
            "1501 objects/bridge.obj",
            "1500 second",
            "1501 objects/bridge.obj",
        ]
        assert "OBJECT_DEF objects/" not in overlay
        assert "OBJECT 0 136.95 37.29 0" in overlay
        for path in src.iterdir():
            assert (
                nav.parent / "objects" / path.name
            ).read_bytes() == path.read_bytes()
        with pytest.raises(ValueError, match="custom jetway"):
            xp.airport_override(nav / "apt.dat", "RJNW", 2, "bridge.obj")
    else:
        assert not any(r.startswith("150") for r in rows)
        assert overlay.count("OBJECT_DEF objects/") == len(list(texture_sets(cfg)))
    with pytest.raises(ValueError, match="jetway"):
        xp.airport_without_jetways(apt, "RJNW", 3)
    with pytest.raises(ValueError, match="jetway"):
        xp.retain_airport_detail([], dsf.read_text().splitlines(), "RJNW", 3)


def test_movable_simobject(tmp_path):
    cfg = read(RJNW / "scenery/jetway/manifest.json")
    cfg.pop("msfs_taxiway_network_path")
    asset = cfg["asset"]
    gates = [
        dict(gateName="GATE", parkingNumber=i, lat=37.29, lon=136.95, heading=h)
        for i, h in enumerate((110.7, 200), 1)
    ]
    cfg.update(
        replace_airport_jetways=True,
        msfs_movable_jetway=dict(
            container_title="Test Jetway", simobject_dir="simobject", gates=gates
        ),
    )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(cfg))
    src = simobject_fixture(tmp_path, cfg)
    root = tmp_path / "bundle"
    msfs_bundle(root, [(tmp_path, manifest)])
    definition = ET.parse(root / "PackageDefinitions/rjnw.xml")
    group = definition.find(f"AssetGroups/AssetGroup[@Name='{asset}']")
    assert group.findtext("Type") == "SimObject"
    assert group.find("Type").attrib == {"Version": "1"}
    assert group.findtext("Flags/FSXCompatibility") == "false"
    folder = f"SimObjects\\Landmarks\\{asset}\\"
    assert group.findtext("OutputDir") == folder
    assert group.findtext("AssetDir") == "PackageSources\\" + folder
    sources = root / "PackageSources"
    dest = sources / "SimObjects/Landmarks" / asset
    for path in src.rglob("*"):
        if path.is_file():
            assert (dest / path.relative_to(src)).read_bytes() == path.read_bytes()
    assert (
        ET.parse(dest / "texture/bridge_Normal.png.xml").findtext("BitmapSlot")
        == "MTL_BITMAP_NORMAL"
    )
    scene = ET.parse(sources / "scene/placement.xml")
    assert scene.find(".//LibraryObject") is None
    assert scene.find("Airport/DeleteAirport").get("deleteAllJetways") == "TRUE"
    jets = scene.findall("Airport/Jetway")
    assert [j.attrib for j in jets] == [
        {"gateName": "GATE", "parkingNumber": str(i)} for i in (1, 2)
    ]
    for jet, heading in zip(jets, ("290.7", "20"), strict=True):
        obj = jet.find("SceneryObject")
        assert obj.get("heading") == heading and obj.get("alt") == "0M"
        assert obj.find("SimObject").attrib == {
            "containerTitle": "Test Jetway",
            "scale": "1",
        }
    gates.append(gates[0])
    with pytest.raises(ValueError, match="Duplicate jetway gate"):
        scene_xml([(tmp_path, cfg)])


def test_rjnw_eight_facilities(tmp_path, monkeypatch):
    manifests = {p.parent.name: p for p in (RJNW / "scenery").glob("*/manifest.json")}
    assert set(manifests) == {
        "cargo",
        "garage",
        "hangar",
        "jetway",
        "power",
        "rescue",
        "terminal",
        "tower",
    }
    pairs = []
    exclusions = set()
    for name, manifest in sorted(manifests.items()):
        cfg = read(manifest)
        work = tmp_path / name
        pairs.append((work, manifest))
        xplane_fixture(work, cfg)
        if name == "jetway":
            jetway = cfg
            simobject_fixture(work, cfg)
        else:
            official_fixture(work, cfg)
        for box in cfg["placement"].get("xplane12_exclusions", []):
            bounds = f"{box['longitudeMinimum']}/{box['latitudeMinimum']}/{box['longitudeMaximum']}/{box['latitudeMaximum']}"
            for kind in ("exclude_obj", "exclude_fac"):
                if box.get(kind, True):
                    exclusions.add(f"PROPERTY sim/{kind} {bounds}")
            if box.get("exclude_for"):
                exclusions.add(f"PROPERTY sim/exclude_for {bounds}")

    global_airports_fixture(tmp_path, monkeypatch)
    xp.bundle(
        tmp_path / "xp", pairs, "DSFTool", tmp_path, icao="RJNW", expected_jetways=2
    )
    nav = tmp_path / "xp/Custom Scenery/RJNW/Earth nav data"
    lines = (nav / "+30+130/+37+136.dsf").read_text().splitlines()
    assert {
        line for line in lines if line.startswith("PROPERTY sim/exclude_")
    } == exclusions
    rows = (nav / "apt.dat").read_text().splitlines()
    indices = [i for i, row in enumerate(rows) if row.startswith("1500 ")]
    assert [rows[i] for i in indices] == ["1500 first", "1500 second"]
    assert all(rows[i + 1] == "1501 objects/RJNW_jetway_11-23.obj" for i in indices)

    root = tmp_path / "msfs"
    msfs_bundle(root, pairs, icao="RJNW")
    scene = ET.parse(root / "PackageSources/scene/placement.xml")
    assert len(scene.findall(".//LibraryObject")) == 7
    assert len(scene.findall("Airport/Tower/SceneryObject/LibraryObject")) == 1
    assert scene.find("Airport/DeleteAirport").attrib == {
        "deleteAllControlTowers": "TRUE",
        "deleteAllJetways": "TRUE",
        "deleteAllTaxiways": "TRUE",
    }
    polygons = scene.findall("Polygon")
    assert len(polygons) == 7
    for polygon in polygons:
        points = [
            (float(v.get("lon")), float(v.get("lat")))
            for v in polygon.findall("Vertex")
        ]
        assert (
            sum(
                x * y2 - x2 * y
                for (x, y), (x2, y2) in zip(
                    points, points[1:] + points[:1], strict=True
                )
            )
            > 0
        )

    jets = scene.findall("Airport/Jetway")
    assert sorted((j.get("gateName"), j.get("parkingNumber")) for j in jets) == [
        ("GATE_SMALL", "1"),
        ("GATE_SMALL", "2"),
    ]
    instances = jetway["placement"]["instances"]
    gates = jetway["msfs_movable_jetway"]["gates"]
    assert len(instances) == len(gates) == 2
    by_parking = {p["msfs_parking"]: p for p in instances}
    for gate in gates:
        pier = by_parking[gate["parkingNumber"]]
        assert gate["gateName"] == pier["msfs_parking_type"]
        north = math.radians(gate["lat"] - pier["lat"])
        east = math.radians(gate["lon"] - pier["lon"]) * math.cos(
            math.radians(pier["lat"])
        )
        assert math.hypot(north, east) * 6_371_000 < 0.1, pier["gate"]


def test_jetway_official_textures_and_ids(tmp_path):
    from airports.RJNW.scenery.jetway.export_msfs_movable import (
        CONFIG,
        NAME,
        finalize_official,
    )

    official_fixture(tmp_path, CONFIG)
    src = tmp_path / "official" / NAME
    model = src / "model"
    model.mkdir()
    texture = src / "texture"
    texture.mkdir()
    path = model / f"{NAME}_LOD0.gltf"
    doc = read(src / path.name)
    doc["nodes"] = [{"name": "Pivot"}, {"name": "Rotation_Base"}]
    for image in doc["images"]:
        png = src / image["uri"]
        for file in (png, png.with_suffix(".png.xml")):
            file.rename(texture / file.name)
        image["uri"] = "../texture/" + png.name
    path.write_text(json.dumps(doc))
    packed = tmp_path / "packed/msfs2024"
    finalize_official(path, packed)
    result = read(path)
    assert "ASOBO_unique_id" in result["extensionsUsed"]
    assert result["nodes"][0]["extensions"]["ASOBO_unique_id"]["id"] == "Pivot"
    normal = next(texture.glob("*_NORM.png"))
    normal.write_bytes(b"changed")
    with pytest.raises(ValueError, match="packed texture"):
        finalize_official(path, packed)
    normal.write_bytes((packed / normal.name).read_bytes())
    normal.with_suffix(".png.xml").unlink()
    with pytest.raises(FileNotFoundError):
        finalize_official(path, packed)
    doc["asset"]["extensions"].clear()
    path.write_text(json.dumps(doc))
    with pytest.raises(ValueError, match="DirectX"):
        finalize_official(path, packed)
