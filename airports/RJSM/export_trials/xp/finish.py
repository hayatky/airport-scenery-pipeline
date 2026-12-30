# SPDX-License-Identifier: GPL-3.0-or-later
"""Repackage the verified XP02 trial, changing only entrance mat sampling."""

import io
import json
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import digest, finish, require_hash
from airports.RJSM.export_trials.xp.prepare import HERE, copy, save
from airports.RJSM.export_trials.xp.side import TRIM, parse, read
from airports.RJSM.export_trials.xp.side_views import views

PREFIX = TRIM.replace("RJSM_Terminal_Trim.obj", "T_RJSM_Terminal_Trim")
CHANGES = {TRIM, *(PREFIX + n + ".png" for n in ("", "_NML", "_LIT"))}


def key(t):
    return tuple(sorted(map(tuple, t.round(5))))


def inspect(old, new, source):
    cmds, first = parse(old.read(TRIM))
    after, last = parse(new.read(TRIM))
    assert cmds == after
    for i, (x, y) in enumerate(zip(first, last, strict=True)):
        assert np.array_equal(x[:, :, :6], y[:, :, :6])
        changed = (x != y).any((1, 2))
        xyz = y[changed][:, :, [0, 2, 1]] * [1, -1, 1]
        mat = read(source, i)[1].get("Mat", [])
        assert Counter(map(key, xyz)) == Counter(map(key, mat))
        assert len(xyz) == (48 if i < 2 else 0)
        uv = y[:, :, 6:] * [2048, -2048] + [0, 2048]
        assert uv.min() >= 0 and uv.max() <= 2048
        if i < 2:
            assert np.all(uv[changed].min((0, 1)) >= [1760, 1568])
            assert np.all(uv[changed].max((0, 1)) <= [1824, 1632])
            assert (
                (xyz[:, :, 0].max(1) < 0).sum() == (xyz[:, :, 0].min(1) > 0).sum() == 24
            )
        rest = uv[~changed]
        # Bounding rectangles, not just the corners of each triangle.
        gap = (
            np.maximum(rest.min(1) - [1840, 1648], [1744, 1552] - rest.max(1))
            .max(1)
            .min()
        )
        assert gap > 16
        print(i, len(xyz), "Mat triangles, minimum other UV gap in pixels", gap)
    for path in sorted(CHANGES - {TRIM}):
        a, b = [np.asarray(Image.open(io.BytesIO(z.read(path)))) for z in (old, new)]
        assert a.shape == b.shape and a.shape[:2] == (2048, 2048)
        yy, xx = np.where((a != b).any(-1))
        assert (xx.min(), yy.min(), xx.max(), yy.max()) == (1744, 1552, 1839, 1647)
        patch = b[1568:1632, 1760:1824]
        if path.endswith("_NML.png"):
            assert (
                (patch[:, :, 2] == 10).all()
                and (patch[:, :, 3] >= 27).all()
                and (patch[:, :, 3] <= 41).all()
            )
        elif path.endswith("_LIT.png"):
            assert (patch == 6).all()
        else:
            assert np.array_equal(a[:, :, 3], b[:, :, 3])
        print(path, len(xx), "changed pixels")


def build(base, terminal, source, out):
    if not __debug__:
        raise RuntimeError("Checks required")
    require_hash(
        base / "SHA256SUMS",
        "3fab853777e34838422a1a8d1ca0794a2ab6290e6c9143b3be2cfe4e4da5df50",
    )
    require_hash(
        terminal, "b5c9e355284e42dd2d21f99472564553bf098c1f9bf1aa8e478f8c51061f3c2d"
    )
    require_hash(
        source / "RJSM_Terminal.blend",
        "6b03b177b82b38e1bf1b21e0b22ac9de0ff8addf7c53a78593dfc4747a898d34",
    )
    files = {}
    for line in (base / "SHA256SUMS").read_text().splitlines():
        h, k = line.split(maxsplit=1)
        require_hash(base / k, h)
        files[k] = base / k
    out.mkdir()
    with (
        tempfile.TemporaryDirectory() as tmp,
        zipfile.ZipFile(base / "candidate.zip") as old,
        zipfile.ZipFile(terminal) as new,
    ):
        assert sorted(new.namelist()) == sorted(
            k for k in old.namelist() if k.startswith("Custom Scenery/RJSM_Misawa/")
        )
        assert {k for k in new.namelist() if new.read(k) != old.read(k)} == CHANGES
        inspect(old, new, source)
        paths = {
            k: Path((new if k in CHANGES else old).extract(k, tmp))
            for k in old.namelist()
        }
        archive(out, "candidate", paths)
        index = json.loads((out / "candidate-files.json").read_text())
        (out / "candidate-files.json").unlink()
    for k, src in files.items():
        if k not in {
            "candidate.zip",
            "files-A.json",
            "files-B.json",
            "windows.md",
            "source-zips.json",
        }:
            copy(src, out / k)
    for mode in "AB":
        k = f"files-{mode}.json"
        baseline = json.loads(files[k].read_text())
        for name in CHANGES:
            baseline[name] = index[name]
        save(out / k, baseline)
    origins = json.loads(files["source-zips.json"].read_text())
    for name in origins:
        if name.startswith("Custom Scenery/RJSM_Misawa/"):
            origins[name] = digest(terminal)
    save(out / "source-zips.json", origins)
    poses = views(mats=True)
    original = json.loads(files["side-views.json"].read_text())
    for k in ("front-west", "front-east", "front-middle"):
        assert json.loads(json.dumps(poses[k])) == original[k]
    save(out / "mat-views.json", poses)
    text = files["windows.md"].read_text()
    text = (
        text[: text.index("今回は integrated-xp02")]
        + "今回は integrated-xp-guard。冒頭のマット比較を優先し、停止中の柱選択と優先順位確認を必ず実施。後段の性能測定や追加起動は別途指示時のみ。\n\n"
        + text[text.index("## 停止中") :]
    )
    (out / "windows.md").write_text(
        (HERE / "guard.md").read_text()
        + "\n"
        + text.replace("integrated-xp02-", "integrated-xp-guard-")
    )
    finish(out, "e4a3c8d8e31ae06b7ba8a1cdeb1c6a651386e24d5c936870d8267ff0e515bb3f")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
