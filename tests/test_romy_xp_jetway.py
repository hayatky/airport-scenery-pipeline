# SPDX-License-Identifier: GPL-3.0-or-later
from itertools import pairwise
from math import cos, dist, radians, sin

import pytest

from airports.ROMY.scenery.jetway.xp_apron import markings, xy
from airports.ROMY.scenery.jetway.xp_layout import AERIAL_GATES, GATES, scales
from airports.ROMY.scenery.jetway.xp_trial import airport, strip_static, verify
from targets.xplane12.jetway import tree


def test_preserve_ramps_and_credits():
    rows = ["1302 gw_credits test  name"]
    for g in GATES:
        rows.extend(
            [
                f"1300 {g.lat:.6f} {g.lon:.6f} {g.heading:.1f} gate jets Gate {g.gate}",
                "1301 C general_aviation",
            ]
        )
    apt = "\n".join([*rows, "99", ""])
    new = airport(apt, apt).splitlines()
    assert new[: len(rows)] == rows
    assert new[-1] == "99"
    for i, spot in enumerate([6, 5, 3]):
        start = len(rows) + 2 * i
        fields = new[start].split()
        assert fields[0] == "1500" and fields[4:6] == ["0", "0"]
        assert 11 <= float(fields[7]) <= 23
        assert 0 <= float(fields[3]) - float(fields[8]) <= 90
        assert new[start + 1] == f"1501 objects/ROMY_Jetway_{spot}_11-23.obj"
    with pytest.raises(ValueError):
        airport(apt, apt.replace("test  name", "test name"))
    with pytest.raises(ValueError):
        airport("\n".join(new), apt)


def test_static_removal_preserves_lights():
    src = (
        "OBJECT_DEF wall\nOBJECT_DEF objects/ROMY_Jetway.obj\nOBJECT_DEF AreaFlood\nOBJECT 0 1 2 3\n"
        + "OBJECT 1 4 5 6\n" * 3
        + "OBJECT 2 7 8 9\n"
    )
    clean = strip_static(src)
    assert (
        clean
        == "OBJECT_DEF wall\nOBJECT_DEF AreaFlood\nOBJECT 0 1 2 3\nOBJECT 1 7 8 9\n"
    )
    with pytest.raises(ValueError):
        strip_static(src + "OBJECT 1 3 4 5\n")
    with pytest.raises(ValueError):
        verify(clean, clean.replace("7 8 9", "7 8 8"))


@pytest.mark.parametrize("gate", GATES + AERIAL_GATES)
def test_separation_and_reach(gate):
    # Nose-in stand frame. Sample forward and transverse door uncertainty.
    for f in (-4, -1, 0, 3):
        for left in (1.5, 2.1):
            length, yaw, cab = gate.reach(f, left)
            assert 11 < length < 23 and abs(yaw) < 60 and -90 < cab < 0
            assert gate.parked[0] + yaw + cab - gate.heading == pytest.approx(94.85)
            a = radians(gate.parked[0] + yaw - gate.heading)
            assert gate.forward + length * cos(a) == pytest.approx(f + 0.25)
            assert gate.left - length * sin(a) - 2.87 == pytest.approx(left)
    h, length, _ = gate.parked
    # Bound the entire parked seal by the radius to its upper nose corner.
    radius = (3.83**2 + 1.24**2) ** 0.5
    assert gate.left - length * sin(radians(h - gate.heading)) - radius > 6.8
    # Terminal-local opening centres measured relative to the v0.2 DSF origin.
    length, h = gate.pier()
    n, e = scales(gate.lat)
    lat, lon = gate.pivot
    x = (lon - 125.297417649) * e - length * sin(radians(h))
    y = (lat - 24.779401751) * n - length * cos(radians(h))
    a = radians(308.385443)
    assert x * cos(a) - y * sin(a) == pytest.approx(
        {6: -44, 5: 11.5, 3: 53}[gate.spot], abs=0.02
    )
    assert x * sin(a) + y * cos(a) == pytest.approx(27, abs=0.02)


def test_pier_outside_animated_groups():
    assert tree({"Foundation": [(0, 6)]}) == ["TRIS 0 6"]
    commands = tree({"Foundation": [(0, 6)], "Outer": [(6, 12)], "Cab": [(18, 9)]})
    assert commands[0] == "TRIS 0 6"
    assert commands.count("ANIM_begin") == commands.count("ANIM_end")
    assert commands.count("ANIM_trans_key 23 0 0 -6") == 2
    assert commands.index("TRIS 6 12") < commands.index("TRIS 18 9")


def test_aerial_piers_and_nose_wheel_markings():
    rows = list(markings())

    def point(fields):
        return xy(*map(float, fields[:2]))

    lines = [
        (point(a.split()[1:]), point(b.split()[1:]))
        for a, b in pairwise(rows)
        if a.startswith("111 ") and a.endswith(" 1")
    ]
    curves = [r.split()[1:] for r in rows if r.startswith("116 ")]
    for g, old, length, heading in zip(
        AERIAL_GATES, GATES, [24.2, 24.0, 28.8], [293, 304, 345], strict=True
    ):
        assert g.pier()[0] == pytest.approx(length, abs=0.1)
        assert g.pier()[1] == pytest.approx(heading, abs=0.5)
        assert g.reach(-0.92, 1.6) == old.reach(-0.92, 1.6)
        stop = xy(g.lat, g.lon)
        join = xy(*g.point(-70, 0))
        assert (
            sum(dist(a, join) < 0.002 and dist(b, stop) < 0.002 for a, b in lines) == 1
        )
        assert (
            sum(
                dist(a, xy(*g.point(0, -2))) < 0.002
                and dist(b, xy(*g.point(0, 2))) < 0.002
                for a, b in lines
            )
            == 1
        )
        # The reflected end handle must point down the straight, towards the stand.
        incoming = [point(q[2:]) for q in curves if dist(point(q), join) < 0.002]
        assert len(incoming) == 2
        for h in incoming:
            assert dist(join, h) + dist(h, stop) == pytest.approx(70, abs=0.002)
