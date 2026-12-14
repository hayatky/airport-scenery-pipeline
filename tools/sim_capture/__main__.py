# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only package, log and Global Airports checks."""

import argparse
from pathlib import Path

from .environment import xplane
from .summarize import save, verify_deploy
from .xplane12 import global_airports, inspect_log


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--deploy", type=Path, nargs=2, metavar=("SOURCE", "DEST"))
    parser.add_argument("--pack")
    parser.add_argument("--airport", nargs=3, metavar=("ICAO", "LAT", "LON"))
    args = parser.parse_args(argv)
    results = {}
    if args.deploy:
        results["deploy"] = verify_deploy(*args.deploy)
    if args.pack or args.airport:
        root = xplane()
        if not root:
            parser.error("Set XPLANE_ROOT")
        if args.pack:
            results["log"] = inspect_log(root / "Log.txt", args.pack)
        if args.airport:
            icao, lat, lon = args.airport
            results["airport"] = global_airports(
                root / "Global Scenery/Global Airports/Earth nav data",
                icao,
                float(lat),
                float(lon),
            )
    if not results:
        parser.error("Select at least one check")
    save(args.output, **results)
    return int(any(not result.get("passed", True) for result in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
