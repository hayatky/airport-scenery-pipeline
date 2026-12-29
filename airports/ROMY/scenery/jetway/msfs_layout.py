# SPDX-License-Identifier: GPL-3.0-or-later
"""Miyako. True headings, WGS84 and metres, before the SDK heading correction."""

import json
from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path

from .xp_layout import scales

HERE = Path(__file__).resolve().parent
BASE = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
AIRPORT = json.loads((HERE.parent / "tower/manifest.json").read_text(encoding="utf-8"))[
    "placement"
]["msfs_control_tower_airport"]


def offset(origin, heading, forward, left=0):
    n, e = scales(origin[0])
    a = radians(heading)
    return (
        origin[0] + (cos(a) * forward + sin(a) * left) / n,
        origin[1] + (sin(a) * forward - cos(a) * left) / e,
    )


def relative(origin, point, heading=0):
    n, e = scales(origin[0])
    a = radians(heading)
    y, x = (point[0] - origin[0]) * n, (point[1] - origin[1]) * e
    return y * cos(a) + x * sin(a), y * sin(a) - x * cos(a)


@dataclass(frozen=True)
class Bridge:
    number: int
    spot: int
    nose: float
    length: float
    bearing: float
    heading: float
    extra: float
    guid: str

    @property
    def rise(self):
        # SimConnect ground altitude at the terminal origin and new pivots.
        return 1.065 + TERMINAL_M - PIVOT_M[self.number]

    @property
    def parking(self):
        # The stock G1 aircraft reference was 3.29 m ahead of the parking
        # centre. Allow for this separately from the L1 aircraft offset.
        return offset(self.pivot, self.nose, -24.5, -15)

    @property
    def portal(self):
        p = next(i for i in BASE["instances"] if i["gate"] == self.spot)
        return p["lat"], p["lon"]

    @property
    def pivot(self):
        return offset(self.portal, self.bearing, self.length)

    def pier(self):
        return self.length, self.bearing

    @property
    def parked(self):
        return self.heading, 11 + self.extra, self.heading

    def reach(self, forward, left=1.7, height=3.4):
        f, lateral = relative(self.parking, self.pivot, self.nose)
        back, across = f - forward, lateral - left - 2.05
        angle = degrees(atan2(across, back))
        horizontal = hypot(back, across) - 1.3
        return dict(
            length=1.3 + hypot(horizontal, height - 4),
            yaw=self.nose + 180 - angle - self.heading,
            cab=angle - 90,
            pitch=degrees(atan2(height - 4, horizontal)),
        )

    def config(self):
        name = f"ROMY_Jetway{self.spot}"
        pos = dict(lat=self.pivot[0], lon=self.pivot[1], heading=self.heading)
        return dict(
            asset=name,
            prefix=f"T_{name}_Opaque",
            guid=self.guid,
            min_size=BASE["min_size"],
            placement=pos,
            profile="building",
            msfs_airport=AIRPORT,
            replace_airport_jetways=True,
            msfs_night_emissive_scale=10,
            tunnel_extra_m=self.extra,
            ground_stairs=True,
            hood_deployment_deg=DEPLOY_DEG,
            msfs_movable_jetway=dict(
                container_title=name,
                simobject_dir="simobject",
                gates=[dict(gateName="GATE", parkingNumber=self.number, **pos)],
            ),
        )


# Measured G1 A320neo V2 offset plus passenger point 0 (without attitude).
A320_L1 = (3.291 + 9.885, 0.096 + 1.924, 3.706 - 0.056)
DEPLOY_DEG = 4
# Gate 3 with teeOffset1=5 restored the A320 reference to +3.288 m.
TEE_M = 5.0
TERMINAL_M = 42.0753
PIVOT_M = {1: 41.6248, 2: 41.9371, 3: 42.3101}
# Height relative to pivot, at rest and at the planned A320 position.
WHEEL_GROUND = {1: (-0.1105, -0.1711), 2: (-0.1008, -0.1538), 3: (-0.0767, -0.1289)}
# Photo estimates anchored to the MSFS facade. G1 aligns with the service-road
# junction. G2/G3 approach perpendicular to the terminal.
BRIDGES = (
    Bridge(3, 3, 128.385443, 28.8, 344.56, 292.3, 0, BASE["guid"]),
    Bridge(
        2,
        5,
        128.385443,
        23.94,
        303.91,
        290.8,
        0,
        "3AEA889A-06A3-441E-9B96-654157DBCB02",
    ),
    Bridge(
        1, 6, 131.145, 24.25, 292.94, 294, 0, "08B4724B-D1D0-46D9-87BF-8CC7CEC077B4"
    ),
)
