# SPDX-License-Identifier: GPL-3.0-or-later
"""Adjust only the three gate approaches in a local ROMY facility capture."""

from math import cos, radians, sin

from .msfs_layout import BRIDGES, TEE_M, offset, relative

AXIS = 38.385443


def position(pair):
    return dict(lat=round(pair[0], 10), lon=round(pair[1], 10))


def network(data, tee_m=TEE_M):
    if not 0 <= tee_m <= 24:
        raise ValueError("Expected a gate tee offset between 0 and 24 m")
    airport = data["AIRPORT"]
    origin = airport["LATITUDE"], airport["LONGITUDE"]
    points, parking, paths = data["TAXI_POINT"], data["TAXI_PARKING"], data["TAXI_PATH"]
    if (airport["ICAO"], len(points), len(parking), len(paths)) != (
        "ROMY",
        68,
        6,
        81,
    ) or data["TAXI_NAME"] != [{"index": 0, "NAME": ""}]:
        raise ValueError("Expected ROMY v0.2.0 local network before jetway replacement")
    for rows in (points, parking, paths):
        if any(row["index"] != i for i, row in enumerate(rows)):
            raise ValueError("Facility records out of order")
    # Guard against index changes in a simulator update before moving points.
    branches = {
        0: (15, 0),
        1: (67, 1),
        2: (66, 2),
        16: (15, 14),
        17: (16, 15),
        18: (17, 16),
        19: (18, 17),
        21: (21, 18),
        32: (21, 29),
        33: (30, 29),
        42: (30, 38),
        43: (39, 38),
        72: (34, 66),
        73: (25, 67),
        74: (64, 63),
        75: (14, 64),
    }
    for first in (21, 30):
        for i in range(8):
            branches[(24 if first == 21 else 34) + i] = (first + i + 1, first + i)
    if any(
        (paths[i]["START"], paths[i]["END"]) != edge for i, edge in branches.items()
    ):
        raise ValueError("Unexpected apron topology")
    if [(p["NUMBER"], p["TYPE"], p["NAME"]) for p in parking] != [
        (1, 8, 10),
        (2, 8, 10),
        (3, 8, 10),
        (4, 3, 1),
        (5, 3, 1),
        (6, 13, 1),
    ]:
        raise ValueError("Unexpected parking layout")

    def geo(row):
        return offset(origin, 0, row["BIAS_Z"], -row["BIAS_X"])

    def xy(row):
        return relative(origin, geo(row), AXIS)

    g1, g2, g3 = BRIDGES[::-1]
    targets = {}
    # G1: retain the junction with the vehicle route at 14 and blend the
    # turn from 18 into the stand axis with tangent cubic control points.
    start = xy(points[18])
    end = relative(origin, offset(g1.parking, g1.nose, -46), AXIS)
    c1 = (start[0] - 17, start[1])
    c2 = relative(origin, offset(g1.parking, g1.nose, -63), AXIS)
    for i in range(1, 4):
        t = i / 3
        targets[18 - i] = tuple(
            (1 - t) ** 3 * a
            + 3 * t * (1 - t) ** 2 * b
            + 3 * t * t * (1 - t) * c
            + t**3 * d
            for a, b, c, d in zip(start, c1, c2, end, strict=True)
        )
    # Two tangent quarter turns per gate. Redistribute existing junctions
    # along the lit apron spine; retain the original path and point indices.
    for bridge, first, join in ((g2, 21, 67), (g3, 30, 66)):
        x, y = relative(origin, bridge.parking, AXIS)
        radius = 24
        spine = (xy(points[first])[1] + xy(points[first + 8])[1]) / 2
        for sign in (-1, 1):
            for step in range(5):
                angle = radians(step * 22.5)
                targets[first + 4 + sign * (4 - step)] = (
                    x + sign * radius * (1 - sin(angle)),
                    spine - radius * (1 - cos(angle)),
                )
        targets[join] = (x, y + 43)
    point_rows = []
    for p in points:
        i = p["index"]
        loc = offset(origin, AXIS, *targets[i]) if i in targets else geo(p)
        point_rows.append(
            dict(
                index=i,
                type={1: "NORMAL", 5: "HOLD_SHORT_NO_DRAW"}[p["TYPE"]],
                orientation={0: "FORWARD", 1: "REVERSE"}[p["ORIENTATION"]],
                **position(loc),
            )
        )
    stands = []
    for p in parking:
        i = p["index"]
        stand = dict(
            index=i,
            heading=p["HEADING"],
            radius=p["RADIUS"],
            number=p["NUMBER"],
            suffix="NONE",
            type={8: "GATE_SMALL", 3: "RAMP_GA_MEDIUM", 13: "VEHICLE"}[p["TYPE"]],
            name={10: "GATE", 1: "PARKING"}[p["NAME"]],
            **position(geo(p)),
        )
        if i < 3:
            bridge = BRIDGES[2 - i]
            stand.update(
                heading=bridge.nose,
                teeOffset1=tee_m,
                pushBack="BOTH",
                **position(bridge.parking),
            )
        stands.append(stand)
    routes = []
    for p in paths:
        # Local RUNWAY links require a local Runway, so follow the Noto
        # approach of unpainted PATH links on top of the intact stock runway.
        kind = {2: "PATH", 3: "PARKING", 4: "PATH", 6: "VEHICLE"}[p["TYPE"]]
        if p["LEFT_EDGE"] or p["RIGHT_EDGE"] or p["NAME_INDEX"] != 0:
            raise ValueError("Unexpected edge markings or named path")
        routes.append(
            dict(
                type=kind,
                start=p["START"],
                end=p["END"],
                width=p["WIDTH"],
                weightLimit=p["WEIGHT"],
                surface="ASPHALT",
                name=0,
                centerLine=bool(p["CENTER_LINE"]),
                centerLineLighted=bool(p["CENTER_LINE_LIGHTED"]),
                leftEdge="NONE",
                rightEdge="NONE",
                leftEdgeLighted=bool(p["LEFT_EDGE_LIGHTED"]),
                rightEdgeLighted=bool(p["RIGHT_EDGE_LIGHTED"]),
                drawSurface=False,
                drawDetail=False,
            )
        )
    return dict(
        delete_all_taxiways=True,
        taxiway_points=point_rows,
        taxiway_parking=stands,
        taxiway_paths=routes,
        taxiway_names=[dict(index=0, name="")],
    )
