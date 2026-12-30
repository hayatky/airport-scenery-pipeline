# SPDX-License-Identifier: GPL-3.0-or-later
"""Passive RJSM measurements. Run as a module from the repository root."""

import argparse
import ctypes as c
import json
import socket
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path

from tools.sim_capture import msfs2024 as ms
from tools.sim_capture import xplane12 as xp
from tools.sim_capture.environment import sdk_file
from tools.sim_capture.summarize import stats, vram


class LocalRref(socket.socket):
    """XP can reply from 49001 to requests sent to 49000."""

    def __init__(self):
        super().__init__(socket.AF_INET, socket.SOCK_DGRAM)
        self.bind(("127.0.0.1", 0))
        self.settimeout(1)

    def send(self, data):
        return self.sendto(data, ("127.0.0.1", 49000))

    def recv(self, size):
        data, sender = self.recvfrom(size)
        return data if sender in (("127.0.0.1", 49000), ("127.0.0.1", 49001)) else b""


def window(sim):
    if sim == "xp":
        with LocalRref() as sock:
            _, samples = xp.sample(sock, (xp.FRAME,), 10)
        timing = stats(samples)
        return {"frame_ms": timing, "fps": 1000 / timing["mean"]}
    path = sdk_file(True)
    if not path or not hasattr(c, "WinDLL"):
        raise RuntimeError("SimConnect unavailable")
    dll = c.WinDLL(str(path))
    handle = c.c_void_p()
    if dll.SimConnect_Open(c.byref(handle), b"RJSM passive", None, 0, None, 0) < 0:
        raise RuntimeError("SimConnect open failed")
    try:
        if dll.SimConnect_SubscribeToSystemEvent(handle, 100, b"Frame") < 0:
            raise RuntimeError("Frame subscription failed")
        return ms.measure(dll, handle, 10)
    finally:
        dll.SimConnect_Close(handle)


def sample(args):
    with args.output.open("x", encoding="utf-8") as out:
        rows = []
        time.sleep(60)
        for _ in range(3):
            row = {"utc": datetime.now(UTC).isoformat()}
            start = time.monotonic()
            try:
                row.update(window(args.sim))
            except (OSError, RuntimeError, ValueError) as error:
                row["missing"] = str(error)
            row["seconds"] = time.monotonic() - start
            rows.append(row)
        json.dump(
            dict(
                sim=args.sim,
                case=args.case,
                pack=args.pack,
                windows=rows,
                vram_mib=vram(),
            ),
            out,
            indent=2,
            allow_nan=False,
        )


def summary(run):
    rows = run["windows"]
    xp_mode = run["sim"] == "xp"
    key = "frame_ms" if xp_mode else "reported_fps"
    if len(rows) != 3 or any(
        "missing" in r or not 10 <= r["seconds"] <= 11 or r[key]["count"] < 30
        for r in rows
    ):
        raise ValueError("Incomplete run: keep record and repeat pair")
    fps = [r["fps"] if xp_mode else r[key]["median"] for r in rows]
    result = {"fps": statistics.median(fps), "fps_range": [min(fps), max(fps)]}
    timing = "frame_ms" if xp_mode else "event_interval_ms"
    for field in ("median", "p95"):
        result[timing + "_" + field] = statistics.median(r[timing][field] for r in rows)
    return result


def compare(a, b):
    if (
        (a["sim"], a["case"]) != (b["sim"], b["case"])
        or a["pack"] != "default"
        or b["pack"] == "default"
    ):
        raise ValueError("Expected default then candidate for same simulator and case")
    x, y = summary(a), summary(b)
    return dict(
        sim=a["sim"],
        case=a["case"],
        pack=b["pack"],
        baseline=x,
        candidate=y,
        delta={k: y[k] - x[k] for k in x if k != "fps_range"},
        fps_percent=100 * (y["fps"] / x["fps"] - 1),
        vram_mib=[a["vram_mib"], b["vram_mib"]],
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(required=True, dest="mode")
    rec = modes.add_parser("sample")
    rec.add_argument("sim", choices=("xp", "msfs"))
    rec.add_argument("case")
    rec.add_argument("pack")
    rec.add_argument("output", type=Path)
    pair = modes.add_parser("compare")
    pair.add_argument("files", nargs=2, type=Path)
    args = cli.parse_args()
    if args.mode == "sample":
        sample(args)
    else:
        print(
            json.dumps(
                compare(
                    *(json.loads(p.read_text(encoding="utf-8-sig")) for p in args.files)
                ),
                indent=2,
                allow_nan=False,
            )
        )
