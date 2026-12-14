# SPDX-License-Identifier: GPL-3.0-or-later
"""Discover tools without running installers or exposing paths in reports."""

import ctypes as c
import os
import shutil
from pathlib import Path


def local():
    return Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData/Local"))


def msfs_dirs():
    roaming = Path(os.getenv("APPDATA", Path.home() / "AppData/Roaming"))
    return [
        roaming / "Microsoft Flight Simulator 2024",
        *local().glob("Packages/Microsoft.Limitless_*/LocalCache"),
    ]


def community():
    if "MSFS_COMMUNITY" in os.environ:
        return Path(os.environ["MSFS_COMMUNITY"])
    for folder in msfs_dirs():
        cfg = folder / "UserCfg.opt"
        if cfg.is_file():
            for line in cfg.read_text(
                encoding="utf-8-sig", errors="replace"
            ).splitlines():
                if line.startswith("InstalledPackagesPath "):
                    value = line.partition(" ")[2].strip().strip('"')
                    if value:
                        return Path(value) / "Community"
    return next(
        (
            p / "Packages/Community"
            for p in msfs_dirs()
            if (p / "Packages/Community").is_dir()
        ),
        None,
    )


def xplane():
    if "XPLANE_ROOT" in os.environ:
        return Path(os.environ["XPLANE_ROOT"])
    paths = local() / "x-plane_install_12.txt"
    roots = (
        paths.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        if paths.is_file()
        else []
    )
    return next(
        (
            Path(p)
            for p in [*roots, "C:/X-Plane 12"]
            if p.strip() and (Path(p) / "Custom Scenery").is_dir()
        ),
        None,
    )


def executable(key, name, *candidates):
    if key in os.environ:
        path = Path(os.environ[key])
        return path if path.is_file() else None
    found = shutil.which(name)
    return Path(found) if found else next((p for p in candidates if p.is_file()), None)


def dsftool():
    root = xplane()
    return executable(
        "DSFTOOL",
        "DSFTool.exe",
        *([root / "Tools/DSFTool.exe"] if root else []),
        *local().glob("*-Tools/xptools*/tools/DSFTool.exe"),
    )


def sdk_file(dll=False):
    root = Path(os.getenv("MSFS_SDK", "C:/MSFS 2024 SDK"))
    if dll:
        path = Path(
            os.getenv("SIMCONNECT_DLL", root / "SimConnect SDK/lib/SimConnect.dll")
        )
        return path.resolve() if path.is_file() else None
    return executable(
        "FSPACKAGETOOL", "fspackagetool.exe", root / "Tools/bin/fspackagetool.exe"
    )


def gui_status(user=None):
    """Query the current input desktop. Never switch desktops or unlock a session."""
    if user is None:
        if os.name != "nt":
            return "unknown"
        user = c.WinDLL("user32")
        user.OpenInputDesktop.restype = c.c_void_p
        user.GetUserObjectInformationW.argtypes = [
            c.c_void_p,
            c.c_int,
            c.c_void_p,
            c.c_uint,
            c.c_void_p,
        ]
        user.CloseDesktop.argtypes = [c.c_void_p]
    desktop = user.OpenInputDesktop(0, False, 1)
    if not desktop:
        return "locked_or_unavailable"
    try:
        name = c.create_unicode_buffer(256)
        if not user.GetUserObjectInformationW(desktop, 2, name, c.sizeof(name), None):
            return "unknown"
        return (
            "available"
            if name.value.casefold() == "default" and user.GetForegroundWindow()
            else "locked_or_unavailable"
        )
    finally:
        user.CloseDesktop(desktop)
