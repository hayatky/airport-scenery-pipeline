# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage an SDK project draft using Blender glTF intermediates."""

import argparse
import configparser
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import UUID, uuid5

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.bundle_inputs import movable_source, placements, validate_manifest

# SDK Scenery XML Properties, Polygon/Attribute. No flattening or road exclusions.
BUILDING_EXCLUSIONS = {
    "ExcludeDetectedBuildings": "{5C1A2387-1F07-47DF-A569-962CF6258E55}",
    "ExcludeOSMBuildings": "{F3C2635D-9F2F-458F-8663-90B3837BED09}",
    "ExcludeMSBuildings": "{F78A3074-8AD5-4B8B-92C4-C1C948BB7AA5}",
}


def write_xml(path, root):
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def write_project(
    root,
    package,
    asset,
    *,
    order_hint="CUSTOM_LOCAL_SCENERY",
    creator="ROMY",
    version="0.1.0",
    simobjects=(),
    include_library=True,
):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", package):
        raise ValueError("Invalid package name")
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

    definition = ET.Element("AssetPackage", Version=version)
    ET.SubElement(definition, "PackageOrderHint").text = order_hint
    item = ET.SubElement(definition, "ItemSettings")
    for key, value in dict(
        ContentType="SCENERY", Title=asset, Manufacturer="", Creator=creator
    ).items():
        ET.SubElement(item, key).text = value
    flags = ET.SubElement(definition, "Flags")
    ET.SubElement(flags, "VisibleInStore").text = "false"
    ET.SubElement(flags, "CanBeReferenced").text = "false"
    groups = ET.SubElement(definition, "AssetGroups")
    for name, kind, type_version in [
        ("modelLib", "ModelLib", "1"),
        ("scene", "BGL", "0"),
    ]:
        if kind == "ModelLib" and not include_library:
            continue
        group = ET.SubElement(groups, "AssetGroup", Name=name)
        ET.SubElement(group, "Type", Version=type_version).text = kind
        ET.SubElement(ET.SubElement(group, "Flags"), "FSXCompatibility").text = "false"
        ET.SubElement(group, "AssetDir").text = f"PackageSources\\{name}\\"
        ET.SubElement(group, "OutputDir").text = f"scenery\\{package}\\{name}\\"
    for name in simobjects:
        folder = f"SimObjects\\Landmarks\\{name}\\"
        group = ET.SubElement(groups, "AssetGroup", Name=name)
        ET.SubElement(group, "Type", Version="1").text = "SimObject"
        ET.SubElement(ET.SubElement(group, "Flags"), "FSXCompatibility").text = "false"
        ET.SubElement(group, "AssetDir").text = "PackageSources\\" + folder
        ET.SubElement(group, "OutputDir").text = folder
    write_xml(root / "PackageDefinitions" / f"{package}.xml", definition)


def write_model(library, config):
    asset = config["asset"]
    guid = "{" + str(UUID(config["guid"])).upper() + "}"
    model = ET.Element("ModelInfo", version="1.1", guid=guid)
    lods = ET.SubElement(model, "LODS")
    for i, size in enumerate(config["min_size"]):
        ET.SubElement(lods, "LOD", minSize=str(size), ModelFile=f"{asset}_LOD{i}.gltf")
    write_xml(library / asset / f"{asset}.xml", model)


