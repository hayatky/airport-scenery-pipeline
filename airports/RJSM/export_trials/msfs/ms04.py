# SPDX-License-Identifier: GPL-3.0-or-later
"""Package only the two approved B47 + MS04 plans after local probe checks."""

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

from airports.RJSM.export_lod_counts import inspect
from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.msfs.prepare import here, tools
from airports.RJSM.export_trials.shared import digest, finish, require_hash
from targets.msfs2024.scaffold import write_project

PINS = {
    "p1": "3832dff1ddeda38dce30c21b829549e3687be9fa27199bb12a5e16464bbac3ce",
    "access": "b24d4e809f8d581e0e48b79cd3454d5c06283a7e05a6f83e311cc2f40ea9e5ca",
    "p2-native": "1bf07355cf281cd0cde6d94ebcbf720b701cdf1c0bcb835cf9f3de5ab1bf9404",
}


def pack(src, ground, base, out):
    if not __debug__:
        raise RuntimeError("Checks required")
    data = json.loads((src / "plan.json").read_text())
    full = data["selected"] == list(PINS)
    assert full or data["selected"] == ["p1"]
    code = "full" if full else "p1"
    name = "rjsm-b47-ms04-" + code
    count, models, projections, objects, images = (
        (65, 48, 41, 234, 66) if full else (47, 33, 27, 227, 48)
    )
    assert [
        data[k]
        for k in ("ground_gltf", "models", "projections", "objects", "ground_png")
    ] == [count, models, projections, objects, images - 8]
    source_bins = {}
    for key in data["selected"]:
        folder = ground / key / "msfs"
        hashes = {
            p.relative_to(folder).as_posix(): digest(p)
            for p in folder.rglob("*")
            if p.is_file() and "probe" not in p.relative_to(folder).parts
        }
        assert (
            hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
            == PINS[key]
        )
        for f in (folder / "probe").glob("*/*.bin"):
            rel = f.relative_to(folder / "probe")
            require_hash(src / "probe" / rel, digest(f))
            source_bins[rel] = digest(f)
    assert len(source_bins) == count
    for rel in source_bins:
        inspect((src / "probe" / rel).with_suffix(".gltf"))
    files = {
        p.relative_to(src).as_posix(): p
        for p in src.rglob("*")
        if p.is_file()
        and "probe" not in p.relative_to(src).parts
        and p.name != "NOT_BUILDABLE"
        and not p.relative_to(src)
        .as_posix()
        .startswith(("project/Project.xml", "project/PackageDefinitions/"))
    }
    out.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        write_project(
            project,
            name,
            "RJSM B47 MS04 " + code,
            creator="RJSM",
            order_hint="CUSTOM_AIRPORT",
        )
        files.update(
            {
                "project/" + p.relative_to(project).as_posix(): p
                for p in project.rglob("*.xml")
            }
        )
        assert len(files) == (209 if full else 158)
        archive(out, "candidate", files)
    (out / "candidate-files.json").rename(out / "files.json")
    tools(out, b47=True, ms04=True)
    shutil.copyfile(
        src / "project/PackageSources/scene/placement.xml", out / "placement.xml"
    )
    require_hash(
        base / "standard-counts.json",
        "2a1fc2d60f6f1f83ed640f114b65d09d5a9b4e15be78875d9e653737ab6ec53c",
    )
    shutil.copyfile(base / "standard-counts.json", out / "standard-counts.json")
    instructions = (here / "conversion.md").read_text().split("SDK2回のログ")[0]
    instructions = instructions.replace(
        "投影27面、立体227件、主棟1件。33モデル・51 glTF・45 PNG",
        f"投影{projections}面、立体{objects}件、主棟1件。{models}モデル・{count + 4} glTF・{images} PNG",
    )
    (out / "conversion.md").write_text(
        instructions + f"地表{count} GLBを先読み。SDK確認と実機はwindows.mdに従う。\n"
    )
    msg = (
        (here / "ms04.md")
        .read_text()
        .format(
            mode="P1＋進入路＋P2無延長" if full else "P1のみ",
            order="先行試験用。" if full else "切り分け用。統合構成と同時導入不可。",
            name=name,
            images=images,
            checks="進入路北端の継ぎ目を両方向から確認し、舗装の重なり・穴・夜の点滅と街灯12基の二重表示を確認。南端の公道標示・車両、P2門の左右と排水、既定の路肩・道路端・高さ・樹冠を記録。門外は無延長のまま、接続が不明なら採用保留。"
            if full
            else "街灯6基とP1南端を確認。進入路とP2は既定のまま。統合時の継ぎ目は判定しない。",
        )
    )
    (out / "windows.md").write_text(msg)
    finish(
        out,
        "6390051d04da71abe27f401b3a5d0a338be2e14e8fabbdbbe7566d2b8994d5eb"
        if full
        else "3a28d8c1a22c3b12d926fc31d8120f617a974dda496ca8ba66c65d23acef9061",
    )


if __name__ == "__main__":
    pack(*map(Path, sys.argv[1:]))
