# SPDX-License-Identifier: GPL-3.0-or-later
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import UUID

import pytest

from targets.msfs2024.scaffold import project_xml
from targets.xplane12.build_overlay import build
from targets.xplane12.scaffold import scaffold

SCENERY = Path("airports/ROMY/scenery")
CONFIG = json.loads((SCENERY / "smoke_test/manifest.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "flag",
    [
        "excludeAirports",
        "excludeAllObjects",
        "excludeTaxiwaySignObjects",
        "excludePolygons",
    ],
)
def test_reject_broad_exclusions(tmp_path, flag):
    placement = dict(CONFIG["placement"], msfs_exclusions=[{flag: True}])
    with pytest.raises(ValueError, match="Unsupported scenery exclusion"):
        project_xml(tmp_path, dict(CONFIG, placement=placement))


def test_reject_airport_overrides(tmp_path):
    placement = dict(
        CONFIG["placement"], msfs_control_tower_airport={"applyFlatten": True}
    )
    with pytest.raises(ValueError, match="Unsupported airport override"):
        project_xml(tmp_path, dict(CONFIG, placement=placement))


def test_project_and_persistent_guid(tmp_path):
    project_xml(tmp_path, CONFIG)
    first = {p: p.read_bytes() for p in tmp_path.rglob("*.xml")}
    assert len(first) == 4
    project_xml(tmp_path, CONFIG)
    assert all(p.read_bytes() == data for p, data in first.items())
    project = ET.parse(tmp_path / "Project.xml").getroot()
    assert project.get("FolderName") == "Packages"
    assert project.get("MetadataFolderName") == "PackagesMetadata"
    package = project.findtext("Packages/Package")
    definition = ET.parse(tmp_path / package.replace("\\", "/"))
    assert definition.findtext("PackageOrderHint") == "CUSTOM_LOCAL_SCENERY"
    types = definition.findall("AssetGroups/AssetGroup/Type")
    assert [(t.text, t.get("Version")) for t in types] == [
        ("ModelLib", "1"),
        ("BGL", "0"),
    ]
    sources = tmp_path / "PackageSources"
    model = ET.parse(sources / "modelLib/ROMY_Smoke/ROMY_Smoke.xml").getroot()
    scene = ET.parse(sources / "scene/placement.xml")
    assert scene.find("Airport") is None
    assert scene.find("Polygon") is None
    assert "msfs_night_emissive_scale" not in CONFIG
    guid = UUID(model.attrib["guid"])
    assert (
        guid
        == UUID(CONFIG["guid"])
        == UUID(scene.find("SceneryObject/LibraryObject").attrib["name"])
    )
    assert guid == UUID("76F57AF0-91F5-4EED-AE95-B262115A34B2")
    assert scene.find("ExclusionRectangle").attrib["excludeLibraryObjects"] == "TRUE"
    assert scene.find("SceneryObject").get("heading") == "128.305833"
    assert (
        "excludeGenericBuildingObjects" not in scene.find("ExclusionRectangle").attrib
    )
    assert [
        (lod.get("ModelFile"), int(lod.get("minSize")))
        for lod in model.findall("LODS/LOD")
    ] == [(f"ROMY_Smoke_LOD{i}.gltf", v) for i, v in enumerate([30, 15, 5, 0])]


def test_xplane_settings_follow_pack(tmp_path):
    packed = tmp_path / "packed/xplane12"
    packed.mkdir(parents=True)
    prefix = CONFIG["prefix"]
    (packed.parent / f"{prefix}.json").write_text('{"f0":0.06}', encoding="utf-8")
    for suffix in ("", "_NML", "_LIT"):
        (packed / f"{prefix}{suffix}.png").touch()
    scaffold(tmp_path, CONFIG)
    root = tmp_path / "xplane12"
    settings = json.loads((root / "placement.json").read_text(encoding="utf-8"))
    assert not settings["blend_glass"] and settings["normal_metalness"]
    assert settings["f0"] == 0.06
    assert len(list((root / "Custom Scenery/ROMY_Smoke/objects").glob("*.png"))) == 3


def test_reference_partition():
    spec = json.loads((SCENERY / "tower/spec.json").read_text(encoding="utf-8"))
    included = spec["included"]
    excluded = spec["excluded"]
    assert {o["name"] for o in included} & {o["name"] for o in excluded} == {
        "Operations gallery / seams"
    }
    assert (
        sum(o.get("triangles", 0) for o in included + excluded)
        == spec["all_triangles"]
        == 78828
    )
    for field in ("vertices", "triangles"):
        assert sum(o[field] for o in included) == spec["baseline"][field]


@pytest.mark.parametrize("asset", ["smoke_test", "tower"])
def test_overlay_exclusions(tmp_path, monkeypatch, asset):
    config = json.loads((SCENERY / asset / "manifest.json").read_text())
    packed = tmp_path / "packed/xplane12"
    packed.mkdir(parents=True)
    prefix = config["prefix"]
    (packed.parent / f"{prefix}.json").write_text('{"f0":0.04}')
    for suffix in ("", "_NML", "_LIT"):
        (packed / f"{prefix}{suffix}.png").touch()
    scaffold(tmp_path, config)
    root = tmp_path / "xplane12"
    settings = root / "placement.json"
    placement = json.loads(settings.read_text())
    (root / "Custom Scenery" / config["asset"] / placement["obj"]).touch()

    def copy_dsf(args, *, check):
        Path(args[3]).write_bytes(Path(args[2]).read_bytes())

    monkeypatch.setattr("targets.xplane12.bundle.subprocess.run", copy_dsf)
    build(root, "DSFTool")
    lines = (root / "overlay.txt").read_text().splitlines()
    exclusions = [line for line in lines if line.startswith("PROPERTY sim/exclude_")]
    if asset == "tower":
        assert exclusions == [
            "PROPERTY sim/exclude_obj 125.298235/24.780163/125.298335/24.780253"
        ]
    else:
        box = "125.298985/24.780345/125.299145/24.78049"
        assert exclusions == [
            f"PROPERTY sim/exclude_{kind} {box}" for kind in ("fac", "obj")
        ]
    placement["exclusion"]["longitudeMaximum"] = 126.01
    settings.write_text(json.dumps(placement))
    with pytest.raises(ValueError, match="tile"):
        build(root, "DSFTool")
