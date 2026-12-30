# /// script
# dependencies = ["numpy","shapely>=2.1","pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate visible texels in world space against the 2048 gate and native UVs."""

import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely import contains_xy, union_all

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ms04"))
from geometry import read

base, full, out = map(Path, sys.argv[1:])
dest = out / "msfs"
gate, aisle = "P2Gate_asphalt", "P2Aisles_asphalt"
original = read(base, gate, 8)
strip = read(dest, gate)
inside = read(dest, aisle, 8)
original_union = union_all([original, read(base, aisle, 8)])
new_union = union_all([strip, inside])
diff = new_union.symmetric_difference(original_union).area
assert (
    diff < 0.0001
    and inside.intersection(strip).area < 0.0001
    and strip.difference(original).area < 0.0001
)
assert original.equals(read(full, gate))
assert not (dest / "projected/P2Link.glb").exists()
print("footprint diff m2", diff, "strip m2", strip.area)


def files(p):
    return {
        k.relative_to(p)
        for k in p.rglob("*")
        if k.is_file() and "probe" not in k.parts and "__pycache__" not in k.parts
    }


assert files(dest) - files(base) == {
    Path(f"maps/RJSM_A01_edge07_{s}.png") for s in ("ALBD", "COMP", "NORM")
}
assert {
    str(k) for k in files(base) if (base / k).read_bytes() != (dest / k).read_bytes()
} == {"projected.json", f"projected/{gate}.glb", f"projected/{aisle}.glb"}


def data(p):
    return json.loads((p / "projected.json").read_text())


assert len(data(dest)) == 5 and len(list((dest / "probe").rglob("*.gltf"))) == 9
for x, y in zip(data(base), data(dest), strict=True):
    for key in x.keys() - {"vertices", "triangles", "material"}:
        assert x[key] == y[key]
print("triangles", *[sum(r["triangles"] for r in data(p)) for p in [base, dest]])
raw = (dest / "projected" / f"{gate}.glb").read_bytes()
length = struct.unpack_from("<I", raw, 12)[0]
doc = json.loads(raw[20 : 20 + length])
(prim,) = doc["meshes"][0]["primitives"]


def attr(name, count):
    acc = doc["accessors"][prim["attributes"][name]]
    view = doc["bufferViews"][acc["bufferView"]]
    return np.frombuffer(
        raw,
        dtype="<f4",
        offset=28 + length + view["byteOffset"] + acc.get("byteOffset", 0),
        count=acc["count"] * count,
    ).reshape((-1, count))


pos = attr("POSITION", 3)
uv = attr("TEXCOORD_0", 2)
assert np.max(abs((pos[:, [0, 2]] - [92.4375, 148]) / [8, 4] - uv)) < 1e-6
assert np.allclose(attr("TANGENT", 4)[:, 0], 1)
for i in doc["images"]:
    view = doc["bufferViews"][i["bufferView"]]
    start = 28 + length + view["byteOffset"]
    assert struct.unpack_from(">II", raw, start + 16) == (1024, 512)
y, x = np.mgrid[:1440, :1440]
wx = 89 + (x + 0.5) / 128
wy = -140 - (y + 0.5) / 128
mask = contains_xy(strip, wx, wy)
interior = contains_xy(original, wx, wy) & ~mask
print("strip / inner samples", mask.sum(), interior.sum())
for suffix in ["ALBD", "NORM", "COMP"]:

    def sample(folder, material, ox, oy, suffix=suffix):
        a = np.asarray(
            Image.open(folder / "maps" / f"RJSM_A01_{material}_{suffix}.png").convert(
                "RGB"
            )
        )
        return a[(y + oy) % a.shape[0], (x + ox) % a.shape[1]]

    original_color = sample(full, "apronedge", 128, 512)
    native = sample(base, "asphalt", 128, 512)
    lite = sample(dest, "edge07", -440, 0)
    assert np.array_equal(original_color[mask], lite[mask])
    print(
        suffix,
        "strip max error 0, inside max error",
        np.abs(original_color[interior].astype(int) - native[interior]).max(),
    )
    if suffix == "ALBD":
        assert np.array_equal(original_color[interior], native[interior])
        print(
            "uniform asphalt vs gate MAE",
            np.abs(native[mask].astype(int) - lite[mask]).mean(),
        )
        # Native 128 px/m crop; include the existing drain in all three frames.
        drain = contains_xy(read(base, "GateChannel_gutter"), wx, wy)
        tile = np.asarray(
            Image.open(base / "maps/RJSM_A01_gutter_ALBD.png").convert("RGB")
        )
        overlay = tile[
            ((-wy / 0.8 % 1) * tile.shape[0]).astype(int),
            ((wx / 0.8 % 1) * tile.shape[1]).astype(int),
        ]
        sheet = Image.new("RGB", (1440, 515), "#142431")
        draw = ImageDraw.Draw(sheet)
        for j, (img, label) in enumerate(
            [
                (native, "MS04   /   asphalt"),
                (original_color, "Margin06   /   2048 x 2048"),
                (np.where(mask[:, :, None], lite, native), "Gate07   /   1024 x 512"),
            ]
        ):
            pixels = np.where(
                drain[:, :, None],
                overlay,
                np.where((mask | interior)[:, :, None], img, 60),
            )
            sheet.paste(Image.fromarray(pixels[930:1380, 580:1050]), (j * 480 + 5, 55))
            draw.text((j * 480 + 16, 14), label, font=ImageFont.load_default(size=23))
        sheet.save(out / "compare.png")
for p, k in [(full, "apronedge"), (dest, "edge07")]:
    sizes = [
        (p / "maps" / f"RJSM_A01_{k}_{s}.png").stat().st_size
        for s in ("ALBD", "COMP", "NORM")
    ]
    print(k, sizes, sum(sizes))
