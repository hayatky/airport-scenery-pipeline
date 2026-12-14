# SPDX-License-Identifier: GPL-3.0-or-later
"""Report local tool availability without exposing account names or paths."""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.sim_capture import environment as env


def addon_version(folder, name):
    path = folder / name / "__init__.py"
    if path.is_file():
        match = re.search(
            r"""["']version["']\s*:\s*\((\d+),\s*(\d+),\s*(\d+)""",
            path.read_text(encoding="utf-8", errors="replace"),
        )
        if match:
            return ".".join(match.groups())
    return None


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
    local_uv = Path.home() / ".local/bin/uv.exe"
    shim = (
        windows
        and bool(uv)
        and (
            Path(uv).suffix.lower() in {".bat", ".cmd"}
            or any(
                part.lower() in {"windowsapps", "shims", "links"}
                for part in Path(uv).parts
            )
        )
    )
    uv_version = version(
        local_uv if windows and local_uv.is_file() else None if shim else uv
    )
    blender = blender_path()
    bv = version(blender)
    program = Path(os.getenv("PROGRAMFILES", "C:/Program Files"))
    gh = env.executable(
        "GH_EXE",
        "gh",
        program / "GitHub CLI/gh.exe",
        env.local() / "Programs/GitHub CLI/gh.exe",
    )
    auth = run(gh, "auth", "status") if gh else None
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
        blender_version=bv,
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
        gh_installed=bool(gh),
        gh_authenticated=auth is not None and auth.returncode == 0,
    )
    if windows:
        xp = env.xplane()
        community = env.community()
        addons = (
            Path(os.getenv("APPDATA", Path.home() / "AppData/Roaming"))
            / "Blender Foundation/Blender"
            / ".".join((bv or "unknown").split(".")[:2])
            / "scripts/addons"
        )
        report.update(
            uv_shim_warning=shim,
            asobo_exporter=addon_version(addons, "io_scene_gltf2_msfs_2024"),
            xplane2blender=addon_version(addons, "io_xplane2blender"),
            fspackagetool=bool(env.sdk_file()),
            simconnect=bool(env.sdk_file(True)),
            dsftool=bool(env.dsftool()),
            community=bool(community and community.is_dir()),
            custom_scenery=bool(xp and (xp / "Custom Scenery").is_dir()),
            gui_session=env.gui_status(),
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
