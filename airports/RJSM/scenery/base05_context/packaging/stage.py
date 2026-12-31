# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage only the six public documents. Never modify runtime archives."""

import argparse
import re
import zipfile
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def package(archive):
    with zipfile.ZipFile(archive) as z:
        paths = {PurePosixPath(n) for n in z.namelist()}
    found = {
        p.parent
        for p in paths
        if p.name == "manifest.json" and p.with_name("layout.json") in paths
    }
    if len(found) != 1:
        raise ValueError("Expected one MSFS package folder")
    folder = found.pop()
    if (
        not re.fullmatch(r"[A-Za-z0-9_-]+", folder.name)
        or folder.name == "rjsm-b48-native-m06-g07"
        or folder.parent.as_posix() not in (".", "Community")
    ):
        raise ValueError("Check MSFS package name and nesting")
    return folder.name


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=["xp", "msfs", "blender"])
    parser.add_argument("destination", type=Path)
    parser.add_argument("--ms-zip", type=Path)
    args = parser.parse_args()
    if bool(args.ms_zip) != (args.kind == "msfs"):
        parser.error("Only msfs requires --ms-zip")
    name = package(args.ms_zip) if args.ms_zip else None
    docs = {
        n: (ROOT / n).read_bytes() for n in ["LICENSE", "LICENSES/CC-BY-SA-4.0.txt"]
    }
    docs["LICENSING.md"] = (HERE / "LICENSING.md").read_bytes()
    docs["NOTICE.md"] = (HERE / "NOTICE.md").read_bytes()
    for file in ["README.md", "README.en.md"]:
        body = (HERE / args.kind / file).read_text()
        if name:
            label = "導入フォルダー" if file == "README.md" else "Package folder"
            body = body.replace("\n## ", "\n" + label + " — `" + name + "`\n\n## ", 1)
        docs[file] = body.encode()
    for key in ["README.md", "README.en.md", "NOTICE.md", "LICENSING.md"]:
        body = docs[key].decode()
        for link in re.findall(r"\]\(([^)]+)\)", body):
            if not link.startswith("https://") and link not in docs:
                raise ValueError(link)
        if re.search(
            r"/Users/|/Volumes/|local-only|windows-|\.png\b|\.jpg\b|TODO|TBD", body
        ):
            raise ValueError(key)
    args.destination.mkdir()
    for key, data in docs.items():
        f = args.destination / key
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(data)
    print(args.kind, name or "", len(docs), "documents")


if __name__ == "__main__":
    main()
