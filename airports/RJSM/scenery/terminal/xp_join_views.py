"""XP join close-ups in the terminal's day/night rig. Do not save the rig."""

from pathlib import Path

import bpy

jamb = bpy.data.objects["RJSM_Terminal_XPJamb_LOD0"]
xs = [v.co.x + jamb.location.x for v in jamb.data.vertices]
cx = round((min(xs) + max(xs)) / 2, 3)
p = Path(__file__).with_name("views.py")
exec(
    compile(
        p.read_text().replace(
            "views = {",
            """views = {
"wall":((cx,10,5.7),(cx,15,5.7),28.25),
"side":((15,10,6),(17.5,13,5.7),28.25),
"join":((cx,19,5.65),(cx,15,5.65),28.25),
"wide":((14.8,9,6),(18.2,13,5.73),22),""",
        ),
        str(p),
        "exec",
    )
)
