from pathlib import Path

p = Path(__file__).with_name("views.py")
exec(
    compile(
        p.read_text().replace(
            "views = {",
            """views = {
"west":((-20.5,-18.25,1.76),(-16.63,-18.4,0.52),23),
"east":((20.5,-18.25,1.76),(16.63,-18.4,0.52),23),
"along":((-19.6,-17.12,1.75),(-6,-18,0.17),24),
""",
        ),
        str(p),
        "exec",
    )
)
