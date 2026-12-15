# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate a dedicated SDK staging project twice, or sample a local flight."""

import argparse
import ctypes as c
import itertools
import json
import re
import struct
import subprocess
import time
import xml.etree.ElementTree as ET
from contextlib import ExitStack
from pathlib import Path

from .environment import msfs_dirs, sdk_file
from .summarize import inventory, save, stats, vram


def check_package(package, sources):
    files = inventory(package)
    entries = json.loads((package / "layout.json").read_text(encoding="utf-8-sig"))[
        "content"
    ]
    sizes = {e["path"].replace("\\", "/").casefold(): e["size"] for e in entries}
    actual = {
        k.casefold(): (package / k).stat().st_size
        for k in files
        if k.casefold() not in {"layout.json", "manifest.json"}
    }
    if (
        len(entries) != len(sizes)
        or sizes != actual
        or "manifest.json" not in files
        or not any(k.endswith(".bgl") for k in sizes)
    ):
        raise ValueError("Incomplete package or layout mismatch")
    textures = [package / k for k in files if k.lower().endswith(".ktx2")]

    def texture_key(path):
        # ModelLib textures may be relocated by the SDK. SimObjects retain
        # separate texture directories, even when filenames coincide.
        key = path.as_posix().casefold()
        return key if key.startswith("simobjects/") else path.name.casefold()

    expected = [
        texture_key(p.relative_to(sources)) + ".ktx2"
        for pattern in ("modelLib/texture/*", "SimObjects/Landmarks/*/texture/*")
        for p in sources.glob(pattern)
        if p.suffix.lower() == ".png"
    ]
    found = [texture_key(p.relative_to(package)) for p in textures]
    if not expected or sorted(expected) != sorted(found):
        raise ValueError("KTX2 set mismatch")
    for path in textures:
        with path.open("rb") as stream:
            if (
                stream.read(12) != bytes.fromhex("ab4b5458203230bb0d0a1a0a")
                or path.stat().st_size < 104
            ):
                raise ValueError("Invalid KTX2")
    return files, len(textures)


def read_log(path):
    return path.read_bytes() if path.is_file() else b""


def build_twice(root, tool=None, log=None):
    root = Path(root).resolve()
    project = root / "Project.xml"
    package = ET.parse(project).getroot().attrib["Name"]
    if not re.fullmatch("[a-z0-9-]+", package):
        raise ValueError("Invalid package name")
    tool = tool or sdk_file()
    if not tool:
        raise FileNotFoundError("fspackagetool.exe")
    logs = (
        [log] if log else [d / "BuilderLogError.txt" for d in msfs_dirs() if d.is_dir()]
    )
    if not logs:
        raise FileNotFoundError("Specify --log")
    report = root / "_RPTErrors.xml"
    builds = []
    for _ in range(2):
        before = {p: read_log(p) for p in logs}
        previous = report.stat().st_mtime_ns if report.exists() else None
        result = subprocess.run(
            [tool, project, "-rebuild", "-nopause"],
            cwd=root,
            capture_output=True,
            check=True,
            timeout=480,
        )
        if not report.is_file() or previous == report.stat().st_mtime_ns:
            raise ValueError("No fresh SDK report")
        xml = ET.parse(report).getroot()
        if xml.tag != "RPTErrors" or len(xml) or (xml.text or "").strip():
            raise ValueError("SDK report contains diagnostics")
        if not any(p.exists() for p in logs):
            raise FileNotFoundError("Cannot verify BuilderLogError.txt")
        for path, old in before.items():
            new = read_log(path)
            if not new.startswith(old) or new[len(old) :].strip():
                raise ValueError("Builder log changed")
        output = (result.stdout + b"\n" + result.stderr).replace(b"\0", b"")
        if re.search(
            rb"(?i)\b(?:warnings?|errors?)\b",
            re.sub(
                rb"(?i)\b(?:0 +(?:warnings?|errors?)|(?:warnings?|errors?) *[:=] *0)\b",
                b"",
                output,
            ),
        ):
            raise ValueError("SDK emitted diagnostics")
        files, count = check_package(
            root / "Packages" / package, root / "PackageSources"
        )
        builds.append(files)
    if builds[0] != builds[1]:
        raise ValueError("Package hashes differ between builds")
    return dict(builds=2, errors=0, warnings=0, ktx2=count, sha256=files)


