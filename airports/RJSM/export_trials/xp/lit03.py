# SPDX-License-Identifier: GPL-3.0-or-later
"""Assert a one-file night texture change against the exact west03-guard B archive."""

import io
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import digest, finish, require_hash
from airports.RJSM.export_trials.xp.prepare import HERE, copy, save
from airports.RJSM.export_trials.xp.west_guard import check

PREFIX = "Custom Scenery/RJSM_Misawa/"
LIT = PREFIX + "objects/T_RJSM_Terminal_Trim_LIT.png"
SOURCE = "textures/T_RJSM_Terminal_Trim_Emissive.png"
PIN = "db4ae29ec07da911faecd4dbe1f3dd557cdf2b5fdc943463a2c6b7f7c43b6c9c"


def build(base, src, terminal, out):
    if not __debug__:
        raise RuntimeError("Checks required")
    files = check(
        base, "1ced387dc4b4342349536d38db1267cbfa09d3e0a02f70c4ff4246354893223d"
    )
    require_hash(src / SOURCE, PIN)
    require_hash(
        terminal, "20bcd80291b8401ac1e6d13e7449471d0761875ede7503882a5bec536589988d"
    )
    old = (base / "resume/input.sha256").read_text()
    manifest = old.replace(
        "6e3cb7bcb5c5a035a7872bae1ece2f46f844fbe17410d6d95d036c2fe6b6e312", PIN
    )
    assert (src / "SHA256SUMS").read_text() == manifest
    for line in manifest.splitlines():
        h, k = line.split(maxsplit=1)
        require_hash(src / k, h)
    with (
        zipfile.ZipFile(base / "candidate.zip") as before,
        zipfile.ZipFile(terminal) as after,
        tempfile.TemporaryDirectory() as tmp,
    ):
        assert sorted(after.namelist()) == sorted(
            k for k in before.namelist() if k.startswith(PREFIX)
        )
        (dsf,) = [p for p in after.namelist() if p.endswith(".dsf")]
        assert after.read(dsf) == (base / "column-xp02/A-fac7.dsf").read_bytes()
        assert before.read(dsf) == (base / "replacement-B.dsf").read_bytes()
        assert {k for k in after.namelist() if before.read(k) != after.read(k)} == {
            dsf,
            LIT,
        }
        assert after.read(LIT) == (src / SOURCE).read_bytes()
        a, b = [
            np.asarray(Image.open(io.BytesIO(z.read(LIT)))) for z in (before, after)
        ]
        yy, xx = np.nonzero((a != b).any(axis=2))
        assert len(xx) == 15744 and (xx.min(), xx.max(), yy.min(), yy.max()) == (
            1408,
            1535,
            1664,
            1791,
        )
        assert (b[1664:1792, 1408:1536] == [15, 7, 4]).all()
        paths = {
            k: Path((after if k == LIT else before).extract(k, tmp))
            for k in before.namelist()
        }
        out.mkdir()
        archive(out, "candidate", paths)
        (out / "candidate-files.json").rename(out / "files-B.json")
        with zipfile.ZipFile(out / "candidate.zip") as final:
            assert (
                sorted(final.namelist()) == sorted(before.namelist())
                and len(final.namelist()) == 31
            )
            assert [k for k in final.namelist() if final.read(k) != before.read(k)] == [
                LIT
            ]
    for k, p in files.items():
        if not k.startswith("resume/") and k not in {
            "windows.md",
            "sources.json",
            "candidate.zip",
            "files-B.json",
        }:
            copy(p, out / k)
    save(
        out / "sources.json",
        {
            "west03-guard": digest(base / "candidate.zip"),
            "terminal": digest(terminal),
            "changed": LIT,
            "sha256": PIN,
        },
    )
    text = files["windows.md"].read_text()
    guide = (
        (HERE / "lit03.md").read_text()
        + "\n"
        + text[text.index("## 停止中の確認") : text.index("## 比較する視点")]
        + text[text.index("## 統合回の優先順位") :]
    )
    (out / "windows.md").write_text(guide)
    resume = out / "resume"
    resume.mkdir()
    (resume / "input.sha256").write_text(manifest)
    copy(HERE / "lit03_resume.md", resume / "README.md")
    finish(out, digest(out / "candidate.zip"))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
