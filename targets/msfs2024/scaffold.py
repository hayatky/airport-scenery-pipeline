# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage an SDK project draft using Blender glTF intermediates."""

import argparse
import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import UUID


def write_xml(path, root):
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def project_xml(root, config):
    package = config["package"]
    asset = config["asset"]
    guid = "{" + str(UUID(config["guid"])).upper() + "}"
    project = ET.Element(
        "Project",
        Version="2",
        Name=package,
        FolderName="Packages",
        MetadataFolderName="PackagesMetadata",
    )
    ET.SubElement(project, "OutputDirectory").text = "."
    ET.SubElement(project, "TemporaryOutputDirectory").text = "."
    definitions = ET.SubElement(project, "Packages")
    ET.SubElement(definitions, "Package").text = f"PackageDefinitions\\{package}.xml"
    write_xml(root / "Project.xml", project)

    definition = ET.Element("AssetPackage", Version="0.1.0")
    ET.SubElement(definition, "PackageOrderHint").text = "CUSTOM_LOCAL_SCENERY"
    item = ET.SubElement(definition, "ItemSettings")
    for key, value in dict(
        ContentType="SCENERY", Title=asset, Manufacturer="", Creator="ROMY"
    ).items():
        ET.SubElement(item, key).text = value
    flags = ET.SubElement(definition, "Flags")
    ET.SubElement(flags, "VisibleInStore").text = "false"
    ET.SubElement(flags, "CanBeReferenced").text = "false"
    groups = ET.SubElement(definition, "AssetGroups")
    for name, kind, version in [("modelLib", "ModelLib", "1"), ("scene", "BGL", "0")]:
        group = ET.SubElement(groups, "AssetGroup", Name=name)
        ET.SubElement(group, "Type", Version=version).text = kind
        ET.SubElement(ET.SubElement(group, "Flags"), "FSXCompatibility").text = "false"
        ET.SubElement(group, "AssetDir").text = f"PackageSources\\{name}\\"
        ET.SubElement(group, "OutputDir").text = f"scenery\\{package}\\{name}\\"
    write_xml(root / "PackageDefinitions" / f"{package}.xml", definition)

    sources = root / "PackageSources"
    model = ET.Element("ModelInfo", version="1.1", guid=guid)
    lods = ET.SubElement(model, "LODS")
    for i, size in enumerate(config["min_size"]):
        ET.SubElement(lods, "LOD", minSize=str(size), ModelFile=f"{asset}_LOD{i}.gltf")
    write_xml(sources / "modelLib" / asset / f"{asset}.xml", model)
    p = config["placement"]
    scene = ET.Element("FSData", version="9.0")
    ET.SubElement(
        scene,
        "ExclusionRectangle",
        excludeLibraryObjects="TRUE",
        **{k: str(v) for k, v in p["exclusion"].items()},
    )
    obj = ET.SubElement(
        scene,
        "SceneryObject",
        lat=str(p["lat"]),
        lon=str(p["lon"]),
        alt="0",
        pitch="0",
        bank="0",
        heading=str(p["heading"]),
        altitudeIsAgl="TRUE",
        imageComplexity="VERY_SPARSE",
    )
    ET.SubElement(obj, "LibraryObject", name=guid, scale="1.0")
    write_xml(sources / "scene" / "placement.xml", scene)