def position(view):
    lat, lon, alt, heading, pitch = view["pose"]
    return struct.pack("<6dII", lat, lon, alt / 0.3048, -pitch, 0, heading, 0, 0)


def frame_event(data):
    if len(data) < 12:
        raise ValueError("Short SimConnect packet")
    kind = struct.unpack_from("<I", data, 8)[0]
    if kind in (1, 3):
        raise RuntimeError("SimConnect exception or quit")
    if kind == 7:
        return struct.unpack_from("<f", data, 24)[0]
    return None


def measure(dll, h, duration):
    ptr = c.c_void_p()
    size = c.c_uint()
    start = time.perf_counter()
    times = []
    rates = []
    while time.perf_counter() - start < duration:
        if dll.SimConnect_GetNextDispatch(h, c.byref(ptr), c.byref(size)) != 0:
            time.sleep(0.001)
            continue
        rate = frame_event(c.string_at(ptr, size.value))
        if rate is not None and rate > 0:
            times.append(time.perf_counter())
            rates.append(rate)
    return dict(
        event_interval_ms=stats([(b - a) * 1000 for a, b in itertools.pairwise(times)]),
        reported_fps=stats(rates),
    )


def capture(view, shoot, dll=None):
    if dll is None:
        path = sdk_file(True)
        if not path:
            raise FileNotFoundError("SimConnect.dll")
        dll = c.WinDLL(str(path))
    h = c.c_void_p()

    def call(name, *args):
        hr = getattr(dll, "SimConnect_" + name)(*args)
        if hr < 0:
            raise RuntimeError(name, hex(hr & 0xFFFFFFFF))

    call("Open", c.byref(h), b"Scenery QA", None, 0, None, 0)
    ids = {}

    def event(name, value):
        if name not in ids:
            ids[name] = len(ids) + 1
            call("MapClientEventToSimEvent", h, ids[name], name.encode())
        call("TransmitClientEvent", h, 0, ids[name], value, 1, 16)

    with ExitStack() as cleanup:
        cleanup.callback(call, "Close", h)
        if theme := view.get("weather_theme"):
            call("WeatherSetModeTheme", h, theme.encode("ascii"))
        for axis in ("LATITUDE_LONGITUDE", "ALTITUDE", "ATTITUDE"):
            key = "FREEZE_" + axis + "_SET"
            event(key, 1)
            cleanup.callback(event, key, 0)
        hour, minute = divmod(view["utc_minutes"], 60)
        event("ZULU_HOURS_SET", hour)
        event("ZULU_MINUTES_SET", minute)
        for index, name, unit, kind, data in [
            (1, b"CAMERA STATE", b"number", 4, struct.pack("<d", 2)),
            (2, b"Initial Position", None, 12, position(view)),
        ]:
            call("AddToDataDefinition", h, index, name, unit, kind, c.c_float(), -1)
            call("SetDataOnSimObject", h, index, 0, 0, 0, len(data), data)
        time.sleep(view["settle"])
        call("SubscribeToSystemEvent", h, 100, b"Frame")
        metrics = measure(dll, h, view["duration"])
        return dict(**metrics, vram_mib=vram(), image=shoot())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_dir", type=Path)
    parser.add_argument("--log", type=Path)
    args = parser.parse_args()
    if (args.project_dir / "verification.json").exists():
        parser.error("Preserve the previous record and use a fresh project directory")
    result = build_twice(args.project_dir, log=args.log)
    save(args.project_dir, sdk=result)
    print({k: v for k, v in result.items() if k != "sha256"}, len(result["sha256"]))
