# SPDX-License-Identifier: GPL-3.0-or-later
"""XP12 trial. Stand geometry for the original and revised aprons."""

import json
from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path

# 1300 positions and headings checked against Desktop-X670, 2026-12-28.
# The last two columns are design offsets (forward, left) from each ramp.
STANDS = (
    (1, 6, 24.779426, 125.296258, 132.0, 12.0, 15.0),
    (2, 5, 24.779737, 125.296724, 128.8, 12.0, 15.5),
    (3, 3, 24.780132, 125.297144, 130.3, 12.5, 14.5),
)


def scales(lat):
    e2 = 0.00669437999014
    q = 1 - e2 * sin(radians(lat)) ** 2
    k = 6378137 * pi / 180 / sqrt(q)
    return k * (1 - e2) / q, k * cos(radians(lat))


@dataclass(frozen=True)
class Stand:
    gate: int
    spot: int
    lat: float
    lon: float
    heading: float
    forward: float
    left: float

    def point(self, forward, left):
        a = radians(self.heading)
        n, e = scales(self.lat)
        return self.lat + (forward * cos(a) + left * sin(a)) / n, self.lon + (
            forward * sin(a) - left * cos(a)
        ) / e

    @property
    def pivot(self):
        return self.point(self.forward, self.left)

    def pier(self):
        portals = json.loads(Path(__file__).with_name("manifest.json").read_text())[
            "instances"
        ]
        portal = next(
            p["xplane12_placement"] for p in portals if p["gate"] == self.spot
        )
        n, e = scales(self.lat)
        lat, lon = self.pivot
        x, y = (lon - portal["lon"]) * e, (lat - portal["lat"]) * n
        return hypot(x, y), degrees(atan2(x, y)) % 360

    @property
    def parked(self):
        return self.heading + 162, 11.5, self.heading + 105

    def record(self):
        lat, lon = self.pivot
        h, length, cab = self.parked
        return f"1500 {lat:.9f} {lon:.9f} {h:.1f} 0 0 {h:.1f} {length:.2f} {cab:.1f}"

    def reach(self, door_f, door_l):
        # B738 photo fit, not a simulator command. The axis is slightly
        # forward of L1 because the cabin faces about 5 degrees towards aft.
        door_f += 0.25
        back = self.forward - door_f
        across = self.left - door_l - 2.87
        heading = self.heading + 180 - degrees(atan2(across, back))
        return (
            hypot(back, across),
            heading - self.parked[0],
            self.heading + 94.85 - heading,
        )


GATES = [Stand(*row) for row in STANDS]

# Trial 4. Keep the measured aircraft-relative geometry of trial 2.
AERIAL_GATES = [
    Stand(g.gate, g.spot, lat, lon, g.heading, g.forward, g.left)
    for g, (lat, lon) in zip(
        GATES,
        ((24.779299, 125.296530), (24.779714, 125.296894), (24.780152, 125.297271)),
        strict=True,
    )
]
