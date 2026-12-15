# SPDX-License-Identifier: GPL-3.0-or-later
"""Build one airport overlay. Use python -m targets.xplane12.bundle."""

import math
import re
import shutil
import subprocess
from pathlib import Path

from tools.bundle_inputs import (
    airport_icao,
    inputs,
    movable_source,
    parser,
    placements,
    texture_sets,
)


def overlay(models):
    definitions, objects, exclusions = [], [], []
    tiles = set()
    for _, cfg in models:
        points = list(placements(cfg, "xplane12"))
        tiles.update((math.floor(p["lat"]), math.floor(p["lon"])) for p in points)
        if "xplane12_movable_jetway" in cfg:
            continue
        for stem, _, _role in texture_sets(cfg):
            index = len(definitions)
            definitions.append(f"OBJECT_DEF objects/{stem}.obj")
            objects.extend((index, p["lon"], p["lat"], p["heading"]) for p in points)
    if len(tiles) != 1:
        raise ValueError("All placements must share a DSF tile")
    lat, lon = tiles.pop()
    for _, cfg in models:
        p = cfg.get("placement", {})
        default = p.get("xplane12_exclusion", p.get("exclusion"))
        for e in p.get("xplane12_exclusions", [default] if default else []):
            w, s, east, n = (
                e[key]
                for key in (
                    "longitudeMinimum",
                    "latitudeMinimum",
                    "longitudeMaximum",
                    "latitudeMaximum",
                )
            )
            if not (lon <= w < east <= lon + 1 and lat <= s < n <= lat + 1):
                raise ValueError("Invalid exclusion bounds for tile")
            for kind in ("exclude_obj", "exclude_fac", "exclude_for"):
                if e.get(kind, kind != "exclude_for"):
                    exclusions.append(f"PROPERTY sim/{kind} {w}/{s}/{east}/{n}")
    lines = [
        "A",
        "800",
        "DSF2TEXT",
        # Finer coordinate pools keep jetway roots within centimetres of portals.
        "DIVISIONS 64",
        "",
        "PROPERTY sim/planet earth",
        "PROPERTY sim/overlay 1",
        f"PROPERTY sim/west {lon}",
        f"PROPERTY sim/east {lon + 1}",
        f"PROPERTY sim/south {lat}",
        f"PROPERTY sim/north {lat + 1}",
        "PROPERTY sim/require_object 1/0",
        *sorted(set(exclusions)),
        *definitions,
    ]
    lines.extend(f"OBJECT {i} {x} {y} {h}" for i, x, y, h in objects)
    return lat, lon, lines


def verify(source, decoded):
    for prefix in ("OBJECT_DEF ", "PROPERTY sim/exclude_"):
        expected = [s for s in source if s.startswith(prefix)]
        actual = [s for s in decoded if s.startswith(prefix)]
        if prefix.startswith("PROPERTY"):
            expected.sort()
            actual.sort()
        if expected != actual:
            raise ValueError(f"DSF mismatch: {prefix}")
    if any(s.startswith("PROPERTY ") and s not in decoded for s in source):
        raise ValueError("Missing DSF property")
    # DSFTool may reorder objects when it groups them into coordinate pools.
    remaining = [s.split() for s in decoded if s.startswith("OBJECT ")]
    for line in source:
        if not line.startswith("OBJECT "):
            continue
        _, i, x, y, h = line.split()
        for row in remaining:
            _, j, a, b, c = row
            if (
                i == j
                and abs(float(x) - float(a)) <= 1e-5
                and abs(float(y) - float(b)) <= 1e-5
                and abs(math.remainder(float(h) - float(c), 360)) <= 0.01
            ):
                remaining.remove(row)
                break
        else:
            raise ValueError(f"Missing DSF placement: {line}")
    if remaining:
        raise ValueError(f"Unexpected DSF placements: {remaining}")


def check_jetways(count, expected, icao):
    if expected is None and icao == "ROMY":
        expected = 3
    if count < 1 or (expected is not None and count != expected):
        raise ValueError(f"Unexpected {icao} jetway count: {count}")


def airport_without_jetways(source, icao="ROMY", expected_jetways=None):
    return airport_override(source, icao, expected_jetways)


