# SPDX-License-Identifier: GPL-3.0-or-later
"""Run pipeline check and plan for every registered airport, including in CI."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(root: Path = ROOT) -> int:
    manifests = sorted(root.glob("airports/*/airport.json"))
    if not manifests:
        print("No airports/*/airport.json found", file=sys.stderr)
        return 1

    failed = []
    for manifest in manifests:
        icao = manifest.parent.name
        for command in ("check", "plan"):
            label = f"{icao}: {command}"
            print(f"=== {label} ===", flush=True)
            result = subprocess.run(
                [sys.executable, "tools/pipeline.py", command, "--airport", icao],
                cwd=root,
                check=False,
            )
            if result.returncode:
                failed.append(label)
    if failed:
        print("Failed: " + ", ".join(failed), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
