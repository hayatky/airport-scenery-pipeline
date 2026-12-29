"""Run in Blender with -- WORK [--official]. Rebuild the rig from clean meshes."""

import json
import shutil
import struct
import sys
from math import dist, radians
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from targets.msfs2024.scaffold import add_jetways, add_taxiways, taxiway_network

NAME = "RJNW_Jetway"
HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "manifest.json").read_text(encoding="utf8"))
# Parent, head in the shared Blender rest frame. Keep the same graph for every LOD.
BONES = {
    "Jetway_Root": (None, (0, 0, 0)),
    "Rotation_Base": ("Jetway_Root", (0, 0, 4)),
    "Bridge_Pitch": ("Rotation_Base", (0, 1.3, 4)),
    "Tunnel_Extension_1": ("Bridge_Pitch", (0, 1.3, 4)),
    "Tunnel_Extension_2": ("Tunnel_Extension_1", (0, 1.3, 4)),
    "Pivot": ("Tunnel_Extension_2", (0, 11, 4)),
    "Cabin_Rotation": ("Pivot", (0, 11, 4)),
    "Contact": ("Cabin_Rotation", (0, 13.05, 4)),
    "Hood": ("Cabin_Rotation", (0, 12.31, 4)),
    "Wheels_Support": ("Tunnel_Extension_2", (0, 8, 4)),
    # Put the sliding joint at the bogie, 3 m below its parent at rest.
    "Wheels_Elevation": ("Wheels_Support", (0, 8, 1)),
    "Wheels_Ground": ("Wheels_Elevation", (0, 8, 0)),
    "Orientation": ("Wheels_Ground", (0, 8, 1)),
    "Wheel_Roll": ("Orientation", (0, 8, 0.4)),
}
ACTIONS = {
    "Wheel_Roll": ("Wheel_Roll", "rotation_euler", 0, 0, -360),
    "Wheel_Orientation": ("Orientation", "rotation_euler", 1, -90, 90),
}
for side, sign in (("Left", -1), ("Right", 1)):
    deploy = f"Hood_{side}_Deployment"
    bend = f"Hood_{side}_Bend"
    BONES[deploy] = ("Hood", (sign * 1.11, 12.69, 4))
    BONES[bend] = (deploy, (sign * 1.11, 12.87, 5.55))
    ACTIONS[deploy] = (deploy, "rotation_euler", 0, 0, -30)
    ACTIONS[bend] = (bend, "rotation_euler", 0, 0, 24)
for dimension, axis in (("Horizontal", 2), ("Vertical", 1)):
    bone = "Hood_Top_" + dimension
    BONES[bone] = ("Hood" if axis == 2 else "Hood_Top_Horizontal", (0, 12.98, 6.4))
    ACTIONS[bone] = (
        bone,
        "location",
        axis,
        0.3 if axis == 2 else -0.3,
        -0.3 if axis == 2 else 0.3,
    )


