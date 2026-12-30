"""Rebuild the frozen XP trial locally from the three approved component archives."""

import argparse
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from airports.RJSM.export_candidate import HOME, ROOT
from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import digest, finish, require_hash, sums
from airports.RJSM.export_trials.xp.side_views import views

HERE = Path(__file__).resolve().parent
INPUTS = {
    "terminal": "b97d00e7ebac6cd89c2d8a33687cc81fd79fc9f677328ebf16e5e3cdf336e35d",
    "office": "035b87842505cbb98bb0bf7bf2b75e7f053781a57d728fcc83c176ce30c87b97",
    "forecourt": "71dd92d52a1be608a20eb1416ed7e10edf82fe9a7414958de9b9aeed2728a02a",
}
PERF = [
    "airports/RJSM/EXPORT_PERFORMANCE.md",
    "airports/RJSM/export_performance.py",
    "targets/xplane12/bundle.py",
    "tools/__init__.py",
    "tools/bundle_inputs.py",
    *[
        "tools/sim_capture/" + n + ".py"
        for n in ("__init__", "environment", "msfs2024", "summarize", "xplane12")
    ],
]
DSF = "Custom Scenery/RJSM_Misawa/Earth nav data/+40+140/+40+141.dsf"


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)


def column(out, tool, work):
    folder = out / "column-xp02"
    a = folder / "A-fac7.dsf"
    b = folder / "B-fac7-str1.dsf"
    copy(work / DSF, a)
    require_hash(a, "816fbe7a5d21e58b7dd43bf297e17438c72004d1e2305d6a4a538ba22cc16d7d")
    decoded = work / "decoded.txt"
    subprocess.run([tool, "--dsf2text", a, decoded], check=True)
    text = (
        "\n".join(
            line
            for line in decoded.read_text().splitlines()
            if not line.startswith("# file:")
        )
        + "\n"
    )
    (folder / "base.txt").write_text(text)
    require_hash(
        folder / "base.txt",
        "933057282b3d4d59721b0a8526058c3d0b6784c5913ed00d706abfa859d19159",
    )
    # Re-encoding already quantized OBJECT coordinates would move the building.
    text = text.replace("DIVISIONS 32", "DIVISIONS 64").replace(
        "141.387776808 40.696501869", "141.387777 40.696502"
    )
    label = "PROPERTY sim/require_object 1/0"
    text = text.replace(
        label,
        label
        + "\nPROPERTY sim/exclude_str 141.3872833252/40.6963996887/141.3873138428/40.6964073181",
    )
    source = work / "column.txt"
    source.write_text(text)
    subprocess.run([tool, "--text2dsf", source, b], check=True)
    require_hash(b, "d423c5ffc75e4145212dec6ea23ce2d170aba3423c12bf612fd3e9cdd3619f26")
    copy(b, out / "replacement-B.dsf")
    for name in ("audit.py", "check_column.py", "windows.md"):
        copy(HERE / "column" / name, folder / name)
    copy(HOME / "export_facade_check.py", folder / "check_facades.py")
    checksum = sums(folder)
    (folder / "READY").write_text(checksum + "\n")
    selector = (
        (HERE / "select_pack.py").read_text().replace("__COLUMN_SUMS__", checksum)
    )
    (out / "select_pack.py").write_text(selector)
    return digest(b)


def build(args, work):
    out = args.out
    out.mkdir()
    for key, h in json.loads((HERE / "references.json").read_text()).items():
        require_hash(args.references / key, h)
        copy(args.references / key, out / key)
    files = {}
    sources = {}
    inputs = dict(INPUTS)
    if args.side02_views:
        inputs["terminal"] = (
            "6ea0c1b627847b4f91896bca42582d6d62a9d674fb2cb6733031b1f6424b38dd"
        )
    for name, expected in inputs.items():
        src = getattr(args, name)
        require_hash(src, expected)
        with zipfile.ZipFile(src) as z:
            for k in z.namelist():
                rel = k.removeprefix("xp/")
                if (
                    not rel.startswith("Custom Scenery/")
                    or ".." in Path(rel).parts
                    or rel in files
                ):
                    raise ValueError(k)
                dest = work / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(z.read(k))
                files[rel] = dest
                sources[rel] = expected
    if len(files) != 31 or len({Path(k).parts[1] for k in files}) != 5:
        raise ValueError("Expected 5 packs and 31 files")
    archive(out, "candidate", files)
    (out / "candidate-files.json").unlink()
    save(out / "source-zips.json", sources)
    index = {k: digest(p) for k, p in files.items()}
    save(out / "files-A.json", index)
    index[DSF] = column(out, args.dsftool, work)
    save(out / "files-B.json", index)
    require_hash(
        out / "files-A.json",
        "f8d1f288b3c8585ed6f22100e2b52d689e0a282fd15be1a1ee5fb74d6ddae47c"
        if args.side02_views
        else "008094232ffce7db4ab5e6defd5bcc2e041dafbcbf2fe6e5974b9706f1bc38bc",
    )
    require_hash(
        out / "files-B.json",
        "c353554153f317c2e9fbdab9cfb60ea714aadedfac27635fbc15fb116a54da2f"
        if args.side02_views
        else "07ed2a2204f76e12f1d9c2438f4e56dd72d735caa1b3dbda8f8cee855b1de4f2",
    )
    for k in PERF:
        copy(ROOT / k, out / "performance" / k)
    copy(HOME / "export_facade_check.py", out / "export_facade_check.py")
    copy(HERE / "windows.md", out / "windows.md")
    copy(HERE / "estimate.py", out / "east/estimate.py")
    copy(HERE / "east.md", out / "east/windows.md")
    sums(out / "east")
    if args.side02_views:
        require_hash(
            args.side02_views,
            "8a3e1c362642cb42dd154908ee0516dad8bde572bc3b80e54fb5537fcb63a46e",
        )
        save(
            out / "side-views.json",
            {**json.loads(args.side02_views.read_text()), **views()},
        )
        copy(HERE / "side.md", out / "side.md")
        instructions = out / "windows.md"
        text = instructions.read_text()
        begin = text.index("性能のA/B")
        end = text.index("## 停止中")
        text = (
            text[:begin]
            + "今回は integrated-xp02。side.md を優先し、前回有効Bを対照に統合1回だけ実施。既定回、性能計測、追加起動は別途指示時のみ。\n\n"
            + text[end:]
        )
        instructions.write_text(text.replace("integrated-xp01-", "integrated-xp02-"))
        finish(out, "fc132a7cfe138da166dd37684e0c686f477d5108b550dd768909bd289e09ac7e")
        return
    finish(out, "2ed230f078fe53111bf87c9f542017016c27c3d08ceee056848c7750fa3dac99")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--side02-views", type=Path)
    for key in ("out", "references", "dsftool", *INPUTS):
        cli.add_argument("--" + key, type=Path, required=True)
    with tempfile.TemporaryDirectory() as tmp:
        build(cli.parse_args(), Path(tmp))
