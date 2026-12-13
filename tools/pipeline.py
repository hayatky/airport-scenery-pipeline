# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify tracked ROMY inputs, retrieve immutable assets and report conversion work."""

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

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
    for name, expected in config["assets"].items():
        if not include_extras and name != "model/ROMY.blend":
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


def check_inputs(folder, cfg):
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
    parser.add_argument("--airport", default="ROMY")
    parser.add_argument(
        "--all",
        action="store_true",
        help="Include optional camera study, walkthroughs and music",
    )
    args = parser.parse_args()
    check(re.fullmatch("[A-Z]{4}", args.airport), "Expected a four-letter ICAO code")
    folder = ROOT / "airports" / args.airport
    cfg = read(folder / "airport.json")
    check(
        cfg["icao"] == args.airport and re.fullmatch(r"v\d+\.\d+\.\d+", cfg["release"]),
        "Invalid manifest",
    )
    if args.command == "plan":
        inventory = read(folder / "references/inventory.json")
        pilot = cfg["pilot"]
        parts = [inventory[key] for key in pilot["sections"]]
        counts = {
            k: sum(p[k] for p in parts)
            for k in ("instances", "meshes_without_uv", "triangles")
        }
        targets = [read(f) for f in sorted((ROOT / "targets").glob("*/target.json"))]
        check({t["id"] for t in targets} == {"xplane12", "msfs2024"}, "Missing target")
        print(
            json.dumps(
                {
                    "airport": cfg["icao"],
                    "pilot": pilot,
                    "source_counts": counts,
                    "targets": targets,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return
    check_inputs(folder, cfg)
    assets(folder, cfg, args.command, args.all)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
