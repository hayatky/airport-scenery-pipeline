#!/bin/bash
# MSFS comparison only. Generate the control and every stage in a new directory.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
[[ $# == 2 && $1 == /* && -f $1 && $2 == /* ]]
out=$2
mkdir "$out"
export BLENDER_USER_CONFIG="$out/config" BLENDER_USER_SCRIPTS="$out/scripts" BLENDER_USER_EXTENSIONS="$out/extensions"
py45() { uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$@"; }
qa() { uv run --no-project --with numpy --with pillow --with shapely python "$@"; }
bash "$S/msfs_lod45.sh" ms-fitted "$out/control"
control="$out/control/ms-fitted"
py45 "$S/msfs_b46.py" "$1" "$control" "$out/base"
py45 "$S/lounge_reload.py" "$out/entry"
py45 "$S/west_stair.py" msfs-b46 "$out/entry" "$out/stair"
py45 "$S/lounge_reload.py" "$out/stair"
qa "$S/west_stair_check.py" "$out/entry" "$out/stair" > "$out/stair.json"
py45 "$S/lounge_lights.py" msfs "$out/stair" "$out/B46"
py45 "$S/lounge_reload.py" "$out/B46"
qa "$S/lounge_lights_check.py" "$out/stair" "$out/B46" > "$out/lounge.json"
qa "$S/msfs_b46_check.py" "$1" "$control" "$out/B46" > "$out/check.log"
(cd "$out/B46" && shasum -a 256 RJSM_Terminal.blend textures/*.png probe/*.bin probe/*.gltf > SHA256SUMS)
