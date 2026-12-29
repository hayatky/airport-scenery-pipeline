# SPDX-License-Identifier: GPL-3.0-or-later
"""Placement and IK limits for the Miyako MSFS trial."""

import itertools
import json
from math import hypot
from xml.etree import ElementTree as ET

import pytest

from airports.RJNW.scenery.jetway.export_msfs_movable import package
from airports.ROMY.scenery.jetway.msfs_bounds import PANELS, validate_panels
from airports.ROMY.scenery.jetway.msfs_layout import (
    A320_L1,
    BASE,
    BRIDGES,
    HERE,
    relative,
)
from airports.ROMY.scenery.jetway.msfs_network import network
from targets.msfs2024.bundle import scene_xml


def test_romy_jetways_replace_static_once(tmp_path):
    assets = [b.config() for b in BRIDGES]
    for name in ("terminal", "annex", "maintenance", "tower", "rescue", "cargo"):
        assets.append(
            json.loads(
                (HERE.parent / name / "manifest.json").read_text(encoding="utf-8")
            )
        )
    assert len({cfg["guid"] for cfg in assets}) == 9
    root = scene_xml([(tmp_path, cfg) for cfg in assets])
    (airport,) = root.findall("Airport")
    assert airport.get("ident") == "ROMY"
    assert len(root.findall(".//LibraryObject")) == 6
    assert all(
        node.get("name").strip("{}") != BASE["guid"]
        for node in root.findall(".//LibraryObject")
    )
    jets = airport.findall("Jetway")
    assert len(jets) == 3
    assert {
        int(j.get("parkingNumber")): j.find("SceneryObject/SimObject").get(
            "containerTitle"
        )
        for j in jets
    } == {1: "ROMY_Jetway6", 2: "ROMY_Jetway5", 3: "ROMY_Jetway3"}
    for b in BRIDGES:
        obj = airport.find(f"Jetway[@parkingNumber='{b.number}']/SceneryObject")
        assert float(obj.get("heading")) == pytest.approx((b.heading + 180) % 360)
        assert (float(obj.get("lat")), float(obj.get("lon"))) == pytest.approx(
            b.pivot, abs=1e-9
        )
        assert obj.get("altitudeIsAgl") == "TRUE"


@pytest.mark.parametrize("bridge", BRIDGES)
def test_romy_portals_reach_and_ik(tmp_path, bridge):
    along, left = relative(bridge.portal, bridge.pivot, bridge.bearing)
    assert along == pytest.approx(bridge.length, abs=0.001)
    assert abs(left) < 0.001
    assert relative(bridge.parking, bridge.pivot, bridge.nose) == pytest.approx(
        (24.5, 15), abs=0.001
    )
    model = package(tmp_path, bridge.config())
    xml = ET.parse(model / (bridge.config()["asset"] + ".xml"))
    assert len(xml.findall("IKChain")) == 3
    assert len(xml.findall("LODS/LOD")) == 4
    strokes = xml.findall("IKConstraint/Z")
    assert len(strokes) == 2
    rest = bridge.parked[1]
    for door in (A320_L1, (8.5, 1.7, 3.4), (13, 1.7, 3.4)):
        pose = bridge.reach(*door)
        assert rest < pose["length"] < rest - sum(float(z.get("min")) for z in strokes)
        assert (
            abs(pose["cab"]) < 95 and abs(pose["yaw"]) < 60 and abs(pose["pitch"]) < 8
        )


def test_romy_pivot_spacing_and_reject_wrong_airport():
    for a, b in itertools.pairwise(BRIDGES):
        assert 59 < hypot(*relative(a.pivot, b.pivot)) < 61
    with pytest.raises(ValueError, match="ROMY"):
        network(
            {
                "AIRPORT": {"ICAO": "RJNW", "LATITUDE": 37, "LONGITUDE": 136},
                "TAXI_POINT": [],
                "TAXI_PARKING": [],
                "TAXI_PATH": [],
            }
        )


@pytest.mark.parametrize("bridge", BRIDGES)
def test_romy_measured_spawn_and_hood_limits(tmp_path, bridge):
    # Gate centre to L1 from the candidate 02 aircraft reference and point 0.
    pose = bridge.reach(9.885 - 4.905, 2.02, 3.285)
    assert 10.64 <= pose["length"] <= 23
    assert abs(pose["yaw"]) < 60 and abs(pose["cab"]) < 95
    cfg = bridge.config()
    model = package(tmp_path, cfg)
    xml = ET.parse(model / (cfg["asset"] + ".xml"))
    assert [v.text for v in xml.findall(".//MAX_ANGLE")] == ["4", "4"]
    assert xml.find("IKChain[@Name='IK_SecondaryHandle']/End").text == "Contact"


@pytest.mark.parametrize("tee", [-0.1, 25, float("nan")])
def test_romy_invalid_tee(tee):
    with pytest.raises(ValueError, match="tee offset"):
        network({}, tee_m=tee)


def test_hood_rigid_panel_export():
    nodes = []
    for panel, bone in PANELS.items():
        nodes.extend(
            [
                {"name": bone, "children": [len(nodes) + 1]},
                {"name": f"ROMY_Jetway3_Hood_{panel}_LOD0", "mesh": 0},
            ]
        )
    doc = {"nodes": nodes}
    validate_panels(doc, "ROMY_Jetway3", 0)
    nodes[1]["skin"] = 0
    with pytest.raises(ValueError, match="Expected rigid"):
        validate_panels(doc, "ROMY_Jetway3", 0)
    del nodes[1]["skin"]
    nodes[0]["children"].clear()
    with pytest.raises(ValueError, match="Expected rigid"):
        validate_panels(doc, "ROMY_Jetway3", 0)
