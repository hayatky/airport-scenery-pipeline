# SPDX-License-Identifier: GPL-3.0-or-later
"""Repackage the verified XP02 trial, changing only the western sidewalk grade."""

import json
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import digest, finish, require_hash
from airports.RJSM.export_trials.xp.prepare import HERE, copy, save
from airports.RJSM.export_trials.xp.side import TRIM, parse, read

CHANGES = {TRIM}


def inspect(old, new, source):
    commands, a = parse(old.read(TRIM))
    other, b = parse(new.read(TRIM))
    assert commands == other
    for i, (x, y) in enumerate(zip(a, b, strict=True)):
        assert np.array_equal(x[:, :, [0, 2, 6, 7]], y[:, :, [0, 2, 6, 7]])
        changed = (x != y).any((1, 2))
        xyz = y[changed][:, :, [0, 2, 1]] * [1, -1, 1]

        def key(t):
            return tuple(sorted(map(tuple, t.round(5))))

        walk = read(source, i)[1]["Walk"]
        assert not Counter(map(key, xyz)) - Counter(map(key, walk))
        dz = y[:, :, 1] - x[:, :, 1]
        moved = dz != 0
        assert (x[:, :, 0][moved] < -18.15).all() and (x[:, :, 1][moved] > 0.08).all()
        assert dz.min() >= 0 and abs(dz.max() - 0.0895) < 1e-6
        normals = np.linalg.norm(y[:, :, 3:6] - x[:, :, 3:6], axis=2)
        assert np.allclose(np.linalg.norm(y[changed][:, :, 3:6], axis=2), 1, atol=1e-5)
        assert np.degrees(2 * np.arcsin(normals.max() / 2)) < 1.3
        print(
            i,
            len(xyz),
            moved.sum(),
            dz.max(),
            (normals > 0).sum(),
            normals.max(),
            x[:, :, 0][normals > 0].max(),
        )


def build(base, terminal, source, out):
    if not __debug__:
        raise RuntimeError("Checks required")
    require_hash(
        base / "SHA256SUMS",
        "3fab853777e34838422a1a8d1ca0794a2ab6290e6c9143b3be2cfe4e4da5df50",
    )
    require_hash(
        terminal, "1118c5052ae7515908f4bbe09a6fd48cf90d7884bb4ce198db3e96d288f1713b"
    )
    require_hash(
        source / "RJSM_Terminal.blend",
        "ca88619089664f461d6cc08dab0c54957ac8fb0efc72295f5fda78957a8090c6",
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

    text = files["windows.md"].read_text().split("## 既定と統合")[0]
    text = (
        text[: text.index("今回は integrated-xp02")]
        + "\n\n"
        + text[text.index("## 停止中") :]
    )
    text = text.replace("失敗時はA", "失敗時はAを記録して起動中止")
    (out / "windows.md").write_text((HERE / "west.md").read_text() + "\n" + text)
    finish(out, "b9ae81fce0c4021f3e8a45d2f48f127cffb803c04f2401ebd039aa75a4207f97")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
