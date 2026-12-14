# SPDX-License-Identifier: GPL-3.0-or-later
"""X-Plane UDP control and read-only airport inspection."""

import re
import socket
import struct
import subprocess
import tempfile
import time
from pathlib import Path

from targets.xplane12.bundle import dsf_tile

from .environment import dsftool
from .summarize import stats, vram

LIGHTS = tuple(
    "sim/cockpit2/switches/" + key + "_on"
    for key in (
        "navigation_lights",
        "beacon",
        "strobe_lights",
        "landing_lights",
        "taxi_light",
    )
)
FRAME = "sim/operation/misc/frame_rate_period"
HOLD = "sim/operation/override/override_planepath[0]"
SYSTEM_TIME = "sim/time/use_system_time"


def inspect_log(path, pack):
    if not pack.strip():
        raise ValueError("Empty scenery pack name")
    lines = (
        path.read_text(encoding="utf-8", errors="replace")
        .replace("\\", "/")
        .splitlines()
    )
    pattern = re.compile(r"(?<![\w-])" + re.escape(pack) + r"(?![\w-])", re.I)
    rows = [s for s in lines if pattern.search(s)]
    loaded = any("DSF load" in s and "E/" not in s for s in rows)
    errors = sum(
        bool(re.search(r"\bE/|\bERROR\b|Failed to find", s, re.I)) for s in rows
    )
    warnings = sum("W/OBJ" in s for s in rows)
    return dict(
        loaded=loaded,
        errors=errors,
        obj_warnings=warnings,
        passed=loaded and not (errors or warnings),
    )


def jetways(lines, icao):
    active = False
    rows = []
    for line in lines:
        parts = line.split()
        if not parts:
            continue
        if parts[0] in {"1", "16", "17", "99"}:
            if active:
                return rows
            active = len(parts) > 4 and parts[4] == icao
        elif active and parts[0] == "1500":
            rows.append(line.strip())
    if not active:
        raise ValueError("Airport not found in apt.dat")
    return rows


def inspect_dsf(lines, icao):
    ids = [s.split()[-1] for s in lines if s.startswith("PROPERTY sim/filter/aptid ")]
    target = ids.index(icao)
    objects, facades = [], []
    obj_defs, poly_defs = [], []
    active = False
    facade = None
    for row in lines:
        fields = row.split()
        if not fields:
            continue
        kind = fields[0]
        if kind == "OBJECT_DEF":
            obj_defs.append(row.split(maxsplit=1)[1])
        elif kind == "POLYGON_DEF":
            poly_defs.append(row.split(maxsplit=1)[1])
        elif kind == "FILTER":
            active = int(fields[1]) == target
            facade = None
        elif active and kind == "OBJECT":
            objects.append(
                dict(
                    resource=obj_defs[int(fields[1])],
                    lon=float(fields[2]),
                    lat=float(fields[3]),
                    heading=float(fields[4]),
                )
            )
        elif active and kind == "BEGIN_POLYGON":
            facade = poly_defs[int(fields[1])]
        elif active and kind == "POLYGON_POINT" and facade:
            if facade.lower().endswith(".fac"):
                facades.append(
                    dict(resource=facade, lon=float(fields[1]), lat=float(fields[2]))
                )
            facade = None
    return dict(
        objects=objects,
        facade_starts=facades,
        area_flood=[o for o in objects if "AreaFlood_" in o["resource"]],
    )


def global_airports(data, icao, lat, lon, tool=None):
    tool = tool or dsftool()
    if not tool:
        raise FileNotFoundError("DSFTool")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "decoded.txt"
        subprocess.run(
            [tool, "--dsf2text", data / dsf_tile(lat, lon), out],
            check=True,
            capture_output=True,
            timeout=90,
        )
        result = inspect_dsf(out.read_text(encoding="utf-8").splitlines(), icao)
    with (data / "apt.dat").open(encoding="utf-8-sig") as stream:
        result["apt1500"] = jetways(stream, icao)
    return result


def dref(key, value):
    return struct.pack("<5sf500s", b"DREF", value, key.encode("ascii"))


def packets(view):
    pose = struct.pack("<5si3d3f", b"VEHX", 0, *view["pose"], 0)
    return [
        dref(HOLD, 1),
        pose,
        b"CMND\0sim/view/forward_with_nothing\0",
        dref(SYSTEM_TIME, 0),
        dref("sim/time/zulu_time_sec", view["utc_minutes"] * 60),
        pose,
        *(dref(k, 0) for k in LIGHTS),
    ]


def sample(sock, refs, duration):
    values = {}
    frames = []

    def subscribe(rate):
        for i, key in enumerate(refs):
            sock.send(struct.pack("<5sii400s", b"RREF", rate, i, key.encode()))

    try:
        subscribe(200)
        end = time.monotonic() + duration
        while time.monotonic() < end:
            data = sock.recv(8192)
            if data[:4] != b"RREF":
                continue
            for i, value in struct.iter_unpack("<if", data[5:]):
                if 0 <= i < len(refs):
                    values[refs[i]] = value
                    if refs[i] == FRAME and value > 0:
                        frames.append(value * 1000)
    finally:
        subscribe(0)
    if set(values) != set(refs):
        raise RuntimeError("Missing dataref readback")
    return values, frames


def connect():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(1)
    sock.connect(("127.0.0.1", 49000))
    return sock


def capture(view, shoot):
    with connect() as sock:
        previous, _ = sample(sock, (HOLD, SYSTEM_TIME, *LIGHTS), 0.3)
        try:
            for packet in packets(view):
                sock.send(packet)
                time.sleep(0.12)
            time.sleep(view["settle"])
            # Use a separate socket so queued hold readbacks cannot become frame samples.
            with connect() as sensor:
                values, frames = sample(sensor, (FRAME, *LIGHTS), view["duration"])
            if any(values[k] != 0 for k in LIGHTS):
                raise RuntimeError("Aircraft lights still active")
            timing = stats(frames)
            return dict(
                frame_ms=timing,
                fps=1000 / timing["mean"],
                lights_off=True,
                vram_mib=vram(),
                image=shoot(),
            )
        finally:
            for key, value in previous.items():
                sock.send(dref(key, value))
