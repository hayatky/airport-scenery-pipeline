"""Closed MSFS room B only. An empty allowlist deliberately blocks release."""

import hashlib
import runpy
import sys
from pathlib import Path

B47 = "f56516952ab53c347d0b289f4e871d80d371927a8168be84a5a3be5d3985579e"
APPROVED = {
    B47: (112006, 32734, 4866, 594),
    "e6513f40b0db4aab5be3cb0c4d0f0a8eaedeccfeb2748ffaf8e6186ad69913ee": (
        111934,
        32662,
        4794,
        594,
    ),
}  # blend SHA-256 -> 4 triangle totals, only after fixed handoff
ASSET = "RJSM_Terminal"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def accept(src):
    h = sha(src / (ASSET + ".blend"))
    if h not in APPROVED:
        raise ValueError("No fixed MSFS B input approved for " + h)
    return APPROVED[h]


def check_names(names):
    for name in names:
        short = name.removeprefix(ASSET + "_").split("_LOD")[0].lower()
        if any(
            mark in short
            for mark in ("gauge", "surveyclosure", "study", "placeholder", "mock")
        ) or short.startswith(
            (
                "link",
                "corridor",
                "passage",
                "trestle",
                "brace",
                "headstock",
                "plinth",
                "xp",
            )
        ):
            raise ValueError("Unexpected geometry: " + name)


def check(src):
    import bpy

    expected = accept(src)
    if bpy.app.version != (4, 5, 17) or not __debug__:
        raise RuntimeError("Expected Blender 4.5.17 with checks")
    bpy.ops.wm.open_mainfile(
        filepath=str(src / (ASSET + ".blend")), load_ui=False, use_scripts=False
    )
    assert (
        bpy.data.version[:2] == (4, 5) and bpy.context.scene.render.engine == "CYCLES"
    )
    version = "B47" if expected == APPROVED[B47] else "B46"
    assert bpy.context.scene.get("MSFS_comparison") == version + " / walking pending"
    check_names(o.name for o in bpy.data.objects)
    check_names(m.name for m in bpy.data.meshes)
    assert {c.name for c in bpy.data.collections if c.objects} == {
        f"{i + 1}0_LOD{i}" for i in range(4)
    }
    seen = set()
    for i in range(4):
        col = bpy.context.scene.collection.children[f"{i + 1}0_LOD{i}"]
        assert all(o.type == "MESH" and o.name not in seen for o in col.objects)
        if i < 3:
            parts = {
                o.name.removeprefix(ASSET + "_").split("_LOD")[0] for o in col.objects
            }
            assert {
                "MSBayWest",
                "MSBayEast",
                "MSBayTop",
                "MSBayScreen",
                "MSBaySeal",
            } <= parts
            if version == "B47":
                assert {"MSBayJacket", "MSBayCorner"} <= parts
        for obj in col.objects:
            if obj.name.startswith(ASSET + "_MSBaySeal_"):
                continue
            coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
            for tri in obj.data.loop_triangles:
                axes = zip(*(coords[j] for j in tri.vertices), strict=True)
                if all(
                    max(axis) > low and min(axis) < high
                    for axis, low, high in zip(
                        axes,
                        (19.9801, -0.5999, 3.6801),
                        (23.5799, 14.9999, 7.3049),
                        strict=True,
                    )
                ):
                    raise ValueError("Bridge volume occupied: " + obj.name)
        seen.update(o.name for o in col.objects)
        assert sum(len(o.data.loop_triangles) for o in col.objects) == expected[i]
    assert seen == set(bpy.data.objects.keys())
    images = set()
    for im in bpy.data.images:
        if im.source == "FILE":
            path = Path(bpy.path.abspath(im.filepath)).resolve()
            assert (
                im.filepath.startswith("//")
                and path.parent == src / "textures"
                and path.is_file()
            )
            images.add(path)
    assert len(images) == 10 and images == set((src / "textures").glob("*.png"))
    sys.argv = [
        "blender",
        "--",
        "--all-lods",
        "--profile-family",
        "showcase_terminal",
        "--strict-warnings",
        "--output",
        str(src / "inspect.json"),
    ]
    assert runpy.run_path("tools/inspect_asset.py")["main"]() == 0
    runpy.run_path("airports/RJSM/export_probe.py")
    print("PASS B geometry input. Traversal pending.")


if __name__ == "__main__":
    check(Path(sys.argv[-1]).resolve())
