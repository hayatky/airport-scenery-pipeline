# SPDX-License-Identifier: GPL-3.0-or-later
"""Local ROMY trial 4. Coordinates in metres relative to the first nose wheel."""

from dataclasses import replace
from math import cos, radians, sin

from .xp_layout import AERIAL_GATES, GATES, scales

# X follows the apron towards Parking 1, Y points away from the terminal.
ORIGIN = replace(AERIAL_GATES[0], heading=128.5)


def position(x, y):
    return ORIGIN.point(-y, x)


def xy(lat, lon):
    n, e = scales(ORIGIN.lat)
    north = (lat - ORIGIN.lat) * n
    east = (lon - ORIGIN.lon) * e
    a = radians(ORIGIN.heading)
    return north * sin(a) - east * cos(a), -north * cos(a) - east * sin(a)


def coords(point):
    return f"{point[0]:.8f} {point[1]:.8f}"


def line(a, b, style=1):
    return ["120", f"111 {coords(a)} {style}", f"115 {coords(b)}"]


def bend(a, handle, end, incoming):
    # The last handle in apt.dat is reflected through the endpoint.
    reflected = tuple(2 * p - q for p, q in zip(end, incoming, strict=True))
    return [
        "120",
        f"112 {coords(a)} {coords(handle)} 1",
        f"116 {coords(end)} {coords(reflected)}",
    ]


# Two retained points of the through taxiway. Keep all branches tangent to it.
WEST = (24.7800083, 125.2954620)
EAST = (24.7810104, 125.2968149)
START = (24.7801488, 125.2960755)


def taxi(x):
    x0, y0 = xy(*START)
    x1, y1 = xy(*EAST)
    return position(x, y0 + (x - x0) * (y1 - y0) / (x1 - x0))


def markings():
    # Replace the western fork and join the existing eastbound centre line.
    yield from bend(WEST, position(-5.4, 112), taxi(30), taxi(10))
    yield from line(taxi(30), START)
    for gate in AERIAL_GATES:
        join = gate.point(-70, 0)
        x, _ = xy(*join)
        if gate.gate == 1:
            yield from bend(WEST, position(-5.4, 110), join, gate.point(-92, 0))
            entries = [30]
        else:
            entries = [x - 24, x + 24]
        for entry in entries:
            yield from bend(
                taxi(entry),
                taxi(entry + (x - entry) * 0.55),
                join,
                gate.point(-83.5, 0),
            )
        # B738 reference point spawns 14 m aft. Front axle is 13.993 m ahead.
        yield from line(join, gate.point(0, 0))
        yield from line(gate.point(0, -2), gate.point(0, 2))
    yield from line(position(30, 10), position(30, 65), 8)


def redraw(rows):
    # Identify complete strings by first point in the SHA-pinned 0.2.0 input.
    # Preserve the shared western approach and eastern taxiway past the fork.
    remove = {
        "24.7794421",  # old dashed lane
        "24.7796486",  # gate 2
        "24.7796913",  # gate 1 turn
        "24.7805614",  # gate 3 turns
        "24.7801444",  # gate 2 turns
        "24.7800432",  # gate 3
    }
    result = []
    ramps = {f"{g.lat:.6f}": new for g, new in zip(GATES, AERIAL_GATES, strict=True)}
    west = through = parking = False
    i = 0
    while i < len(rows):
        row = rows[i]
        if row == "120":
            end = i + 1
            while not rows[end].startswith(("115 ", "116 ")):
                end += 1
            nodes = rows[i + 1 : end + 1]
            key = nodes[0].split()[1]
            if key in remove:
                remove.remove(key)
            elif key == "24.7800083":
                result.extend(markings())
                result.extend(["120", *nodes[2:]])
                through = True
            elif key == "24.7807325":
                result.extend(["120", *nodes[:2], f"115 {coords(WEST)}"])
                west = True
            else:
                if nodes[-1] == "115 24.7804077 125.2971530":
                    # End the Parking 1 dashed lane outside the Gate 3 wing.
                    nodes[-1] = f"115 {coords(position(142, 21))}"
                    parking = True
                result.extend(["120", *nodes])
            i = end + 1
            continue
        if row.startswith("1300 "):
            _, lat, _, rest = row.split(maxsplit=3)
            if lat in ramps:
                g = ramps.pop(lat)
                row = f"1300 {g.lat:.6f} {g.lon:.6f} {rest}"
        result.append(row)
        i += 1
    if remove or ramps or not (west and through and parking):
        raise ValueError("Missing ROMY apron features")
    return result


def relocate(text):
    # Key by original longitude and verify the library asset before moving it.
    moves = {
        "125.296716688": ("Luggage_Truck.obj", -15, -9),
        "125.296651122": ("Luggage_Truck.obj", -23, -9),
        "125.297251469": ("AreaFlood_Large.obj", 83, -34),
        "125.297558318": ("AreaFlood_Large.obj", 128, -34),
    }
    rows = text.splitlines()
    definitions = [r.split()[1] for r in rows if r.startswith("OBJECT_DEF ")]
    grid = 64 * 65535
    for i, row in enumerate(rows):
        if not row.startswith("OBJECT "):
            continue
        _, idx, lon, _, heading = row.split()
        if lon in moves:
            asset, x, y = moves.pop(lon)
            if not definitions[int(idx)].endswith("/" + asset):
                raise ValueError("Unexpected apron object")
            lat, lon = (round(v * grid) / grid for v in position(x, y))
            rows[i] = f"OBJECT {idx} {lon:.9f} {lat:.9f} {heading}"
    if moves:
        raise ValueError("Missing apron objects")
    return "\n".join(rows) + "\n"
