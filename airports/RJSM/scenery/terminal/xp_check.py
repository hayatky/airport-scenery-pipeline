import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

config, common, variant = map(Path, sys.argv[1:])
settings = json.loads(config.read_text())
center = settings["center_x_m"]
for name, run in (("common", common), ("xp", variant)):
    for i in range(4):
        folder = run / "probe"
        d = json.loads((folder / f"RJSM_Terminal_LOD{i}.gltf").read_text())
        buf = (folder / d["buffers"][0]["uri"]).read_bytes()

        def data(idx, d=d, buf=buf):
            a = d["accessors"][idx]
            view = d["bufferViews"][a["bufferView"]]
            off = a.get("byteOffset", 0) + view.get("byteOffset", 0)
            dtype = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
            assert not view.get("byteStride")
            return np.frombuffer(
                buf,
                dtype,
                count=a["count"] * (3 if a["type"] == "VEC3" else 1),
                offset=off,
            )

        collisions = Counter()
        bridge = []
        maxy = -1e9
        floor = []
        ceiling = []
        verts = 0
        tris = 0
        for node in d["nodes"]:
            key = node["name"].removeprefix("RJSM_Terminal_").split("_LOD")[0]
            if key.startswith(("Link", "Corridor")) or key in (
                "Plinth",
                "Brace",
                "Trestle",
                "Passage",
                "Headstock",
            ):
                bridge.append(key)
            assert "rotation" not in node and "scale" not in node
            for m in d["meshes"][node["mesh"]]["primitives"]:
                assert {"TEXCOORD_0", "NORMAL", "TANGENT"} <= m["attributes"].keys()
                v = (
                    data(m["attributes"]["POSITION"]).reshape(-1, 3)
                    + np.array(node.get("translation", [0, 0, 0]))
                )[:, [0, 2, 1]] * [1, -1, 1]
                ids = data(m["indices"]).reshape(-1, 3)
                verts += len(v)
                tris += len(ids)
                maxy = max(maxy, v[:, 1].max())
                t = v[ids]
                lo, hi = t.min(axis=1), t.max(axis=1)
                within = (
                    (lo[:, :2] < [center + 1.2, 15.25])
                    & (hi[:, :2] > [center - 1.2, settings["inside_y_m"]])
                ).all(axis=1)
                inside = within & (lo[:, 2] < 6.85) & (hi[:, 2] > 4.54)
                if inside.any():
                    collisions[key] += int(inside.sum())
                if (within & (hi[:, 2] < 4.54)).any():
                    floor.append((float(hi[within & (hi[:, 2] < 4.54), 2].max()), key))
                if (within & (lo[:, 2] > 6.85)).any():
                    ceiling.append(
                        (float(lo[within & (lo[:, 2] > 6.85), 2].min()), key)
                    )
        if name == "common":
            assert bridge and maxy >= 44.99
        else:
            assert not bridge and maxy < 22
        if name == "xp" and i < 3:
            assert not collisions, collisions
        print(
            name,
            i,
            "bridges",
            len(bridge),
            "maxY",
            maxy,
            "obstacles",
            dict(collisions),
            "floor",
            max(floor, default=None),
            "top",
            min(ceiling, default=None),
            "verts/tris",
            verts,
            tris,
        )