def add_exclusions(scene, config):
    p = config.get("placement", {})
    for box in p.get("msfs_exclusions", [p["exclusion"]] if "exclusion" in p else []):
        flags = {"excludeLibraryObjects": "TRUE"}
        allowed = {
            "latitudeMinimum",
            "latitudeMaximum",
            "longitudeMinimum",
            "longitudeMaximum",
            "excludeGenericBuildingObjects",
            "excludeSimPropContainer",
        }
        if set(box) - allowed:
            raise ValueError("Unsupported scenery exclusion")
        ET.SubElement(
            scene,
            "ExclusionRectangle",
            **flags,
            **{
                k: str(v).upper() if isinstance(v, bool) else str(v)
                for k, v in box.items()
            },
        )
    if vertices := p.get("msfs_building_exclusion"):
        polygon = ET.SubElement(scene, "Polygon", version="0.5.0", altitude="0")
        ET.SubElement(
            polygon,
            "Attribute",
            name="UniqueGUID",
            guid="{359C73E8-06BE-4FB2-ABCB-EC942F7761D0}",
            type="GUID",
            value="{"
            + str(uuid5(UUID(config["guid"]), "building-exclusion")).upper()
            + "}",
        )
        for name, attr_guid in BUILDING_EXCLUSIONS.items():
            ET.SubElement(
                polygon, "Attribute", name=name, guid=attr_guid, type="UINT8", value="1"
            )
        # Save Scenery writes counterclockwise rings in (longitude, latitude).
        area = sum(
            (lon1 - lon0) * (lat1 + lat0)
            for (lat0, lon0), (lat1, lon1) in zip(
                vertices, vertices[1:] + vertices[:1], strict=True
            )
        )
        if len(vertices) < 3 or area == 0:
            raise ValueError("Degenerate building exclusion")
        for lat, lon in reversed(vertices) if area > 0 else vertices:
            ET.SubElement(polygon, "Vertex", lat=str(lat), lon=str(lon))


PATH_ATTRIBUTES = {"draw_surface": "drawSurface", "draw_detail": "drawDetail"}
TAXIWAY_ELEMENTS = {
    "taxiway_points": ("TaxiwayPoint", "index type orientation lat lon"),
    "taxiway_parking": (
        "TaxiwayParking",
        "index lat lon heading radius type name number suffix teeOffset1 pushBack",
    ),
    "taxiway_names": ("TaxiName", "index name"),
    "taxiway_paths": (
        "TaxiwayPath",
        "type start end width weightLimit surface centerLine centerLineLighted "
        "leftEdge rightEdge leftEdgeLighted rightEdgeLighted number designator name "
        "drawSurface drawDetail draw_surface draw_detail",
    ),
}
NETWORK_FIELDS = {*TAXIWAY_ELEMENTS, "delete_all_taxiways"}
NETWORK_KEYS = {"taxiway_network", "msfs_taxiway_network", "msfs_taxiway_network_path"}


def taxiway_network(config, manifest_dir=None):
    """Read one airport-wide network, leaving the manifest unchanged."""
    networks = []
    for source in (config, config.get("placement", {})):
        for options in (
            source,
            source.get("msfs_airport") or {},
            source.get("msfs_control_tower_airport") or {},
        ):
            if fields := NETWORK_FIELDS.intersection(options):
                networks.append({key: options[key] for key in fields})
            for key in NETWORK_KEYS.intersection(options):
                value = options[key]
                if key == "msfs_taxiway_network_path":
                    if (
                        manifest_dir is None
                        or not isinstance(value, str)
                        or Path(value).is_absolute()
                    ):
                        raise ValueError(
                            "Expected a manifest-relative msfs_taxiway_network_path"
                        )
                    value = json.loads(
                        (manifest_dir / value).read_text(encoding="utf-8")
                    )
                networks.append(value)
    if not networks:
        return None
    if len(networks) != 1 or not isinstance(networks[0], dict):
        raise ValueError("Expected one taxiway network object")
    return networks[0]


def add_taxiways(airport, network):
    delete = network.get("delete_all_taxiways", False)
    if type(delete) is not bool or network.keys() - NETWORK_FIELDS:
        raise ValueError("Invalid taxiway network settings")
    if delete:
        override = airport.find("DeleteAirport")
        if override is None:
            override = ET.SubElement(airport, "DeleteAirport")
        override.set("deleteAllTaxiways", "TRUE")
    for key, (tag, fields) in TAXIWAY_ELEMENTS.items():
        rows = network.get(key, [])
        if not isinstance(rows, list):
            raise ValueError(f"Expected a list for {key}")
        allowed = set(fields.split())
        indices = set()
        for row in rows:
            if not isinstance(row, dict) or not row or row.keys() - allowed:
                raise ValueError(f"Invalid {tag} attributes")
            if (
                key == "taxiway_paths"
                and row.get("type") != "RUNWAY"
                and {"number", "designator"}.intersection(row)
            ):
                raise ValueError("Only RUNWAY paths accept number or designator")
            if key != "taxiway_paths":
                index = str(row.get("index", ""))
                if not index.isdecimal() or int(index) in indices:
                    raise ValueError(f"Invalid or duplicate {tag} index: {index}")
                indices.add(int(index))
            attrs = {}
            for name, value in row.items():
                if not isinstance(value, (str, int, float)):
                    raise ValueError(f"Invalid {tag} attribute: {name}")
                if key == "taxiway_paths":
                    if row.get("type") == "RUNWAY" and name == "name":
                        if value in ("", 0, "0"):
                            continue
                        raise ValueError("RUNWAY paths cannot reference a TaxiName")
                    name = PATH_ATTRIBUTES.get(name, name)
                    if name in attrs:
                        raise ValueError(f"Duplicate TaxiwayPath attribute: {name}")
                attrs[name] = (
                    str(value).upper() if isinstance(value, bool) else str(value)
                )
            ET.SubElement(airport, tag, attrs)


