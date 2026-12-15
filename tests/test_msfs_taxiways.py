# SPDX-License-Identifier: GPL-3.0-or-later
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from targets.msfs2024.bundle import bundle, scene_xml
from targets.msfs2024.scaffold import project_xml, write_xml
from tools.bundle_inputs import inputs


def manifest(asset):
    return json.loads(Path(f"airports/RJNW/scenery/{asset}/manifest.json").read_text())


@pytest.fixture
def network():
    return dict(
        delete_all_taxiways=True,
        taxiway_points=[
            dict(index=0, type="NORMAL", orientation="FORWARD", lat=37.29, lon=136.95)
        ],
        taxiway_names=[dict(index=0, name="A & B")],
        taxiway_parking=[
            dict(
                index=i,
                lat=37.29,
                lon=136.95,
                heading=30,
                radius="20M",
                type="GATE_SMALL",
                name="GATE",
                number=i,
                suffix="NONE",
                teeOffset1="0M",
                pushBack="BOTH",
            )
            for i in (1, 2)
        ],
        taxiway_paths=[
            dict(
                type="PARKING",
                start=0,
                end=1,
                width="15M",
                weightLimit=0,
                surface="ASPHALT",
                centerLine=True,
                centerLineLighted=False,
                leftEdge="NONE",
                rightEdge="NONE",
                leftEdgeLighted=False,
                rightEdgeLighted=False,
                name=0,
            )
        ],
    )


def test_bundle_network_relative_to_manifest(tmp_path, monkeypatch, network):
    cfg = manifest("jetway")
    cfg["msfs_taxiway_network_path"] = "network.json"
    (tmp_path / "network.json").write_text(json.dumps(network))
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(cfg))
    monkeypatch.setattr("targets.msfs2024.bundle.stage_simobject", lambda *args: {})
    root = tmp_path / "project"
    bundle(root, [(tmp_path / "work", path)])
    (apt,) = ET.parse(root / "PackageSources/scene/placement.xml").findall("Airport")
    (delete,) = apt.findall("DeleteAirport")
    assert delete.attrib == {"deleteAllTaxiways": "TRUE", "deleteAllJetways": "TRUE"}
    assert len(apt.findall("Jetway")) == 2
    assert [e.attrib for e in apt.findall("TaxiwayParking")] == [
        {k: str(v) for k, v in row.items()} for row in network["taxiway_parking"]
    ]
    assert apt.find("TaxiwayPoint").attrib == dict(
        index="0", type="NORMAL", orientation="FORWARD", lat="37.29", lon="136.95"
    )
    assert apt.find("TaxiName").attrib == dict(index="0", name="A & B")
    assert apt.find("TaxiwayPath").attrib == dict(
        type="PARKING",
        start="0",
        end="1",
        width="15M",
        weightLimit="0",
        surface="ASPHALT",
        centerLine="TRUE",
        centerLineLighted="FALSE",
        leftEdge="NONE",
        rightEdge="NONE",
        leftEdgeLighted="FALSE",
        rightEdgeLighted="FALSE",
        name="0",
    )


@pytest.mark.parametrize(
    "key", ["taxiway_network", "msfs_taxiway_network", "msfs_airport"]
)
def test_inline_network_without_jetways(tmp_path, network, key):
    cfg = manifest("terminal")
    cfg["msfs_airport"] = manifest("jetway")["msfs_airport"]
    if key == "msfs_airport":
        cfg[key].update(network)
    else:
        cfg[key] = network
    project_xml(tmp_path, cfg)
    for scene in (
        ET.parse(tmp_path / "PackageSources/scene/placement.xml"),
        scene_xml([(tmp_path, cfg)]),
    ):
        (apt,) = scene.findall("Airport")
        assert set(apt.attrib) == {"name", "ident", "lat", "lon", "alt"}
        assert apt.find("DeleteAirport").attrib == {"deleteAllTaxiways": "TRUE"}
        assert len(apt.findall("TaxiwayParking")) == 2


def test_shared_tower_override_and_duplicate_parking(tmp_path, network):
    cfg = manifest("jetway")
    cfg.pop("msfs_taxiway_network_path")
    cfg["msfs_taxiway_network"] = network
    models = [(tmp_path, manifest("tower")), (tmp_path, cfg)]
    (apt,) = scene_xml(models).findall("Airport")
    (delete,) = apt.findall("DeleteAirport")
    assert delete.attrib == dict(
        deleteAllControlTowers="TRUE", deleteAllJetways="TRUE", deleteAllTaxiways="TRUE"
    )
    network["delete_all_taxiways"] = False
    assert (
        "deleteAllTaxiways"
        not in scene_xml(models).find("Airport/DeleteAirport").attrib
    )
    network["taxiway_parking"].append(network["taxiway_parking"][0])
    with pytest.raises(ValueError, match="duplicate TaxiwayParking"):
        scene_xml(models)


def test_romy_retains_stock_taxiways():
    root = Path("airports/ROMY/scenery")
    models = inputs(
        [(root / name, root / name / "manifest.json") for name in ("tower", "jetway")]
    )
    (apt,) = scene_xml(models).findall("Airport")
    assert apt.find("DeleteAirport").attrib == dict(
        deleteAllControlTowers="TRUE", deleteAllJetways="TRUE"
    )
    assert not any(child.tag.startswith("Taxiway") for child in apt)


