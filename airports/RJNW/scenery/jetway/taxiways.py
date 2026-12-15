"""Generate the MSFS ground network from AIP and GSI measurements in coords.json."""

import json
from pathlib import Path

from airports.RJNW.scenery._common.coords import (
    DATA,
    FEATURES,
    HEADING,
    forward,
    inverse,
)
from airports.RJNW.scenery._common.coords import point as coordinates


def position(pair):
    return dict(zip(("lat", "lon"), (round(v, 9) for v in pair), strict=True))


def network():
    aip = DATA["aip"]
    runway = aip["runway"]
    ends = runway["thresholds"]
    points, parking, paths = [], [], []

    def point(pair, kind="NORMAL"):
        index = len(points)
        points.append(
            dict(index=index, type=kind, orientation="FORWARD", **position(pair))
        )
        return index

    def path(start, end, kind, width, name=0):
        paths.append(
            dict(
                type=kind,
                start=start,
                end=end,
                width=width,
                weightLimit=500000,
                surface="ASPHALT",
                centerLine=kind != "PATH",
                centerLineLighted=False,
                leftEdge="NONE",
                rightEdge="NONE",
                leftEdgeLighted=False,
                rightEdgeLighted=False,
                name=name,
                **(
                    dict(draw_surface=False, draw_detail=False)
                    if kind == "PATH"
                    else {}
                ),
            )
        )

    def stand(pair, kind, number, radius, tee):
        index = len(parking)
        parking.append(
            dict(
                index=index,
                **position(pair),
                heading=HEADING,
                radius=radius,
                type=kind,
                name="GATE" if kind == "GATE_SMALL" else "PARKING",
                number=number,
                suffix="NONE",
                pushBack="BOTH",
                teeOffset1=tee,
            )
        )
        return index

    # INS references are not aircraft centres. Tune the two gate offsets in the
    # runway frame for port-side cabin clearance; keep spots 1 and 2 as published.
    spots = aip["spot_ins"]
    gates = [
        stand(forward(dx, dy, spots[s]), "GATE_SMALL", i, 18, 12)
        for i, (s, dx, dy) in enumerate([("3", -4, -18), ("4", 0, -20)], 1)
    ]
    ramps = [
        stand(coordinates(spots[s]), "RAMP_GA_MEDIUM", int(s), 12, 5)
        for s in ("1", "2")
    ]
    hangar = FEATURES["RJNW_JAA_Hangar_2"]
    jaa = stand(
        forward(0, -hangar["depth_m"] / 2 - 18, hangar), "RAMP_GA_SMALL", 5, 8, 3
    )

    corners = DATA["gsi_photo_estimates"]["apron_corners"]
    public_x = sum(inverse(corners[k])[0] for k in ("SW", "SE")) / 2
    jaa_x = inverse(parking[jaa])[0]
    x0, y0 = inverse(ends["07"])
    x1, y1 = inverse(ends["25"])

    def runway_y(x):
        return y0 + (x - x0) * (y1 - y0) / (x1 - x0)

    first = point(coordinates(ends["07"]))
    public = point(forward(public_x, runway_y(public_x)))
    school = point(forward(jaa_x, runway_y(jaa_x)))
    last = point(coordinates(ends["25"]))
    # The stock runway is retained. RUNWAY paths require a local Runway element.
    for start, end in [(first, public), (public, school), (school, last)]:
        path(start, end, "PATH", runway["width_m"], name=2)

    # ADC-1: 210 m from runway edge to public apron. Hold positions and
    # school connector width are design estimates, not surveyed coordinates.
    def connector(junction, x, width, name):
        y = runway_y(x)
        hold = point(forward(x, y + 90), "HOLD_SHORT")
        edge = point(forward(x, y + runway["width_m"] / 2 + 210))
        path(junction, hold, "TAXI", width, name)
        path(hold, edge, "TAXI", width, name)
        return edge

    edge = connector(public, public_x, 23, 0)
    spine_y = sum(inverse(corners[k])[1] for k in ("SW", "SE")) / 2 + 20
    middle = point(forward(public_x, spine_y))
    path(edge, middle, "TAXI", 23)
    for side in (ramps[::-1], gates):
        previous = middle
        for index in side:
            node = point(forward(inverse(parking[index])[0], spine_y))
            path(previous, node, "TAXI", 23)
            path(node, index, "PARKING", 15)
            previous = node
    path(connector(school, jaa_x, 10, 1), jaa, "PARKING", 10, 1)
    return dict(
        delete_all_taxiways=True,
        taxiway_points=points,
        taxiway_parking=parking,
        taxiway_names=[
            dict(index=0, name="A"),
            dict(index=1, name="J"),
            dict(index=2, name=""),
        ],
        taxiway_paths=paths,
    )


if __name__ == "__main__":
    Path(__file__).with_name("taxiway_network.json").write_text(
        json.dumps(network(), indent=2) + "\n", encoding="utf-8"
    )
