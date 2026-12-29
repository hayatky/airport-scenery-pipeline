# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify rigid jetway canopy panels on the final exported nodes."""

import json

PANELS = {
    "LeftLower": "Hood_Left_Deployment",
    "RightLower": "Hood_Right_Deployment",
    "LeftUpper": "Hood_Left_Bend",
    "RightUpper": "Hood_Right_Bend",
    "Roof": "Hood_Top_Vertical",
}


def validate_panels(doc, asset, lod):
    nodes = doc["nodes"]
    for panel, bone in PANELS.items():
        name = f"{asset}_Hood_{panel}_LOD{lod}"
        (i,) = [i for i, n in enumerate(nodes) if n.get("name") == name]
        parents = [n["name"] for n in nodes if i in n.get("children", [])]
        if parents != [bone] or "mesh" not in nodes[i] or "skin" in nodes[i]:
            raise ValueError(f"Expected rigid {name} under {bone}")


def check_panels(work, cfg):
    asset = cfg["asset"]
    model = work / cfg["msfs_movable_jetway"]["simobject_dir"] / "model"
    for lod in range(3):
        path = model / f"{asset}_LOD{lod}.gltf"
        validate_panels(json.loads(path.read_text(encoding="utf-8")), asset, lod)
