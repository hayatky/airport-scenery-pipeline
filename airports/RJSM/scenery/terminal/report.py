"""Compare the authoring file and independent edit at glTF buffer level."""

import json
import struct
import sys
from pathlib import Path

from PIL import Image, ImageStat

root = Path(sys.argv[1])


def inspect(run):
    folder = run / "probe"
    results = []
    for i in range(4):
        doc = json.loads((folder / f"RJSM_Terminal_LOD{i}.gltf").read_text())
        entries = [p for mesh in doc["meshes"] for p in mesh["primitives"]]
        assert all(
            {"TANGENT", "TEXCOORD_0", "NORMAL"} <= p["attributes"].keys()
            for p in entries
        )
        assert len(doc["samplers"]) == 1
        results.append(
            dict(
                vertices=sum(
                    doc["accessors"][p["attributes"]["POSITION"]]["count"]
                    for p in entries
                ),
                primitives=len(entries),
            )
        )
        if i == 0:
            lod0 = doc

    def node(name):
        return next(
            n for n in lod0["nodes"] if n["name"] == f"RJSM_Terminal_{name}_LOD0"
        )

    def attribute(name, key):
        idx = lod0["meshes"][node(name)["mesh"]]["primitives"][0]["attributes"][key]
        return lod0["accessors"][idx]

    axis = attribute("Jambs", "POSITION")
    uv = attribute("Fascia", "TEXCOORD_0")
    view = lod0["bufferViews"][uv["bufferView"]]
    data = (folder / lod0["buffers"][view["buffer"]]["uri"]).read_bytes()
    offset = view.get("byteOffset", 0) + uv.get("byteOffset", 0)
    u = struct.unpack_from("<f", data, offset)[0]
    return results, [
        axis["max"][2] - axis["min"][2],
        node("Letters2I")["translation"][1],
        u,
    ]


stats, base = inspect(root)
edit_stats, edit = inspect(root.parent / ("edit-" + root.name))
assert all(
    abs(a - b) < 1e-5
    for a, b in zip(edit, [base[0] * 1.2, base[1] + 0.25, base[2] + 0.25], strict=True)
)


def exposure(folder):
    out = {}
    for name, region in {
        "shutter": (262, 331, 336, 380),
        "pillar": (253, 315, 257, 381),
        "lamp": (270, 300, 307, 304),
        "lounge": (246, 220, 271, 246),
        "letters": (510, 130, 730, 171),
    }.items():
        crop = Image.open(folder / "front-night.png").convert("L").crop(region)
        out[name] = round(ImageStat.Stat(crop).mean[0], 2)
    return out


report = dict(lod=stats, base=base, edit=edit, verified_in_sim=False)
if len(sys.argv) == 3:
    report.update(before=exposure(Path(sys.argv[2])), after=exposure(root))
print(json.dumps(report, indent=2))
