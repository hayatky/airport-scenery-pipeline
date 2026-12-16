# /// script
# dependencies = ["numpy","scipy"]
# ///
import json
import os
import subprocess as sp
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

output = Path(__file__).resolve().parents[1] / "work/pv"
output.mkdir(parents=True, exist_ok=True)
os.chdir(output)
S = 48000
B = 60 / 108
N = 68 * S
rng = np.random.default_rng(723)
mix = np.zeros((N, 2))
room = mix.copy()


def put(at, x, p=0, dry=False):
    i = round(at * B * S)
    n = min(len(x), N - i)
    if n > 0:
        (mix if dry else room)[i : i + n] += x[:n, None] * np.sqrt([1 - p, 1 + p])


def note(a, m, d, v, k="keys", p=0):
    f = 440 * 2 ** ((m - 69) / 12)
    t = (
        np.arange(
            round((d * B + dict(keys=0.57, bass=0.07, pad=1.1, bell=1.25)[k]) * S)
        )
        / S
    )
    w = 2 * np.pi * f * t
    sin = np.sin

    def env(attack, decay, release):
        return (
            (1 - np.exp(-t / attack))
            * np.exp(-t / decay)
            * np.exp(-np.maximum(t - d * B, 0) / release)
            * np.minimum(1, (t[-1] - t) / 0.03)
        )

    if k == "keys":
        x = (
            sin(w + 0.31 * sin(2 * w) * np.exp(-6 * t))
            + 0.17 * sin(2 * w)
            + 0.075 * sin(4.01 * w) * np.exp(-4 * t)
            + 0.23 * sin(w * 1.002 + 0.4 * sin(4 * t))
        ) * env(0.008, 1.28, 0.11)
    elif k == "bass":
        x = (
            sin(w)
            + 0.33 * sin(2 * w) * np.exp(-1.2 * t)
            + 0.11 * sin(3 * w) * np.exp(-4 * t)
        ) * env(0.014, 1.55, 0.016)
    elif k == "bell":
        x = (sin(w) + 0.22 * sin(3.99 * w) * np.exp(-9 * t) + 0.09 * sin(2 * w)) * env(
            0.005, 0.49, 0.23
        )
    else:
        for side in [-1, 1]:
            phase = (
                w * (1 + 0.003 * side) + rng.uniform(0, 6) + 0.16 * sin(3 * t + side)
            )
            x = sum(sin(h * phase) / h**1.45 for h in range(1, 7))
            x = signal.sosfilt(signal.butter(2, 1300, fs=S, output="sos"), x)
            put(a, x * v * env(0.45, 6, 0.38), side * 0.77)
        return
    put(a, v * x, p, k == "bass")


def beat(a, k, v):
    t = np.arange(S // 2) / S
    noise = rng.normal(size=len(t))
    if k == 0:
        x = np.sin(2 * np.pi * (52 * t + 1.65 * (1 - np.exp(-41 * t)))) * np.exp(
            -11 * t
        )
    elif k == 1:
        x = (
            0.45 * np.sin(1190 * t)
            + signal.sosfilt(
                signal.butter(2, [650, 5300], fs=S, btype="bandpass", output="sos"),
                noise,
            )
        ) * np.exp(-16 * t)
    else:
        x = signal.sosfilt(
            signal.butter(2, [4700, 10500], fs=S, btype="bandpass", output="sos"), noise
        ) * np.exp(-30 * t)
    put(
        a,
        v * x * np.minimum(t / 0.004, 1) * np.minimum((t[-1] - t) / 0.02, 1),
        0.26 if k == 2 else 0,
        True,
    )


H = [
    (41, 48, 57, 60, 64, 67),
    (43, 50, 55, 59, 64, 67),
    (40, 47, 55, 59, 62, 67),
    (33, 48, 55, 59, 60, 64),
    (38, 48, 53, 57, 60, 64),
    (31, 47, 53, 57, 62, 64),
    (36, 48, 55, 59, 62, 64),
    (36, 46, 53, 55, 60, 62),
]
for bar, j in enumerate(list(range(8)) * 3 + [0, 1, 2, 3, 4, 5, 6]):
    a = 4 * bar
    b, *c = H[j]
    for i, m in enumerate(c):
        note(
            a + i * 0.017,
            m,
            3.65 if bar < 4 or bar >= 27 else 2.26,
            0.118 if i else 0.084,
            p=(i - 2) * 0.19,
        )
        if i in (1, 2, 4):
            note(a, m, 3.68, 0.046, "pad")
        if 4 <= bar < 27 and i > 1:
            note(a + 2.54 + i * 0.014, m, 0.87, 0.064, p=0.25 - i * 0.13)
    note(a, b, 3.7 if bar < 4 or bar >= 27 else 1.65, 0.26, "bass")
    if 4 <= bar < 27:
        note(a + 2, b + 12, 0.42, 0.14, "bass")
        note(a + 2.53, b, 1.24, 0.21, "bass")
        g = min(1, (bar - 3) / 2, (27 - bar) / 3)
        for i in range(8):
            beat(a + i * 0.5 + 0.03 * (i % 2), 2, g * (0.047 + 0.037 * (i % 2)))
        for i in [0, 2.5]:
            beat(a + i, 0, 0.34 * g)
        for i in [1.02, 3.02]:
            beat(a + i, 1, 0.16 * g)
for a in [8, 32, 64, 96]:
    for i, m in [
        (0, 69),
        (1.5, 72),
        (2, 76),
        (3.5, 74),
        (5, 67),
        (6, 69),
        (7.5, 72),
        (9, 71),
        (10, 67),
        (11.5, 64),
        (13, 69),
        (14, 72),
    ]:
        note(
            a + i,
            m,
            1,
            0.103 if a == 64 else 0.074,
            "bell" if a == 64 else "keys",
            0.16,
        )
for i, m in [
    (0, 77),
    (1, 76),
    (1.5, 72),
    (3, 69),
    (4.5, 74),
    (6, 76),
    (8, 79),
    (9.5, 76),
    (10, 74),
    (12, 72),
    (14, 67),
]:
    note(80 + i, m, 1, 0.097, "bell", -0.18)
for i in range(2):
    t = np.arange(2 * S) / S
    ir = rng.normal(size=len(t)) * np.exp(-3.8 * t) * (t > 0.027)
    ir = signal.sosfilt(signal.butter(2, 4200, fs=S, output="sos"), ir)
    mix[:, i] += (
        room[:, i]
        + 0.27 * signal.fftconvolve(room[:, 1 - i], ir / np.linalg.norm(ir))[:N]
    )
mix = np.tanh(mix * 1.12)
for x, length in [(mix, 1.5), (mix[::-1], 2.5)]:
    n = int(S * length)
    x[:n] *= np.sin(np.linspace(0, np.pi / 2, n))[:, None] ** 2
wavfile.write("mix.wav", S, mix.astype("f"))
cmd = ["ffmpeg", "-hide_banner", "-y", "-i", "mix.wav", "-af"]
f = "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json"
r = sp.run(
    [*cmd, f, "-f", "null", "-"], capture_output=True, text=True, check=True
).stderr
j = json.loads(r[r.rindex("{") : r.rindex("}") + 1])
sp.run(
    [
        *cmd,
        f
        + ":linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset=0".format(
            **j
        )
        + ",volume=-0.12dB",
        "-ar",
        "48000",
        "-c:a",
        "pcm_s16le",
        "normalized.wav",
    ],
    check=True,
)
Path("normalized.wav").replace("RJNW-Theme.wav")
Path("mix.wav").unlink()
