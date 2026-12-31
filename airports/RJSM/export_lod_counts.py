# SPDX-License-Identifier: GPL-3.0-or-later
"""Report facility glTF per-primitive POSITION totals and check local index bounds."""

import argparse
import json
import struct
from collections import Counter
from pathlib import Path
from urllib.parse import unquote


def inspect(path):
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    buffers = {}
    positions = set()
    widths = Counter()
    vertices = indices = peak = 0
    for mesh in doc["meshes"]:
        for p in mesh["primitives"]:
            if p.get("mode", 4) != 4:
                raise ValueError("Expected TRIANGLES")
            attrs = p["attributes"]
            pos = attrs["POSITION"]
            positions.add(pos)
            count = doc["accessors"][pos]["count"]
            if not count or any(
                doc["accessors"][attrs[k]]["count"] != count
                for k in ("NORMAL", "TANGENT", "TEXCOORD_0")
            ):
                raise ValueError("Vertex attribute mismatch")
            vertices += count
            a = doc["accessors"][p["indices"]]
            if (
                a["type"] != "SCALAR"
                or "sparse" in a
                or not a["count"]
                or a["count"] % 3
            ):
                raise ValueError("Expected indexed triangles")
            fmt = "<" + {5121: "B", 5123: "H", 5125: "I"}[a["componentType"]]
            size = struct.calcsize(fmt)
            view = doc["bufferViews"][a["bufferView"]]
            ident = view["buffer"]
            if ident not in buffers:
                file = (path.parent / unquote(doc["buffers"][ident]["uri"])).resolve()
                if file.parent != path.resolve().parent:
                    raise ValueError("Expected adjacent binary")
                buffers[ident] = file.read_bytes()
            data = buffers[ident]
            stride = view.get("byteStride", size)
            start = view.get("byteOffset", 0)
            offset = start + a.get("byteOffset", 0)
            end = offset + stride * (a["count"] - 1) + size
            if stride < size or not 0 <= start <= offset < end <= start + view[
                "byteLength"
            ] <= len(data):
                raise ValueError("Index range outside buffer view")
            highest = max(
                struct.unpack_from(fmt, data, offset + j * stride)[0]
                for j in range(a["count"])
            )
            if highest >= count:
                raise ValueError(
                    f"Index {highest} exceeds local POSITION range 0..{count - 1}"
                )
            peak = max(peak, highest)
            indices += a["count"]
            widths[size * 8] += 1
    if not indices:
        raise ValueError("Empty LOD")
    return dict(
        position_sum=vertices,
        distinct_position_accessors_sum=sum(
            doc["accessors"][i]["count"] for i in positions
        ),
        index_count=indices,
        triangles=indices // 3,
        max_local_index=peak,
        primitives_by_index_bits=dict(widths),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument(
        "--asset",
        default="RJSM_Terminal",
        help="Filename prefix before _LOD (default: RJSM_Terminal)",
    )
    args = cli.parse_args()
    print(
        json.dumps(
            [
                dict(lod=i, **inspect(args.folder / f"{args.asset}_LOD{i}.gltf"))
                for i in range(4)
            ],
            indent=2,
        )
    )
