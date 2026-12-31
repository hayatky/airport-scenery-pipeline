# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify the stand-alone SouthTone input and its selected glTF output."""

import io
import json
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image


def alpha(source):
    with Image.open(source) as image:
        channel = image.getchannel("A")
        assert channel.getextrema() == (0, 69)
        return channel.size, channel.tobytes()


def check(root, gltf):
    if not __debug__:
        raise RuntimeError
    (row,) = json.loads((root / "projected.json").read_bytes())
    assert row["enabled"] is False and row["asset"] == "RJSM_B05_SouthTone"
    (node,) = ET.parse(root / "project/PackageSources/scene/placement.xml").getroot()
    assert node.tag == "ProjectedMesh" and node.get("drawOrder") == "MARKING"
    (obj,) = node
    assert (
        obj.get("heading") == "185"
        and obj.get("alt") == "0"
        and obj.get("altitudeIsAgl") == "TRUE"
    )
    assert obj.find("LibraryObject").get("name").strip("{}").lower() == row["guid"]
    raw = (root / "projected/SouthTone.glb").read_bytes()
    end = 20 + struct.unpack_from("<I", raw, 12)[0]
    reference = alpha(root / "maps/RJSM_B05_SouthTone_ALBD.png")
    for data, embedded in [
        (json.loads(raw[20:end]), True),
        (json.loads(gltf.read_bytes()), False),
    ]:
        (mesh,) = data["meshes"]
        (prim,) = mesh["primitives"]
        mat = data["materials"][prim["material"]]
        assert (
            mat["alphaMode"] == "BLEND"
            and data["accessors"][prim["indices"]]["count"] == 6
        )
        pbr = mat["pbrMetallicRoughness"]
        assert pbr.get("baseColorFactor", [1] * 4)[3] == 1
        image = data["images"][
            data["textures"][pbr["baseColorTexture"]["index"]]["source"]
        ]
        if embedded:
            view = data["bufferViews"][image["bufferView"]]
            offset = end + 8 + view.get("byteOffset", 0)
            img = io.BytesIO(raw[offset : offset + view["byteLength"]])
        else:
            img = gltf.parent / image["uri"]
        assert alpha(img) == reference
    print("BLEND alpha 0..69 identical", reference[0], gltf.name)


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
