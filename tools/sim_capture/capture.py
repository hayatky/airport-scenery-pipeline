# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate viewpoints by default. --send moves the aircraft in a local test flight."""

import argparse
import ctypes as c
import json
import math
import re
import time
from ctypes import wintypes as wt
from pathlib import Path

from PIL import ImageGrab, ImageStat

from . import msfs2024, xplane12
from .environment import gui_status
from .summarize import save


def quality(image, roi=None):
    gray = image.convert("L")
    if roi is not None:
        left, top, right, bottom = roi
        if not (0 <= left < right <= gray.width and 0 <= top < bottom <= gray.height):
            raise ValueError("ROI outside image")
    crop = gray.crop(roi) if roi else gray
    hist = crop.histogram()
    edges = [
        gray.crop(box)
        for box in [
            (0, 0, gray.width, 1),
            (0, gray.height - 1, gray.width, gray.height),
            (0, 0, 1, gray.height),
            (gray.width - 1, 0, gray.width, gray.height),
        ]
    ]
    return dict(
        black=gray.getextrema()[1] <= 5,
        roi_median=ImageStat.Stat(crop).median[0],
        clipped_pixels=sum(hist[250:]),
        possible_border=sum(ImageStat.Stat(edge).stddev[0] < 1 for edge in edges) >= 3,
    )


def client_rect(sim):
    if gui_status() != "available":
        raise RuntimeError("Input desktop unavailable")
    user = c.WinDLL("user32")
    kernel = c.WinDLL("kernel32")
    user.SetProcessDPIAware()
    user.GetForegroundWindow.restype = wt.HWND
    hwnd = user.GetForegroundWindow()
    pid = wt.DWORD()
    user.GetWindowThreadProcessId(wt.HWND(hwnd), c.byref(pid))
    kernel.OpenProcess.restype = wt.HANDLE
    handle = kernel.OpenProcess(0x1000, False, pid)
    if not handle:
        raise RuntimeError("Cannot identify foreground process")
    try:
        buf = c.create_unicode_buffer(32768)
        if not kernel.QueryFullProcessImageNameW(
            wt.HANDLE(handle), 0, buf, c.byref(wt.DWORD(len(buf)))
        ):
            raise RuntimeError("Cannot identify window")
        expected = "x-plane.exe" if sim == "xplane12" else "flightsimulator2024.exe"
        if Path(buf.value).name.lower() != expected:
            raise RuntimeError("Simulator must be in foreground")
    finally:
        kernel.CloseHandle(wt.HANDLE(handle))
    rect = wt.RECT()
    point = wt.POINT()
    if (
        not user.GetClientRect(wt.HWND(hwnd), c.byref(rect))
        or not user.ClientToScreen(wt.HWND(hwnd), c.byref(point))
        or min(rect.right, rect.bottom) <= 0
    ):
        raise RuntimeError("No visible client")
    return point.x, point.y, point.x + rect.right, point.y + rect.bottom


def screenshot(sim, view, path):
    rect = client_rect(sim)
    im = ImageGrab.grab(bbox=rect, all_screens=True)
    if rect != client_rect(sim):
        raise RuntimeError("Window moved during capture")
    checks = quality(im, view.get("roi"))
    if checks["black"]:
        raise RuntimeError("Black screenshot")
    with path.open("xb") as f:
        im.save(f, "PNG")
    return checks


def validate(config):
    if (
        not re.fullmatch("[A-Z]{4}", config["icao"])
        or config["sim"] not in {"xplane12", "msfs2024"}
        or not config["views"]
    ):
        raise ValueError("Invalid airport or simulator")
    for name, v in config["views"].items():
        if not re.fullmatch("[A-Za-z0-9_-]+", name):
            raise ValueError("Invalid viewpoint name")
        lat, lon, _, heading, pitch = v["pose"]
        if not all(map(math.isfinite, v["pose"])) or not (
            -90 <= lat <= 90
            and -180 <= lon <= 180
            and 0 <= heading < 360
            and abs(pitch) <= 90
        ):
            raise ValueError("Invalid camera pose")
        if type(v["utc_minutes"]) is not int or not 0 <= v["utc_minutes"] < 1440:
            raise ValueError("Invalid UTC time")
        if not (0 < v["settle"] <= 120 and 0 < v["duration"] <= 300):
            raise ValueError("Invalid sampling window")
        if "roi" in v:
            left, top, right, bottom = v["roi"]
            if not all(type(n) is int for n in v["roi"]) or not (
                0 <= left < right and 0 <= top < bottom
            ):
                raise ValueError("Invalid ROI")
        if "weather_theme" in v and (
            config["sim"] != "msfs2024"
            or not re.fullmatch("[A-Za-z0-9 _-]+", v["weather_theme"])
        ):
            raise ValueError("Invalid SDK weather theme")


def run(config, output, send=False):
    validate(config)
    sim = config["sim"]
    driver = xplane12 if sim == "xplane12" else msfs2024
    if not send:
        for view in config["views"].values():
            if sim == "xplane12":
                driver.packets(view)
            else:
                driver.position(view)
        return
    client_rect(sim)
    output.mkdir(parents=True, exist_ok=False)
    results = {}
    for name, view in config["views"].items():
        client_rect(sim)

        def shoot(view=view, name=name):
            return screenshot(sim, view, output / (name + ".png"))

        results[name] = driver.capture(view, shoot)
    save(output, config=config, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("viewpoints", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--send", action="store_true")
    args = parser.parse_args()
    if args.send:
        if gui_status() != "available":
            parser.error("Input desktop unavailable")
        print("Bring the test flight to the foreground within 5 seconds.", flush=True)
        time.sleep(5)
    run(json.loads(args.viewpoints.read_text(encoding="utf-8")), args.output, args.send)
    print("Captured" if args.send else "Dry run OK")
