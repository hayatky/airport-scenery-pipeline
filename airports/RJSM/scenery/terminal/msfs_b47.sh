#!/bin/bash
# Keep the B46 input, B47 output and optional diagnostic views separate.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
[[ $# == 2 && $1 == /* && $2 == /* && -f "$1/probe/RJSM_Terminal_LOD3.gltf" ]]
mkdir "$2"
export BLENDER_USER_CONFIG="$2/config" BLENDER_USER_SCRIPTS="$2/scripts" BLENDER_USER_EXTENSIONS="$2/extensions"
py45() { uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$@"; }
qa() { uv run --no-project --with numpy --with pillow --with shapely python "$@"; }
dst="$2/B47"
py45 "$S/msfs_b47.py" "$1" "$dst"
py45 "$S/lounge_reload.py" "$dst"
qa "$S/msfs_b47_check.py" "$1" "$dst" > "$2/check.log"
qa "$S/msfs_b47_sight.py" "$dst" > "$2/sight.log"
(cd "$dst" && shasum -a 256 RJSM_Terminal.blend textures/*.png probe/*.bin probe/*.gltf > SHA256SUMS)
