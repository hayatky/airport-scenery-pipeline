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


def test_cli_plan_outputs_valid_json() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools/pipeline.py"), "plan"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["airport"] == "ROMY"
    assert data["pilot"]["name"] == "tower"
    assert set(data["pilot"]["sections"]) == {"50", "54"}
    assert {t["id"] for t in data["targets"]} == {"xplane12", "msfs2024"}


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
