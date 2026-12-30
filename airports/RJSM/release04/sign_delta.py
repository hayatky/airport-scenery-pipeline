# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare a sign trial with the actual Noto04 test inputs, independent of staging."""

import hashlib
import json
import sys
from pathlib import Path

from tools.compare_scenery_zips import inventory


def checked(p, sha):
    data = p.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(p)
    return json.loads(data)


def delta(a, b, allowed):
    if a.keys() != b.keys():
        raise ValueError(sorted(a.keys() ^ b.keys()))
    changed = sorted(k for k in a if a[k] != b[k])
    bad = [k for k in changed if k not in allowed]
    if bad:
        raise ValueError(bad)
    print(len(a), "files", len(changed), "changed", changed)
    return changed


def msfs(base, trial):
    src = checked(
        base / "noto-sources.json",
        "abbfafd51b6e09eeee541ff7952ede21a5e298e61d665c53a4e771f674c3a03b",
    )
    sdk = checked(
        base / "verification.json",
        "228b7890ac33704c71d0fb389b5354a4bab4c5900dd46a8da61f395146458a7f",
    )["sdk"]
    root = "PackageSources/modelLib/"
    textures = {
        root + "texture/T_RJSM_Terminal_Trim_" + slot + ".png"
        for slot in ("ALBD", "EMIS", "COMP", "NORM")
    }
    models = {
        root + f"RJSM_Terminal/RJSM_Terminal_LOD{i}.{ext}"
        for i in range(2)
        for ext in ("bin", "gltf")
    }
    changes = delta(
        src, json.loads((trial / "noto-sources.json").read_bytes()), models | textures
    )
    report = json.loads((trial / "verification.json").read_bytes())["sdk"]
    if (report["builds"], report["errors"], report["warnings"], report["ktx2"]) != (
        2,
        0,
        0,
        69,
    ):
        raise ValueError("SDK")

    def images(data):
        return {k: v for k, v in data["sha256"].items() if k.lower().endswith(".ktx2")}

    if report["sha256"].keys() != sdk["sha256"].keys():
        raise ValueError("package inventory")
    allowed = {Path(k).name.lower() + ".ktx2" for k in changes if k in textures}
    delta(
        images(sdk),
        images(report),
        {k for k in images(sdk) if Path(k).name.lower() in allowed},
    )


def xp(base, trial):
    ref = checked(
        base, "b4b3de5db9677fb9704693535448268f8946f1f7137a94f14b1c867c057ffe23"
    )
    delta(
        ref,
        inventory([trial]),
        {
            "Custom Scenery/RJSM_Misawa/objects/" + k
            for k in (
                "RJSM_Terminal_Trim.obj",
                "T_RJSM_Terminal_Trim.png",
                "T_RJSM_Terminal_Trim_LIT.png",
                "T_RJSM_Terminal_Trim_NML.png",
            )
        },
    )


if __name__ == "__main__":
    {"xp": xp, "msfs": msfs}[sys.argv[1]](*map(Path, sys.argv[2:]))
