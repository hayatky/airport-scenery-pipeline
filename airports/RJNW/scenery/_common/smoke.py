"""Build and check the three jetway saves without rendering review images."""

import subprocess
from uuid import uuid4

from .workflow import BLENDER, HERE, ROOT, assert_no_personal_paths, run


def main():
    jetway = HERE.parent / "jetway"
    work = run(jetway / "build.py", f"common-smoke-{uuid4().hex[:8]}", review=False)
    # The standalone rig exporter inherits the UI state from the main file.
    base = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1"]
    subprocess.run(
        [*base, "-P", jetway / "export_msfs_movable.py", "--", work], check=True
    )
    rig = work / "RJNW_Jetway_Rig.blend"
    assert_no_personal_paths(rig)
    # The rig needs live armature modifiers, which the static workflow rejects.
    subprocess.run(
        [
            *base,
            rig,
            "-P",
            ROOT / "tools/inspect_asset.py",
            "--",
            "--all-lods",
            "--profile-family",
            "building",
            "--strict-warnings",
            "--output",
            work / "qa-rig.json",
        ],
        check=True,
    )
    print(f"{work.name}: main, edit and rig passed path and LOD checks")


if __name__ == "__main__":
    main()
