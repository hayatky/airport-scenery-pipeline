"""Local X-Plane study only. Do not use for other simulators."""

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import bpy

config, common, dst = map(Path, sys.argv[-3:])
settings = json.loads(config.read_text())

dst.mkdir()
shutil.copytree(common / "textures", dst / "textures")
shutil.copy2(common / "lettering.json", dst / "lettering.json")
source = Path(__file__).with_name("build.py")
spec = importlib.util.spec_from_file_location("terminal_common", source)
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
ctx = vars(model)
base = ctx["box"]
bridge = {"Passage", "Trestle", "Plinth", "Brace", "Headstock"}
windows = {
    "Piers",
    "ColumnLining",
    "Shoe",
    "Sills",
    "ApronGlass",
    "Jambs",
    "Transoms",
    "Fanlights",
    "InnerSills",
    "GlazingBead",
    "WeatherSeal",
    "DrainSlot",
    "WindowPull",
    "InnerReveal",
}
desk = {
    "QueuingPier",
    "Counter",
    "CounterTop",
    "Reader",
    "Monitor",
    "Display",
    "MonitorPost",
    "DeskStripes",
    "GateSign",
}
center = settings["center_x_m"]


def corridor(name):
    return name in bridge or name.startswith(("Link", "Corridor"))


def adapt(name, tile, x, y, z, w, d, h, angle=0, bevel=0):
    if corridor(name):
        return
    if name in {"DoorReveal", "DoorJamb", "PortalWest", "PortalHeader"}:
        return
    if name == "PortalEast":
        low = settings["closure_start_x_m"]
        base("XPClosure", 0, (25 + low) / 2, 15, 5.92, 25 - low, 0.42, 2.84)
        base("XPPortalHeader", 0, center, 15, 7.168, 2.714, 0.42, 0.344)
        base("XPPortalLintel", 1, center, 15, 6.951, 2.71, 0.48, 0.095)
        for k in (-1, 1):
            base("XPJamb", 1, center + k * 1.303, 15, 5.701, 0.102, 0.48, 2.402)
            base("XPShadow", 7, center + k * 1.348, 15.253, 5.7, 0.041, 0.045, 2.4)
        return
    if (
        name in windows
        and x > settings["remove_after_x_m"]
        and (name != "Piers" or y > 0)
    ):
        return
    if name == "ApronBeam":
        w = settings["beam_end_x_m"] - (x - w / 2)
        x = settings["beam_end_x_m"] - w / 2
    if name in desk:
        x += settings["desk_shift_m"]
    if name.startswith("Seat1A") or (
        name == "Benches" and abs(x - 16) < 0.01 and y > 12
    ):
        return
    if (
        name in ("Recesses", "Diffusers")
        and x > settings["remove_after_x_m"]
        and y > 12
    ):
        return
    base(name, tile, x, y, z, w, d, h, angle, bevel)


ctx["box"] = adapt
for lod in range(4):
    ctx["build"](lod)
    col = bpy.data.collections[f"{(lod + 1) * 10}_LOD{lod}"]
    assert not any(
        corridor(o.name.removeprefix("RJSM_Terminal_").split("_LOD")[0])
        for o in col.objects
    )
    assert all(
        max(v.co.y + o.location.y for v in o.data.vertices) < 22 for o in col.objects
    )
bpy.context.view_layer.update()
scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
hits = []
for x in [center - 1.2, center - 0.6, center, center + 0.6, center + 1.2, 22.0]:
    for h in [0.04, 0.85, 1.9, 2.35]:
        hit, pos, _, _, o, _ = scene.ray_cast(
            dg, (x, 15.85, 4.5 + h), (0, -1, 0), distance=5.3
        )
        hits.append([x, h, o.name if hit else None, tuple(pos) if hit else None])
        if x == 22:
            assert hit and pos.y > 14.6, hits[-1]
        else:
            assert not hit, hits[-1]
(dst / "route.json").write_text(json.dumps(hits, indent=2))
bpy.ops.wm.save_as_mainfile(
    filepath=str(dst / "RJSM_Terminal.blend"), relative_remap=False
)
