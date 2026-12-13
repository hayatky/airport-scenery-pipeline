import bpy, sys, time, datetime
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1 :]
out = Path(args[0])
out.mkdir(exist_ok=True, parents=True)
S = bpy.context.scene
S.render.resolution_x = int(args[1])
S.render.resolution_y = round(int(args[1]) * 9 / 16)
S.cycles.samples = int(args[2])
S.render.use_persistent_data = True
S.render.image_settings.file_format = "JPEG"
S.render.image_settings.quality = 96
S.render.use_stamp_filename = False
cams = sorted([o for o in S.objects if o.type == "CAMERA"], key=lambda c: c.name)
for key in args[3:]:
    S.camera = next(o for o in cams if o.name.startswith(key.zfill(2) + "_"))
    S.view_settings.exposure = S.camera["EV"]
    S.render.filepath = str(out / (S.camera.name + ".jpg"))
    if Path(S.render.filepath).exists():
        raise FileExistsError(S.render.filepath)
    print("START", S.camera.name, datetime.datetime.now(), flush=True)
    bpy.ops.render.render(write_still=True)
    print("END", S.camera.name, datetime.datetime.now(), flush=True)
