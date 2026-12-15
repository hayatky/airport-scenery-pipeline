"""Build a single-atlas animated XP12 OBJ8 from the QA glTFs (already Y-up)."""

import json
import struct
import sys
from collections import defaultdict
from math import asin, degrees
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from targets.xplane12.check_obj import BOUNDS, validate

REF = "sim/graphics/animation/jetways/jw_"
BASE = "RJNW_jetway"
OBJ = BASE + "_11-23.obj"
VPATH = "RJNW/jetways/" + OBJ
GLASS = (0, 0.25, 682 / 2048, 0.5)
REST = degrees(asin(3.8 / 7))


def geometry(work, lod):
    gltf = work / "gltf" / f"RJNW_Jetway_LOD{lod}.gltf"
    doc = json.loads(gltf.read_text(encoding="utf-8"))
    data = gltf.with_suffix(".bin").read_bytes()

    def read(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        offset = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        fmt = struct.Struct(
            "<"
            + {"SCALAR": "1", "VEC2": "2", "VEC3": "3"}[a["type"]]
            + {5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]
        )
        return [
            fmt.unpack_from(data, offset + j * view.get("byteStride", fmt.size))
            for j in range(a["count"])
        ]

    for node in doc["nodes"]:
        if set(node) - {"name", "mesh"}:
            raise ValueError(node)
        name = node["name"].removeprefix("RJNW_Jetway_").removesuffix(f"_LOD{lod}")
        (p,) = doc["meshes"][node["mesh"]]["primitives"]
        vertices = list(
            zip(
                *(
                    read(p["attributes"][k])
                    for k in ("POSITION", "NORMAL", "TEXCOORD_0")
                ),
                strict=True,
            )
        )
        yield name, vertices, [i for (i,) in read(p["indices"])]


def shift(x, y, z):
    return f"ANIM_trans {x} {y} {z} {x} {y} {z}"


def turn(axis, key, lo, hi, offset=0):
    return (
        f"ANIM_rotate {axis} {offset - lo:.7f} {offset - hi:.7f} {lo} {hi} {REF}{key}"
    )


def tree(groups):
    """Bind vertices in rest coordinates. Pivot translations cancel at rest."""
    lines = []

    def draw(*keys):
        for key in keys:
            for first, count in groups.pop(key, []):
                lines.append(f"TRIS {first} {count}")

    def begin(*commands):
        lines.extend(("ANIM_begin", *commands))

    def end():
        lines.append("ANIM_end")

    x, y = "1 0 0", "0 1 0"
    draw("Foundation", "Vestibule")
    if "Curtain" in groups:
        begin(f"ANIM_rotate {y} 30 -30 -60 60 {REF}base_rotation")
        draw("Curtain")
        end()
    begin(turn(y, "base_rotation", -60, 60))
    draw("Rotunda")
    begin(shift(0, 4, -1.3), turn(x, "tunnel_pitch", -8, 8), shift(0, -4, 1.3))
    draw("Inner")
    for segment in ("Middle", "Outer"):
        begin(
            "ANIM_trans_begin " + REF + "tunnel_extension",
            "ANIM_trans_key 10.64 0 0 0.18",
            "ANIM_trans_key 11 0 0 0",
            "ANIM_trans_key 23 0 0 -6",
            "ANIM_trans_end",
        )
        draw(segment)
    begin(shift(0, 4, -11), turn(y, "cabin_rotation", -90, 90), shift(0, -4, 11))
    draw("Cab", "Hood")
    end()
    if "Bogie" in groups:
        begin(f"ANIM_trans 0 -2 0 0 2 0 -2 2 {REF}bogie_elevation")
        draw("Pistons")
        begin(
            shift(0, 1, -8),
            turn(y, "bogie_rotation", -90, 90),
            shift(0, -0.6, 0),
            turn("0 0 -1", "bogie_bogie_tilt", -10, 10),
            shift(0, -0.4, 8),
        )
        draw("Bogie")
        for side in ("left", "right"):
            begin(
                shift(0, 0.4, -8), turn(x, "wheel_" + side, 0, 180), shift(0, -0.4, 8)
            )
            draw("Wheel" + side.title())
            end()
        end()
        end()
    if "StairFlight" in groups:
        begin(
            shift(0, 4, -9.35),
            turn(x, "stairs_angle", -60, 0, -REST),
            shift(0, -4, 9.35),
        )
        draw("StairFlight")
        if "StairCaster" in groups:
            z = -9.35 + (49 - 3.8**2) ** 0.5
            begin(
                shift(0, 0.2, z),
                turn(x, "stairs_bogie_angle", 0, 60, REST),
                shift(0, -0.2, -z),
            )
            draw("StairCaster")
            end()
        end()
    for _ in range(4):
        end()
    if groups:
        raise ValueError(groups)
    return lines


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
    vt, indices, commands, expected = [], [], [], []
    for lod in range(4):
        commands.append(f"ATTR_LOD {BOUNDS[lod]} {BOUNDS[lod + 1]}")
        counts = [0, 0]
        batches = [defaultdict(list), defaultdict(list)]
        for name, vertices, ids in geometry(work, lod):
            is_glass = name.endswith("Glass")
            key = next(
                (k for k in ("Inner", "Middle", "Outer", "Cab") if name.startswith(k)),
                name,
            )
            batches[is_glass][key].append((len(indices), len(ids)))
            counts[is_glass] += len(ids) // 3
            for i in range(0, len(ids), 3):
                indices.extend(len(vt) + j for j in reversed(ids[i : i + 3]))
            for pos, normal, (u, v) in vertices:
                if is_glass:
                    u, v = u * GLASS[2], 0.5 - 0.25 * v
                else:
                    v = 1 - v
                vt.append("VT " + " ".join(f"{a:.8f}" for a in (*pos, *normal, u, v)))
        expected.append((sum(counts), counts[1]))
        for batch in batches:
            if batch:
                commands.extend(tree(batch))
    lines = [
        "I",
        "800",
        "OBJ",
        "",
        f"TEXTURE {BASE}.png",
        f"TEXTURE_NORMAL {BASE}_NML.png",
        f"TEXTURE_LIT {BASE}_LIT.png",
        "NORMAL_METALNESS",
        "GLOBAL_specular 1",
        f"POINT_COUNTS {len(vt)} 0 0 {len(indices)}",
        *vt,
    ]
    for i in range(0, len(indices), 10):
        ids = indices[i : i + 10]
        if len(ids) == 10:
            lines.append("IDX10 " + " ".join(map(str, ids)))
        else:
            lines.extend(f"IDX {j}" for j in ids)
    data = "\n".join([*lines, *commands, ""])
    print(validate(data, folder, BASE, expected=expected, glass_region=GLASS))
    (folder / OBJ).write_text(data, encoding="ascii")
    (folder / "library.txt").write_text(f"A\n800\nLIBRARY\n\nEXPORT {VPATH} {OBJ}\n")
    (folder / "1501.txt").write_text(f"1501 {VPATH}\n")


if __name__ == "__main__":
    export(Path(sys.argv[1]))
