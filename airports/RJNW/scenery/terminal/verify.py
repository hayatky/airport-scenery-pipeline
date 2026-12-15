"""Measure exported ramp-side floor edges, then record the checked placement."""

import json
import struct
from pathlib import Path

from airports.RJNW.scenery._common import coords
from airports.RJNW.scenery._common.workflow import assert_no_personal_paths

HERE = Path(__file__).resolve().parent
CENTER = coords.point("RJNW_Terminal")


def measured_ends(folder, lod):
    gltf = folder / "gltf" / f"RJNW_Terminal_LOD{lod}.gltf"
    data = json.loads(gltf.read_text(encoding="utf-8"))
    ends = {}
    for spot in (3, 4):
        name = (
            f"RJNW_Terminal_Pier{spot}_LOD{lod}"
            if lod < 3
            else "RJNW_Terminal_Silhouette_LOD3"
        )
        node = next(n for n in data["nodes"] if n["name"] == name)
        if set(node).intersection({"matrix", "translation", "rotation", "scale"}):
            raise ValueError(f"Unexpected node transform: {name}")
        (primitive,) = data["meshes"][node["mesh"]]["primitives"]
        acc = data["accessors"][primitive["attributes"]["POSITION"]]
        if acc["componentType"] != 5126 or acc["type"] != "VEC3":
            raise ValueError(name)
        view = data["bufferViews"][acc["bufferView"]]
        buf = (gltf.parent / data["buffers"][view["buffer"]]["uri"]).read_bytes()
        offset = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        pts = [
            struct.unpack_from("<3f", buf, offset + i * view.get("byteStride", 12))
            for i in range(acc["count"])
        ]
        # Blender Z-up -> glTF Y-up, model +Y points towards -Z in glTF.
        if lod == 3:
            target = coords.pier_ends(CENTER)[spot][0]
            pts = [pt for pt in pts if abs(pt[0] - target) < 2.1]
        end = max(p[2] for p in pts)
        xs = [x for x, z, b in pts if abs(b - end) < 0.0001 and abs(z - 4.0) < 0.0001]
        if abs(max(xs) - min(xs) - 3.8) > 0.001:
            raise ValueError(name)
        ends[spot] = ((max(xs) + min(xs)) / 2, -end)
    return ends


def verify_lighting(folder, lod, data):
    """Sample the exported texture at triangle centroids, including rear caps."""
    import numpy as np
    from PIL import Image

    buf = (folder / data["buffers"][0]["uri"]).read_bytes()

    def read(index):
        acc = data["accessors"][index]
        view = data["bufferViews"][acc["bufferView"]]
        dtype = np.dtype({5126: "<f4", 5123: "<u2", 5125: "<u4"}[acc["componentType"]])
        width = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[acc["type"]]
        return np.ndarray(
            (acc["count"], width),
            dtype,
            buf,
            offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0),
            strides=(view.get("byteStride", width * dtype.itemsize), dtype.itemsize),
        )

    results = {}
    for name in ("Satoyama", "Noto", "ParkingTruss", "SlidingDoors", "ParkingRoof"):
        label = f"RJNW_Terminal_{name}_LOD{lod}"
        node = next(n for n in data["nodes"] if n["name"] == label)
        (primitive,) = data["meshes"][node["mesh"]]["primitives"]
        tri = read(primitive["indices"]).reshape(-1, 3)
        xyz = read(primitive["attributes"]["POSITION"])[tri]
        uv = read(primitive["attributes"]["TEXCOORD_0"])[tri]
        if name in ("ParkingRoof", "ParkingTruss"):
            scale = np.linalg.norm(
                uv - np.roll(uv, 1, axis=1), axis=-1
            ) / np.linalg.norm(xyz - np.roll(xyz, 1, axis=1), axis=-1)
            ratio = float((scale.max(axis=1) / scale.min(axis=1)).max())
            if not 1 <= ratio < 1.001:
                raise ValueError(f"Stretched walkway UV: {label}")
            results[name + "_max_uv_ratio"] = ratio
            if name == "ParkingRoof":
                continue
        mat = data["materials"][primitive["material"]]
        texture = data["textures"][mat["emissiveTexture"]["index"]]
        with Image.open(folder / data["images"][texture["source"]]["uri"]) as im:
            px, py = (uv.mean(axis=1) * im.size).astype(int).T
            lit = np.asarray(im)[py, px, :3].max(axis=1) > 0
        if name in ("Satoyama", "Noto"):
            # glTF +Z points toward the apron.
            front = (xyz[:, :, 2] * (-1 if name == "Satoyama" else 1) > 19.8).all(
                axis=1
            )
            if not front.any() or not np.array_equal(lit, front):
                raise ValueError(f"Incorrect letter emission: {label}")
            results[name + "_lit_front_triangles"] = int(front.sum())
        else:
            z = xyz[:, :, 1]
            mask = (
                z.min(axis=1) < 4
                if name == "ParkingTruss"
                else (z.min(axis=1) > 1.05) & (z.max(axis=1) < 1.15)
            )
            if (
                not mask.any()
                or lit[mask].any()
                or (name == "ParkingTruss" and not lit.any())
            ):
                raise ValueError(f"Incorrect emission: {label}")
            results[name + "_lit_column_or_decal_triangles"] = int(lit[mask].sum())
    return results


