import json
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

airport = Path(__file__).resolve().parents[1]
root = Path(os.environ.get("RJNW_RENDERS", airport / "work/pv_renders")).resolve()
root.mkdir(parents=True, exist_ok=True)
models = Path(os.environ.get("RJNW_MODELS", airport / "work")).resolve()


def clean(path):
    data = path.read_bytes()
    out = bytearray(data[:8])
    i = 8
    while i < len(data):
        end = i + 12 + int.from_bytes(data[i : i + 4], "big")
        if data[i + 4 : i + 8] not in (b"tEXt", b"zTXt", b"iTXt", b"eXIf"):
            out.extend(data[i:end])
        i = end
    path.write_bytes(out)


shots = [
    ("terminal-v7", "apron", (14, -48, 13), (0, -19, 15.6), 46, 0),
    ("terminal-v7", "satoyama", (-10, 46, 13), (0, 19, 15.6), 47, 1),
    ("terminal-v7", "entrance", (-10, 89, 12), (0, 20, 7), 38, 1),
    ("terminal-v7", "atrium", (-0.8, 0, 1.72), (-19, 0, 7), 19, 0),
    ("jetway-m2", "bridge", (-29, 27, 9), (0, 12, 3.45), 38, 0),
    ("hangar-05", "academy", (24, -79, 6), (3, -15, 6), 37, 0),
    ("garage-05", "service", (-61, -61, 29), (3, 0, 3), 39, 0),
    ("tower-05", "cab", (-1, -23, 16), (-7.64, -3.85, 16.9), 46, 1),
]
for folder, name, eye, target, lens, dusk in shots:
    if "--" in sys.argv and name not in sys.argv[sys.argv.index("--") + 1 :]:
        continue
    start = time.monotonic()
    filename = "RJNW_" + folder.split("-")[0].title() + ".blend"
    path = models / folder / filename
    if not path.is_file():
        (path,) = models.rglob(filename)
    qa = path.with_name("qa.json")
    if qa.exists() and not json.loads(qa.read_text())["passed"]:
        raise ValueError(qa)
    bpy.ops.wm.open_mainfile(filepath=str(path))
    if name == "bridge":
        for ob in bpy.data.objects:
            if ob.type != "MESH":
                continue
            n = ob.name.split("_")[2]
            if n.startswith(("Foundation", "Vestibule", "Curtain", "Rotunda", "Inner")):
                continue
            pivot = Matrix.Translation((0, 11, 0))
            m = Matrix.Translation((0, 6 if n.startswith("Middle") else 12, 0))
            if n.startswith(("Cab", "Hood")):
                m = m @ pivot @ Matrix.Rotation(0.314, 4, "Z") @ pivot.inverted()
            ob.data.transform(m)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    s.cycles.device = "CPU"
    if sys.platform == "darwin":
        prefs.compute_device_type = "METAL"
        for d in prefs.get_devices_for_type("METAL"):
            d.use = d.type == "METAL"
            if d.use:
                s.cycles.device = "GPU"
    s.cycles.samples = 18 if name in ("atrium", "entrance") else 12
    s.cycles.use_denoising = True
    s.cycles.transparent_max_bounces = 24
    s.cycles.max_bounces = 5
    s.render.resolution_x = 1920
    s.render.resolution_y = 1080
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.use_stamp = False
    s.view_settings.look = "AgX - Medium High Contrast"
    s.world = bpy.data.worlds.new("Coastal sky")
    t = s.world.node_tree

    def node(n, tree=t):
        return tree.nodes.new("ShaderNode" + n)

    sep = node("SeparateXYZ")
    r = node("ValToRGB")
    t.links.new(node("TexCoord").outputs["Generated"], sep.inputs[0])
    t.links.new(sep.outputs[2], r.inputs[0])
    t.links.new(r.outputs[0], t.nodes["Background"].inputs[0])
    e = r.color_ramp.elements
    e[0].color = (0.43, 0.22, 0.18, 1) if dusk else (1.25, 1.4, 1.56, 1)
    e[1].position = 0.42
    e[1].color = (0.012, 0.025, 0.09, 1) if dusk else (0.14, 0.34, 0.68, 1)
    e.new(0.14).color = (0.064, 0.112, 0.245, 1) if dusk else (0.47, 0.8, 1.29, 1)
    bpy.ops.object.light_add(type="SUN")
    o = bpy.context.object
    o.rotation_euler = (
        Vector((0.65, -1 if eye[1] > 35 else 1, -0.32 if dusk else -0.83))
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    o.data.energy = 0.75 if dusk else 4.2
    o.data.angle = 0.07
    o.data.color = (1, 0.54, 0.27) if dusk else (1, 0.865, 0.7)
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -0.005))
    ground = bpy.context.object
    if name == "cab":
        bpy.context.object.visible_camera = False
    if dusk:
        s.view_settings.exposure = 1.05
    if name in ("bridge", "service", "academy"):
        s.view_settings.exposure = -0.64
    if name == "entrance":
        for x in (-24, -3, 17):
            bpy.ops.object.light_add(type="AREA", location=(x, 24, 4.4))
            lamp = bpy.context.object.data
            lamp.energy = 350
            lamp.size = 6
            lamp.color = (1, 0.62, 0.29)
    mat = bpy.data.materials.new("Apron")
    mat.diffuse_color = (0.23, 0.25, 0.28, 1)
    ground.data.materials.append(mat)
    bpy.ops.object.camera_add(location=eye)
    c = s.camera = bpy.context.object
    c.data.lens = lens
    c.data.clip_end = 3000
    c.rotation_euler = (Vector(target) - c.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = str(root / (name + ".png"))
    bpy.ops.render.render(write_still=True)
    clean(root / (name + ".png"))
    print("SHOT", name, round(time.monotonic() - start, 2), flush=True)
