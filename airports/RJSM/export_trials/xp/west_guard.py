# SPDX-License-Identifier: GPL-3.0-or-later
"""Pin the two solo trials and assemble only the column-B combination."""

import json
import sys
import tempfile
import zipfile
from pathlib import Path

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import digest, finish, require_hash
from airports.RJSM.export_trials.xp import finish as mat
from airports.RJSM.export_trials.xp import west
from airports.RJSM.export_trials.xp.prepare import HERE, copy, save
from airports.RJSM.export_trials.xp.side import TRIM


def check(folder, pin):
    require_hash(folder / "SHA256SUMS", pin)
    files = {}
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        h, k = line.split(maxsplit=1)
        require_hash(folder / k, h)
        files[k] = folder / k
    return files


def build(w, g, terminal, src, out):
    if not __debug__:
        raise RuntimeError("Checks required")
    check(w, "6ae33e48ed9c2227515129d6451d9967587a5d132e7aa0e52bf8de5f4a48303f")
    files = check(g, "db457f24fa6bb11339bad22b9800f18e3f497e903e5974f8bfa7200e28ebdbcb")
    require_hash(
        terminal, "b696c5e5073aef6202bf5b481c11cc062320bfdea4c968389ffe977019d1ffc3"
    )
    require_hash(
        src / "RJSM_Terminal.blend",
        "4ba3696b7e8ac1a3ef3d1b82c58412f8ae83c6248ead9328b36eb85e607bd406",
    )
    prefix = "Custom Scenery/RJSM_Misawa/"
    with (
        tempfile.TemporaryDirectory() as tmp,
        zipfile.ZipFile(w / "candidate.zip") as a,
        zipfile.ZipFile(g / "candidate.zip") as b,
        zipfile.ZipFile(terminal) as c,
    ):
        assert sorted(c.namelist()) == sorted(
            k for k in b.namelist() if k.startswith(prefix)
        )
        for old, expected in [(a, mat.CHANGES), (b, {TRIM})]:
            assert {k for k in c.namelist() if c.read(k) != old.read(k)} == expected
        west.inspect(b, c, src)
        mat.inspect(a, c, src)
        paths = {
            k: Path((c if k.startswith(prefix) else b).extract(k, tmp))
            for k in b.namelist()
        }
        (dsf,) = [k for k in paths if k.startswith(prefix) and k.endswith(".dsf")]
        paths[dsf] = files["replacement-B.dsf"]
        assert len(paths) == 31
        for baseline, expected in [(w, mat.CHANGES), (g, {TRIM})]:
            old = json.loads((baseline / "files-B.json").read_text())
            assert paths.keys() == old.keys()
            assert {k for k, p in paths.items() if digest(p) != old[k]} == expected
        out.mkdir()
        archive(out, "candidate", paths)
        (out / "candidate-files.json").rename(out / "files-B.json")
    for k, p in files.items():
        if k.startswith("column-xp02/") or k in {
            "replacement-B.dsf",
            "combined.json",
            "export_facade_check.py",
            "mat-views.json",
            "side-views.json",
        }:
            copy(p, out / k)
    # Keep the pinned verifier and extraction logic. No fallback to A.
    pre, sep, _ = files["select_pack.py"].read_text().partition('    mode = "A"')
    assert sep
    selector = (
        pre
        + """    if not args.inventory_confirmed or len(tiles)<2 or len(set(tiles))!=len(tiles):
        raise ValueError("Confirm distinct lower tiles including base mesh")
    audit.main(args.tool, args.out / "audit-result02", *tiles)
    extract(args.out, "B")
"""
    )
    compile(selector, "select_pack.py", "exec")
    (out / "select_pack.py").write_text(selector)
    guide = (w / "windows.md").read_text().split("## 統合回の優先順位")[1]
    (out / "windows.md").write_text(
        (HERE / "west_guard.md").read_text()
        + "\n## 統合回の優先順位"
        + guide.replace("（柱A・B共通）", "（柱Bのみ）")
    )
    save(
        out / "sources.json",
        {
            "west03": digest(w / "candidate.zip"),
            "guard": digest(g / "candidate.zip"),
            "terminal": digest(terminal),
            "column_B": digest(paths[dsf]),
        },
    )
    resume = out / "resume"
    resume.mkdir()
    copy(HERE / "west_guard_resume.md", resume / "README.md")
    copy(HERE / "west_guard_restore.sh", resume / "restore.sh")
    inputs = {"RJSM_Terminal.blend": src / "RJSM_Terminal.blend"}
    for pattern in ("textures/*.png", "probe/*.gltf", "probe/*.bin"):
        inputs.update(
            {f.relative_to(src).as_posix(): f for f in sorted(src.glob(pattern))}
        )
    manifest = resume / "input.sha256"
    manifest.write_text("".join(f"{digest(path)}  {k}\n" for k, path in inputs.items()))
    require_hash(
        manifest, "ddcbd31d5665073ec9322dc481207014348505157a68b459e97c63b172867f3b"
    )
    archive(
        resume,
        "delta",
        {
            k: inputs[k]
            for k in (
                "RJSM_Terminal.blend",
                "probe/RJSM_Terminal_LOD0.bin",
                "probe/RJSM_Terminal_LOD1.bin",
            )
        },
    )
    finish(out, "91947b172ff0cb04d30d6774d06f2af5d1956681690ea11a9c906502a9045c02")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