def airport_override(source, icao, expected_jetways, obj=None):
    """Keep the installed airport definition, including all ground and ATC data."""
    rows = []
    count = 0
    with source.open(encoding="utf-8-sig") as stream:
        header = [next(stream).strip(), next(stream).strip()]
        if header[1].split()[0] != "1200":
            raise ValueError("Expected apt.dat 1200")
        for line in stream:
            fields = line.split()
            if not fields:
                continue
            code = fields[0]
            if code in {"1", "16", "17", "99"}:
                if rows:
                    break
                if code != "1" or fields[4] != icao:
                    continue
            if not rows and code != "1":
                continue
            if code == "1500":
                count += 1
                if obj:
                    rows.extend([line.rstrip(), f"1501 objects/{obj}"])
            elif code == "1501":
                raise ValueError(f"Unexpected custom jetway at {icao}")
            else:
                rows.append(line.rstrip())
        else:
            raise ValueError(f"Missing or incomplete {icao} airport")
    check_jetways(count, expected_jetways, icao)
    if not any(row.startswith("100 ") for row in rows):
        raise ValueError(f"Unexpected {icao} runway or jetway data")
    return "\n".join([*header, "", *rows, "", "99", ""])


def retain_airport_detail(
    lines, global_lines, icao="ROMY", expected_jetways=None, *, movable=False
):
    """An apt.dat override also disables all filtered scenery in Global Airports."""
    ids = [
        s.split()[-1]
        for s in global_lines
        if s.startswith("PROPERTY sim/filter/aptid ")
    ]
    target = ids.index(icao)
    offset = sum(s.startswith("OBJECT_DEF ") for s in lines)
    boxes = {"obj": [], "fac": [], "for": []}
    for line in lines:
        if line.startswith("PROPERTY sim/exclude_"):
            _, key, bounds = line.split()
            boxes[key.removeprefix("sim/exclude_")].append(
                tuple(map(float, bounds.split("/")))
            )

    def excluded(kind, x, y):
        return any(
            w <= float(x) <= e and s <= float(y) <= n for w, s, e, n in boxes[kind]
        )

    definitions = [
        s for s in global_lines if s.startswith(("OBJECT_DEF ", "POLYGON_DEF "))
    ]
    objects = [s for s in definitions if s.startswith("OBJECT_DEF ")]
    polygons = [s for s in definitions if s.startswith("POLYGON_DEF ")]

    def forest_points(block):
        kept = [block[0]]
        for row in block[1:-1]:
            if row.startswith("POLYGON_POINT ") and excluded("for", *row.split()[1:3]):
                continue
            if row == "END_WINDING" and kept[-1] == "BEGIN_WINDING":
                kept.pop()
                continue
            kept.append(row)
        return (
            [*kept, "END_POLYGON"]
            if any(row.startswith("POLYGON_POINT ") for row in kept)
            else []
        )

    active = False
    detail = []
    jetways = 0
    stream = iter(global_lines)
    for line in stream:
        if line.startswith("FILTER "):
            active = int(line.split()[1]) == target
        elif active and line.startswith("OBJECT "):
            _, index, x, y, heading = line.split()
            if "AreaFlood" in objects[int(index)] or not excluded("obj", x, y):
                detail.append(f"OBJECT {offset + int(index)} {x} {y} {heading}")
        elif active and line.startswith("BEGIN_POLYGON "):
            block = [line]
            while block[-1] != "END_POLYGON":
                block.append(next(stream))
            resource = polygons[int(line.split()[1])]
            if "/Jetways/" in resource or (
                movable and resource.endswith("/Jetway_1_glass.fac")
            ):
                jetways += 1
                continue
            if (
                boxes["for"]
                and resource.endswith(".for")
                and int(line.split()[2]) & 512
            ):
                detail.extend(forest_points(block))
                continue
            first = next(s for s in block if s.startswith("POLYGON_POINT "))
            if not resource.endswith(".fac") or not excluded(
                "fac", *first.split()[1:3]
            ):
                detail.extend(block)
    check_jetways(jetways, expected_jetways, icao)
    if not detail:
        raise ValueError(f"Unexpected Global Airports {icao} DSF")
    start = next(
        (i for i, s in enumerate(lines) if s.startswith("OBJECT ")), len(lines)
    )
    return lines[:start] + definitions + lines[start:] + detail


def dsf_tile(lat, lon):
    lat, lon = math.floor(lat), math.floor(lon)
    return (
        Path(f"{lat // 10 * 10:+03d}{lon // 10 * 10:+04d}")
        / f"{lat:+03d}{lon:+04d}.dsf"
    )


