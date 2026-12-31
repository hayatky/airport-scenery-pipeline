# SPDX-License-Identifier: GPL-3.0-or-later
"""Create an independent conversion-only handoff from a checked build."""

import shutil
import sys
from pathlib import Path

from airports.RJSM.export_trials.shared import require_hash, sums


def prepare(src, dest):
    src = src / "handoff"
    require_hash(src / "SHA256SUMS", (src / "READY").read_text().strip())
    for line in (src / "SHA256SUMS").read_text().splitlines():
        h, p = line.split("  ", 1)
        require_hash(src / p, h)
    dest.mkdir()
    shutil.copytree(src / "ms", dest / "ms")
    doc = (src / "windows.md").read_text()
    before, rest = doc.split("XPはxp.zip")
    body = rest.split("MSFSは")[1].split("Packages内")[0]
    (dest / "windows.md").write_text(
        before
        + "MSFSは"
        + body
        + "公式変換とSDK検査のみ。Communityに入れない。XP・地表なし。\n"
    )
    (dest / "READY").write_text(sums(dest) + "\n")


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
