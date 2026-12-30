from pathlib import Path

p = Path(__file__).with_name("views.py")
exec(
    compile(
        p.read_text().replace(
            "views = {",
            """views = {
"outside":((-17.68,-16.61,.42),(-16.61,-15.09,.205),32),
"arrive":((17.68,-16.61,.42),(16.61,-15.09,.205),32),
"inside":((16.04,-13.94,.37),(16.68,-15.1,.16),29),
"route":((-16.65,-18.3,1.61),(-16.65,-15.1,.55),25),
""",
        ),
        str(p),
        "exec",
    )
)
