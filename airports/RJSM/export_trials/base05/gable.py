# SPDX-License-Identifier: GPL-3.0-or-later
"""Standalone conversion and read-only lower-tile screening. No installation."""

import json
import shutil
import sys
from pathlib import Path

from airports.RJSM.export_trials.base05.ms_only import prepare
from airports.RJSM.export_trials.shared import sums


def bundle(src, positions, dest):
    rows = json.loads(positions.read_bytes())
    (row,) = rows
    name = "RJSM_B05MainGable"
    if (
        row["id"] != name
        or row["enabled"] != []
        or json.loads((src / "handoff/ms/plan.json").read_bytes())["models"]
        != {name: [4368, 1248, 564, 156]}
    ):
        raise ValueError("Gable only")
    here = Path(__file__).resolve().parent
    origin = json.loads((here.parents[1] / "layout.json").read_bytes())["origin"]
    prepare(src, dest)
    (dest / "READY").unlink()
    (dest / "SHA256SUMS").unlink()
    for file in ("limit.py", "survey.py"):
        shutil.copyfile(here / file, dest / file)
    for file in ("xp.zip", "xp-files.json"):
        shutil.copyfile(src / "handoff" / file, dest / file)
    (dest / "selection.json").write_text(json.dumps(dict(origin=origin, rows=rows)))
    doc = dest / "windows.md"
    doc.write_text(
        """# MainGable 単独の変換・照合専用。シム導入禁止

シム停止中に下記のSHA照合を先に行う。XPは空の作業先でxp.zipを展開しxp-files.jsonの相対パスとSHAを確認。除外なしの配置1件で検査用。シムには入れない。民間5件を維持し、Arcや地表と併用しない。

windows-xp-baseで照合済みの全下位+40+141と順序を再確認。Global Airports、標準地形、追加の下位タイルの順でDSFTool全文ダンプを漏れなく渡す。
~~~powershell
uv run --no-project python -B limit.py selection.json $globalDump $meshDump
if ($LASTEXITCODE) {throw 'STOP'}
~~~
全下位照合の成否と出力だけを返す。既定行や画像素材の転送不要。facは外接矩形、OBJは原点。review_onlyは接地矩形内で他の同種頂点を避けた単精度の候補に限る。付属部一体・複数棟・不明OBJ・隣接物への影響が不明なら保留。0件でも重複なしと断定しない。除外は作成しない。

"""
        + doc.read_text().replace("XP・地表なし。", "地表なし。"),
        encoding="utf8",
    )
    (dest / "READY").write_text(sums(dest) + "\n")


if __name__ == "__main__":
    bundle(*map(Path, sys.argv[1:]))
