# SPDX-License-Identifier: GPL-3.0-or-later
"""Build vegetation-only XML for a separate copy of the MS04 full project."""

import json
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from shapely import Point, Polygon
from shapely.geometry.polygon import orient

from airports.RJSM.export_landside import C, S, xy
from airports.RJSM.export_trials.msfs.parking import footprint
from airports.RJSM.export_trials.shared import require_hash, sums

BASE = "6390051d04da71abe27f401b3a5d0a338be2e14e8fabbdbbe7566d2b8994d5eb"
SCENE = "project/PackageSources/scene/placement.xml"


def region(row, road):
    if set(row) != {"trunk_xy", "boundary_xy"}:
        raise ValueError("Expected trunk_xy and boundary_xy only")
    trunk = Point(row["trunk_xy"])
    area = Polygon(row["boundary_xy"])
    if not area.is_valid or not area.contains(trunk) or not road.contains(area):
        raise ValueError("Check trunk and road coordinates")
    shape = ET.Element("Polygon", version="0.5.0", altitude="0")
    uid = str(uuid5(NAMESPACE_URL, "RJSM/MS05/" + area.normalize().wkt)).upper()
    for name, guid, kind, value in (
        ("UniqueGUID", "359C73E8-06BE-4FB2-ABCB-EC942F7761D0", "GUID", "{" + uid + "}"),
        ("VegetationDensity", "41EFF715-C392-4B31-A457-50A504353A90", "UINT32", "0"),
        ("VegetationFalloff", "E82ABE17-FB4C-4F67-A28C-ED41969AEAD6", "FLOAT32", "0"),
    ):
        ET.SubElement(
            shape, "Attribute", name=name, guid="{" + guid + "}", type=kind, value=value
        )
    for x, y in list(orient(area, sign=1).exterior.coords)[:-1]:
        lon = 141.387777 + (C * x + S * y) / 84512
        lat = 40.696502 + (C * y - S * x) / 111048
        ET.SubElement(shape, "Vertex", lat=f"{lat:.10f}", lon=f"{lon:.10f}")
    back = Polygon([xy(v.get("lon"), v.get("lat")) for v in shape.findall("Vertex")])
    if (
        not back.is_valid
        or not back.contains(trunk)
        or not road.covers(back)
        or back.hausdorff_distance(area) > 0.0001
    ):
        raise ValueError("Coordinate conversion changed mask coverage")
    return shape, back


def prepare(base, request, out):
    require_hash(base / "candidate.zip", BASE)
    with (
        tempfile.TemporaryDirectory() as tmp,
        zipfile.ZipFile(base / "candidate.zip") as z,
    ):
        road = footprint(Path(z.extract("projected/TerminalDrive_asphalt.glb", tmp)))
        src = z.read(SCENE)
    rows = json.loads(request.read_text())
    if not rows or not isinstance(rows, list):
        raise ValueError("No approved polygons")
    regions = []
    additions = []
    for row in rows:
        shape, area = region(row, road)
        if any(area.intersects(other) for other in regions):
            raise ValueError("Overlapping masks")
        regions.append(area)
        ET.indent(shape, level=1)
        additions.append(b"  " + ET.tostring(shape) + b"\n")
    xml = src.replace(b"</FSData>", b"".join(additions) + b"</FSData>")
    if len(ET.fromstring(xml).findall("Polygon")) != 1 + len(rows):
        raise ValueError("Unexpected polygon count")
    out.mkdir()
    (out / "placement.xml").write_bytes(xml)
    (out / "areas.json").write_text(json.dumps([p.area for p in regions]))
    sums(out)


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
