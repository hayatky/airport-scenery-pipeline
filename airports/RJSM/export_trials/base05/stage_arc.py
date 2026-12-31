# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage B from a private copy of the original Arc03 official export."""

import shutil
import sys
import xml.etree.ElementTree as ET
from hashlib import sha256
from pathlib import Path

from stage import stage


def apply(root):
    a = ET.parse(root / "A/PackageSources/scene/placement.xml").getroot()
    b = ET.parse(root / "B.xml").getroot()
    path = root / "project/PackageSources/scene/placement.xml"
    placed = ET.parse(path).getroot()

    def canon(node):
        return ET.canonicalize(ET.tostring(node), strip_text=True)

    if (
        len(a) != 1
        or len(b) != 2
        or len(placed) != 1
        or canon(a[0]) != canon(b[0])
        or canon(b[1]) != canon(placed[0])
    ):
        raise ValueError("Arc A/B mismatch")
    shutil.copyfile(root / "B.xml", path)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    name = "RJSM_B05MainArc"
    src = Path(sys.argv[1]) / name
    if (
        sha256((src / (name + ".blend")).read_bytes()).hexdigest()
        != "040d148ef53bc96da242c87b0728e8cd778e2b75da65ef36e652719dbbac461d"
    ):
        raise ValueError("Arc03 required")
    dest = root / name
    dest.mkdir()
    shutil.copyfile(src / "manifest.json", dest / "manifest.json")
    shutil.copytree(src / "packed", dest / "packed")
    shutil.copytree(src / "official", dest / "official")
    stage(root)
    apply(root)
    print("PASS B")
