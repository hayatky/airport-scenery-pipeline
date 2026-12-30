# SPDX-License-Identifier: GPL-3.0-or-later
"""Build local runtime candidates from verified archives and explicit public files."""

import hashlib
import io
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

from tools.compare_scenery_zips import compare, inventory

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MS = "rjsm-b48-native-m06-g07"
PACKS = (
    "RJSM_Misawa",
    "RJSM_Office",
    "RJSM_Test_F02",
    "RJSM_Test_BusPost",
    "RJSM_Test_BusRoof",
)
BAD = re.compile(
    rb"(?i)(?:/users/|/volumes/|/home/|/private/var/|/tmp/|[a-z]:[\\/][a-z0-9_.-]{2,}[\\/]|\\\\[^\\ ]+\\users\\|rjsm-20261230-|local-only/|[a-z0-9][a-z0-9_.+-]{0,62}@[a-z0-9.-]+\.[a-z]{2,})"
)


def scan(k, data):
    if k.lower().endswith(".png"):
        with Image.open(io.BytesIO(data)) as img:
            img.load()
            data = repr(img.info).encode()
    for b in (data, data.replace(b"\x00", b"")):
        username = Path.home().name.encode().lower()
        if len(username) >= 4 and username in b.lower():
            raise ValueError(("local account", k))
        if BAD.search(b.replace(b"://", b":")):
            raise ValueError(("private path or contact", k))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def build(sim, archive, report, out):
    if sim not in ("xp", "msfs"):
        raise ValueError(sim)
    old = inventory([archive])
    ref = json.loads(report.read_text(encoding="utf-8-sig"))
    docs = HERE / "docs"
    extra = {
        k: REPO / k for k in ("LICENSE", "LICENSING.md", "LICENSES/CC-BY-SA-4.0.txt")
    }
    extra.update({k: docs / k for k in ("NOTICE.md", "OFL-NotoSansJP.txt")})
    extra.update({k: docs / sim / k for k in ("README.md", "README.en.md")})
    if sim == "xp":
        if (
            len(ref) != 31
            or {p.split("/")[1] for p in ref} != set(PACKS)
            or not all(p.startswith("Custom Scenery/") for p in ref)
        ):
            raise ValueError("packs")
        for k in ["README.md", *(p + ".txt" for p in PACKS)]:
            extra["Overlay-source/" + k] = HERE / "Overlay-source" / k
    else:
        sdk = ref["sdk"]
        ref = {MS + "/" + k: v for k, v in sdk["sha256"].items()}
        if (sdk["builds"], sdk["errors"], sdk["warnings"], sdk["ktx2"], len(ref)) != (
            2,
            0,
            0,
            69,
            144,
        ):
            raise ValueError("SDK")
    if old != ref:
        raise ValueError(compare(ref, old))
    out.mkdir()
    dest = out / f"RJSM-{sim}.zip"
    expected = old | {k: sha(p.read_bytes()) for k, p in extra.items()}
    with zipfile.ZipFile(archive) as src, zipfile.ZipFile(dest, "x") as z:
        for k in sorted(expected):
            data = src.read(k) if k in old else extra[k].read_bytes()
            scan(k, data)
            z.writestr(
                zipfile.ZipInfo(k),
                data,
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=6,
            )
    got = inventory([dest])
    if got != expected:
        raise ValueError(compare(expected, got))
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(dest) as z:
        z.extractall(tmp)
        check = {
            p.relative_to(tmp).as_posix(): sha(p.read_bytes())
            for p in Path(tmp).rglob("*")
            if p.is_file()
        }
        if check != expected:
            raise ValueError("extraction")
    summary = dict(
        input_sha=sha(archive.read_bytes()),
        reference_sha=sha(report.read_bytes()),
        archive_sha=sha(dest.read_bytes()),
        extracted=len(got),
        **compare(old, got),
    )
    (out / "comparison.json").write_text(json.dumps(summary, indent=2) + "\n")
    (out / "files.sha256").write_text("".join(f"{v}  {k}\n" for k, v in got.items()))
    print(dest, summary)


if __name__ == "__main__":
    build(sys.argv[1], *map(Path, sys.argv[2:]))