def add_airport(scene, airport):
    airport = {
        k: v for k, v in airport.items() if k not in NETWORK_FIELDS | NETWORK_KEYS
    }
    if set(airport) != {"name", "ident", "lat", "lon", "alt"}:
        raise ValueError("Unsupported airport override")
    return ET.SubElement(scene, "Airport", **{k: str(v) for k, v in airport.items()})


def airport_override(scene, configs, feature):
    """Reuse the tower override so airport-wide deletions share one element."""
    airport = scene.find("Airport")
    if airport is not None:
        return airport
    for cfg in configs:
        for source in (cfg, cfg.get("placement", {})):
            for key in ("msfs_airport", "msfs_control_tower_airport"):
                if source.get(key):
                    return add_airport(scene, source[key])
    raise ValueError(f"{feature} requires msfs_airport or msfs_control_tower_airport")


def scenery_object(parent, p, *, alt="0"):
    # Blender +Y becomes -Z in Y-up glTF. Match the jetway exporter and
    # LibraryObject placement by applying the scenery heading offset once.
    return ET.SubElement(
        parent,
        "SceneryObject",
        lat=str(p["lat"]),
        lon=str(p["lon"]),
        alt=alt,
        pitch="0",
        bank="0",
        heading=str(round((p["heading"] + 180) % 360, 8) % 360),
        altitudeIsAgl="TRUE",
        imageComplexity="VERY_SPARSE",
    )


def add_jetways(airport, settings, occupied):
    title = settings.get("container_title")
    gates = settings.get("gates")
    if (
        not isinstance(title, str)
        or not title.strip()
        or not isinstance(gates, list)
        or not gates
    ):
        raise ValueError("Expected container_title and nonempty gates")
    for gate in gates:
        name, number = gate.get("gateName"), gate.get("parkingNumber")
        if (
            not isinstance(name, str)
            or not name.strip()
            or type(number) is not int
            or number < 0
            or not -90 <= gate["lat"] < 90
            or not -180 <= gate["lon"] < 180
            or not 0 <= gate["heading"] < 360
        ):
            raise ValueError(f"Invalid jetway gate: {gate}")
        key = name.casefold(), number
        if key in occupied:
            raise ValueError(f"Duplicate jetway gate: {key}")
        occupied.add(key)
        jetway = ET.SubElement(
            airport, "Jetway", gateName=name, parkingNumber=str(number)
        )
        obj = scenery_object(jetway, gate, alt="0M")
        ET.SubElement(obj, "SimObject", containerTitle=title, scale="1")


def add_object(scene, config, p):
    guid = "{" + str(UUID(config["guid"])).upper() + "}"
    parent = scene
    if airport := p.get("msfs_control_tower_airport"):
        # A procedural Tower belongs to the airport. Supply its replacement
        # as a child, since an empty Tower can generate another stock model.
        apt = add_airport(scene, airport)
        ET.SubElement(apt, "DeleteAirport", deleteAllControlTowers="TRUE")
        parent = ET.SubElement(
            apt, "Tower", lat=str(p["lat"]), lon=str(p["lon"]), alt=airport["alt"]
        )
    obj = scenery_object(parent, p)
    ET.SubElement(obj, "LibraryObject", name=guid, scale="1.0")


