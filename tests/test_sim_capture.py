# SPDX-License-Identifier: GPL-3.0-or-later
import ctypes as c
import json
import os
import struct
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest
from PIL import Image

from tools import doctor, inspect_asset
from tools.sim_capture import capture
from tools.sim_capture import environment as env
from tools.sim_capture import msfs2024 as ms
from tools.sim_capture import summarize as summary
from tools.sim_capture import xplane12 as xp
from tools.sim_capture.__main__ import main

VIEW = dict(pose=[12, 34, 30.48, 90, -10], utc_minutes=750, settle=2, duration=3)


def test_migrated_collection():
    name = "10_LOD0"
    assert inspect_asset.lod_collection(name, {name + ".000"}) == name + ".000"
    assert inspect_asset.lod_collection(name, {name, name + ".000"}) == name


def test_gui():
    user = Mock()
    user.OpenInputDesktop.return_value = None
    assert env.gui_status(user) == "locked_or_unavailable"
    user.OpenInputDesktop.return_value = 42

    def info(handle, key, name, size, needed):
        name.value = "Default"
        return True

    user.GetUserObjectInformationW.side_effect = info
    assert env.gui_status(user) == "available"
    user.CloseDesktop.assert_called_once_with(42)
    user.GetUserObjectInformationW.side_effect = None
    user.GetUserObjectInformationW.return_value = False
    assert env.gui_status(user) == "unknown"


def test_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path))
    for key in ("XPLANE_ROOT", "MSFS_COMMUNITY"):
        monkeypatch.delenv(key, raising=False)
    (tmp_path / "Custom Scenery").mkdir()
    (tmp_path / "x-plane_install_12.txt").write_text(str(tmp_path), encoding="utf-8")
    assert env.xplane() == tmp_path
    folder = env.msfs_dirs()[0]
    folder.mkdir()
    (folder / "UserCfg.opt").write_text(
        f'InstalledPackagesPath "{tmp_path}"', encoding="utf-8"
    )
    assert env.community() == tmp_path / "Community"
    exe = tmp_path / "test"
    exe.touch()
    for key in ("FSPACKAGETOOL", "SIMCONNECT_DLL", "DSFTOOL"):
        monkeypatch.setenv(key, str(exe))
    assert env.sdk_file() == env.sdk_file(True) == env.dsftool() == exe
    (folder / "__init__.py").write_text('bl_info={"version": (5, 4, 7)}')
    assert doctor.addon_version(tmp_path, folder.name) == "5.4.7"


