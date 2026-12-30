# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Noto trial from the exact B and a separately exported A terminal."""

import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageChops

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import digest, finish, require_hash, sums
from airports.RJSM.export_trials.xp.verify04 import PINS, ROOTS
from airports.RJSM.export_trials.xp.west_guard import check

HERE = Path(__file__).parent
OBJ = "Custom Scenery/RJSM_Misawa/objects/"
T = OBJ + "T_RJSM_Terminal_Trim"
L = T + "_LIT.png"


def build(w, lit, v, out):
    if not __debug__:
        raise RuntimeError
    check(w, ROOTS["west03-guard"])
    files = check(lit, ROOTS["lit03"])
    old, base = [json.loads((p / "files-B.json").read_text()) for p in (w, lit)]
    assert old.keys() == base.keys() and {k for k in old if old[k] != base[k]} == {L}
    out.mkdir()
    root = out / "input"
    root.mkdir()
    with (
        tempfile.TemporaryDirectory() as tmp,
        zipfile.ZipFile(lit / "candidate.zip") as z,
    ):
        paths = {k: Path(z.extract(k, tmp)) for k in base}
        assert {k: digest(p) for k, p in paths.items()} == base
        changes = set()
        for k in base:
            if not k.startswith("Custom Scenery/RJSM_Misawa/"):
                continue
            p = v / "on" / k
            if k.endswith(".dsf"):
                require_hash(p, PINS["A-fac7"])
                require_hash(paths[k], PINS["B-fac7-str1"])
            else:
                if digest(p) != base[k]:
                    changes.add(k)
                paths[k] = p
        assert changes == {L, T + ".png", OBJ + "RJSM_Terminal_Trim.obj"}
        masks = []
        for k in (T + ".png", L):
            a, b = [Image.open(p) for p in (Path(tmp) / k, paths[k])]
            assert a.mode == b.mode in ("RGB", "RGBA") and a.size == b.size == (
                2048,
                2048,
            )
            for box in [(1744, 1552, 1840, 1648), (1408, 1664, 1536, 1792)]:
                assert a.crop(box).tobytes() == b.crop(box).tobytes()
            if a.mode == "RGBA":
                assert a.getchannel("A").tobytes() == b.getchannel("A").tobytes()
            r, g, b = ImageChops.difference(a, b).convert("RGB").split()
            masks.append(
                ImageChops.lighter(ImageChops.lighter(r, g), b).point(
                    lambda x: 255 if x else 0
                )
            )
        assert not ImageChops.subtract(masks[1], masks[0]).getbbox()
        print("day/LIT changed pixels", [m.histogram()[255] for m in masks])
        archive(root, "candidate", paths)
    (root / "candidate-files.json").rename(root / "files-B.json")
    for k, p in files.items():
        if k.startswith("column-xp02/") or k in {
            "replacement-B.dsf",
            "combined.json",
            "export_facade_check.py",
            "mat-views.json",
            "side-views.json",
            "select_pack.py",
        }:
            (root / k).parent.mkdir(exist_ok=True)
            shutil.copyfile(p, root / k)
    finish(root, digest(root / "candidate.zip"))
    template = (HERE / "verify04.py").read_text()
    (out / "verify04.py").write_text(
        template[: template.index("ROOTS =")]
        + f'ROOTS = {{"noto": "{digest(root / "SHA256SUMS")}"}}\n'
        + template[template.index("PINS =") :]
    )
    (out / "windows.md").write_text(
        (HERE / "noto04.md").read_text()
        + "\n## 統合回"
        + (lit / "windows.md").read_text().split("## 統合回")[1]
    )
    (out / "READY").write_text(sums(out) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
