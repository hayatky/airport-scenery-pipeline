"""Blender subprocess entry point for workflow.run."""

import json
import sys
from collections import defaultdict
from math import dist
from pathlib import Path
from runpy import run_path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.RJNW.scenery._common import geometry, pbr, workflow
from airports.RJNW.scenery._common.atlas import trims


def collection(lod):
    return bpy.data.collections[f"{lod + 1}0_LOD{lod}"]


def save_blend(path):
    # The factory Shading workspace remembers the home directory even in background mode.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    # A shorter RNA assignment leaves the old tail in FileSelectParams.dir.
                    params = space.params
                    params.directory = b"/" * max(2, len(params.directory))
                    params.directory = b"//"
    if bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=False) != {
        "FINISHED"
    }:
        raise RuntimeError(f"Failed to save {path.name}")


def build(spec, work, config, path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    for name in [
        "00_Reference",
        *(f"{i + 1}0_LOD{i}" for i in range(4)),
        "90_QA_Helpers",
    ]:
        scene.collection.children.link(bpy.data.collections.new(name))
    asset = config["asset"]
    materials = {
        role: pbr.material(work / "source", prefix, asset, role)
        for role, prefix in workflow.prefixes(config).items()
    }
    for lod in range(4):
        parts = defaultdict(geometry.Parts)
        spec["draw"](parts, lod)
        if lod == 0:
            role, key = spec.get("EDIT_CELL", ("Opaque", "band"))
            if not any(
                key in part.keys
                and spec.get("ROLES", {}).get(
                    name, "Glass" if name == "Glass" else "Opaque"
                )
                == role
                for name, part in parts.items()
            ):
                raise ValueError("EDIT_CELL must be visible on a LOD0 part")
        geometry.link_parts(
            parts, asset, lod, spec.get("ATLAS", trims()), materials, spec.get("ROLES")
        )
        collection(lod).hide_viewport = collection(lod).hide_render = bool(lod)
    for image in bpy.data.images:
        if image.source == "FILE":
            image.filepath = "//source/" + Path(image.filepath).name
    save_blend(path)


def export(work, asset, lod):
    col = collection(lod)
    folder = work / "gltf"
    folder.mkdir(exist_ok=True)
    path = folder / f"{asset}_LOD{lod}.gltf"
    hidden = col.hide_viewport
    col.hide_viewport = False
    bpy.context.view_layer.update()
    mods = []
    try:
        bpy.ops.object.select_all(action="DESELECT")
        for obj in col.objects:
            obj.select_set(True)
            if any(len(f.vertices) > 4 for f in obj.data.polygons):
                mod = obj.modifiers.new("Export n-gons", "TRIANGULATE")
                mod.min_vertices = 5
                mods.append((obj, mod))
        result = bpy.ops.export_scene.gltf(
            filepath=str(path),
            export_format="GLTF_SEPARATE",
            use_selection=True,
            export_tangents=True,
            export_apply=True,
            export_animations=False,
        )
        if result != {"FINISHED"}:
            raise RuntimeError(result)
    finally:
        for obj, mod in mods:
            obj.modifiers.remove(mod)
        bpy.ops.object.select_all(action="DESELECT")
        col.hide_viewport = hidden
    doc = json.loads(path.read_text(encoding="utf-8"))
    primitives = [p for m in doc["meshes"] for p in m["primitives"]]
    positions = set()
    for p in primitives:
        attrs = p["attributes"]
        pos = attrs["POSITION"]
        tangent = doc["accessors"][attrs["TANGENT"]]
        if (
            tangent["type"] != "VEC4"
            or tangent["count"] != doc["accessors"][pos]["count"]
        ):
            raise ValueError(path)
        positions.add(pos)
    if not positions:
        raise ValueError(path)
    return dict(
        primitives=len(primitives),
        vertices=sum(doc["accessors"][i]["count"] for i in positions),
        tangents=True,
        samplers=doc.get("samplers", []),
    )


def measure(asset):
    bpy.context.view_layer.update()
    return {
        obj.name.removeprefix(asset + "_").removesuffix("_LOD0"): [
            list(obj.dimensions),
            [sum(v[i] for v in obj.bound_box) / 8 for i in range(3)],
        ]
        for obj in collection(0).objects
    }


def edit(spec, asset, path):
    before = measure(asset)
    objects = {name: bpy.data.objects[f"{asset}_{name}_LOD0"] for name in before}
    resized, moved = spec["edit_test"](objects)
    for obj in objects.values():
        obj.data.update()
    after = measure(asset)
    if (
        resized == moved
        or before[resized][0] == after[resized][0]
        or before[moved][1] == after[moved][1]
        or dist(before[moved][0], after[moved][0]) > 1e-5
    ):
        raise ValueError("Expected distinct in-mesh dimension and translation edits")
    save_blend(path)
    bpy.ops.wm.open_mainfile(filepath=str(path))
    if measure(asset) != after:
        raise ValueError("Edits lost on reload")
    (path.parent / "edit.json").write_text(
        json.dumps(dict(before=before, after=after), indent=2)
    )
    return resized, moved


def check_export(work, asset, changed):
    doc = json.loads((work / "gltf" / f"{asset}_LOD0.gltf").read_text(encoding="utf-8"))
    for part in changed:
        obj = bpy.data.objects[f"{asset}_{part}_LOD0"]
        node = next(n for n in doc["nodes"] if n["name"] == obj.name)
        (primitive,) = doc["meshes"][node["mesh"]]["primitives"]
        acc = doc["accessors"][primitive["attributes"]["POSITION"]]
        points = [(x, z, -y) for x, y, z in obj.bound_box]
        for key, func in (("min", min), ("max", max)):
            if any(
                abs(func(p[i] for p in points) - acc[key][i]) > 1e-4 for i in range(3)
            ):
                raise ValueError((part, key))


def main():
    mode, script, work = sys.argv[sys.argv.index("--") + 1 :]
    script, work = Path(script), Path(work)
    spec = run_path(str(script))
    config = json.loads(script.with_name("manifest.json").read_text(encoding="utf8"))
    asset = config["asset"]
    path = work / f"{asset}.blend"
    if mode == "build":
        build(spec, work, config, path)
    bpy.ops.wm.open_mainfile(filepath=str(path))
    if mode == "review":
        from airports.RJNW.scenery._common.review import render

        render(work / "review", spec.get("REVIEW_WIDTH", 1280), spec.get("SAMPLES", 12))
        return
    if mode == "edit":
        changed = edit(spec, asset, path)
    for file in bpy.utils.blend_paths(absolute=False, packed=False):
        resolved = Path(bpy.path.abspath(file)).resolve()
        if (
            not file.replace("\\", "/").startswith("//source/")
            or not resolved.is_relative_to((work / "source").resolve())
            or not resolved.is_file()
        ):
            raise ValueError(file)
    stats = [export(work, asset, lod) for lod in range(4)]
    (work / "export.json").write_text(json.dumps(stats, indent=2))
    if mode == "edit":
        check_export(work, asset, changed)


if __name__ == "__main__":
    main()