def package(work, config=CONFIG, here=HERE):
    asset = config["asset"]
    icao = config["msfs_airport"]["ident"]
    model = work / "PackageSources" / "SimObjects" / "Landmarks" / asset / "model"
    model.mkdir(exist_ok=True, parents=True)
    (model.parent / "sim.cfg").write_text(
        f'[VERSION]\nmajor=1\nminor=0\n[fltsim.0]\ntitle={asset}\nmodel=""\ntexture=""\n[General]\ncategory=StaticObject\n',
        encoding="ascii",
    )
    (model / "model.cfg").write_text(
        f"[models]\nnormal={asset}.xml\n", encoding="ascii"
    )
    root = ET.Element("ModelInfo", version="1.1", guid="{" + config["guid"] + "}")
    lods = ET.SubElement(root, "LODS")
    for i, size in enumerate(config["min_size"]):
        ET.SubElement(lods, "LOD", ModelFile=f"{asset}_LOD{i}.gltf", minSize=str(size))
    for name, start, end, ts, rs in (
        ("MainHandle", "Rotation_Base", "Pivot", 0.4, 3),
        ("SecondaryHandle", "Cabin_Rotation", "Contact", 0.4, 30),
        ("WheelsGroundLock", "Wheels_Support", "Wheels_Ground", 10, 90),
    ):
        chain = ET.SubElement(root, "IKChain", Name="IK_" + name)
        for k, v in dict(
            Start=start, End=end, TranslationSpeed=ts, RotationSpeed=rs
        ).items():
            ET.SubElement(chain, k).text = str(v)
    stroke = 6 + config.get("tunnel_extra_m", 0)
    for node, axis, lo, hi in (
        ("Rotation_Base", "Heading", -60, 60),
        ("Bridge_Pitch", "Pitch", -8, 8),
        ("Tunnel_Extension_1", "Z", -stroke, 0.18),
        ("Tunnel_Extension_2", "Z", -stroke, 0.18),
        ("Cabin_Rotation", "Heading", -95, 95),
        ("Wheels_Support", "Pitch", -10, 10),
        # Parent-relative glTF Y, not a delta from the rest position.
        ("Wheels_Elevation", "Y", -5, -1),
    ):
        entry = ET.SubElement(root, "IKConstraint")
        ET.SubElement(entry, "Node").text = node
        ET.SubElement(entry, axis, min=str(lo), max=str(hi))
    behavior = ET.SubElement(root, "Behaviors", Version="1")
    ET.SubElement(behavior, "Include", Path=r"Asobo\Misc\SimObjects.xml")
    for key in ACTIONS:
        component = ET.SubElement(behavior, "Component", ID=icao + "_" + key)
        use = ET.SubElement(component, "UseTemplate", Name="ASOBO_Jetway_" + key)
        ET.SubElement(use, "ANIM_NAME").text = key
        if key == "Wheel_Roll":
            ET.SubElement(use, "WHEEL_RADIUS").text = "0.4"
        if key.endswith("Deployment"):
            ET.SubElement(use, "MAX_ANGLE").text = str(
                config.get("hood_deployment_deg", 30)
            )
    ET.indent(root)
    ET.ElementTree(root).write(
        model / (asset + ".xml"), encoding="utf-8", xml_declaration=True
    )
    # Merge this Airport fragment into the project's single BGL scene.
    airport = ET.Element(
        "Airport", {k: str(v) for k, v in config["msfs_airport"].items()}
    )
    ET.SubElement(airport, "DeleteAirport", deleteAllJetways="TRUE")
    if (network := taxiway_network(config, here)) is not None:
        add_taxiways(airport, network)
    add_jetways(airport, config["msfs_movable_jetway"], set())
    ET.indent(airport)
    ET.ElementTree(airport).write(
        work / "jetway-airport.xml", encoding="utf-8", xml_declaration=True
    )
    return model


def rest_bones(extra, bones=BONES):
    # Move the whole bogie and cabin as rigid assemblies when sleeves grow.
    return {
        name: (parent, (x, y + extra if y >= 8 else y, z))
        for name, (parent, (x, y, z)) in bones.items()
    }


