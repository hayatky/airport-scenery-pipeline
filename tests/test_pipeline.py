# SPDX-License-Identifier: GPL-3.0-or-later
"""Unit tests for tools/pipeline.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from tools import pipeline

ROOT = Path(__file__).resolve().parents[1]


def test_cli_check_passes() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools/pipeline.py"), "check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "ROMY: 80 images and recorded checks OK" in result.stdout


@pytest.mark.parametrize("icao", ["ROMY", "RJNW"])
def test_cli_plan_outputs_valid_json(icao: str) -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools/pipeline.py"), "plan", "--airport", icao],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["airport"] == icao
    if icao == "ROMY":
        assert data["pilot"]["name"] == "tower"
        assert set(data["pilot"]["sections"]) == {"50", "54"}
    else:
        assert len(data["facilities"]) == 8
    cfg = json.loads((ROOT / "airports" / icao / "airport.json").read_text())
    assert {t["id"] for t in data["targets"]} == {"xplane12", "msfs2024"}
    for target in data["targets"]:
        assert target["status"] == "verified"
        assert target["verified_in_sim"] is True
        assert target["verified_release"] == "v0.5.0"
        suffix = f"_{target['id']}_{target['verified_release']}.zip".lower()
        packages = [name for name in cfg["assets"] if name.lower().endswith(suffix)]
        assert len(packages) == 1
        assert cfg["asset_releases"][packages[0]] == target["verified_release"]
        assert target["scope"]


def test_partial_sim_verification():
    record = {"status": "verified", "verified_in_sim": True}
    targets = pipeline.target_plan({"sim_verification": {"xplane12": record}})
    by_id = {target["id"]: target for target in targets}
    assert by_id["xplane12"]["verified_in_sim"] is True
    assert by_id["msfs2024"]["status"] == "planned"
    assert by_id["msfs2024"]["verified_in_sim"] is False


@pytest.mark.parametrize("command", ["check", "plan"])
@pytest.mark.parametrize(
    "records",
    [
        {"xplane12": {"status": "verified", "verified_in_sim": False}},
        {"msfs2024": {"status": "planned", "verified_in_sim": True}},
        {"msfs2024": {"status": "verified", "verified_in_sim": 1}},
        {"xplane12": {"status": "unknown", "verified_in_sim": False}},
        {"xplane12": {"status": "verified"}},
        {
            "xplane12": {
                "status": "planned",
                "verified_in_sim": False,
                "toolchain_verified": True,
            }
        },
        {"unknown": {}},
        {"xplane12": None},
        [],
    ],
)
def test_cli_rejects_invalid_sim_verification(tmp_path, command, records):
    folder = tmp_path / "airports/RORS"
    folder.mkdir(parents=True)
    cfg = dict(icao="RORS", release="v0.1.0", assets={}, sim_verification=records)
    (folder / "airport.json").write_text(json.dumps(cfg))
    result = subprocess.run(
        [
            sys.executable,
            "tools/pipeline.py",
            command,
            "--root",
            tmp_path,
            "--airport",
            "RORS",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "sim_verification" in result.stderr
    assert not result.stdout


def test_cli_rejects_invalid_icao() -> None:
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools/pipeline.py"),
            "plan",
            "--airport",
            "../ROMY",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "four-letter ICAO" in result.stderr


def test_assets_rejects_path_traversal(tmp_path: Path) -> None:
    cfg = {
        "release": "v0.1.0",
        "assets": {
            "../escape.blend": "0" * 64,
        },
    }
    with pytest.raises(ValueError):
        pipeline.assets(tmp_path, cfg, mode="check", include_extras=True)


def test_assets_detects_modified_checksum(tmp_path: Path) -> None:
    model_dir = tmp_path / "model"
    model_dir.mkdir()
    blend = model_dir / "ROMY.blend"
    blend.write_bytes(b"corrupted")
    cfg = {
        "release": "v0.1.0",
        "assets": {
            "model/ROMY.blend": "0" * 64,
        },
    }
    with pytest.raises(ValueError, match="Missing or modified"):
        pipeline.assets(tmp_path, cfg, mode="check", include_extras=False)


def test_assets_passes_when_checksum_matches(
    tmp_path: Path, capsys: pytest.CaptureFixture
) -> None:
    model_dir = tmp_path / "model"
    model_dir.mkdir()
    blend = model_dir / "ROMY.blend"
    blend.write_bytes(b"clean-blend-bytes")
    scenery_dir = tmp_path / "scenery"
    scenery_dir.mkdir()
    clean_asset = scenery_dir / "ROMY_Tower_clean.blend"
    clean_asset.write_bytes(b"tower-clean-bytes")
    cfg = {
        "release": "v0.1.0",
        "assets": {
            "model/ROMY.blend": pipeline.digest(blend),
            "scenery/ROMY_Tower_clean.blend": pipeline.digest(clean_asset),
        },
    }
    pipeline.assets(tmp_path, cfg, mode="verify", include_extras=True)
    out = capsys.readouterr().out
    assert "OK model/ROMY.blend" in out
    assert "OK scenery/ROMY_Tower_clean.blend" in out
