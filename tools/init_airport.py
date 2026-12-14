# SPDX-License-Identifier: GPL-3.0-or-later
"""Create an airport or add a facility without replacing existing files."""

import argparse
import json
import math
import re
from pathlib import Path
from uuid import uuid4


def create(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        if isinstance(content, dict):
            content = json.dumps(content, ensure_ascii=False, indent=2) + "\n"
        stream.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("icao")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Project root containing airports/",
    )
    parser.add_argument("--name")
    for key in ("lat", "lon", "elevation", "heading"):
        parser.add_argument("--" + key, type=float)
    parser.add_argument("--add-asset")
    parser.add_argument(
        "--profile",
        choices=("tower", "building", "hero_terminal", "showcase_terminal"),
        default="building",
    )
    parser.add_argument("--no-glass", action="store_true")
    args = parser.parse_args()
    icao, facility = args.icao, args.add_asset
    if not re.fullmatch("[A-Z]{4}", icao):
        parser.error("Expected four uppercase ICAO letters")
    if facility is not None and not re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", facility):
        parser.error("Invalid facility name")
    folder = args.root / "airports" / icao
    path = folder / "airport.json"
    if any(
        p.is_symlink()
        for p in (
            folder.parent,
            folder,
            path,
            folder / "scenery",
            folder / "scenery" / (facility or ""),
        )
    ):
        parser.error("Refusing symlink destination")
    if path.exists():
        if not facility:
            parser.error("Airport already exists. Use --add-asset to add a facility")
        airport = json.loads(path.read_text(encoding="utf-8"))
        if airport["icao"] != icao:
            parser.error("ICAO mismatch")
    else:
        if not args.name or args.lat is None or args.lon is None:
            parser.error("New airports require --name, --lat and --lon")
        airport = dict(
            icao=icao,
            name=args.name,
            release="v0.1.0",
            assets={},
            lat=args.lat,
            lon=args.lon,
            elevation=args.elevation or 0,
            heading=args.heading or 0,
        )
    placement = {
        k: getattr(args, k) if getattr(args, k) is not None else airport.get(k)
        for k in ("lat", "lon", "heading")
    }
    if None in placement.values() or not (
        -90 <= placement["lat"] < 90
        and -180 <= placement["lon"] < 180
        and 0 <= placement["heading"] < 360
        and math.isfinite(airport.get("elevation", 0))
    ):
        parser.error("Invalid airport coordinates, elevation or heading")
    files = {}
    if not path.exists():
        files = {
            path: airport,
            folder
            / "AGENTS.md": f"# {icao} の作業手順\n\nリポジトリの AGENTS.md に従い、作業用ファイルは work/ に置きます。施設の GUID は変更しません。\n",
            folder
            / "README.md": f"# {icao} {args.name}\n\n基準点の緯度 {args.lat}、経度 {args.lon}、標高 {airport['elevation']} m。施設ごとに配置を確認してください。\n",
            folder
            / "scenery/README.md": "# 施設一覧\n\n施設ごとの manifest.json に配置と固定 GUID を記録します。両シミュレーターでの動作は未検証です。\n",
        }
    if facility:
        asset = f"{icao}_{facility[0].upper()}{facility[1:]}"
        for existing in folder.glob("scenery/*/manifest.json"):
            if (
                json.loads(existing.read_text(encoding="utf-8"))["asset"].casefold()
                == asset.casefold()
            ):
                parser.error("Asset already exists")
        files[folder / "scenery" / facility / "manifest.json"] = dict(
            asset=asset,
            prefix=f"T_{asset}_Opaque",
            package=f"{icao}-{facility}".lower().replace("_", "-"),
            guid=str(uuid4()).upper(),
            profile=args.profile,
            has_glass=not args.no_glass,
            min_size=[35, 18, 6, 0],
            placement=dict(placement, approximate=True),
            verified_in_sim=False,
        )
    for dest in files:
        if dest.exists() or dest.is_symlink():
            parser.error(f"Already exists: {dest.name}")
    for dest, content in files.items():
        create(dest, content)


if __name__ == "__main__":
    main()
