# /// script
# dependencies = ["numpy", "pillow", "shapely>=2.1"]
# ///
"""Prepare mutually exclusive MS02 test inputs from the self-contained MS01 folder."""

import json
import shutil
import struct
import sys
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image
from shapely import (
    Polygon,
    constrained_delaunay_triangles,
    get_parts,
    orient_polygons,
    union_all,
)

src, dest, packs = map(Path, sys.argv[1:])
dest.mkdir()


def load(name):
    return json.loads((src / (name + ".json")).read_text())


def read(name):
    data = (src / "projected" / (name + ".glb")).read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + n])
    assert (
        doc["nodes"][0]
        .keys()
        .isdisjoint({"translation", "rotation", "matrix", "scale"})
    )

    def arr(idx, fmt):
        a = doc["accessors"][idx]
        v = doc["bufferViews"][a["bufferView"]]
        offset = 28 + n + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.ndarray(
            (a["count"],),
            dtype=fmt,
            buffer=data,
            offset=offset,
            strides=(v.get("byteStride", np.dtype(fmt).itemsize),),
        )

    prim = doc["meshes"][0]["primitives"][0]
    xyz = arr(prim["attributes"]["POSITION"], "(3,)<f4").astype(float)
    assert np.all(xyz[:, 1] == 0)
    idx = prim["indices"]
    faces = arr(
        idx,
        {5123: "<u2", 5125: "<u4", 5121: "u1"}[doc["accessors"][idx]["componentType"]],
    ).reshape(-1, 3)
    return union_all([Polygon(t) for t in (xyz[:, [0, 2]] * [1, -1])[faces]])


rows = load("projected")
ground = {
    r["name"]: read(r["name"])
    for r in rows
    if r["priority"] == 0 or r["name"] == "Access_asphalt"
}
(dest / "base.json").write_text(
    json.dumps({k: v.__geo_interface__ for k, v in ground.items()})
)
base = union_all(list(ground.values()))
south = Polygon(
    [
        (-14, -105),
        (-18, -89),
        (-12, -86),
        (1, -85),
        (2, -89),
        (4, -93),
        (8, -99),
        (11, -105),
        (-5, -105),
        (-10, -105.5),
    ]
)
west = Polygon(
    [
        (-154, -45),
        (-157.10, -45),
        (-157.96, -48),
        (-158.02, -51),
        (-157.40, -57),
        (-156.54, -62),
        (-155.52, -68),
        (-154.44, -71),
        (-152, -71),
    ]
)


def clean(shape):
    return max(get_parts(shape.difference(base)), key=lambda a: a.area).simplify(0.0001)


sw = [clean(south), clean(west)]
gate = ground["P2Gate_asphalt"]
a, b = (
    min(gate.exterior.coords, key=lambda p: p[1]),
    max(gate.exterior.coords, key=lambda p: p[0]),
)
a, b = map(np.array, sorted([a, b]))
u = (b - a) / np.linalg.norm(b - a)
v = np.array([u[1], -u[0]])
mid = (a + b) / 2
link = Polygon(
    [
        a,
        b,
        mid + v * 4 + u * 2.45,
        mid + v * 8.2 + u * 0.70,
        mid + v * 8.2 - u * 6.6,
        mid + v * 4 - u * 4.55,
    ]
)
assert link.is_valid and link.intersection(base).area < 0.001


def material(path):
    for suffix in ["ALBD", "COMP", "NORM"]:

        def data(k, suffix=suffix):
            return np.array(
                Image.open(src / "maps" / (k + "_" + suffix + ".png")).convert("RGBA"),
                dtype=float,
            )

        dark = data("RJSM_F02_asphalt")
        warm = data("RJSM_A01_gravel")
        h, _w = dark.shape[:2]
        t = np.linspace(1, 0, h)[:, None, None]
        mix = 0.06 + 0.72 * t * t * (3 - 2 * t)
        merged = dark * (1 - mix) + warm * mix
        if suffix == "NORM":
            vec = merged[:, :, :3] - 127.5
            merged[:, :, :3] = 127.5 + 127.5 * vec / np.linalg.norm(
                vec, axis=2, keepdims=True
            )
        Image.fromarray(np.clip(merged, 0, 255).astype("uint8")).save(
            path / ("RJSM_MS02_margin_" + suffix + ".png")
        )


