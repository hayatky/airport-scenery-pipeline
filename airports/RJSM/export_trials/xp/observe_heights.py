# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only evidence for the known column B. Never selects or approves a pack."""

import difflib
import hashlib
import struct
import sys
from pathlib import Path

KNOWN = "d423c5ffc75e4145212dec6ea23ce2d170aba3423c12bf612fd3e9cdd3619f26"


def atoms(data):
    while data:
        tag, size = struct.unpack_from("<4sI", data)
        if not 8 <= size <= len(data):
            raise ValueError("Invalid atom length")
        yield tag[::-1], data[8:size]
        data = data[size:]


def observe(binary, prior, current):
    data = binary.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    print("Evidence only. No selection. DSF SHA256", digest)
    if digest != KNOWN:
        raise ValueError("Not the known B DSF")
    for tag, body in atoms(data[12:-16]):
        if tag == b"GEOD":
            for name, value in atoms(body):
                if name == b"POOL":
                    print("POOL count and depth", struct.unpack_from("<IB", value))
                elif name == b"SCAL":
                    print(
                        "SCAL bytes",
                        len(value),
                        "pairs",
                        list(struct.iter_unpack("<ff", value)),
                    )
        elif tag == b"CMDS":
            print("CMDS", body.hex())
    dumps = []
    for file in (prior, current):
        raw = file.read_bytes()
        lines = raw.decode("utf-8-sig").splitlines()
        print(file.name, hashlib.sha256(raw).hexdigest(), len(lines), "lines")
        for line in lines:
            if line.startswith(("HEIGHTS ", "OBJECT ", "# Result code:")):
                print(line)
        dumps.append(lines)
    # Keep path comments and HEIGHTS. Show all other differences as well.
    for line in difflib.unified_diff(
        *dumps, fromfile=prior.name, tofile=current.name, lineterm="", n=0
    ):
        print(line)


if __name__ == "__main__":
    observe(*map(Path, sys.argv[1:]))