@pytest.mark.parametrize("field", ["number", "designator"])
def test_runway_only_attributes(tmp_path, network, field):
    cfg = manifest("terminal")
    cfg["msfs_airport"] = manifest("jetway")["msfs_airport"]
    cfg["taxiway_network"] = network
    network["taxiway_paths"][0][field] = "0"
    with pytest.raises(ValueError, match="Only RUNWAY"):
        scene_xml([(tmp_path, cfg)])


@pytest.mark.parametrize("name", [0, "0", "", 1])
def test_runway_path_name(tmp_path, network, name):
    cfg = manifest("jetway")
    cfg.pop("msfs_taxiway_network_path", None)
    cfg["taxiway_network"] = network
    network["taxiway_paths"][0].update(
        type="RUNWAY", number="07", designator="NONE", name=name
    )
    if name == 1:
        with pytest.raises(ValueError, match="cannot reference a TaxiName"):
            scene_xml([(tmp_path, cfg)])
    else:
        path = scene_xml([(tmp_path, cfg)]).find("Airport/TaxiwayPath")
        assert "name" not in path.attrib


def test_rjnw_ground_network(tmp_path):
    from airports.RJNW.scenery.jetway.taxiways import network

    root = Path("airports/RJNW/scenery")
    data = json.loads((root / "jetway/taxiway_network.json").read_text())
    assert data == network()
    indices = {row["index"] for row in data["taxiway_names"]}
    for row in data["taxiway_paths"]:
        assert type(row["name"]) is int and row["name"] in indices
    models = inputs([(p.parent, p) for p in root.glob("*/manifest.json")])
    placement = tmp_path / "placement.xml"
    write_xml(placement, scene_xml(models))
    (apt,) = ET.parse(placement).findall("Airport")
    assert apt.find("Runway") is None
    assert [e.tag for e in apt] == ["DeleteAirport", "Tower"] + [
        "TaxiwayPoint"
    ] * 13 + ["TaxiwayParking"] * 5 + ["TaxiName"] * 3 + ["TaxiwayPath"] * 17 + [
        "Jetway"
    ] * 2
    assert apt.find("DeleteAirport").attrib == dict(
        deleteAllControlTowers="TRUE", deleteAllJetways="TRUE", deleteAllTaxiways="TRUE"
    )
    points = {e.get("index"): set() for e in apt.findall("TaxiwayPoint")}
    names = {e.attrib["index"]: e.attrib["name"] for e in apt.findall("TaxiName")}
    assert names == {"0": "A", "1": "J", "2": ""}
    stands = {e.get("index"): e for e in apt.findall("TaxiwayParking")}
    assert [
        (i, e.get("number"), e.get("type"), e.get("radius"), e.get("heading"))
        for i, e in stands.items()
        if e.get("name") == "GATE"
    ] == [
        ("0", "1", "GATE_SMALL", "18", "336.77"),
        ("1", "2", "GATE_SMALL", "18", "336.77"),
    ]
    linked = []
    for i, path in enumerate(apt.findall("TaxiwayPath")):
        start, end = path.get("start"), path.get("end")
        assert float(path.attrib["weightLimit"]) > 0
        assert not {"number", "designator"}.intersection(path.attrib)
        assert path.attrib["name"] in names
        if i < 3:
            assert path.attrib == dict(
                type="PATH",
                start=str(i),
                end=str(i + 1),
                width="45",
                weightLimit="500000",
                surface="ASPHALT",
                centerLine="FALSE",
                centerLineLighted="FALSE",
                leftEdge="NONE",
                rightEdge="NONE",
                leftEdgeLighted="FALSE",
                rightEdgeLighted="FALSE",
                name="2",
                drawSurface="FALSE",
                drawDetail="FALSE",
            )
        else:
            assert path.get("type") in {"TAXI", "PARKING"}
        if path.get("type") == "PARKING":
            assert start in points
            linked.append(end)
        else:
            points[start].add(end)
            points[end].add(start)
    assert sorted(linked) == sorted(stands)
    seen = set()
    pending = {"0"}
    while pending:
        node = pending.pop()
        seen.add(node)
        pending.update(points[node] - seen)
    assert seen == points.keys()


@pytest.mark.parametrize("forward_m", [8.5, 10, 11, 13])
def test_rjnw_jetway_envelope(forward_m):
    import math

    from airports.RJNW.scenery._common.coords import HEADING, inverse
    from airports.RJNW.scenery.jetway.taxiways import network

    # Sweep the assumed A320neo / 737-800 range, not measured sim datums.
    for gate in manifest("jetway")["msfs_movable_jetway"]["gates"]:
        stand = network()["taxiway_parking"][gate["parkingNumber"] - 1]
        x, y = inverse(stand, gate)
        # Cabin pivot sits outboard of L1 by the rig's contact distance.
        dx, dy = x - 1.7 - 2.05, -y - forward_m
        reach = math.hypot(dx, dy)
        angle = HEADING - 180 - math.degrees(math.atan2(dx, dy)) - gate["heading"]
        assert 11 < reach < 23 and abs(angle) < 35
        if forward_m in (10, 11):
            assert 18 <= reach <= 20
