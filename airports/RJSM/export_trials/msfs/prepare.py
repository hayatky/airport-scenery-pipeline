"""Build a new local input only after an independent B handoff."""

import json
import shutil
import sys
from pathlib import Path

from airports.RJSM.export_candidate import HOME, ROOT, save
from airports.RJSM.export_lod_counts import inspect
from airports.RJSM.export_ms_integration import building, plan
from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.msfs.check_b import ASSET, B47, accept, sha
from airports.RJSM.export_trials.shared import finish, require_hash
from tools.pack_textures import pack

here = Path(__file__).resolve().parent


def tools(out, *, b47=False, ms04=False):
    names = [
        "targets/msfs2024/" + x
        for x in (
            "asobo.py",
            "bundle.py",
            "export_gltf.py",
            "scaffold.py",
            "target.json",
        )
    ]
    names += [
        "tools/" + x
        for x in (
            "__init__.py",
            "asset_rules.py",
            "bundle_inputs.py",
            "doctor.py",
            "inspect_asset.py",
        )
    ]
    names += [
        "tools/sim_capture/" + x + ".py"
        for x in (
            "__init__",
            "__main__",
            "capture",
            "environment",
            "msfs2024",
            "summarize",
            "xplane12",
        )
    ]
    names += ["airports/RJSM/export_lod_counts.py", "airports/RJSM/export_probe.py"]
    archive(
        out,
        "tools",
        {
            **{k: ROOT / k for k in names},
            "stage_b.py": here / ("stage_ms04.py" if ms04 else "stage_b.py"),
            "check_b.py": here / ("check_b.py" if b47 else "check_b46.py"),
        },
    )


def prepare(src, p1, out):
    accept(src)
    sums = {
        k: h
        for h, k in (
            line.split(maxsplit=1)
            for line in (src / "SHA256SUMS").read_text().splitlines()
        )
    }
    selected = [src / (ASSET + ".blend"), *(src / "textures").glob("*.png")]
    assert len(selected) == 11 and all(
        not p.is_symlink() and sha(p) == sums[p.relative_to(src).as_posix()]
        for p in selected
    )
    plan(out, p1)
    term = out / "terminal"
    (term / "textures").mkdir(parents=True)
    for f in selected:
        shutil.copyfile(f, term / f.relative_to(src))
    cfg = json.loads((HOME / "scenery/terminal/manifest.json").read_text())
    cfg["placement"]["msfs_building_exclusion"] = building(cfg["placement"])
    save(term / "manifest.json", cfg)
    for role, prefix in cfg["materials"].items():
        pack(
            term / "textures",
            term / "packed",
            prefix,
            f0=0.06 if role == "Glass" else 0.04,
            fill_missing=True,
        )
    save(out / "walking.json", {"status": "pending", "connection": False})
    accept(term)


def package(src, out):
    term = src / "terminal"
    accept(term)
    b47 = sha(term / (ASSET + ".blend")) == B47
    if not (term / "inspect.json").is_file():
        raise ValueError("Run check_b.py on the staged terminal first")
    counts = [
        dict(lod=i, **inspect(term / "probe" / f"{ASSET}_LOD{i}.gltf"))
        for i in range(4)
    ]
    if tuple(c["triangles"] for c in counts) != accept(term) or counts[2][
        "position_sum"
    ] != (9726 if b47 else 9582):
        raise ValueError("Unexpected terminal probe")
    files = {
        f.relative_to(src).as_posix(): f
        for f in src.rglob("*")
        if f.is_file()
        and "probe" not in f.relative_to(src).parts
        and f.name not in ("NOT_BUILDABLE", "inspect.json")
    }
    assert not any(k.endswith((".gltf", ".bin", ".blend1")) for k in files)
    assert len([k for k in files if k.endswith(".blend")]) == 1
    if len(files) != 156:
        raise ValueError("Expected exactly 156 fixed inputs")
    out.mkdir()
    save(out / "standard-counts.json", counts)
    shutil.copyfile(
        src / "project/PackageSources/scene/placement.xml", out / "placement.xml"
    )
    archive(out, "candidate", files)
    (out / "candidate-files.json").rename(out / "files.json")
    require_hash(
        out / "files.json",
        "33d52c5c61901ea58b8960f302261c9d7001a25e9bdb9d661a055199215e92d1"
        if b47
        else "daf33a22a1a5260d6a36ec962e62f4f46bd6abe01457a7f5b3fbd037c621decd",
    )
    tools(out, b47=b47)
    if b47:
        shutil.copyfile(here / "windows47.md", out / "windows.md")
        instructions = (here / "conversion.md").read_text().split("SDK2回のログ")[0]
        (out / "conversion.md").write_text(
            instructions
            + "SDK以降の判断は windows.md に従う。実機指示がなければここで終了。\n"
        )
        finish(out, "c979fdb6ec24ef4aa7b404d753b41f7b38139aa31abdc2ead5e09653c2e1b05a")
        return
    shutil.copyfile(here / "windows.md", out / "windows.md")
    shutil.copyfile(here / "conversion.md", out / "conversion.md")
    finish(out, "98aaea029f585ffa39488cfabc95a92c13c098a871c6707b6f8fd42d984d3612")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks required")
    {"prepare": prepare, "package": package, "tools": tools}[sys.argv[1]](
        *map(Path, sys.argv[2:])
    )
