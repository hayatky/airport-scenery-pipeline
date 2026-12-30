import json
import shutil
import sys
from pathlib import Path

from PIL import Image

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import require_hash
from targets.xplane12.bundle import compile_overlay


def parse(f):
    lines = f.read_text().splitlines()
    vertices = [
        list(map(float, row.split()[1:])) for row in lines if row.startswith("VT ")
    ]
    ids = [int(k) for row in lines if row.startswith("IDX") for k in row.split()[1:]]
    spans = [
        list(map(int, row.split()[1:])) for row in lines if row.startswith("TRIS ")
    ]
    return lines, vertices, ids, spans


def tile(v):
    return int(v[-2] * 4) + 4 * int((1 - v[-1]) * 4)


def box(i):
    return (i % 4 * 512, i // 4 * 512, i % 4 * 512 + 512, i // 4 * 512 + 512)


def blend(x, g, a):
    def lin(c):
        return ((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 3294.6

    c = lin(x) * (1 - a) + lin(g) * a
    return round(255 * (1.055 * c ** (1 / 2.4) - 0.055 if c > 0.0031308 else 12.92 * c))


def convert(f):
    lines, v, ix, spans = parse(f)
    _, gv, gi, gs = parse(f.with_name(f.name.replace("Opaque", "Glass")))

    def front(q):
        return abs(q[5]) > 0.99 and q[2] * q[5] > 0

    def key(q):
        return (round(q[0], 4), round(q[1], 4), int(q[5]))

    i, n = gs[1]
    glass = {key(gv[k]): gv[k] for k in gi[i : i + n] if front(gv[k])}
    assert len(glass) == 76
    remap = {6: 7, 9: 15}
    assert not set(map(tile, v)) & set(remap.values())
    i, n = spans[2]
    new = []
    used = {}
    seen = set()
    for j in range(i, i + n):
        k = ix[j]
        q = v[k]
        t = tile(q)
        if t not in remap or not front(q) or key(q) not in glass:
            continue
        assert abs(abs(glass[key(q)][2] - q[2]) - 0.0475) < 0.0001
        seen.add(key(q))
        if k not in used:
            used[k] = len(v) + len(new)
            u, b = q[-2:]
            r = remap[t]
            new.append(
                "VT "
                + " ".join(
                    f"{a:.8f}"
                    for a in [
                        *q[:-2],
                        u + (r % 4 - t % 4) / 4,
                        b - (r // 4 - t // 4) / 4,
                    ]
                )
            )
        ix[j] = used[k]
    assert seen == glass.keys() and len(used) == len(glass)
    for j in range(i, i + n, 3):
        assert sum(k >= len(v) for k in ix[j : j + 3]) in (0, 3)
    start = next(k for k, line in enumerate(lines) if line.startswith("IDX"))
    idx = 0
    for k, line in enumerate(lines):
        if line.startswith("POINT_COUNTS"):
            lines[k] = f"POINT_COUNTS {len(v) + len(new)} 0 0 {len(ix)}"
        if line.startswith("IDX"):
            m = len(line.split()) - 1
            lines[k] = line.split()[0] + " " + " ".join(map(str, ix[idx : idx + m]))
            idx += m
    assert idx == len(ix)
    lines[start:start] = new
    f.write_text("\n".join(lines) + "\n")
    glasscolor = Image.open(
        f.parent / ("T_" + f.stem.replace("Opaque", "Glass") + ".png")
    ).getpixel((0, 0))
    for suffix in ("", "_LIT", "_NML"):
        path = f.parent / ("T_" + f.stem + suffix + ".png")
        im = Image.open(path)
        for t, r in remap.items():
            part = im.crop(box(t))
            if not suffix:
                channels = list(part.split())
                for j, g in enumerate(glasscolor[:3]):
                    channels[j] = channels[j].point(
                        [blend(x, g, glasscolor[3] / 255) for x in range(256)]
                    )
                part = Image.merge(im.mode, channels)
            im.paste(part, box(r))
        im.save(path, compress_level=2)
    print(f.name, len(seen) // 4, "complete opaque window faces")


def office(src, spec, tool, out):
    require_hash(
        spec, "1b5325a83c261379323a51608ea54ab04a8acb60e93015e5c40a5f20086a8261"
    )
    west = json.loads(spec.read_text())["boxes"][-1]
    pack = out / "Custom Scenery/RJSM_Office"
    out.mkdir()
    shutil.copytree(src / "Custom Scenery/RJSM_Misawa/objects", pack / "objects")
    convert(pack / "objects/RJSM_Office_Opaque.obj")
    lines = (src / "overlay.txt").read_text().splitlines()
    lines.insert(
        lines.index("OBJECT_DEF objects/RJSM_Office_Opaque.obj"),
        "PROPERTY sim/exclude_fac " + "/".join(map(str, west)),
    )
    compile_overlay(out, pack, tool, 40, 141, lines)
    archive(
        out,
        "candidate",
        {f.relative_to(out).as_posix(): f for f in pack.rglob("*") if f.is_file()},
    )
    require_hash(
        out / "candidate.zip",
        "035b87842505cbb98bb0bf7bf2b75e7f053781a57d728fcc83c176ce30c87b97",
    )


if __name__ == "__main__":
    office(*map(Path, sys.argv[1:]))