def project_xml(root, config, *, creator=None, manifest_dir=None):
    icao = validate_manifest(config)
    if creator is None:
        creator = config.get("creator", icao or "ROMY")
    write_project(root, config["package"], config["asset"], creator=creator)
    sources = root / "PackageSources"
    write_model(sources / "modelLib", config)
    scene = ET.Element("FSData", version="9.0")
    add_exclusions(scene, config)
    # Keep the primary placement first in standalone projects.
    base = config["placement"]
    for p in sorted(
        placements(config, "msfs2024"),
        key=lambda p: any(p[k] != base.get(k) for k in ("lat", "lon", "heading")),
    ):
        add_object(scene, config, p)
    if (network := taxiway_network(config, manifest_dir)) is not None:
        add_taxiways(airport_override(scene, [config], "taxiway_network"), network)
    write_xml(sources / "scene" / "placement.xml", scene)


def stage_lod(
    source,
    library,
    asset,
    prefix,
    lod,
    *,
    official=False,
    has_glass=True,
    lod_materials=None,
):
    """Rebind by glTF material slot, independent of Blender's image order."""
    stem = f"{asset}_LOD{lod}"
    doc = json.loads((source / f"{stem}.gltf").read_text(encoding="utf-8"))
    binary = source / f"{stem}.bin"
    if doc["buffers"] != [{"uri": binary.name, "byteLength": binary.stat().st_size}]:
        raise ValueError(f"Unexpected buffer for {stem}")
    bindings = {}
    multi = isinstance(prefix, dict)
    roles = None
    if isinstance(lod_materials, list):
        if len(lod_materials) != 4:
            raise ValueError("Expected four LOD material lists")
        roles = lod_materials[lod]
    elif lod_materials is not None:
        roles = lod_materials.get(str(lod), lod_materials.get(f"LOD{lod}"))
    if roles is not None:
        if not isinstance(roles, list) or not roles:
            raise ValueError(f"Invalid materials for {stem}")
        roles = [role.removeprefix(f"M_{asset}_") for role in roles]
        if not has_glass and "Glass" in roles:
            raise ValueError(f"Unexpected glass for {stem}")
    if multi:
        if roles is None:
            roles = [
                role
                for role in prefix
                if ("Lod3" not in prefix or (role == "Lod3") == (lod == 3))
                and (has_glass or role != "Glass")
            ]
        if not set(roles) <= prefix.keys():
            raise ValueError(f"Unknown materials for {stem}")
        expected = {f"M_{asset}_{role}": prefix[role] for role in roles}
        if sorted(m["name"] for m in doc["materials"]) != sorted(expected):
            raise ValueError(f"Unexpected materials for {stem}")
    if official:
        convention = doc["asset"]["extensions"]["ASOBO_normal_map_convention"]
        if convention["tangent_space_convention"] != "DirectX":
            raise ValueError("Expected DirectX normal convention")
        modes = sorted(m.get("alphaMode", "OPAQUE") for m in doc["materials"])
        glass = "Glass" in roles if roles is not None else has_glass and lod < 3
        if not multi and modes != (["BLEND", "OPAQUE"] if glass else ["OPAQUE"]):
            raise ValueError(f"Unexpected materials for {stem}")
    for mat in doc["materials"]:
        base = expected[mat["name"]] if multi else prefix
        if multi and mat.get("alphaMode", "OPAQUE") != (
            "BLEND" if mat["name"].endswith("_Glass") else "OPAQUE"
        ):
            raise ValueError("Invalid alpha mode")
        pbr = mat["pbrMetallicRoughness"]
        if official:
            if mat.get(
                "alphaMode", "OPAQUE"
            ) == "BLEND" and "ASOBO_material_glass_v2" not in mat.get("extensions", {}):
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
            name = f"{base}_{suffix}"
            if bindings.setdefault(index, name) != name:
                raise ValueError("Conflicting image roles")
    for i, image in enumerate(doc["images"]):
        name = bindings[i]
        if official:
            # Blender can append -1 to a duplicated COMP image name.
            exported = source / image["uri"]
            if (
                exported.read_bytes()
                != (library / "texture" / f"{name}.png").read_bytes()
            ):
                raise ValueError(f"Exporter changed {name}")
            if lod == 0 or multi:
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


BITMAP_SLOTS = {
    "ALBD": "DECAL0",
    "COMP": "METAL_ROUGH_AO",
    "NORM": "NORMAL",
    "EMIS": "EMISSIVE",
}


