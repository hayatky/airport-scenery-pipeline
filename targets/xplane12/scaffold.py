# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare the Custom Scenery tree for OBJ8 and WED."""

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.bundle_inputs import texture_sets

CHECKLIST = """# X-Plane 12 実機未検証

- [ ] XPlane2Blender でシーナリー用 OBJ8 を objects/ に出力する。BLEND_GLASS は使用しない。
- [ ] 通常アルファで不透明部、ガラスの順に描画する。ガラス越しの卓と背景を確認する。
- [ ] TEXTURE / TEXTURE_NORMAL / TEXTURE_LIT、NORMAL_METALNESS、GLOBAL_specular 1.0 を確認する。
- [ ] ATTR_LOD と TRIS を確認する。距離の初期値は 0–500、500–2000、2000–8000、8000–16000 m。
- [ ] WED で滑走路両端と塔中心を照合し、Objects / Facades の除外範囲と配置を調整する。
- [ ] X-Plane 12 向け Validate 後に Export Scenery Pack を実行する。
- [ ] 接地、重複、昼夜の反射・発光、法線の向き、LOD、フレーム時間、VRAM、ツールのバージョンを記録する。
"""


def scaffold(work, config):
    root = work / "xplane12"
    package = root / "Custom Scenery" / config["asset"]
    objects = package / "objects"
    objects.mkdir(parents=True, exist_ok=True)
    (package / "Earth nav data").mkdir(exist_ok=True)
    placement = dict(
        config["placement"],
        normal_metalness=True,
        blend_glass=False,
        verified_in_sim=False,
    )
    if "has_glass" in config:
        placement["has_glass"] = config["has_glass"]
    if "lod_materials" in config and "materials" not in config:
        roles = config["lod_materials"]
        if not isinstance(roles, list):
            roles = [roles.get(str(i), roles.get(f"LOD{i}")) for i in range(4)]
        if len(roles) != 4 or any(
            not isinstance(row, list) or not row for row in roles
        ):
            raise ValueError("Expected four LOD material lists")
        placement["glass_lods"] = [
            i
            for i, row in enumerate(roles)
            if any(role in ("Glass", f"M_{config['asset']}_Glass") for role in row)
        ]
    for stem, prefix, role in texture_sets(config):
        meta = json.loads((work / f"packed/{prefix}.json").read_text(encoding="utf-8"))
        for suffix in ("", "_NML", "_LIT"):
            shutil.copy(work / f"packed/xplane12/{prefix}{suffix}.png", objects)
        part = dict(obj=f"objects/{stem}.obj", f0=meta["f0"])
        if role:
            placement["asset"] = config["asset"]
            placement.setdefault("parts", {})[role] = dict(part, prefix=prefix)
        else:
            placement.update(part)
    placement.update(placement.pop("xplane12_placement", {}))
    if "xplane12_exclusion" in placement:
        placement["exclusion"] = placement.pop("xplane12_exclusion")
    (root / "placement.json").write_text(
        json.dumps(placement, indent=2) + "\n", encoding="utf-8"
    )
    (root / "CHECKLIST.md").write_text(CHECKLIST, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    scaffold(args.work, json.loads(args.manifest.read_text(encoding="utf-8")))
