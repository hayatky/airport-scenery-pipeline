# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the West replacement only after validating its A-only polygon."""

import xml.etree.ElementTree as ET
from pathlib import Path

from stage import stage


def apply(root):
    a = ET.parse(root / "A/PackageSources/scene/placement.xml").getroot()
    b = ET.parse(root / "B.xml").getroot()
    path = root / "project/PackageSources/scene/placement.xml"
    single = ET.parse(path).getroot()

    def canon(p):
        return ET.canonicalize(ET.tostring(p), strip_text=True)

    if (
        [x.tag for x in b] != ["Polygon", "SceneryObject"]
        or len(a) != 1
        or len(single) != 1
        or canon(a[0]) != canon(b[0])
        or canon(single[0]) != canon(b[1])
    ):
        raise ValueError("West polygon or placement mismatch")
    path.write_bytes((root / "B.xml").read_bytes())


if __name__ == "__main__":
    d = Path(__file__).resolve().parent
    stage(d)
    apply(d)
    print("PASS West B")
