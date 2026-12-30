# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare actual SDK package bytes, excluding build caches."""

import json
import sys
from hashlib import sha256
from pathlib import Path


def sizes(root, count):
    files = {
        p.relative_to(root)
        .as_posix()
        .lower()
        .replace("rjsm-b47-ms04-full", "rjsm-b47-gate07"): p
        for p in root.rglob("*")
        if p.is_file()
    }
    textures = [k for k in files if k.endswith(".ktx2")]
    if len(textures) != count or sum(k.endswith(".bgl") for k in files) != 2:
        raise ValueError(root)
    return {
        k: (p.stat().st_size, sha256(p.read_bytes()).hexdigest())
        for k, p in sorted(files.items())
    }


def compare(a, b):
    old, new = sizes(a, 66), sizes(b, 69)
    extra = {k: v[0] for k, v in new.items() if k.endswith(".ktx2") and "edge07" in k}

    def total(x):
        return sum(v[0] for v in x.values())

    print(
        json.dumps(
            dict(
                old_bytes=total(old),
                new_bytes=total(new),
                delta_bytes=total(new) - total(old),
                edge07_bytes=extra,
                edge07_sum=sum(extra.values()),
                changed={
                    k: [old.get(k), new.get(k)]
                    for k in sorted(old.keys() | new.keys())
                    if new.get(k) != old.get(k)
                },
            ),
            indent=2,
        )
    )
    if len(extra) != 3 or any(
        new.get(k) != v for k, v in old.items() if k.endswith(".ktx2") or "/scene/" in k
    ):
        raise ValueError("Check texture names, cached textures and placement")


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:]))
