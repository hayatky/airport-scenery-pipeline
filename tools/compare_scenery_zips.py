# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare every uncompressed file in scenery archives without writing to disk."""

import argparse
import hashlib
import json
import stat
from pathlib import Path
from zipfile import BadZipFile, ZipFile


def inventory(paths: list[Path]) -> dict[str, str]:
    hashes = {}
    seen = set()
    for path in paths:
        with ZipFile(path) as archive:
            for entry in archive.infolist():
                name = entry.filename
                if entry.is_dir():
                    continue
                parts = name.split("/")
                if (
                    "\\" in name
                    or ":" in name
                    or any(p in ("", ".", "..") for p in parts)
                    or stat.S_ISLNK(entry.external_attr >> 16)
                    or name.casefold() in seen
                ):
                    raise ValueError(f"Unsafe or ambiguous ZIP entry: {name}")
                seen.add(name.casefold())
                with archive.open(entry) as stream:
                    hashes[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    if not hashes:
        raise ValueError("No files to compare")
    return hashes


def compare(before: dict[str, str], after: dict[str, str]) -> dict:
    common = before.keys() & after.keys()
    changed = sorted(n for n in common if before[n] != after[n])
    return {
        "unchanged": len(common) - len(changed),
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "changed": changed,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument(
        "--extra-reference",
        type=Path,
        action="append",
        default=[],
        help="Merge a separately tested optional ZIP into the reference inventory",
    )
    parser.add_argument("--full", action="store_true", help="Include per-file hashes")
    args = parser.parse_args()
    try:
        before = inventory([args.reference, *args.extra_reference])
        after = inventory([args.candidate])
    except (BadZipFile, OSError, RuntimeError, ValueError) as exc:
        parser.error(str(exc))
    result = compare(before, after)
    if args.full:
        result.update(before=before, after=after)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(before != after)


if __name__ == "__main__":
    raise SystemExit(main())
