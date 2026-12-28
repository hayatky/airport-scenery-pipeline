"""Build a single-atlas animated XP12 OBJ8 from the QA glTFs (already Y-up)."""

import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from targets.xplane12.check_obj import validate as validate
from targets.xplane12.jetway import REF as REF
from targets.xplane12.jetway import write_obj

BASE = "RJNW_jetway"
OBJ = BASE + "_11-23.obj"
VPATH = "RJNW/jetways/" + OBJ
GLASS = (0, 0.25, 682 / 2048, 0.5)


def export(work):
    folder = work / "xp12"
    folder.mkdir(exist_ok=True)
    for suffix in ("", "_LIT", "_NML"):

        def sheet(role, suffix=suffix):
            return Image.open(
                work / "packed/xplane12" / f"T_RJNW_Jetway_{role}{suffix}.png"
            )

        with sheet("Opaque") as im, sheet("Glass") as glass:
            im = im.convert("RGBA")
            im.paste(glass.convert("RGBA").resize((682, 512)), (0, 1024))
            im.save(folder / (BASE + suffix + ".png"))
    write_obj(work, folder, "RJNW_Jetway", BASE, OBJ, GLASS, remap_glass=True)
    (folder / "library.txt").write_text(f"A\n800\nLIBRARY\n\nEXPORT {VPATH} {OBJ}\n")
    (folder / "1501.txt").write_text(f"1501 {VPATH}\n")


if __name__ == "__main__":
    export(Path(sys.argv[1]))
