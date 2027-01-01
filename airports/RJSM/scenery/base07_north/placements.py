# SPDX-License-Identifier: GPL-3.0-or-later
"""Representative groups for the simulator, in the RJSM local reference frame."""

import json

SIZES = {"Arc": (22, 36), "Bay": (24, 38), "Hall": (31, 17)}
# Approximate visual rhythm only. No operational assignments.
GROUPS = [
    ("Arc", 5, [(-1035, 680), (-840, 655), (-780, 655), (5, 580), (310, 900)]),
    ("Bay", 185, [(-985, 670), (-885, 1000), (-765, 990), (60, 580), (350, 890)]),
    ("Arc", 355, [(50, 975), (90, 970)]),
    ("Bay", 345, [(-185, 905), (-145, 905), (-70, 960)]),
    ("Arc", 275, [(260, 555), (300, 735)]),
    ("Bay", 245, [(365, 550), (475, 755)]),
    ("Arc", 65, [(490, 710)]),
    ("Hall", 5, [(-630, 780), (555, 675), (760, 475)]),
    ("Hall", 95, [(620, 745), (800, 740)]),
]


def placements():
    for model, heading, sites in GROUPS:
        x, y = (v / 2 for v in SIZES[model])
        for east, north in sites:
            yield dict(
                id="RJSM_B07North" + model,
                origin_enu_m=[east, north, 0],
                heading_deg=heading,
                footprint_local_xy_m=[[-x, -y], [x, -y], [x, y], [-x, y]],
                enabled=["XPlane", "MSFS"],
                source="GSI seamlessphoto, approximate scenery grouping. Dimensions and elevations inferred.",
            )


if __name__ == "__main__":
    print(json.dumps(list(placements()), indent=2))
