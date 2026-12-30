"""Check both lamp rows and compare all other exported primitives with the input."""

import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from xp_walk_check import read

lights = {"Diffusers", "Recesses"}


def inspect_lights(geometry, key):
    boxes = geometry[key].reshape(-1, 36, 3)
    lo, hi = boxes.min(1), boxes.max(1)
    centers = (lo + hi) / 2
    hits = {}
    for name, tri in geometry.items():
        if name in lights or name == "Ceiling":
            continue
        bottom, top = tri.min(1), tri.max(1)
        if top[:, 2].max() < lo[:, 2].min() or bottom[:, 2].min() > hi[:, 2].max():
            continue
        count = sum(
            np.any(np.all((bottom < v - 1e-5) & (top > u + 1e-5), 1))
            for u, v in zip(lo, hi, strict=True)
        )
        if count:
            hits[name] = int(count)
    return dict(
        count=len(boxes),
        overlaps=hits,
        area_m2=round(float((hi - lo)[:, :2].prod(1).sum()), 4),
    ), [(round(float(x), 3), round(float(y), 3)) for x, y, _ in centers]


def metadata(folder, i):
    scene = json.loads((folder / f"probe/RJSM_Terminal_LOD{i}.gltf").read_text())
    primitives = [p for mesh in scene["meshes"] for p in mesh["primitives"]]
    return dict(
        vertices=sum(
            scene["accessors"][p["attributes"]["POSITION"]]["count"] for p in primitives
        ),
        primitives=len(primitives),
        materials=len(scene["materials"]),
    ), [scene.get(k) for k in ("materials", "textures", "images", "samplers")]


def check(src, dst, i):
    old, a, _ = read(src, i)
    new, b, _ = read(dst, i)
    assert old.keys() == new.keys()
    changed = {k for k in old if old[k] != new[k]}
    assert changed == (lights if i < 2 else set()), changed
    before, ma = metadata(src, i)
    after, mb = metadata(dst, i)
    assert ma == mb and before["primitives"] == after["primitives"]
    report = dict(
        lod=i,
        before=before,
        after=after,
        changed=sorted(changed),
        unchanged=len(new) - len(changed),
    )
    if i < 2:
        for key in sorted(lights):
            initial, points = inspect_lights(a, key)
            final, result = inspect_lights(b, key)
            # Retain each X, including the gap left by the XP portal.
            expected = [
                (x, {13.3: 12.72, 10.22: 8.81}[y]) for x, y in points if y != 7.14
            ]
            assert Counter(result) == Counter(expected) and not final["overlaps"], (
                key,
                final,
            )
            assert len(points) - len(result) == 11
            report[key] = dict(before=initial, after=final)
        assert before["vertices"] - after["vertices"] == 528
    else:
        assert before == after
    return report


if __name__ == "__main__":
    source, output = map(Path, sys.argv[1:])
    print(json.dumps([check(source, output, i) for i in range(4)], indent=2))
