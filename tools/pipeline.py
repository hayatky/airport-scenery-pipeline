# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify airport inputs, retrieve immutable assets and report conversion work."""

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path
from uuid import UUID

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.bundle_inputs import validate_manifest

ROOT = Path(__file__).resolve().parents[1]
REPO = "hayatky/airport-scenery-pipeline"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def assets(folder, config, mode, include_extras):
    legacy = "model/ROMY.blend"
    defaults = config.get(
        "default_assets", [legacy] if legacy in config["assets"] else []
    )
    check(
        isinstance(defaults, list)
        and all(isinstance(n, str) and n in config["assets"] for n in defaults),
        "Invalid default_assets",
    )
    for name, expected in config["assets"].items():
        if not include_extras and name not in defaults:
            continue
        check(
            ".." not in name
            and re.fullmatch(
                r"(model/[A-Za-z0-9._-]+\.blend"
                r"|movie/[A-Za-z0-9._-]+\.(?:mp4|wav)"
                r"|scenery/[A-Za-z0-9._-]+\.(?:blend|zip))",
                name,
            ),
            name,
        )
        target = folder / name
        check(
            not target.is_symlink()
            and target.resolve().is_relative_to(folder.resolve()),
            name,
        )
        if mode == "fetch" and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            tag = config.get("asset_releases", {}).get(name, config["release"])
            check(re.fullmatch(r"v\d+\.\d+\.\d+", tag), "Invalid asset release")
            url = f"https://github.com/{REPO}/releases/download/{tag}/{target.name}"
            with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
                part = Path(tmp) / target.name
                with (
                    urllib.request.urlopen(url, timeout=90) as response,
                    part.open("xb") as fp,
                ):
                    shutil.copyfileobj(response, fp)
                check(digest(part) == expected, f"Download checksum mismatch: {name}")
                # Exclusive creation prevents overwriting a file saved during the download.
                target.hardlink_to(part)
        if mode != "check" or target.exists():
            check(
                target.is_file() and digest(target) == expected,
                f"Missing or modified: {name}. Preserve edits separately before fetching.",
            )
            print("OK", name)


def facilities(folder, icao=None):
    names, guids = set(), set()
    result = []
    for path in sorted(folder.glob("scenery/*/manifest.json")):
        data = read(path)
        check(isinstance(data, dict), f"Invalid manifest: {path}")
        asset = data.get("asset")
        check(
            isinstance(asset, str) and re.fullmatch(r"[A-Za-z0-9_-]+", asset),
            f"Invalid asset in {path}",
        )
        check(asset.casefold() not in names, f"Duplicate asset: {asset}")
        names.add(asset.casefold())
        try:
            guid = UUID(str(data.get("guid")))
        except ValueError as exc:
            raise ValueError(f"Invalid guid for {asset}") from exc
        check(guid not in guids, f"Duplicate guid: {guid}")
        guids.add(guid)
        check(isinstance(data.get("placement"), dict), f"Missing placement for {asset}")
        validate_manifest(data, icao)
        result.append(
            dict(
                name=path.parent.name,
                asset=asset,
                profile=data.get("profile", "building"),
                guid=data["guid"],
                placement=data["placement"],
                verified_in_sim=data.get("verified_in_sim", False),
                **({"instances": data["instances"]} if "instances" in data else {}),
            )
        )
    return result


def check_status(status, verified, source):
    check(status in ("planned", "in_progress", "verified"), f"{source}: invalid status")
    check(
        verified is (status == "verified"), f"{source}: inconsistent verification flag"
    )