def record(folder):
    folder = Path(folder)
    report = json.loads((folder / "qa.json").read_text(encoding="utf-8"))
    report.update(
        {
            "asset": "RJNW_Terminal",
            "verified_in_sim": False,
            "run": folder.name,
            "profile": "showcase_terminal",
        }
    )
    for label, path in (("build", folder), ("edit_test", folder / "edit_test")):
        assert_no_personal_paths(path / "RJNW_Terminal.blend")
        lods = json.loads((path / "qa.json").read_text(encoding="utf-8"))["lods"]
        exports = json.loads((path / "export.json").read_text(encoding="utf-8"))
        if len(lods) != 4 or len(exports) != 4:
            raise ValueError(label)
        report[label] = {"passed": True, "personal_paths": 0, "lods": {}}
        for i, (key, details) in enumerate(sorted(lods.items())):
            m = details["metrics"]
            if (
                not details["passed"]
                or details["errors"]
                or details["warnings"]
                or m["boundary_edges"]
            ):
                raise ValueError(key)
            gltf = json.loads(
                (path / "gltf" / f"RJNW_Terminal_LOD{i}.gltf").read_text(
                    encoding="utf-8"
                )
            )
            if any(
                Path(image["uri"]).is_absolute()
                or not (path / "gltf" / image["uri"]).is_file()
                for image in gltf["images"]
            ):
                raise ValueError("Non-portable glTF image")
            if exports[i]["samplers"] != [{"magFilter": 9729, "minFilter": 9987}]:
                raise ValueError("Unexpected texture sampling")
            report[label]["lods"][key] = dict(
                passed=True,
                triangles=m["evaluated_triangles"],
                boundary_edges=m["boundary_edges"],
                errors=[],
                warnings=[],
                **exports[i],
            )
            if i < 2:
                report[label]["lods"][key]["lighting_and_uv"] = verify_lighting(
                    path / "gltf", i, gltf
                )
            ends = measured_ends(path, i)
            report[label]["lods"][key]["end_xy_m"] = ends
            report[label]["lods"][key]["pier_floor_m"] = 4.0
            report[label]["lods"][key]["pivot_error_m"] = coords.verify_piers(
                CENTER, ends
            )
            if max(report[label]["lods"][key]["pivot_error_m"].values()) >= 0.01:
                raise ValueError("Pier pivot error reaches 1 cm")
    coords.update_placement(
        HERE / "manifest.json", CENTER, ends=measured_ends(folder, 0)
    )
    (HERE / "qa.json").write_text(json.dumps(report, indent=2) + "\n")
