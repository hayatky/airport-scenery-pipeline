# SPDX-License-Identifier: GPL-3.0-or-later
"""Report local tool availability without exposing account names or paths."""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
from pathlib import Path


def run(*command):
    try:
        return subprocess.run(command, capture_output=True, timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None


def version(command):
    result = run(command, "--version") if command else None
    if result and result.returncode == 0:
        match = re.search(rb"(?m)^(?:Blender|uv) (\d+\.\d+(?:\.\d+)?)", result.stdout)
        if match:
            return match[1].decode()
    return None


def blender_path():
    if exe := shutil.which("blender"):
        return Path(exe)
    mac = Path("/Applications/Blender.app/Contents/MacOS/Blender")
    if mac.is_file():
        return mac
    if os.name == "nt":
        root = Path(os.environ.get("PROGRAMFILES", r"C:\Program Files"))
        return next(
            (
                p
                for p in sorted(
                    root.glob("Blender Foundation/Blender */blender.exe"), reverse=True
                )
                if p.is_file()
            ),
            None,
        )
    return None


def diagnose():
    windows = os.name == "nt"
    uv = shutil.which("uv")
    uv_version = version(uv)
    shim = (
        windows
        and bool(uv)
        and (
            not uv_version
            or any(
                part.lower() in {"windowsapps", "shims", "links"}
                for part in Path(uv).parts
            )
        )
    )
    if windows and not uv_version:
        local_uv = Path.home() / ".local/bin/uv.exe"
        if local_uv.is_file():
            uv_version = version(local_uv)
    blender = blender_path()
    auth = run("gh", "auth", "status")
    fonts = (
        [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"]
        if windows
        else [
            Path("/System/Library/Fonts"),
            Path("/Library/Fonts"),
            Path.home() / "Library/Fonts",
        ]
    )
    report = dict(
        python=platform.python_version(),
        uv=uv_version,
        blender_found=bool(blender),
        blender_version=version(blender),
        japanese_fonts=[
            label
            for label, pattern in (
                ("Hiragino", "ヒラ*"),
                ("Noto Sans JP", "NotoSans*JP*"),
                ("Yu Gothic", "YuGoth*"),
                ("Meiryo", "meiryo*"),
            )
            if any(any(folder.glob(pattern)) for folder in fonts)
        ],
        gh_installed=bool(shutil.which("gh")),
        gh_authenticated=auth is not None and auth.returncode == 0,
    )
    if windows:
        xp = Path(os.environ.get("XPLANE_ROOT", r"C:\X-Plane 12"))
        sdk = Path(os.environ.get("MSFS_SDK", r"C:\MSFS 2024 SDK"))
        local = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
        roaming = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming"))
        report.update(
            uv_shim_warning=shim,
            fspackagetool=bool(shutil.which("fspackagetool.exe"))
            or (sdk / "Tools/bin/fspackagetool.exe").is_file(),
            dsftool=bool(shutil.which("DSFTool.exe"))
            or (xp / "Tools/DSFTool.exe").is_file(),
            community=Path(os.environ["MSFS_COMMUNITY"]).is_dir()
            if "MSFS_COMMUNITY" in os.environ
            else (
                roaming / "Microsoft Flight Simulator 2024/Packages/Community"
            ).is_dir()
            or any(
                local.glob(
                    "Packages/Microsoft.Limitless_*/LocalCache/Packages/Community"
                )
            ),
            custom_scenery=(xp / "Custom Scenery").is_dir(),
        )
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = diagnose()
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for key, value in report.items():
            print(f"{key:24} {value}")