def armature(icao="RJNW", extra=0, bones=BONES):
    import bpy

    data = bpy.data.armatures.new("JetwaySkeleton")
    rig = bpy.data.objects.new(icao + "_Rig", data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (parent, head) in rest_bones(extra, bones).items():
        b = data.edit_bones.new(name)
        b.head = head
        # Rest axes coincide with glTF X, Y (up), Z (aft).
        b.tail = (head[0], head[1], head[2] + 0.16)
        if parent:
            b.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    return rig


def attach(obj, rig, extra=0, ground_stairs=False):
    from mathutils import Matrix

    name = obj.name.split("_")[2]
    if ground_stairs and name.startswith("Stair"):
        # The foot follows terrain without inheriting wheel steering.
        upper = obj.vertex_groups.new(name="Tunnel_Extension_2")
        lower = obj.vertex_groups.new(name="Wheels_Elevation")
        for v in obj.data.vertices:
            t = max(0, min(1, (9.35 + extra - v.co.y) / (7**2 - 3.8**2) ** 0.5))
            if name == "StairCaster":
                t = 1
            if t < 1:
                upper.add([v.index], 1 - t, "REPLACE")
            if t > 0:
                lower.add([v.index], t, "REPLACE")
        obj.modifiers.new("StairSkin", "ARMATURE").object = rig
        obj.parent = rig
        return
    if name == "Curtain":
        # Equal skin weights give half the yaw and a radial scale of cos(yaw/2).
        indices = list(range(len(obj.data.vertices)))
        for bone in ("Jetway_Root", "Rotation_Base"):
            obj.vertex_groups.new(name=bone).add(indices, 0.5, "REPLACE")
        obj.modifiers.new("CurtainSkin", "ARMATURE").object = rig
        obj.parent = rig
        return
    if name == "Hood":
        groups = {
            n: obj.vertex_groups.new(name=n) for n in BONES if n.startswith("Hood")
        }
        for v in obj.data.vertices:
            x, y, z = v.co
            side = "Left" if x < 0 else "Right"
            top = max(0, min(1, (z - 5.65) / 0.7))
            influence = max(0, min(1, (y - extra - 12.31) / 0.45))
            center = top * max(0, 1 - abs(x) / 1.22)
            weights = {
                "Hood": 1 - influence,
                "Hood_Top_Vertical": influence * center,
                f"Hood_{side}_Deployment": influence * (1 - center) * (1 - top),
                f"Hood_{side}_Bend": influence * (1 - center) * top,
            }
            for bone, weight in weights.items():
                if weight > 0:
                    groups[bone].add([v.index], weight, "REPLACE")
        obj.modifiers.new("HoodSkin", "ARMATURE").object = rig
        obj.parent = rig
        return
    bone = next(
        bone
        for prefix, bone in (
            ("Foundation", "Jetway_Root"),
            ("Vestibule", "Jetway_Root"),
            ("Rotunda", "Rotation_Base"),
            ("Inner", "Bridge_Pitch"),
            ("Middle", "Tunnel_Extension_1"),
            ("Outer", "Tunnel_Extension_2"),
            ("Stair", "Tunnel_Extension_2"),
            ("Cab", "Cabin_Rotation"),
            ("Pistons", "Wheels_Elevation"),
            ("Bogie", "Orientation"),
            ("Wheel", "Wheel_Roll"),
        )
        if name.startswith(prefix)
    )
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    obj.matrix_parent_inverse = (
        rig.pose.bones[bone].matrix @ Matrix.Translation((0, 0.16, 0))
    ).inverted()


def animate(rig, actions=ACTIONS):
    import bpy

    anim = rig.animation_data_create()
    for name, (bone, prop, axis, lo, hi) in actions.items():
        b = rig.pose.bones[bone]
        b.rotation_mode = "XYZ"
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        anim.action = action
        for frame in (0, 25, 50, 75, 100):
            # Explicit Euler channels prevent the exporter filling X with 1 radian.
            if name == "Wheel_Orientation":
                b.rotation_euler = (0, 0, 0)
            value = lo + (hi - lo) * frame / 100
            getattr(b, prop)[axis] = (
                radians(value) if prop == "rotation_euler" else value
            )
            b.keyframe_insert(
                data_path=prop,
                index=-1 if name == "Wheel_Orientation" else axis,
                frame=frame,
            )
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for key in curve.keyframe_points:
                            key.interpolation = "LINEAR"
        anim.action = None
        getattr(b, prop)[axis] = 0
    bpy.context.view_layer.update()


def asobo(work, collections, config=CONFIG):
    asset = config["asset"]
    import bpy

    from targets.msfs2024.asobo import enable_asobo

    finish = enable_asobo()
    packed = work / "packed"
    for mat in {ob.active_material for col in collections for ob in col.objects}:
        role = mat.name.removeprefix(f"M_{asset}_")
        prefix = (
            config["materials"][role] if "materials" in config else config["prefix"]
        )
        meta = json.loads((packed / f"{prefix}.json").read_text(encoding="utf-8"))
        if not meta["flip_normal_y"] or meta["msfs_normal_y"] != "-Y":
            raise ValueError(f"Pack {prefix} with --flip-normal-y before export")
        glass = role == "Glass"
        mat.msfs_material_type = "msfs_glass" if glass else "msfs_standard"
        mat.msfs_alpha_mode = "BLEND" if glass else "OPAQUE"
        for slot, suffix in (
            ("base_color", "ALBD"),
            ("occlusion_metallic_roughness", "COMP"),
            ("normal", "NORM"),
            ("emissive", "EMIS"),
        ):
            setattr(
                mat,
                "msfs_" + slot + "_texture",
                bpy.data.images.load(
                    str(packed / "msfs2024" / f"{prefix}_{suffix}.png"),
                    check_existing=True,
                ),
            )
        mat.msfs_base_color_factor = (1, 1, 1, 1)
        mat.msfs_metallic_factor = 0 if glass else 1
        mat.msfs_roughness_factor = 1
        mat.msfs_emissive_factor = (1, 1, 1)
        mat.msfs_day_night_cycle = not glass
        mat.msfs_emissive_scale = 1 if glass else config["msfs_night_emissive_scale"]
    return finish


def check_wheel_orientation(doc, folder):
    animation = next(a for a in doc["animations"] if a["name"] == "Wheel_Orientation")
    (channel,) = animation["channels"]
    target = channel["target"]
    if (
        target["path"] != "rotation"
        or doc["nodes"][target["node"]]["name"] != "Orientation"
    ):
        raise ValueError("Unexpected Wheel_Orientation target")
    sampler = animation["samplers"][channel["sampler"]]
    acc = doc["accessors"][sampler["output"]]
    if (acc["componentType"], acc["type"], acc["count"]) != (5126, "VEC4", 5):
        raise ValueError("Expected five Wheel_Orientation float quaternions")
    view = doc["bufferViews"][acc["bufferView"]]
    start = view.get("byteOffset", 0)
    offset = acc.get("byteOffset", 0)
    stride = view.get("byteStride", 16)
    if offset + 4 * stride + 16 > view["byteLength"]:
        raise ValueError("Truncated Wheel_Orientation bufferView")
    binary = folder / doc["buffers"][view["buffer"]]["uri"]
    with binary.open("rb") as stream:
        stream.seek(start)
        data = stream.read(view["byteLength"])
    keys = [struct.unpack_from("<4f", data, offset + i * stride) for i in range(5)]
    if not all(abs(x) < 1e-4 and abs(z) < 1e-4 for x, _, z, _ in keys):
        raise ValueError(f"Wheel_Orientation has pitch or roll: {keys}")
    if not dist(keys[2], (0, 0, 0, 1)) < 1e-4:
        raise ValueError(f"Wheel_Orientation is not neutral at 50%: {keys[2]}")
    return keys


def check_rig_export(doc, folder):
    nodes = doc["nodes"]
    by_name = {n["name"]: n for n in nodes}
    for name, height in (("Wheels_Elevation", -3), ("Wheels_Ground", -1)):
        node = by_name[name]
        if (
            dist(node.get("translation", (0, 0, 0)), (0, height, 0)) > 1e-5
            or dist(node.get("rotation", (0, 0, 0, 1)), (0, 0, 0, 1)) > 1e-5
        ):
            raise ValueError(f"Unexpected ground lock rest transform: {name}")
    skins = doc.get("skins", [])
    if len(skins) != 1 or {nodes[i]["name"] for i in skins[0]["joints"]} != set(BONES):
        raise ValueError("Expected the complete jetway skeleton")
    if not any(n.get("skin") == 0 for n in nodes):
        raise ValueError("No mesh bound to jetway skeleton")
    for node in nodes:
        if "mesh" not in node:
            continue
        required = {"TANGENT"}
        if "skin" in node:
            required.update(("JOINTS_0", "WEIGHTS_0"))
        for primitive in doc["meshes"][node["mesh"]]["primitives"]:
            if not required.issubset(primitive["attributes"]):
                raise ValueError(f"Missing vertex attributes on {node['name']}")
    if set(ACTIONS) != {a["name"] for a in doc.get("animations", [])}:
        raise ValueError("Incomplete jetway animations")
    return check_wheel_orientation(doc, folder)


def finalize_official(path, packed, config=CONFIG):
    asset = config["asset"]
    doc = json.loads(path.read_text(encoding="utf-8"))
    convention = (
        doc["asset"].get("extensions", {}).get("ASOBO_normal_map_convention", {})
    )
    if convention.get("tangent_space_convention") != "DirectX":
        raise ValueError(f"Expected Asobo DirectX normals in {path.name}")
    # Keep IK references stable across LODs, including unweighted control bones.
    used = doc.setdefault("extensionsUsed", [])
    if "ASOBO_unique_id" not in used:
        used.append("ASOBO_unique_id")
    ids = set()
    for node in doc["nodes"]:
        ext = node.setdefault("extensions", {})
        identifier = ext.setdefault("ASOBO_unique_id", {"id": node["name"]})["id"]
        if (
            not identifier
            or identifier in ids
            or (node["name"] in BONES and identifier != node["name"])
        ):
            raise ValueError(f"Invalid jetway node ID: {identifier}")
        ids.add(identifier)
    for mat in doc["materials"]:
        role = mat["name"].removeprefix(f"M_{asset}_")
        prefix = (
            config["materials"][role] if "materials" in config else config["prefix"]
        )
        pbr = mat["pbrMetallicRoughness"]
        for slot, suffix in (
            (pbr["baseColorTexture"], "ALBD"),
            (pbr["metallicRoughnessTexture"], "COMP"),
            (mat["occlusionTexture"], "COMP"),
            (mat["normalTexture"], "NORM"),
            (mat["emissiveTexture"], "EMIS"),
        ):
            image = doc["images"][doc["textures"][slot["index"]]["source"]]
            png = (path.parent / image["uri"]).resolve()
            if (
                png.parent != (path.parent.parent / "texture").resolve()
                or png.read_bytes() != (packed / f"{prefix}_{suffix}.png").read_bytes()
            ):
                raise ValueError(f"Unexpected packed texture: {png.name}")
            ET.parse(png.with_suffix(".png.xml"))
    path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def main(
    work,
    official,
    config=CONFIG,
    here=HERE,
    *,
    hood_skin=None,
    actions=ACTIONS,
    bones=BONES,
):
    asset = config["asset"]
    import bmesh
    import bpy

    source = work / (asset + ".blend")
    if bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False) != {"FINISHED"}:
        raise RuntimeError(f"Could not open {source.name}")
    # Resolve the loaded scene, without relying on the startup view layer.
    scene = bpy.context.scene
    cols = []
    for i in range(4):
        name = f"{i + 1}0_LOD{i}"
        col = scene.collection.children.get(name)
        if col is None:
            meshes = [
                obj
                for obj in scene.objects
                if obj.type == "MESH"
                and obj.name.startswith(asset + "_")
                and obj.name.endswith(f"_LOD{i}")
            ]
            if not meshes:
                raise ValueError(f"{source.name} has no jetway meshes for {name}")
            col = bpy.data.collections.new(name)
            scene.collection.children.link(col)
            for obj in meshes:
                for parent in list(obj.users_collection):
                    parent.objects.unlink(obj)
                col.objects.link(obj)
        cols.append(col)
    model = package(work, config, here)
    extra = config.get("tunnel_extra_m", 0)
    rig = armature(config["msfs_airport"]["ident"], extra, bones)
    for col in cols:
        for obj in col.objects:
            if hood_skin and obj.name.split("_")[2] == "Hood":
                hood_skin(obj, rig, extra)
            else:
                attach(obj, rig, extra, config.get("ground_stairs", False))
    animate(rig, actions)
    from airports.RJNW.scenery._common.scene import save_blend

    save_blend(work / f"{asset}_Rig.blend")
    if official:
        finish = asobo(work, cols, config)
    paths = []
    for i, col in enumerate(cols):
        col.hide_viewport = False
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        rig.select_set(True)
        for obj in col.objects:
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
            bm.to_mesh(obj.data)
            bm.free()
            obj.select_set(True)
        path = model / f"{asset}_LOD{i}.gltf"
        result = bpy.ops.export_scene.gltf(
            filepath=str(path),
            export_format="GLTF_SEPARATE",
            export_texture_dir="../texture",
            use_selection=True,
            export_tangents=True,
            export_yup=True,
            export_skins=True,
            export_animations=True,
            export_animation_mode="ACTIONS",
            export_force_sampling=False,
            export_anim_single_armature=True,
        )
        if result != {"FINISHED"}:
            raise RuntimeError(result)
        paths.append(str(path))
        doc = json.loads(path.read_text(encoding="utf-8"))
        keys = check_rig_export(doc, path.parent)
        print(f"{path.name} Wheel_Orientation: {keys}")
        col.hide_viewport = i != 0
    if official:
        finish(paths)
        for path in paths:
            finalize_official(Path(path), work / "packed/msfs2024", config)
    shutil.copytree(model.parent, work / config["msfs_movable_jetway"]["simobject_dir"])


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    main(Path(args[0]).resolve(), "--official" in args)