def test_deployment(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    for d in (a, b):
        d.mkdir()
        (d / "asset").write_bytes(b"A")
    assert summary.verify_deploy(a, b)["passed"]
    (b / "asset").write_bytes(b"B")
    (b / "extra").touch()
    (a / "missing").touch()
    assert main([str(tmp_path), "--deploy", str(a), str(b)]) == 1
    assert json.loads((tmp_path / "verification.json").read_text())["deploy"] == dict(
        files=2, changed=["asset"], extra=["extra"], missing=["missing"], passed=False
    )
    with pytest.raises(ValueError):
        summary.inventory(tmp_path / "empty")


def test_metrics(monkeypatch):
    assert summary.stats(range(1, 21))["p95"] == 19
    with pytest.raises(ValueError):
        summary.stats([])
    monkeypatch.setattr(
        summary.subprocess, "check_output", Mock(return_value=b"100\n278\n")
    )
    assert summary.vram() == [100, 278]
    summary.subprocess.check_output.side_effect = FileNotFoundError
    assert summary.vram() is None


def test_image(tmp_path, monkeypatch):
    im = Image.new("RGB", (10, 10))
    assert capture.quality(im)["black"]
    im.paste("white", (3, 3, 6, 6))
    result = capture.quality(im, (3, 3, 6, 6))
    assert (
        result["roi_median"] == 255
        and result["clipped_pixels"] == 9
        and result["possible_border"]
    )
    with pytest.raises(ValueError):
        capture.quality(im, (0, 0, 12, 12))
    monkeypatch.setattr(capture, "client_rect", lambda sim: (0, 0, 10, 10))
    monkeypatch.setattr(capture.ImageGrab, "grab", lambda **kw: im)
    monkeypatch.setattr(xp, "capture", lambda view, shoot: shoot())
    capture.run(
        dict(icao="TEST", sim="xplane12", views={"night": VIEW}),
        tmp_path / "shots",
        True,
    )
    assert (tmp_path / "shots/night.png").exists()
    assert (tmp_path / "shots/verification.json").exists()


@pytest.mark.parametrize("sim", ["xplane12", "msfs2024"])
def test_dry_and_locked(tmp_path, monkeypatch, sim):
    cfg = dict(icao="TEST", sim=sim, views={"day": VIEW})
    monkeypatch.setattr(capture, "gui_status", lambda: "locked_or_unavailable")
    output = tmp_path / "out"
    capture.run(cfg, output)
    assert not output.exists()
    with pytest.raises(RuntimeError, match="desktop"):
        capture.run(cfg, output, True)
    for bad in [
        dict(utc_minutes=1440),
        dict(pose=[100, 10, 0, 0, 0]),
        dict(duration=0),
        dict(roi=[1, 0, 0, 3]),
    ]:
        with pytest.raises(ValueError):
            capture.validate(dict(cfg, views={"bad": VIEW | bad}))


def test_log(tmp_path):
    log = tmp_path / "Log.txt"
    log.write_text("E/SCN: Other\nW/OBJ: Pack_2/obj")
    assert not xp.inspect_log(log, "Pack")["passed"]
    log.write_text("DSF load time: Pack/nav\nW/OBJ: Pack_2/obj")
    assert xp.inspect_log(log, "Pack")["passed"]
    with log.open("a") as f:
        f.write("\nW/OBJ: Pack/test\nE/SCN: Pack/file")
    assert xp.inspect_log(log, "Pack") == dict(
        loaded=True, passed=False, errors=1, obj_warnings=1
    )


def test_global(tmp_path, monkeypatch):
    (tmp_path / "apt.dat").write_text(
        "1 0 0 0 TEST A\n1500 one\n1 0 0 0 NEXT B\n1500 two"
    )

    def decode(cmd, **kw):
        assert cmd[2].name == "-01-002.dsf"
        cmd[3].write_text("""PROPERTY sim/filter/aptid NEXT
PROPERTY sim/filter/aptid TEST
OBJECT_DEF lib/AreaFlood_1.obj
POLYGON_DEF lib/test.fac
FILTER 0
OBJECT 0 1 2 3
FILTER 1
OBJECT 0 -1.2 -0.5 30
BEGIN_POLYGON 0 2 3
POLYGON_POINT 4 5 6
POLYGON_POINT 7 8 9
END_POLYGON
FILTER -1
OBJECT 0 1 2 3""")

    monkeypatch.setattr(xp.subprocess, "run", decode)
    result = xp.global_airports(tmp_path, "TEST", -0.5, -1.2, "tool")
    assert result["apt1500"] == ["1500 one"]
    assert result["facade_starts"] == [dict(resource="lib/test.fac", lon=4, lat=5)]
    assert result["objects"] == result["area_flood"] and len(result["objects"]) == 1


def test_udp(monkeypatch):
    commands = xp.packets(VIEW)
    assert struct.unpack("<5si3d3f", commands[1])[2:] == (*VIEW["pose"], 0)
    assert commands[2].startswith(b"CMND") and commands[-5:] == [
        xp.dref(k, 0) for k in xp.LIGHTS
    ]
    sock = Mock()
    sock.recv.return_value = b"RREF," + struct.pack("<if", 0, 0.01)
    monkeypatch.setattr(xp.time, "monotonic", Mock(side_effect=[0, 1, 4]))
    values, frames = xp.sample(sock, [xp.FRAME], 3)
    assert frames == pytest.approx([10]) and values[xp.FRAME] > 0
    assert struct.unpack_from("<i", sock.send.call_args.args[0], 5) == (0,)


@pytest.mark.parametrize("on", [0, 1])
def test_udp_cleanup(monkeypatch, on):
    sock = MagicMock()
    monkeypatch.setattr(xp, "connect", lambda: sock)
    monkeypatch.setattr(xp.time, "sleep", lambda _: None)
    monkeypatch.setattr(xp, "vram", lambda: [5])
    monkeypatch.setattr(
        xp,
        "sample",
        Mock(side_effect=[({xp.HOLD: 0}, []), (dict.fromkeys(xp.LIGHTS, on), [20])]),
    )
    if on:
        with pytest.raises(RuntimeError):
            xp.capture(VIEW, lambda: None)
    else:
        assert xp.capture(VIEW, lambda: None)["fps"] == 50
    assert sock.__enter__().send.call_args.args == (xp.dref(xp.HOLD, 0),)


def test_simconnect(monkeypatch):
    data = struct.pack("<8xI12xf", 7, 60)
    assert ms.frame_event(data) == 60
    with pytest.raises(RuntimeError):
        ms.frame_event(struct.pack("<8xI", 1))
    assert struct.unpack("<6dII", ms.position(VIEW))[2:5] == pytest.approx((100, 10, 0))
    dll = Mock()
    buf = c.create_string_buffer(data)

    def receive(h, p, n):
        p._obj.value = c.addressof(buf)
        n._obj.value = len(data)
        return 0

    dll.SimConnect_GetNextDispatch.side_effect = receive
    monkeypatch.setattr(
        ms.time, "perf_counter", Mock(side_effect=[0, 0, 0.01, 0.015, 0.03, 4])
    )
    assert ms.measure(dll, None, 3)["event_interval_ms"]["median"] == pytest.approx(20)


def test_release_after_failure(monkeypatch):
    dll = Mock()
    for key in [
        "Open",
        "Close",
        "WeatherSetModeTheme",
        "MapClientEventToSimEvent",
        "TransmitClientEvent",
        "AddToDataDefinition",
        "SetDataOnSimObject",
        "SubscribeToSystemEvent",
    ]:
        getattr(dll, "SimConnect_" + key).return_value = 0
    monkeypatch.setattr(ms.time, "sleep", lambda _: None)
    monkeypatch.setattr(ms, "measure", Mock(side_effect=RuntimeError("frame")))
    with pytest.raises(RuntimeError, match="frame"):
        ms.capture(VIEW | dict(weather_theme="Clear"), None, dll)
    assert [
        call.args[3] for call in dll.SimConnect_TransmitClientEvent.call_args_list
    ] == [1, 1, 1, 12, 30, 0, 0, 0]
    dll.SimConnect_Close.assert_called_once()


@pytest.mark.parametrize(
    "fault", ["ok", "different", "log", "warning", "report", "layout", "ktx", "stale"]
)
def test_build(tmp_path, monkeypatch, fault):
    (tmp_path / "Project.xml").write_text('<Project Name="test"/>')
    src = tmp_path / "PackageSources/modelLib/texture"
    src.mkdir(parents=True)
    (src / "color.png").touch()
    pkg = tmp_path / "Packages/test"
    pkg.mkdir(parents=True)
    (pkg / "manifest.json").write_text("{}")
    log = tmp_path / "BuilderLogError.txt"
    log.write_text("old error")
    report = tmp_path / "_RPTErrors.xml"
    runs = []

    def build(cmd, cwd, **kwargs):
        runs.append(cmd)
        assert cwd == tmp_path and "-rebuild" in cmd
        if fault != "stale":
            report.write_text(
                "<RPTErrors><Warning/></RPTErrors>"
                if fault == "report"
                else "<RPTErrors/>"
            )
            os.utime(report, (1000 + len(runs),) * 2)
        if fault == "log":
            log.write_text("old error\nnew")
        (pkg / "model.bgl").write_bytes(
            bytes([len(runs) if fault == "different" else 0])
        )
        (pkg / "color.png.ktx2").write_bytes(
            (bytes(12) if fault == "ktx" else bytes.fromhex("ab4b5458203230bb0d0a1a0a"))
            + bytes(92)
        )
        (pkg / "layout.json").write_text(
            json.dumps(
                dict(
                    content=[
                        dict(path="model.bgl", size=2 if fault == "layout" else 1),
                        dict(path="color.png.ktx2", size=104),
                    ]
                )
            )
        )
        return SimpleNamespace(
            stdout=b"warning: test" if fault == "warning" else b"0 warnings", stderr=b""
        )

    monkeypatch.setattr(ms.subprocess, "run", build)
    if fault == "ok":
        assert ms.build_twice(tmp_path, "tool", log)["ktx2"] == 1 and len(runs) == 2
    else:
        with pytest.raises(ValueError):
            ms.build_twice(tmp_path, "tool", log)


def test_simobject_texture_paths(tmp_path):
    sources = tmp_path / "PackageSources"
    pkg = tmp_path / "package"
    pkg.mkdir()
    (pkg / "manifest.json").write_text("{}")
    (pkg / "scene.bgl").touch()
    for folder in ("modelLib/texture", "SimObjects/Landmarks/Bridge/texture"):
        (sources / folder).mkdir(parents=True)
        (sources / folder / "day.png").touch()
        (pkg / folder).mkdir(parents=True)
        (pkg / folder / "day.png.ktx2").write_bytes(
            bytes.fromhex("ab4b5458203230bb0d0a1a0a") + bytes(92)
        )

    def layout():
        entries = [
            dict(path=p.relative_to(pkg).as_posix(), size=p.stat().st_size)
            for p in pkg.rglob("*")
            if p.is_file() and p.suffix != ".json"
        ]
        (pkg / "layout.json").write_text(json.dumps(dict(content=entries)))

    layout()
    assert ms.check_package(pkg, sources)[1] == 2
    (pkg / "SimObjects/Landmarks/Bridge/texture/day.png.ktx2").rename(
        pkg / "day.png.ktx2"
    )
    layout()
    with pytest.raises(ValueError, match="KTX2"):
        ms.check_package(pkg, sources)
