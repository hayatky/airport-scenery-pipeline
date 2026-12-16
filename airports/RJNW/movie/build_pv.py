# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow","opencv-python-headless","numpy"]
# ///
"""Assemble the 16 production shots with bilingual captions at 60 fps."""

import hashlib
import json
import subprocess as sp
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
r = root / "work/pv_renders"
sim = root / "scenery/images"
output = root / "work/pv"
# Filename, source, captions, net frames and start/end (zoom, crop x, crop y).
m = {
    "crossfade": 0.8,
    "shots": [
        [
            "apron.png",
            "pbr",
            "のと里山空港",
            "NOTO SATOYAMA AIRPORT",
            252,
            [1.01, 0.5, 0.5],
            [1.12, 0.62, 0.22],
        ],
        [
            "xp12_overview_day.jpg",
            "xp12",
            "能登半島の空の玄関口",
            "GATEWAY TO THE NOTO PENINSULA",
            252,
            [1.01, 0.5, 0.5],
            [1.065, 0.5, 0.45],
        ],
        [
            "atrium.png",
            "pbr",
            "光の差し込む吹き抜け",
            "THE ATRIUM",
            252,
            [1.01, 0.5, 0.5],
            [1.13, 0.5, 0.05],
        ],
        [
            "msfs2024_overview_day.jpg",
            "msfs",
            "滑走路とエプロン",
            "RUNWAY AND APRON",
            252,
            [1.01, 0.5, 0.5],
            [1.065, 0.5, 0.45],
        ],
        [
            "bridge.png",
            "pbr",
            "搭乗橋を伸ばして",
            "PASSENGER BOARDING BRIDGE",
            252,
            [1.045, 0, 0.5],
            [1.07, 1, 0.5],
        ],
        [
            "xp12_jetway_docked.jpg",
            "xp12",
            "スポット4で機体に接続",
            "DOCKED AT STAND 4",
            252,
            [1.01, 0.5, 0.5],
            [1.065, 0.5, 0.45],
        ],
        [
            "msfs2024_apron_spot3.jpg",
            "msfs",
            "スポット3から望む旅客棟",
            "TERMINAL FROM STAND 3",
            252,
            [1.01, 0.5, 0.5],
            [1.065, 0.5, 0.45],
        ],
        [
            "academy.png",
            "pbr",
            "日本航空学園の格納庫",
            "JAPAN AVIATION ACADEMY",
            252,
            [1.13, 0.25, 0.36],
            [1.02, 0.8, 0.5],
        ],
        [
            "service.png",
            "pbr",
            "西側の除雪車庫と給油施設",
            "WEST SERVICE YARD",
            252,
            [1.01, 0.4, 0.5],
            [1.085, 0.48, 0.44],
        ],
        [
            "cab.png",
            "pbr",
            "夕暮れの管制塔",
            "CONTROL TOWER AT DUSK",
            252,
            [1.1, 0.52, 0.48],
            [1.01, 0.5, 0.5],
        ],
        [
            "msfs2024_tower_cab_night.jpg",
            "msfs",
            "夜の管制室",
            "CONTROL TOWER AT NIGHT",
            252,
            [1.01, 0.5, 0.5],
            [1.065, 0.5, 0.45],
        ],
        [
            "xp12_airside_night.jpg",
            "xp12",
            "夜のエプロン",
            "APRON LIGHTS",
            252,
            [1.01, 0.5, 0.5],
            [1.065, 0.5, 0.45],
        ],
        [
            "msfs2024_clock_night.jpg",
            "msfs",
            "時計を照らす明かり",
            "THE TERMINAL CLOCK",
            252,
            [1.01, 0.5, 0.5],
            [1.065, 0.5, 0.45],
        ],
        [
            "entrance.png",
            "pbr",
            "明かりがともる車寄せ",
            "TERMINAL ENTRANCE",
            252,
            [1.015, 0.5, 0.5],
            [1.12, 0.5, 0.5],
        ],
        [
            "xp12_landside_night.jpg",
            "xp12",
            "夜の正面玄関",
            "LANDSIDE AT NIGHT",
            252,
            [1.01, 0.5, 0.5],
            [1.065, 0.5, 0.45],
        ],
        [
            "satoyama.png",
            "pbr",
            "のと里山空港",
            "NOTO SATOYAMA AIRPORT",
            300,
            [1.12, 0.47, 0.2],
            [1.01, 0.5, 0.5],
        ],
    ],
}
shots = m["shots"]
fade = round(m["crossfade"] * 60)
total = sum(s[4] for s in shots)
assert total == 4080 and all(s[4] > fade > 0 for s in shots)
cache = output / "cache"
cache.mkdir(parents=True, exist_ok=True)
ff = ["ffmpeg", "-v", "error", "-y"]
fonts = Path("/System/Library/Fonts")


def font(size, jp=False):
    return ImageFont.truetype(
        str(fonts / ("ヒラギノ角ゴシック W6.ttc" if jp else "HelveticaNeue.ttc")), size
    )


badges = {
    "pbr": ("Blender 5.3 Clean PBR Render", "#124e55", "#81ebd5"),
    "msfs": ("MSFS 2024 Live Sim", "#835011", "#ffcd67"),
    "xp12": ("X-Plane 12 Live Sim", "#164b88", "#8fcaff"),
}


