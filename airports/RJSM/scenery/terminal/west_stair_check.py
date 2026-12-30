"""Check all glTF primitives, including placement and UVs, after the optional stair pass."""

import json
import sys
from pathlib import Path

from xp_walk_check import read

src, out = map(Path, sys.argv[1:])
report = []
for lod, increase in enumerate((360, 120, 0, 0)):
    old, before, _ = read(src, lod)
    new, after, _ = read(out, lod)
    assert old.keys() == new.keys()
    changed = {name for name in old if new[name] != old[name]}
    assert changed == (
        {"StairLight", "TowerLamps", "TowerFloods"} if lod < 2 else set()
    ), changed
    delta = sum(len(after[k]) - len(before[k]) for k in changed)
    assert delta == increase
    report.append(dict(lod=lod, changed=sorted(changed), extra_triangles=delta))
print(json.dumps(report, indent=2))
