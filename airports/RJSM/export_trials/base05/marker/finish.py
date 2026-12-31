# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify diagnostic geometry and copy only approved simulator inputs."""

import json
import shutil
import sys
from pathlib import Path

from airports.RJSM.export_trials.base05.axis import vertices
from airports.RJSM.export_trials.base05.stage import inspect
from airports.RJSM.export_trials.shared import sums


def finish(work, out):
    if not __debug__:
        raise RuntimeError
    for k in "FT":
        assert json.loads((work.parent / f"{work.name}-{k}.json").read_bytes())[
            "passed"
        ]
        root = work / "ms" / ("RJSM_DiagnosticOnly_" + k)
        for i in range(4):
            p = root / "probe" / f"{root.name}_LOD{i}.gltf"
            assert inspect(p)["triangles"] == 12
            xyz = [pt for _, pt in vertices(p)]
            assert [
                (round(min(v), 3), round(max(v), 3)) for v in zip(*xyz, strict=True)
            ] == [(-1.2, 1.2), (-0.62, 0.06), (-1.2, 1.2)]
    shutil.copytree(
        work, out, ignore=shutil.ignore_patterns("probe", "__pycache__", "*.blend1")
    )
    for name in ("fit.py", "windows.md", "views.json"):
        shutil.copyfile(Path(__file__).with_name(name), out / name)
    (out / "READY").write_text(sums(out) + "\n")


if __name__ == "__main__":
    finish(*map(Path, sys.argv[1:]))
