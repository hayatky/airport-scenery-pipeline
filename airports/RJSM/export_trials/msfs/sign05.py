# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a fresh Sign05 A handoff from pinned Noto04 and the Windows return."""

import json
import shutil
import sys
from pathlib import Path

from PIL import Image

from airports.RJSM.export_trials.shared import digest, require_hash, sums
from tools.pack_textures import pack

NEW = "2904b835454108a661e3633e319fb1b014f57dba5c70a4257ec16a8b9ae2b9ca"
OLD = "f354fe8dfc85d28eee5b0855d5fb4475f028c05529b4fb1b0d44fd2cc387cc27"


def checked(p, h):
    require_hash(p / "SHA256SUMS", h)
    for line in (p / "SHA256SUMS").read_text().splitlines():
        expected, k = line.split(maxsplit=1)
        require_hash(p / k, expected)


def build(base, refs, src, out):
    if not __debug__:
        raise RuntimeError
    checked(base, "0c6348cb875d70cfa0768eab041779458224d45a33dfa304d2780aa9712ae2c3")
    checked(src, "1121523c2748f4d3224dc22b01e0030509b2df883b0e8044e86b9b69bb55e084")
    require_hash(src / "RJSM_Terminal.blend", NEW)
    require_hash(
        refs / "noto-sources.json",
        "abbfafd51b6e09eeee541ff7952ede21a5e298e61d665c53a4e771f674c3a03b",
    )
    require_hash(
        refs / "verification.json",
        "228b7890ac33704c71d0fb389b5354a4bab4c5900dd46a8da61f395146458a7f",
    )
    out.mkdir()
    root = out / "input"
    shutil.copytree(base / "input", root)
    info = json.loads((root / "sources.json").read_text())
    info["sources"] = json.loads((refs / "noto-sources.json").read_bytes())
    (root / "sources.json").write_text(json.dumps(info, indent=2))
    shutil.copyfile(refs / "verification.json", root / "verification.json")
    term = root / "terminal"
    require_hash(term / "RJSM_Terminal.blend", OLD)
    shutil.copyfile(src / "RJSM_Terminal.blend", term / "RJSM_Terminal.blend")
    for p in (term / "textures").glob("*.png"):
        fresh = src / "textures" / p.name
        if digest(p) == digest(fresh):
            continue
        assert p.name.startswith("T_RJSM_Terminal_Trim_")
        a, b = Image.open(p), Image.open(fresh)
        for x in [1536, 1920]:
            box = (x, 1536, x + 128, 1664)
            a.paste(b.crop(box), box)
        assert a.tobytes() == b.tobytes()
        shutil.copyfile(fresh, p)
    pack(
        term / "textures",
        term / "packed",
        "T_RJSM_Terminal_Trim",
        f0=0.04,
        fill_missing=True,
    )
    slots = ["ALBD", "EMIS", "COMP", "NORM"]
    png = [f"T_RJSM_Terminal_Trim_{k}.png" for k in slots]
    assert {
        p.name
        for p in (term / "packed/msfs2024").glob("*.png")
        if digest(p) != info["sources"]["PackageSources/modelLib/texture/" + p.name]
    } == set(png)
    check = root / "tools/check_b.py"
    check.write_text(check.read_text().replace(OLD, NEW))
    assert NEW in check.read_text()
    code = (base / "noto04.py").read_text()
    code = code[: code.index("def build(")] + code[code.index("def stage(") :]
    code = (
        code.replace(OLD, NEW)
        .replace('    {"build": build, ', "    {")
        .replace("Noto v2 terminal", "Sign05 A")
    )
    assert "build," not in code
    code = (
        code.replace(
            '"T_RJSM_Terminal_Trim_EMIS.png",',
            '"T_RJSM_Terminal_Trim_EMIS.png","T_RJSM_Terminal_Trim_COMP.png","T_RJSM_Terminal_Trim_NORM.png",',
        )
        .replace(
            '"t_rjsm_terminal_trim_emis.png.ktx2",',
            '"t_rjsm_terminal_trim_emis.png.ktx2","t_rjsm_terminal_trim_comp.png.ktx2","t_rjsm_terminal_trim_norm.png.ktx2",',
        )
        .replace("two changed textures", "four changed textures")
    )
    code = code.replace(
        "    print(sorted(delta))",
        """    print(sorted(delta))
    for key in delta:
        if Path(key).parent.name==TERM:
            assert Path(key).stem in {"RJSM_Terminal_LOD0","RJSM_Terminal_LOD1"},key""",
    )
    assert "trim_norm.png.ktx2" in code and "Trim_NORM.png" in code
    compile(code, "sign05_stage.py", "exec")
    (out / "sign05_stage.py").write_text(code)
    guide = (
        (base / "windows.md")
        .read_text()
        .replace("Noto v2", "Sign05 A")
        .replace(
            "旧統合のSDK合格済み project-integrated", "Noto04のSDK合格済み project-noto"
        )
        .replace("$patch/project-noto", "$patch/project-sign05")
        .replace("noto04.py", "sign05_stage.py")
        .replace("ALBDとEMIS", "ALBD、EMIS、COMP、NORM")
    )
    (out / "windows.md").write_text(
        guide
        + "\n比較元 windows-ms-noto04-runtime。kanjiClose/Angleの夜間とarrivalFront/Angleの昼間を優先し、MISAWA、吊り看板、壁面の漏光、LOD変化も確認。Noto04の作業先を変更せず、新規先のnoto-sources.jsonを返却。\n"
    )
    (out / "READY").write_text(sums(out) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
