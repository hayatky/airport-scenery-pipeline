from pathlib import Path

import bpy

seal = bpy.data.objects["RJSM_Terminal_MSBaySeal_LOD0"]
bounds = [v.co.x + seal.location.x for v in seal.data.vertices]
inner = sorted(set(round(x, 4) for x in bounds))[1:-1]
cx = round((min(inner) + max(inner)) / 2, 2)
p = Path(__file__).with_name("views.py")
exec(
    compile(
        p.read_text()
        .replace(
            "root = Path(bpy.data.filepath).parent",
            "root = Path(bpy.data.filepath).parent.parent",
        )
        .replace(
            "views = {",
            """views = {
"seam":((24,21.6,5.95),(cx,15,5.74),30),
"inside":((15,11.1,6),(20,7.1,5.72),20),
"partition":((21.77,2.25,5.5),(21.77,-.6,5.5),19),
"bay":((21.81,-.42,5.68),(21.5,14.7,5.67),21),
""",
        ),
        str(p),
        "exec",
    )
)
