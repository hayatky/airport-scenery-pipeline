import sys
from pathlib import Path

root = Path(sys.argv.pop(sys.argv.index("--") + 1))
root.mkdir()
p = Path(__file__).with_name("views.py")
s = p.read_text()
assert "root = Path(bpy.data.filepath).parent" in s
exec(
    compile(
        s.replace("root = Path(bpy.data.filepath).parent", "")
        .replace(
            "ground = bpy.context.object",
            "ground = bpy.context.object\nground.location.z=-.27",
        )
        .replace(
            "views = {",
            """views = {
"a":((34.45,-19.93,-.15),(32,-19.93,-.15),28.25),
"b":((34.45,-19.18,-.15),(32,-19.18,-.15),28.25),
"c":((34.45,-18.43,-.15),(32,-18.43,-.15),28.25),
"d":((35,-22,.86),(32.5,-19.5,.08),26),
"low":((34.4,-22,-.15),(31,-20,-.15),28.25),
"along":((28,-22.45,-.15),(33,-20.55,-.15),28.25),
"reverse":((31.55,-19.18,.72),(34,-19.18,.12),28.25),
"road":((20,-22.45,.16),(21,-20.6,.1),28.25),
"west":((-31,-22.3,.15),(-32,-20.5,.03),28.25),
""",
        ),
        str(p),
        "exec",
    )
)