def overlay(i, source, ja, en):
    title, color, accent = badges[source]
    im = Image.new("RGBA", (1920, 1080))
    d = ImageDraw.Draw(im)
    for y in range(680, 1080):
        d.line((0, y, 1920, y), fill=(6, 21, 33, round(217 * ((y - 680) / 400) ** 1.4)))
    d.rectangle((96, 850, 102, 992), fill=accent)
    d.text(
        (130, 852),
        f"RJNW   /   ISHIKAWA, JAPAN     •     {i + 1:02d}",
        font=font(21),
        anchor="lt",
        fill=accent,
    )
    d.text((127, 896), ja, font=font(54, True), anchor="lt", fill="white")
    d.text((130, 971), en, font=font(25), anchor="lt", fill="white")
    f = font(26)
    x = 1848 - round(d.textlength(title, font=f)) - 76
    d.rounded_rectangle((x, 54, 1848, 112), 29, fill=color)
    d.ellipse((x + 22, 77, x + 34, 89), fill=accent)
    d.text((x + 48, 82), title, anchor="lm", font=f, fill="white")
    file = cache / f"{i:02}-{source}.png"
    im.save(file)
    return file


cv2.setNumThreads(6)
args = []
filters = []
start = time.time()
offset = 0
for i, row in enumerate(shots):
    file, src, ja, en, net, k0, k1 = row
    path = (r if src == "pbr" else sim) / file
    if not path.is_file():
        raise SystemExit("Missing " + src + " capture: " + file)

    print("[SHOT]", file, flush=True)
    n = net + (fade if i < len(shots) - 1 else 0)
    ov = overlay(i, src, ja, en)
    key = hashlib.sha256(
        str([row, n, hashlib.sha256(path.read_bytes()).hexdigest()]).encode()
        + ov.read_bytes()
        + Path(__file__).read_bytes()
    ).hexdigest()[:14]
    clip = cache / f"{i:02}-{key}.mov"
    if not clip.exists():
        img = cv2.imread(str(path))
        if img is None:
            raise ValueError(file)
        out = clip.with_suffix(".part.mov")
        proc = sp.Popen(
            [
                *ff,
                "-f",
                "rawvideo",
                "-pix_fmt",
                "bgr24",
                "-s",
                "1920x1080",
                "-r",
                "60",
                "-i",
                "pipe:0",
                "-i",
                str(ov),
                "-filter_complex",
                f"[1:v]loop=loop=-1:size=1:start=0,setpts=N/(60*TB),fps=60,format=rgba,fade=in:0:{fade}:alpha=1,fade=out:{n - fade}:{fade}:alpha=1[o];[0:v][o]overlay=shortest=1:format=auto,format=yuv420p",
                "-frames:v",
                str(n),
                "-c:v",
                "h264_videotoolbox",
                "-b:v",
                "42M",
                str(out),
            ],
            stdin=sp.PIPE,
        )
        for j in range(n):
            h, w = img.shape[:2]
            u = j / (n - 1)
            u = u * u * (3 - 2 * u)
            z, x, y = np.array(k0) * (1 - u) + np.array(k1) * u
            assert z >= 1 and 0 <= x <= 1 and 0 <= y <= 1
            scale = max(1920 / w, 1080 / h) * z
            mat = np.array(
                [[scale, 0, (1920 - w * scale) * x], [0, scale, (1080 - h * scale) * y]]
            )
            frame = cv2.warpAffine(
                img, mat, (1920, 1080), borderMode=cv2.BORDER_REPLICATE
            )
            proc.stdin.write(memoryview(frame))
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(file)

        out.replace(clip)
    args += ["-i", str(clip)]
    filters.append(f"[{i}:v]settb=1/60,setpts=N,format=yuv420p[v{i}]")
    if i:
        filters.append(
            f"[x{i - 1}][v{i}]xfade=transition=fade:duration={fade / 60}:offset={offset / 60}[x{i}]"
        )
    else:
        filters.append("[v0]null[x0]")
    offset += net
filters.append(f"[x{i}]fade=in:0:48,fade=out:3972:108,format=yuv420p[v]")
dest = str(output / "RJNW-PV.mp4")
sp.run(
    ff
    + args
    + [
        "-i",
        str(output / "RJNW-Theme.wav"),
        "-filter_complex_threads",
        "6",
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[v]",
        "-map",
        f"{len(shots)}:a",
        "-c:v",
        "h264_videotoolbox",
        "-b:v",
        "20M",
        "-pix_fmt",
        "yuv420p",
        "-r",
        "60",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-t",
        "68",
        "-movflags",
        "+faststart",
        "-map_metadata",
        "-1",
        dest + ".part.mp4",
    ],
    check=True,
)
probe = json.loads(
    sp.check_output(
        ["ffprobe", "-v", "error", "-of", "json", "-show_streams", dest + ".part.mp4"]
    )
)["streams"]
if (
    len(probe) != 2
    or any(abs(float(s["duration"]) - 68) > 0.03 for s in probe)
    or int(probe[0]["nb_frames"]) != 4080
):
    raise RuntimeError("Incomplete export")
Path(dest + ".part.mp4").replace(dest)
print(dest, round(time.time() - start, 1), "s")
