# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise both bundle paths without an installed simulator SDK."""

import json
from pathlib import Path

import pytest

from targets.msfs2024.bundle import bundle as msfs_bundle
from targets.xplane12.bundle import bundle as xp_bundle
from tools.bundle_inputs import inputs

MANIFEST = Path("airports/ROMY/scenery/terminal/manifest.json")
CFG = json.loads(MANIFEST.read_text())
ASSET = CFG["asset"]


def test_duplicate_part_prefix(tmp_path):
    cfg = json.loads(MANIFEST.read_text())
    cfg["materials"]["Roof"] = cfg["materials"]["Trim"].lower()
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(cfg))
    with pytest.raises(ValueError, match="duplicate prefix"):
        inputs([(tmp_path, manifest)])


def test_multi_obj_bundle(tmp_path, monkeypatch):
    source = tmp_path / "xplane12/Custom Scenery" / ASSET / "objects"
    source.mkdir(parents=True)
    for role, prefix in CFG["materials"].items():
        (source / f"{ASSET}_{role}.obj").write_text(role)
        for suffix in ("", "_NML", "_LIT"):
            (source / f"{prefix}{suffix}.png").write_text(prefix)

    def copy_dsf(args, *, check):
        Path(args[3]).write_bytes(Path(args[2]).read_bytes())

    monkeypatch.setattr("targets.xplane12.bundle.subprocess.run", copy_dsf)
    out = tmp_path / "output"
    xp_bundle(out, [(tmp_path, MANIFEST)], "DSFTool")
    package = out / "Custom Scenery/ROMY_Miyako/objects"
    assert {f.name for f in package.iterdir()} == {f.name for f in source.iterdir()}
    lines = (out / "overlay.txt").read_text().splitlines()
    assert [s for s in lines if s.startswith("OBJECT ")] == [
        f"OBJECT {i} 125.29741767 24.77940184 308.385443" for i in range(5)
    ]


def test_texturelib_per_material(tmp_path):
    """Small exporter-shaped fixture, including a unique final-LOD image set."""
    src = tmp_path / "official" / ASSET
    packed = tmp_path / "packed/msfs2024"
    packed.mkdir(parents=True)
    src.mkdir(parents=True)
    for prefix in CFG["materials"].values():
        (packed.parent / f"{prefix}.json").write_text('{"msfs_normal_y":"-Y"}')
        for suffix in ("COMP", "NORM", "EMIS", "ALBD"):
            name = f"{prefix}_{suffix}.png"
            (packed / name).write_text(name)
            (src / name).write_text(name)
            (src / f"{name}.xml").write_text(f'<BitmapConfiguration name="{name}"/>')
    for i in range(4):
        stem = f"{ASSET}_LOD{i}"
        (src / f"{stem}.bin").write_bytes(b"test")
        doc = dict(
            asset={
                "extensions": {
                    "ASOBO_normal_map_convention": {
                        "tangent_space_convention": "DirectX"
                    }
                }
            },
            buffers=[dict(uri=stem + ".bin", byteLength=4)],
            textures=[],
            images=[],
            materials=[],
            meshes=[],
        )
        for role, prefix in reversed(CFG["materials"].items()):
            if (i == 3) != (role == "Lod3"):
                continue
            indices = {}
            for suffix in ("NORM", "EMIS", "COMP", "ALBD"):
                index = len(doc["images"])
                doc["textures"].append(dict(source=index))
                doc["images"].append(dict(uri=f"{prefix}_{suffix}.png"))
                indices[suffix] = dict(index=index)
            doc["materials"].append(
                dict(
                    name=f"M_{ASSET}_{role}",
                    alphaMode="BLEND" if role == "Glass" else "OPAQUE",
                    extensions={"ASOBO_material_glass_v2": {}}
                    if role == "Glass"
                    else {},
                    pbrMetallicRoughness=dict(
                        baseColorTexture=indices["ALBD"],
                        metallicRoughnessTexture=indices["COMP"],
                    ),
                    occlusionTexture=indices["COMP"],
                    normalTexture=indices["NORM"],
                    emissiveTexture=indices["EMIS"],
                )
            )
        (src / f"{stem}.gltf").write_text(json.dumps(doc))
    out = tmp_path / "output"
    msfs_bundle(out, [(tmp_path, MANIFEST)])
    library = out / "PackageSources/modelLib"
    assert len(list((library / "texture").glob("*.png.xml"))) == 20
    for i in range(4):
        doc = json.loads((library / ASSET / f"{ASSET}_LOD{i}.gltf").read_text())
        for mat in doc["materials"]:
            prefix = CFG["materials"][mat["name"].split("_")[-1]]
            pbr = mat["pbrMetallicRoughness"]
            for slot, suffix in [
                (pbr["baseColorTexture"], "ALBD"),
                (pbr["metallicRoughnessTexture"], "COMP"),
                (mat["normalTexture"], "NORM"),
                (mat["emissiveTexture"], "EMIS"),
            ]:
                image = doc["images"][doc["textures"][slot["index"]]["source"]]
                assert image["uri"] == f"../texture/{prefix}_{suffix}.png"
    (src / "T_ROMY_Terminal_Glass_NORM.png").write_text("changed")
    with pytest.raises(ValueError, match="Exporter changed"):
        msfs_bundle(tmp_path / "invalid", [(tmp_path, MANIFEST)])