def target_plan(cfg):
    records = cfg.get("sim_verification", {})
    check(isinstance(records, dict), "Invalid sim_verification")
    paths = sorted((ROOT / "targets").glob("*/target.json"))
    ids = {path.parent.name for path in paths}
    check(ids == {"xplane12", "msfs2024"}, "Missing target")
    check(
        records.keys() <= ids,
        f"Unknown sim_verification targets: {sorted(records.keys() - ids)}",
    )

    result = []
    for path in paths:
        target = read(path)
        name = path.parent.name
        check(
            isinstance(target, dict) and target.get("id") == name,
            f"Invalid target: {path}",
        )
        source = f"sim_verification.{name}"
        fields = {"status", "verified_in_sim", "verified_release", "scope"}
        check(
            fields.isdisjoint(target),
            f"Move airport verification from {path} to {source}",
        )
        check_status(
            target.get("toolchain_status"), target.get("toolchain_verified"), path
        )

        record = records.get(name, {"status": "planned", "verified_in_sim": False})
        check(isinstance(record, dict) and record.keys() <= fields, f"Invalid {source}")
        check_status(record.get("status"), record.get("verified_in_sim"), source)
        if "verified_release" in record:
            tag = record["verified_release"]
            check(
                record["verified_in_sim"]
                and isinstance(tag, str)
                and re.fullmatch(r"v\d+\.\d+\.\d+", tag),
                f"Invalid {source}.verified_release",
            )
        if "scope" in record:
            check(
                isinstance(record["scope"], str) and record["scope"].strip(),
                f"Invalid {source}.scope",
            )
        result.append(target | record)
    return result


def check_inputs(folder, cfg):
    facilities(folder, cfg["icao"])
    if not (folder / "references/images.json").is_file():
        print(f"{cfg['icao']}: facility manifests OK")
        return
    refs = folder / "references"
    images = read(refs / "images.json")
    gallery = (folder / "images/index.html").read_text(encoding="utf-8")
    names = re.findall(r'src="([^"]+\.jpg)"', gallery)
    check(
        sorted(names)
        == sorted(images)
        == sorted(p.name for p in (folder / "images").glob("*.jpg")),
        "Gallery/image manifest mismatch",
    )
    check(
        names == re.findall(r'href="([^"]+\.jpg)"', gallery), "Gallery links mismatch"
    )
    for name, attrs in images.items():
        check(digest(folder / "images" / name) == attrs["sha256"], name)
    for report in ("verification", "preservation", "service-check", "contact"):
        check(read(refs / (report + ".json"))["passed"], report)
    check(
        read(refs / "preservation.json")["baseline"]
        == cfg["assets"]["model/ROMY.blend"],
        "Model baseline",
    )
    check(not any(read(refs / "walk.json").values()), "Route obstruction")
    check(
        not any(v["outside_tolerance"] for v in read(refs / "surfaces.json").values()),
        "Floor heights",
    )
    print(f"{cfg['icao']}: {len(images)} images and recorded checks OK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "fetch", "verify", "plan"])
    parser.add_argument(
        "--root", type=Path, default=ROOT, help="Project root containing airports/"
    )
    parser.add_argument("--airport", default="ROMY")
    parser.add_argument(
        "--all",
        action="store_true",
        help="Include optional camera study, walkthroughs and music",
    )
    args = parser.parse_args()
    check(re.fullmatch("[A-Z]{4}", args.airport), "Expected a four-letter ICAO code")
    folder = args.root / "airports" / args.airport
    cfg = read(folder / "airport.json")
    check(
        cfg["icao"] == args.airport and re.fullmatch(r"v\d+\.\d+\.\d+", cfg["release"]),
        "Invalid manifest",
    )
    if args.command in ("check", "plan"):
        targets = target_plan(cfg)
    if args.command == "plan":
        if (folder / "references/inventory.json").is_file():
            inventory = read(folder / "references/inventory.json")
            pilot = cfg["pilot"]
            parts = [inventory[key] for key in pilot["sections"]]
            counts = {
                k: sum(p[k] for p in parts)
                for k in ("instances", "meshes_without_uv", "triangles")
            }
            plan = dict(
                airport=cfg["icao"], pilot=pilot, source_counts=counts, targets=targets
            )
        else:
            plan = dict(
                airport=cfg["icao"],
                facilities=facilities(folder, cfg["icao"]),
                targets=targets,
            )
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return
    check_inputs(folder, cfg)
    assets(folder, cfg, args.command, args.all)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