def stage_lod(source, library, asset, prefix, lod, *, official=False):
    """Rebind by glTF material slot, independent of Blender's image order."""
    stem = f"{asset}_LOD{lod}"
    doc = json.loads((source / f"{stem}.gltf").read_text(encoding="utf-8"))
    binary = source / f"{stem}.bin"
    if doc["buffers"] != [{"uri": binary.name, "byteLength": binary.stat().st_size}]:
        raise ValueError(f"Unexpected buffer for {stem}")
    bindings = {}
    if official:
        convention = doc["asset"]["extensions"]["ASOBO_normal_map_convention"]
        if convention["tangent_space_convention"] != "DirectX":
            raise ValueError("Expected DirectX normal convention")
        modes = sorted(m["alphaMode"] for m in doc["materials"])
        if modes != (["BLEND", "OPAQUE"] if lod < 3 else ["OPAQUE"]):
            raise ValueError(f"Unexpected materials for {stem}")
    for mat in doc["materials"]:
        pbr = mat["pbrMetallicRoughness"]
        if official:
            if mat["alphaMode"] == "BLEND" and "ASOBO_material_glass_v2" not in mat.get(
                "extensions", {}
            ):
                raise ValueError("Expected Asobo glass")
            if (
                mat["occlusionTexture"]["index"]
                != pbr["metallicRoughnessTexture"]["index"]
            ):
                raise ValueError("Expected shared COMP")
        mat["occlusionTexture"] = {"index": pbr["metallicRoughnessTexture"]["index"]}
        for slot, suffix in [
            (pbr["baseColorTexture"], "ALBD"),
            (pbr["metallicRoughnessTexture"], "COMP"),
            (mat["normalTexture"], "NORM"),
            (mat["emissiveTexture"], "EMIS"),
        ]:
            index = doc["textures"][slot["index"]]["source"]
            if bindings.setdefault(index, suffix) != suffix:
                raise ValueError("Conflicting image roles")
    for i, image in enumerate(doc["images"]):
        name = f"{prefix}_{bindings[i]}"
        if official:
            # Blender can append -1 to a duplicated COMP image name.
            exported = source / image["uri"]
            if (
                exported.read_bytes()
                != (library / "texture" / f"{name}.png").read_bytes()
            ):
                raise ValueError(f"Exporter changed {name}")
            if lod == 0:
                shutil.copyfile(
                    exported.with_suffix(".png.xml"),
                    library / "texture" / f"{name}.png.xml",
                )
        image.update(name=name, uri=f"../texture/{name}.png")
        if not (library / "texture" / f"{name}.png").is_file():
            raise FileNotFoundError(name)
    shutil.copyfile(binary, library / asset / binary.name)
    (library / asset / f"{stem}.gltf").write_text(
        json.dumps(doc, indent=2) + "\n", encoding="utf-8"
    )
    return sum(
        doc["accessors"][primitive["attributes"]["POSITION"]]["count"]
        for mesh in doc["meshes"]
        for primitive in mesh["primitives"]
    )


def scaffold(work, config, *, official=False):
    root = work / "msfs2024"
    library = root / "PackageSources/modelLib"
    prefix = config["prefix"]
    meta = json.loads((work / f"packed/{prefix}.json").read_text(encoding="utf-8"))
    if official and meta["msfs_normal_y"] != "-Y":
        raise ValueError("DirectX normals required")
    project_xml(root, config)
    textures = library / "texture"
    textures.mkdir(exist_ok=True)
    # ModelLib v1 omits textures without a sibling bitmap configuration.
    for suffix, slot in {
        "ALBD": "DECAL0",
        "COMP": "METAL_ROUGH_AO",
        "NORM": "NORMAL",
        "EMIS": "EMISSIVE",
    }.items():
        shutil.copy(work / f"packed/msfs2024/{prefix}_{suffix}.png", textures)
        if not official:
            bitmap = ET.Element("BitmapConfiguration")
            ET.SubElement(bitmap, "BitmapSlot").text = f"MTL_BITMAP_{slot}"
            if suffix == "COMP":
                ET.SubElement(bitmap, "ForceNoAlpha").text = "true"
            write_xml(textures / f"{prefix}_{suffix}.png.xml", bitmap)
    vertices = [
        stage_lod(
            work / "official" / config["asset"] if official else work / "gltf",
            library,
            config["asset"],
            prefix,
            i,
            official=official,
        )
        for i in range(4)
    ]
    report = dict(
        official=official,
        vertices=vertices,
        normal_y=meta["msfs_normal_y"],
        verified_in_sim=False,
        sdk_built=False,
        approximate=config["placement"]["approximate"],
    )
    (root / "staging.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--official", action="store_true")
    args = parser.parse_args()
    scaffold(
        args.work,
        json.loads(args.manifest.read_text(encoding="utf-8")),
        official=args.official,
    )
