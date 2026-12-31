# SPDX-License-Identifier: GPL-3.0-or-later
"""Use the approved trial B DSF unchanged, exchange the model only."""

import json
import shutil
import sys
from pathlib import Path

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import digest, require_hash, sums


def prepare(old, new, xp, ms):
    for d in (old / "handoff", new / "handoff"):
        require_hash(d / "SHA256SUMS", (d / "READY").read_text().strip())
        for line in (d / "SHA256SUMS").read_text().splitlines():
            h, p = line.split("  ", 1)
            require_hash(d / p, h)
    src = new / "handoff/ms"
    name = "RJSM_B05MainArc"
    require_hash(
        src / name / (name + ".blend"),
        "040d148ef53bc96da242c87b0728e8cd778e2b75da65ef36e652719dbbac461d",
    )
    if json.loads((src / "plan.json").read_bytes())["models"] != {
        name: [6096, 3048, 1188, 228]
    }:
        raise ValueError("LOD")

    def extract(p, key):
        return [
            s for s in (p / "decoded.txt").read_text().splitlines() if s.startswith(key)
        ]

    a = extract(old / "A", "PROPERTY sim/exclude_")
    if (
        len(a) != 1
        or not a[0].startswith("PROPERTY sim/exclude_fac ")
        or a != extract(old / "B", "PROPERTY sim/exclude_")
        or extract(old / "B", "OBJECT") != extract(new / "xp", "OBJECT")
    ):
        raise ValueError("Overlay changed")
    expected = json.loads((old / "handoff/B-files.json").read_bytes())
    objs = new / "xp/Custom Scenery/RJSM_B05_arc03/objects"
    files = {
        k: old / "B" / k if k.endswith(".dsf") else objs / Path(k).name
        for k in expected
    }
    if len(files) != 5 or [k for k, p in files.items() if digest(p) != expected[k]] != [
        "Custom Scenery/RJSM_B05_ArcTrial/objects/RJSM_B05MainArc_Opaque.obj"
    ]:
        raise ValueError("Unexpected changes")
    xp.mkdir()
    archive(xp, "C", files)
    for file in ("limit.py", "survey.py", "selection.json", "survey.sha256"):
        shutil.copyfile(old / "handoff" / file, xp / file)
    code = (old / "handoff/check_arc.py").read_text()
    (xp / "check_arc.py").write_text(
        code.replace('mode not in ("A", "B")', 'mode != "C"').replace(
            '(1 if mode == "A" else 5)', "5"
        )
    )
    doc = (new / "handoff/windows.md").read_text()
    verify = doc[doc.index("~~~powershell") : doc.index("XPはxp.zip")]
    (xp / "windows.md").write_text(
        """# XP MainArc C（ready03）試験専用
xp-arc01のAで主部だけが消え周囲を維持できた場合のみ。旧A/Bと同名・排他。シム停止中にiniと民間31件、下位タイルの一覧・SHAを退避照合し、旧試験分を外す。上書き禁止。
"""
        + verify
        + """
C.zipを空展開。windows-xp-baseと同じ全下位+40+141の全文ダンプを指定し、追加分は末尾に列挙。欠落・差分時は停止。
~~~powershell
uv run --no-project python -B check_arc.py C $expanded $globalDump $meshDump
if ($LASTEXITCODE) {throw 'STOP'}
~~~
逆変換でAと同じexclude_fac 1件、Bと同じ配置1件を確認。Custom Scenery内のRJSM_B05_ArcTrialだけを民間5件直下・Global Airportsより上へ。XPルートで再照合しiniと実ログを確認。Bとの差はOBJのみ。taxi、S、SEを同条件（日180、晴天無雪、2560×1440、水平65°、03:00と10:30 UTC）で撮影し、全幅曲面の端部、窓帯、接地・重なり、右張出し・青枠隣棟、左の抜け、背後、標示と灯火を比較。停止後に試験5件の一致を確認して追加分だけ撤去しini・一覧・民間31件を復元照合。
"""
    )
    ms.mkdir()
    shutil.copytree(src / name, ms / "ms" / name)
    for rel in (
        "plan.json",
        "targets/msfs2024/export_gltf.py",
        "targets/msfs2024/asobo.py",
        "targets/msfs2024/target.json",
    ):
        (ms / "ms" / rel).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(src / rel, ms / "ms" / rel)
    (ms / "windows.md").write_text(
        "# MainArc ready03 公式変換だけ。SDK実行・導入・保存禁止。新規ローカル先で実施。\n"
        + verify
        + "MSFSは"
        + doc.split("MSFSは")[1].split("& $uv")[0]
        + "~~~\nLOD0〜3の三角形数6096/3048/1188/228と画像参照を確認。\n"
    )
    for d in (xp, ms):
        (d / "READY").write_text(sums(d) + "\n")


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
