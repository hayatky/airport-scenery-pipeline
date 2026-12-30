# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply isolated official glTFs to a fresh copy of the checked MS04-full sources."""

import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage_margin import LIB, checked_files, deps, sha


def stage(base, delta, out):
    if not __debug__:
        raise RuntimeError("Checks required")
    checked_files(
        base,
        base.parent / "files.json",
        "882a9227dac91cda000e6bf8fefe5c67332db5885060502b1d0a1382af6ac621",
    )
    checked_files(delta, delta.parent / "files.json", "PATCH_PIN")
    root = base / "project"
    if base in out.parents or delta in out.parents:
        raise ValueError("Use a separate destination")
    src = root / "PackageSources"
    lib = src / LIB
    fresh = delta / "project/PackageSources" / LIB
    rows = json.loads((delta / "projected.json").read_text())
    original = json.loads((base / "projected.json").read_text())
    old = [r for r in original if r["layer"] in ("P2Gate", "P2Aisles")]
    assert len(old) == len(rows) == 2
    shared = deps(lib, old[1])
    assert {p for p in shared if p.parent == Path("texture")} == {
        p for p in deps(lib, old[0]) if p.parent == Path("texture")
    }
    removed = {p for r in old for p in deps(lib, r) if p.parent != Path("texture")}
    added = deps(fresh, rows[0])

    def canonical(p):
        return re.sub(r"_comp-[0-9]+[.]png", "_comp.png", p.name.lower())

    rename = {}
    for p in deps(fresh, rows[1]):
        if p.parent == Path("texture"):
            (existing,) = [q for q in shared if canonical(q) == canonical(p)]
            assert sha(fresh / p) == sha(lib / existing), p
            if existing != p and p.suffix.lower() == ".png":
                rename[p.name] = existing.name
        else:
            added.add(p)
    assert len(removed) == 4 and len(added) == 10
    models = list(lib.glob("*/*.gltf"))
    assert len(models) == 69 and len(list((lib / "texture").glob("*.png"))) == 66
    assert {p.parent.name for p in removed} == {r["asset"] for r in rows}
    out.mkdir()
    dest = out / "PackageSources"
    inventory = {p.relative_to(src): p for p in src.rglob("*") if p.is_file()}
    for key in removed:
        inventory.pop(LIB / key)
    for key in added:
        assert LIB / key not in inventory
        inventory[LIB / key] = fresh / key
    for k, p in inventory.items():
        target = dest / k
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, target)
        assert sha(target) == sha(p)
    if rename:
        model = dest / LIB / rows[1]["asset"] / (rows[1]["asset"] + "_LOD0.gltf")
        doc = json.loads(model.read_text(encoding="utf-8-sig"))
        for img in doc["images"]:
            name = Path(img["uri"]).name
            if name in rename:
                img["uri"] = "../texture/" + rename[name]
        model.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        print("Reused equivalent textures", rename)
    assert deps(dest / LIB, rows[0]) == deps(fresh, rows[0])
    assert deps(dest / LIB, rows[1]) == shared
    assert len(list((dest / LIB / "texture").glob("*.png"))) == 69
    for k in ("Project.xml", "PackageDefinitions/rjsm-b47-ms04-full.xml"):
        target = out / k.replace("ms04-full", "gate07")
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(
            (root / k)
            .read_bytes()
            .replace(b"ms04-full", b"gate07")
            .replace(b"MS04 full", b"gate07")
        )
    print("PASS: 67 glTFs reused; 2 replaced; source files checked", len(inventory))


if __name__ == "__main__":
    stage(*(Path(s).resolve() for s in sys.argv[1:]))