def stage_jetway(work, settings, objects):
    source = movable_source(work, settings.get("source_dir", "xp12"))
    obj = source / settings["obj"]
    textures = {}
    with obj.open(encoding="utf-8") as stream:
        for line in stream:
            fields = line.partition("#")[0].split()
            if not fields or fields[0] not in {
                "TEXTURE",
                "TEXTURE_LIT",
                "TEXTURE_NORMAL",
            }:
                continue
            if (
                len(fields) < 2
                or fields[0] in textures
                or not re.fullmatch(r"[A-Za-z0-9_.-]+[.](png|dds)", fields[-1], re.I)
            ):
                raise ValueError(f"Invalid jetway texture: {line.strip()}")
            textures[fields[0]] = fields[-1]
    if "TEXTURE" not in textures:
        raise ValueError("Missing jetway TEXTURE")
    names = {obj.name, *textures.values()}
    existing = {p.name.casefold() for p in objects.iterdir()}
    for name in sorted(names):
        if name.casefold() in existing:
            raise ValueError(f"Duplicate jetway file: {name}")
        existing.add(name.casefold())
        shutil.copyfile(source / name, objects / name)


def bundle(
    root,
    pairs,
    tool,
    global_data=None,
    *,
    icao="ROMY",
    package_name=None,
    expected_jetways=None,
):
    if package_name is None:
        package_name = "ROMY_Miyako" if icao == "ROMY" else icao
    if not re.fullmatch("[A-Z]{4}", icao) or not re.fullmatch(
        "[A-Za-z0-9_-][A-Za-z0-9 _-]*", package_name
    ):
        raise ValueError("Invalid ICAO or package name")
    models = inputs(pairs, icao=icao)
    movable = [
        (work, cfg["xplane12_movable_jetway"])
        for work, cfg in models
        if "xplane12_movable_jetway" in cfg
    ]
    if len(movable) > 1:
        raise ValueError("Only one movable jetway OBJ per airport")
    obj = None
    if movable:
        obj = movable[0][1].get("obj")
        if not isinstance(obj, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+[.]obj", obj):
            raise ValueError("Invalid movable jetway OBJ name")
    lat, lon, lines = overlay(models)
    root.mkdir(parents=True, exist_ok=False)
    package = root / "Custom Scenery" / package_name
    if any(cfg.get("replace_airport_jetways") for _, cfg in models):
        if global_data is None:
            raise ValueError(
                "Jetway replacement needs --global-data (Global Airports/Earth nav data)"
            )
        airport = airport_override(global_data / "apt.dat", icao, expected_jetways, obj)
        decoded = root / "global-airports.txt"
        subprocess.run(
            [tool, "--dsf2text", global_data / dsf_tile(lat, lon), decoded],
            check=True,
        )
        lines = retain_airport_detail(
            lines,
            decoded.read_text(encoding="utf-8").splitlines(),
            icao,
            expected_jetways,
            movable=bool(movable),
        )
        nav = package / "Earth nav data"
        nav.mkdir(parents=True)
        (nav / "apt.dat").write_text(airport, encoding="utf-8", newline="\n")
    objects = package / "objects"
    objects.mkdir(parents=True)
    for work, cfg in models:
        if "xplane12_movable_jetway" in cfg:
            continue
        asset = cfg["asset"]
        src = work / "xplane12/Custom Scenery" / asset / "objects"
        for stem, prefix, _ in texture_sets(cfg):
            shutil.copyfile(src / f"{stem}.obj", objects / f"{stem}.obj")
            for suffix in ("", "_LIT", "_NML"):
                name = prefix + suffix + ".png"
                shutil.copyfile(src / name, objects / name)
    for work, settings in movable:
        stage_jetway(work, settings, objects)
    compile_overlay(root, package, tool, lat, lon, lines)


def compile_overlay(root, package, tool, lat, lon, lines):
    dsf = package / "Earth nav data" / dsf_tile(lat, lon)
    dsf.parent.mkdir(parents=True)
    source, decoded = root / "overlay.txt", root / "decoded.txt"
    source.write_text("\n".join(lines) + "\n", encoding="ascii")
    subprocess.run([tool, "--text2dsf", source, dsf], check=True)
    subprocess.run([tool, "--dsf2text", dsf, decoded], check=True)
    verify(lines, decoded.read_text(encoding="utf-8").splitlines())


def main(argv=None):
    cli = parser(__doc__)
    cli.add_argument("--dsftool", type=Path, required=True)
    cli.add_argument("--global-data", type=Path)
    cli.add_argument("--package-name")
    cli.add_argument("--expected-jetways", type=int)
    args = cli.parse_args(argv)
    bundle(
        args.output,
        args.asset,
        args.dsftool,
        args.global_data,
        icao=airport_icao(args) or "ROMY",
        package_name=args.package_name,
        expected_jetways=args.expected_jetways,
    )


if __name__ == "__main__":
    main()
