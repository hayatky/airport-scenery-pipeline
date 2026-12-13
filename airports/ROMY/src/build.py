from pathlib import Path
import sys, bpy, random, time

ROOT = Path(__file__).resolve().parents[1]


def run(name):
    p = ROOT / "src" / (name + ".py")
    exec(compile(p.read_text(), str(p), "exec"), globals())


args = sys.argv[sys.argv.index("--") + 1 :]
dest = (ROOT / args[0]).resolve()
if dest.exists():
    raise FileExistsError(dest)
if dest.suffix != ".blend":
    raise ValueError(dest)
bpy.ops.wm.read_factory_settings(use_empty=True)
run("core")
run("architecture")
S.unit_settings.system = "METRIC"
S.unit_settings.scale_length = 1
S["Origin"] = "RWY midpoint • 24°46′58″ N 125°17′46″ E approx • 42.8 m"
S["Axis X"] = "038°18′21″ true • toward RWY22 threshold"
modules = "terminal interior shisa bridges service rescue field garden access landscape".split()
selection = args[1:] or modules
if any(k not in modules for k in selection):
    raise ValueError(selection)
for module in modules:
    if module not in selection and not (module == "garden" and "access" in selection):
        continue
    random.seed("ROMY." + module)
    run(module)
    flush()
finish_text()
if "garden" not in selection and "access" in selection:
    for c in list(S.collection.children):
        if c.name[:2] in ["60", "61", "62", "63"]:
            for ob in list(c.objects):
                D.objects.remove(ob, do_unlink=True)
            D.collections.remove(c)
run("finish")
run("views")
bpy.context.view_layer.update()
for screen in D.screens:
    for a in screen.areas:
        if a.type == "VIEW_3D":
            sp = a.spaces.active
            sp.clip_end = 12000
            sp.clip_start = 0.08
            sp.overlay.show_overlays = False
            sp.shading.color_type = "MATERIAL"
            sp.shading.show_cavity = True
            sp.region_3d.view_distance = 212
            sp.region_3d.view_location = (-148, -400, 4)
            sp.region_3d.view_rotation = S.camera.rotation_euler.to_quaternion()
S.render.resolution_x = 1920
S.render.resolution_y = 1080
bpy.context.preferences.filepaths.save_version = 0
S["Generator"] = "ROMY / " + ",".join(selection)
for collection in S.collection.children:
    collection.color_tag = "COLOR_0" + str(min(8, int(collection.name[0])))
    for ob in collection.objects:
        if ob.type == "MESH":
            ob["ROMY_section"] = collection.name[:2]
S.render.filepath = "//../work/render_"
print("Meshes", len(D.meshes), "Faces", sum(len(m.polygons) for m in D.meshes))
bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