shutil.copytree(
    packs / "access/msfs", dest / "access/msfs", ignore=shutil.ignore_patterns("probe")
)


for islink, shapes in [(False, sw), (True, [link])]:
    name = "P2Link" if islink else "P1Margin"
    asset = "RJSM_A01_P2Link_asphalt" if islink else "RJSM_MS02_P1Margin_margin"
    material_name = "asphalt" if islink else "margin"
    key = "p2" if islink else "p1"
    target = dest / key / "msfs"
    shutil.copytree(
        packs / key / "msfs", target, ignore=shutil.ignore_patterns("probe")
    )
    assert (target / "export_projected.py").read_bytes() == (
        Path(__file__).resolve().parents[3] / "export_projected.py"
    ).read_bytes()
    lib = Path("project/PackageSources/modelLib")
    projected = json.loads((target / "projected.json").read_text())
    street = json.loads((target / "street.json").read_text())
    items = json.loads((target / "furniture.json").read_text())
    xml = target / "project/PackageSources/scene/placement.xml"
    scene = ET.parse(xml)
    root = scene.getroot()
    if not islink:
        material(target / "maps")
    triangles = []
    for i, shape in enumerate(shapes):
        assert shape.is_valid and shape.intersection(base).area < 0.001
        tri = [
            list(t.exterior.coords)[:3]
            for t in get_parts(orient_polygons(constrained_delaunay_triangles(shape)))
            if t.area > 1e-6
        ]
        assert (
            union_all([Polygon(t) for t in tri]).symmetric_difference(shape).area
            < 0.001
        )
        for t in tri:

            def uv(x, y, i=i, islink=islink):
                if islink:
                    return [x / 8, y / 8]
                if i:
                    return [
                        y / 8,
                        0.05
                        + 0.88 * (-157.34943 - 0.110437 * (y + 43.00251) - x) / 1.85,
                    ]
                return [-y / 8, 0.04 + 0.92 * (x + 16) / 24.5]

            triangles.append([[x, y, *uv(x, y)] for x, y in t])
        print(name, shape.bounds, shape.area, len(tri))
    guid = str(uuid.uuid5(uuid.NAMESPACE_URL, asset))
    tag = "{" + guid.upper() + "}"
    row = dict(
        rows[0],
        name=name,
        asset=asset,
        layer=name,
        guid=guid,
        material=material_name,
        triangles=len(triangles),
        vertices=len({tuple(v) for t in triangles for v in t}),
    )
    projected.append(row)
    node = ET.fromstring(ET.tostring(root.find("ProjectedMesh")))
    node.set("displayName", asset)
    node.set("priority", "0")
    node.find(".//LibraryObject").set("name", tag)
    root.append(node)
    assert len(root.findall("SceneryObject")) == len(items) and len(
        root.findall("ProjectedMesh")
    ) == len(projected)
    scene.write(xml, encoding="utf-8", xml_declaration=True)
    model = ET.Element("ModelInfo", version="1.1", guid=tag)
    ET.SubElement(
        ET.SubElement(model, "LODS"), "LOD", minSize="0", ModelFile=asset + "_LOD0.gltf"
    )
    (target / lib / asset).mkdir()
    ET.ElementTree(model).write(
        target / lib / asset / (asset + ".xml"), encoding="utf-8", xml_declaration=True
    )
    for key, content in [
        ("projected", projected),
        ("street", street),
        ("furniture", items),
        ("../triangles", triangles),
    ]:
        (target / (key + ".json")).write_text(json.dumps(content, indent=2))
