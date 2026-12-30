# /// script
# dependencies = ["numpy", "shapely>=2.1"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify all non-shoulder assets remain unchanged and no new surface is covered."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ms04"))
from geometry import read

src, out = map(Path, sys.argv[1:])


def files(p):
    return {
        f.relative_to(p)
        for f in p.rglob("*")
        if f.is_file() and "probe" not in f.parts and "__pycache__" not in f.parts
    }


a, b = src / "p1/msfs", out / "p1/msfs"
assert files(a) == files(b)
changes = {str(k) for k in files(a) if (a / k).read_bytes() != (b / k).read_bytes()}
print("changed", sorted(changes))
assert changes == {
    "projected/P1Margin.glb",
    *[f"maps/RJSM_F02_shoulder_{s}.png" for s in ("ALBD", "NORM", "COMP")],
}
old, new = [read(d, "P1Margin") for d in (a, b)]
assert new.is_valid and new.difference(old).area < 0.0001
assert new.intersection(read(src / "access/msfs", "TerminalDrive_asphalt")).area < 0.001
assert new.intersection(read(b, "Loop_asphalt")).area < 0.001
assert len(list((b / "probe").rglob("*.gltf"))) == len(
    list((b / "projected").glob("*.glb"))
)
print(
    "area removed", old.difference(new).area, "max setback", old.hausdorff_distance(new)
)
a, b = src / "p2-native/msfs", out / "p2-native/msfs"
gate, updated = [read(d, "P2Gate_asphalt") for d in (a, b)]
assert gate.equals(updated) and not (b / "projected/P2Link.glb").exists()
expected = json.loads((a / "projected.json").read_text())
expected[0].update(
    asset="RJSM_A01_P2Gate_apronedge", material="apronedge", texture_repeat_m=16
)
assert json.loads((b / "projected.json").read_text()) == expected
expected_paths = {
    str(k).replace("P2Gate_asphalt", "P2Gate_apronedge")
    if k.suffix == ".xml"
    else str(k)
    for k in files(a)
}
assert set(map(str, files(b))) - expected_paths == {
    f"maps/RJSM_A01_apronedge_{s}.png" for s in ("ALBD", "COMP", "NORM")
}
for k in files(a):
    if str(k) == "projected.json":
        continue
    if k.suffix == ".xml":
        other = b / str(k).replace("P2Gate_asphalt", "P2Gate_apronedge")
        assert other.read_text() == (a / k).read_text().replace(
            "P2Gate_asphalt", "P2Gate_apronedge"
        )
    elif k.name != "P2Gate_asphalt.glb":
        assert (a / k).read_bytes() == (b / k).read_bytes()
assert len(list((b / "probe").rglob("*.gltf"))) == len(
    list((b / "projected").glob("*.glb"))
)
print("P2 exterior difference m2", gate.symmetric_difference(updated).area)
