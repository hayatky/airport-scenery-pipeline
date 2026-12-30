"""Offline selection only. No simulator configuration or installed files are modified."""

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
column = root / "column-xp02"
sys.path.insert(0, str(column))
import audit  # noqa: E402
from export_facade_check import inspect  # noqa: E402


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    if digest(column / "SHA256SUMS") != "__COLUMN_SUMS__":
        raise ValueError("Wrong audit release")
    audit.verify()
    for row in (root / "SHA256SUMS").read_text().splitlines():
        h, k = row.split(maxsplit=1)
        if digest(root / k) != h:
            raise ValueError(k)
    if digest(root / "candidate.zip") != (root / "READY").read_text().strip():
        raise ValueError("READY")


def extract(out, mode):
    expected = json.loads((root / f"files-{mode}.json").read_text())
    (key,) = [
        k
        for k in expected
        if k.startswith("Custom Scenery/RJSM_Misawa/") and k.endswith(".dsf")
    ]
    with zipfile.ZipFile(root / "candidate.zip") as z:
        if len(z.namelist()) != 31 or set(z.namelist()) != set(expected):
            raise ValueError("Wrong files")
        for k in expected:
            if not k.startswith("Custom Scenery/") or ".." in Path(k).parts:
                raise ValueError(k)
            data = (
                (root / "replacement-B.dsf").read_bytes()
                if mode == "B" and k == key
                else z.read(k)
            )
            if hashlib.sha256(data).hexdigest() != expected[k]:
                raise ValueError(k)
            f = out / k
            f.parent.mkdir(parents=True, exist_ok=True)
            with f.open("xb") as stream:
                stream.write(data)
            if digest(f) != expected[k]:
                raise ValueError(k)
    (out / "SELECTED.txt").write_text(mode + " " + expected[key] + "\n")
    print("SELECTED", mode, "31 files", expected[key])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("tool")
    cli.add_argument("out", type=Path)
    cli.add_argument("tiles", nargs="+", type=Path)
    cli.add_argument("--inventory-confirmed", action="store_true")
    args = cli.parse_args()
    verify()
    args.out.mkdir()
    tiles = [p.resolve() for p in args.tiles]
    if digest(tiles[0]) != audit.SHA:
        raise ValueError("Global Airports changed; stop")
    dump = args.out / "facades.txt"
    audit.decode(args.tool, tiles[0], dump)
    if (
        not dump.read_text(encoding="utf-8-sig", errors="replace")
        .strip()
        .endswith("# Result code: 0")
    ):
        raise ValueError("Incomplete tile")
    inspect(dump, json.loads((root / "combined.json").read_text()))
    mode = "A"
    if args.inventory_confirmed:
        try:
            audit.main(args.tool, args.out / "audit-result02", *tiles)
        except Exception as exc:
            print("B withheld; fallback A:", repr(exc))
        else:
            mode = "B"
    extract(args.out, mode)
