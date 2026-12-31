# SPDX-License-Identifier: GPL-3.0-or-later
"""Repack a private simulator input unchanged with exactly six staged documents."""

import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from airports.RJSM.release04.runtime import BAD, MS, PACKS, scan
from tools.compare_scenery_zips import compare, inventory

from ..shared import digest, require_hash
from .check_base import PACK, TILE

PAIR = "rjsm-b05-pair"
DOCS = {
    "README.md",
    "README.en.md",
    "NOTICE.md",
    "LICENSE",
    "LICENSING.md",
    "LICENSES/CC-BY-SA-4.0.txt",
}


def scan_texture(name, data):
    """Inspect the SDK pair's BC1/BC5 KTX2 metadata separately from block data."""
    if data[:12] != bytes.fromhex("ab4b5458203230bb0d0a1a0a") or len(data) < 344:
        raise ValueError("KTX2 header")
    fmt, size, w, h, depth, layers, faces, levels, scheme, dfd, dl, kvd, kl, sgd, sl = (
        struct.unpack_from("<13I2Q", data, 12)
    )
    block = {133: 8, 142: 16}.get(fmt)
    if (
        not block
        or (size, w, h, depth, layers, faces, levels, scheme, dfd, sgd, sl)
        != (1, 1024, 1024, 0, 0, 1, 11, 0, 344, 0, 0)
        or kvd != dfd + dl
    ):
        raise ValueError("unexpected pair texture")
    end = kvd + kl
    scan(name, data[:end])
    for level in reversed(range(levels)):
        offset, length, raw = struct.unpack_from("<3Q", data, 80 + 24 * level)
        if (
            offset != ((end + 15) // 16 * 16 if level == levels - 1 else end)
            or any(data[end:offset])
            or length != raw
            or length != max(1, (w >> level) // 4) ** 2 * block
        ):
            raise ValueError("KTX2 mip bounds")
        end = offset + length
    if end != len(data) or BAD.search(data) or BAD.search(data.replace(b"\x00", b"")):
        raise ValueError("KTX2 length or private path")
    # One pinned BC1 block in the tested Arc COMP has a four-byte account-like sequence.
    if (
        name
        == f"{PAIR}/scenery/{PAIR}/modelLib/texture/T_RJSM_B05MAINARC_OPAQUE_COMP.PNG.KTX2"
        and hashlib.sha256(data).hexdigest()
        == "ab9fac495fd7c51d9a93c3c8cb011c1b3a65839b61ab5dd0d74f07929a109a05"
    ):
        if not offset <= 367605 < 367609 <= end:
            raise ValueError("expected BC1 level zero")
        data = data[:367605] + b"####" + data[367609:]
    scan(name, data)


def runtime(sim, archive, report):
    actual = inventory([archive])
    if sim == "xp":
        require_hash(
            report, "7104daf30a9be4e01920a081426828c64a7819f194576677ee09047096ad25a2"
        )
        require_hash(
            archive, "e8eccfd449e89be25402ed80c68db08b82ff412134092de143a1e41d5baa82bb"
        )
        expected = json.loads(report.read_bytes())
        if len(expected) != 13 or PACK + "/" + TILE not in expected:
            raise ValueError("XP")
    else:
        sdk = json.loads(report.read_text(encoding="utf-8-sig"))["sdk"]
        if [sdk[k] for k in ("builds", "errors", "warnings", "ktx2")] != [2, 0, 0, 8]:
            raise ValueError("SDK checks")
        base = f"scenery/{PAIR}/"
        allowed = {
            "manifest.json",
            "layout.json",
            "bglIndex.bout",
            f"ContentInfo/{PAIR}/ContentHistory.json",
            base + "modelLib/modelLib.BGL",
            base + "scene/placement.bgl",
        }
        for asset in ("MAINARC", "CONTEXTWEST"):
            for slot in ("ALBD", "COMP", "NORM", "EMIS"):
                name = (
                    base + f"modelLib/texture/T_RJSM_B05{asset}_OPAQUE_{slot}.PNG.KTX2"
                )
                allowed.update([name, name + ".json"])
        if set(sdk["sha256"]) != allowed:
            raise ValueError("Unexpected SDK files")
        expected = {PAIR + "/" + p: h for p, h in sdk["sha256"].items()}
    if actual != expected:
        raise ValueError("runtime differs from recorded inventory")
    with zipfile.ZipFile(archive) as z:
        if sim == "msfs":
            rows = json.loads(z.read(PAIR + "/layout.json").decode("utf-8-sig"))[
                "content"
            ]
            sizes = {
                PAIR + "/" + r["path"].replace("\\", "/").casefold(): r["size"]
                for r in rows
            }
            files = {
                p.casefold(): z.getinfo(p).file_size
                for p in actual
                if p not in {PAIR + "/manifest.json", PAIR + "/layout.json"}
            }
            if len(sizes) != len(rows) or sizes != files:
                raise ValueError("layout")
        for p in actual:
            (scan_texture if p.lower().endswith(".ktx2") else scan)(p, z.read(p))
    return actual


def files(root):
    return {
        p.relative_to(root).as_posix(): digest(p)
        for p in root.rglob("*")
        if p.is_file()
    }


def copy_fresh(source, target):
    if any(
        p.name.casefold() == target.name.casefold() for p in target.parent.iterdir()
    ):
        raise FileExistsError(target)
    shutil.copytree(source, target)


def build(sim, archive, report, docs, civil, out, previous=None):
    before = runtime(sim, archive, report)
    out.mkdir()
    name = out / f"RJSM-base-{sim}.zip"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        stage = root / "docs"
        cmd = [sys.executable, "-B", docs / "stage.py", sim, stage]
        if sim == "msfs":
            cmd.extend(["--ms-zip", archive])
        subprocess.run(cmd, check=True)
        extra = files(stage)
        if set(extra) != DOCS:
            raise ValueError("documents")
        for path in DOCS:
            scan(path, (stage / path).read_bytes())
        for path in ("README.md", "README.en.md"):
            body = (stage / path).read_text()
            terms = (
                ["SCENERY_PACK " + PACK + "/", "*GLOBAL_AIRPORTS*", "scenery_packs.ini"]
                if sim == "xp"
                else [PAIR, "Community", "layout.json", "manifest.json"]
            )
            if not all(t in body for t in terms):
                raise ValueError("installation text")
        with (
            zipfile.ZipFile(archive) as z,
            zipfile.ZipFile(root / "test.zip", "x") as dest,
        ):
            for p in sorted(before | extra):
                dest.writestr(
                    zipfile.ZipInfo(p),
                    z.read(p) if p in before else (stage / p).read_bytes(),
                    compress_type=zipfile.ZIP_DEFLATED,
                )
        after = inventory([root / "test.zip"])
        if after != before | extra:
            raise ValueError("repack")
        if previous:
            delta = compare(inventory([previous]), after)
            if (
                delta["changed"] != ["README.en.md", "README.md"]
                or delta["added"]
                or delta["removed"]
            ):
                raise ValueError(
                    "changes beyond the two guides, or missing guide revision"
                )
        expanded = root / "empty"
        with zipfile.ZipFile(root / "test.zip") as z:
            z.extractall(expanded)
        if files(expanded) != after:
            raise ValueError("extract")
        live = root / "simulation"
        prefixes = (
            ["Custom Scenery/" + k + "/" for k in PACKS] if sim == "xp" else [MS + "/"]
        )
        original = {
            p: h
            for p, h in inventory([civil]).items()
            if any(p.startswith(k) for k in prefixes)
        }
        if len(original) != (31 if sim == "xp" else 144):
            raise ValueError("civil")
        with zipfile.ZipFile(civil) as z:
            z.extractall(live, original)
        folder = PACK if sim == "xp" else PAIR
        target = live / folder
        for conflict in (target, target.with_name(target.name.swapcase())):
            conflict.mkdir()
            sentinel = conflict / "existing"
            sentinel.write_bytes(b"keep")
            try:
                copy_fresh(expanded / folder, target)
            except FileExistsError:
                if (
                    files(conflict) != {"existing": digest(sentinel)}
                    or sentinel.read_bytes() != b"keep"
                ):
                    raise ValueError("modified existing folder") from None
            else:
                raise ValueError("accepted conflicting folder")
            sentinel.unlink()
            conflict.rmdir()
        copy_fresh(expanded / folder, target)
        if files(live) != original | before:
            raise ValueError("coexistence")
        shutil.rmtree(live / folder)
        if files(live) != original:
            raise ValueError("removal")
        shutil.copyfile(root / "test.zip", name)
        if inventory([name]) != after:
            raise ValueError("final")
    audit = dict(
        input_sha=digest(archive),
        report_sha=digest(report),
        sha256=digest(name),
        civil_restored=len(original),
        conflicts_rejected=["exact", "case-insensitive"],
        previous_sha=digest(previous) if previous else None,
        previous_diff=delta if previous else None,
        **compare(before, after),
    )
    (out / "comparison.json").write_text(json.dumps(audit, indent=2) + "\n")
    (out / "files.sha256").write_text("".join(f"{h}  {p}\n" for p, h in after.items()))
    print(audit)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("sim", choices=["xp", "msfs"])
    for k in ("archive", "report", "docs", "civil", "out"):
        cli.add_argument(k, type=Path)
    cli.add_argument("--previous", type=Path)
    build(**vars(cli.parse_args()))
