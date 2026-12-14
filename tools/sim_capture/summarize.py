# SPDX-License-Identifier: GPL-3.0-or-later
"""Portable checks and local verification records."""

import hashlib
import json
import math
import statistics
import subprocess
from pathlib import Path


def inventory(root):
    root = Path(root)
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            with path.open("rb") as stream:
                result[path.relative_to(root).as_posix()] = hashlib.file_digest(
                    stream, "sha256"
                ).hexdigest()
    if not result:
        raise ValueError("Missing or empty package")
    return result


def verify_deploy(source, destination):
    a, b = inventory(source), inventory(destination)
    return dict(
        passed=a == b,
        files=len(a),
        missing=sorted(a.keys() - b.keys()),
        extra=sorted(b.keys() - a.keys()),
        changed=sorted(k for k in a.keys() & b.keys() if a[k] != b[k]),
    )


def stats(samples):
    if not samples or not all(math.isfinite(x) and x > 0 for x in samples):
        raise ValueError("No valid frame series")
    return dict(
        count=len(samples),
        mean=statistics.mean(samples),
        median=statistics.median(samples),
        p95=sorted(samples)[math.ceil(0.95 * len(samples)) - 1],
    )


def vram():
    try:
        raw = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            timeout=5,
            stderr=subprocess.DEVNULL,
        )
        return [int(v) for v in raw.splitlines()] or None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def save(output, **results):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    with (output / "verification.json").open("x", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2, allow_nan=False)
