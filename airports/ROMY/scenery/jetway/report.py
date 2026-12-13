# SPDX-License-Identifier: GPL-3.0-or-later
"""Summarize inspected geometry and the actual glTF accessors after review."""

import json


def read(path):
    return json.loads(path.read_text())


def summarize(here, work, version):
    config = read(here / "manifest.json")
    baseline = read(here / "spec.json")["baseline"]["triangles"]
    copies = len(config.get("instances", [config["placement"]]))
    staging = read(work / "msfs2024/staging.json")
    rows = []
    for i in range(4):
        report = read(work / f"qa-lod{i}.json")
        edited = read(work / f"edit_test/qa-lod{i}.json")
        m = report["metrics"]
        doc = read(work / f"gltf/{config['asset']}_LOD{i}.gltf")
        vertices = triangles = glass = 0
        for mesh in doc["meshes"]:
            for prim in mesh["primitives"]:
                vertices += doc["accessors"][prim["attributes"]["POSITION"]]["count"]
                count = doc["accessors"][prim["indices"]]["count"] // 3
                triangles += count
                if doc["materials"][prim["material"]]["name"].endswith("_Glass"):
                    glass += count
        if vertices != staging["vertices"][i] or triangles != m["evaluated_triangles"]:
            raise ValueError(f"LOD{i}: glTF and QA metrics differ")
        rows.append(
            dict(
                lod=i,
                triangles=triangles,
                glass_triangles=glass,
                vertices=m["evaluated_vertices"],
                gltf_vertices=vertices,
                materials=len(m["materials"]),
                boundary_edges=m["boundary_edges"],
                reduction_percent=round(100 * (1 - copies * triangles / baseline), 3),
                passed=report["passed"],
                errors=len(report["errors"]),
                warnings=len(report["warnings"]),
                degenerate_uv_meshes=len(m["degenerate_uv_meshes"]),
                edit_passed=edited["passed"] and not edited["warnings"],
            )
        )
    result = dict(
        blender=version,
        exporter=doc["asset"]["generator"],
        baseline_triangles=baseline,
        instance_count=copies,
        lods=rows,
        edit=read(work / "edit_test/edit.json"),
        official_export=staging["official"],
        sdk_built=staging["sdk_built"],
        verified_in_sim=staging["verified_in_sim"],
    )
    (here / "qa.json").write_text(json.dumps(result, indent=2) + "\n")
