# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only reference comparison of SDK projects. No installation."""

import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PACKAGE = "rjsm-b05-pair"
SCENE = "PackageSources/scene/placement.xml"
SCENE_SHA = "dcbc29bc8374a319dcb833cd50990221140da72d38abe7bac0ce963674a62b83"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def files(p):
    return {f.relative_to(p).as_posix(): sha(f) for f in p.rglob("*") if f.is_file()}


def fields(a, b, path=""):
    if a == b:
        return []
    if isinstance(a, dict) and isinstance(b, dict):
        return [
            q
            for k in sorted(a.keys() | b.keys())
            for q in (
                fields(a[k], b[k], path + "/" + k)
                if k in a and k in b
                else [path + "/" + k]
            )
        ]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [
            q
            for i, (x, y) in enumerate(zip(a, b, strict=True))
            for q in fields(x, y, f"{path}/{i}")
        ]
    return [path or "/"]


def compare(a, b):
    left, r = files(a), files(b)
    result = {}
    for k in sorted(left.keys() | r.keys()):
        if left.get(k) == r.get(k):
            continue
        row = {"old": left.get(k), "new": r.get(k)}
        if k in left and k in r and k.lower().endswith((".json", ".gltf")):
            row["fields"] = fields(read(a / k), read(b / k))
        result[k] = row
    return {
        "identical": sum(left[k] == r[k] for k in left.keys() & r.keys()),
        "changes": result,
    }


def check_sdk(project):
    from tools.sim_capture.msfs2024 import check_package

    package = project / "Packages" / PACKAGE
    sdk = read(project / "verification.json")["sdk"]
    if (
        [sdk[k] for k in ("builds", "errors", "warnings", "ktx2")] != [2, 0, 0, 8]
        or files(package) != sdk["sha256"]
        or len(sdk["sha256"]) != 22
    ):
        raise ValueError("SDK inventory or build status")
    check_package(package, project / "PackageSources")
    return package


def run(root, ref, mode):
    from stage import stage

    from airports.RJSM.export_trials.msfs.native08 import required

    new = root / "project"
    if not __debug__ or ref == new or sha(ref / SCENE) != SCENE_SHA:
        raise ValueError("wrong reference")
    if mode == "stage":
        if new.exists():
            raise FileExistsError(new)
        stage(root)

        def objects(p):
            return sorted(
                ET.canonicalize(ET.tostring(n), strip_text=True)
                for n in ET.parse(p).findall("SceneryObject")
            )

        source = root / "placement.xml"
        if sha(source) != SCENE_SHA or objects(source) != objects(new / SCENE):
            raise ValueError("placement")
        (new / SCENE).write_bytes(source.read_bytes())
    for project in [ref, new]:
        if sha(project / SCENE) != SCENE_SHA:
            raise ValueError("scene")
        lib = project / "PackageSources/modelLib"
        if len(required(lib, ET.parse(project / SCENE))) != 34:
            raise ValueError("library")
    diff = compare(ref / "PackageSources", new / "PackageSources")
    report = {"sources": diff, "scene_sha": SCENE_SHA}
    if mode == "sdk":
        report["sdk"] = compare(check_sdk(ref), check_sdk(new))
    out = root / (mode + "-diff.json")
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(
        mode,
        "source changes",
        list(diff["changes"]),
        "SDK changes",
        list(report.get("sdk", {}).get("changes", {})),
    )
    for p, row in diff["changes"].items():
        if not p.endswith(".gltf") or any(
            k != "/asset/generator" for k in row.get("fields", ["/"])
        ):
            raise ValueError("source mismatch, inspect diff before proceeding")
    if mode == "sdk" and report["sdk"]["changes"]:
        raise ValueError("SDK differs, review sdk-diff.json")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("stage", "sdk"):
        raise ValueError("stage|sdk reference-project")
    run(Path(__file__).resolve().parent, Path(sys.argv[2]).resolve(), sys.argv[1])