def write_bitmap(path, suffix):
    bitmap = ET.Element("BitmapConfiguration")
    ET.SubElement(bitmap, "BitmapSlot").text = f"MTL_BITMAP_{BITMAP_SLOTS[suffix]}"
    if suffix == "COMP":
        ET.SubElement(bitmap, "ForceNoAlpha").text = "true"
    write_xml(path, bitmap)


def stage_simobject(work, config, sources):
    asset = config["asset"]
    settings = config["msfs_movable_jetway"]
    relative = Path("SimObjects/Landmarks") / asset
    source = movable_source(
        work, settings.get("simobject_dir", f"PackageSources/{relative.as_posix()}")
    )
    sim = configparser.ConfigParser(interpolation=None)
    sim.read(source / "sim.cfg", encoding="utf-8-sig")
    if (
        sim.get("fltsim.0", "title", fallback="").strip('"')
        != settings["container_title"]
    ):
        raise ValueError("Jetway container_title must match sim.cfg")
    model = source / "model"
    required = [model / "model.cfg", model / f"{asset}.xml"]
    for i in range(len(config["min_size"])):
        required.extend(model / f"{asset}_LOD{i}.{ext}" for ext in ("gltf", "bin"))
    for path in required:
        if not path.is_file():
            raise FileNotFoundError(path)
    destination = sources / relative
    shutil.copytree(source, destination)
    textures = sorted((destination / "texture").glob("*.png"))
    if not textures:
        raise ValueError(f"No jetway textures for {asset}")
    for png in textures:
        bitmap = png.with_suffix(".png.xml")
        if bitmap.is_file() and bitmap.stat().st_size:
            continue
        role = png.stem.rsplit("_", 1)[-1].upper()
        suffix = {
            "BASECOLOR": "ALBD",
            "ROUGHNESS": "COMP",
            "NORMAL": "NORM",
            "EMISSIVE": "EMIS",
        }.get(role, role)
        if suffix not in BITMAP_SLOTS:
            raise ValueError(f"Unknown TextureLib slot for {png.name}")
        write_bitmap(bitmap, suffix)
    return dict(
        simobject=settings["container_title"],
        textures=len(textures),
        verified_in_sim=False,
        sdk_built=False,
    )


def stage_model(work, config, library, *, official=False):
    sets = config.get("materials") or config["prefix"]
    for prefix in sets.values() if isinstance(sets, dict) else [sets]:
        meta = json.loads((work / f"packed/{prefix}.json").read_text(encoding="utf-8"))
        if official and meta["msfs_normal_y"] != "-Y":
            raise ValueError("DirectX normals required")
        textures = library / "texture"
        textures.mkdir(exist_ok=True)
        # ModelLib v1 omits textures without a sibling bitmap configuration.
        for suffix in BITMAP_SLOTS:
            shutil.copy(work / f"packed/msfs2024/{prefix}_{suffix}.png", textures)
            if not official:
                write_bitmap(textures / f"{prefix}_{suffix}.png.xml", suffix)
    vertices = [
        stage_lod(
            work / "official" / config["asset"] if official else work / "gltf",
            library,
            config["asset"],
            sets,
            i,
            official=official,
            has_glass=config.get("has_glass", True),
            lod_materials=config.get("lod_materials"),
        )
        for i in range(4)
    ]
    report = dict(
        official=official,
        vertices=vertices,
        normal_y=meta["msfs_normal_y"],
        verified_in_sim=False,
        sdk_built=False,
        approximate=config.get("placement", {}).get("approximate", True),
    )
    return report


def scaffold(work, config, *, official=False, creator=None, manifest_dir=None):
    root = work / "msfs2024"
    project_xml(root, config, creator=creator, manifest_dir=manifest_dir)
    report = stage_model(
        work, config, root / "PackageSources/modelLib", official=official
    )
    (root / "staging.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--official", action="store_true")
    parser.add_argument("--creator")
    args = parser.parse_args()
    scaffold(
        args.work,
        json.loads(args.manifest.read_text(encoding="utf-8")),
        official=args.official,
        creator=args.creator,
        manifest_dir=args.manifest.parent,
    )
