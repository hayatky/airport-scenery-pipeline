"""Local handoff checks, no uploads."""

import hashlib
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_hash(path, expected):
    if digest(path) != expected:
        raise ValueError(f"Unexpected trial input or output: {path}")


def sums(folder):
    paths = sorted(
        p.relative_to(folder)
        for p in folder.rglob("*")
        if p.is_file()
        and p.relative_to(folder) not in (Path("READY"), Path("SHA256SUMS"))
    )
    target = folder / "SHA256SUMS"
    target.write_text(
        "".join(f"{digest(folder / p)}  {p.as_posix()}\n" for p in paths),
        encoding="utf-8",
    )
    return digest(target)


def finish(folder, expected):
    require_hash(folder / "candidate.zip", expected)
    sums(folder)
    (folder / "READY").write_text(expected + "\n")
