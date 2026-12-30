#!/bin/bash
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
src=$1
out=$2
[[ $out == /* && $src == /* ]]
mkdir "$out"
export BLENDER_USER_CONFIG="$out/config" BLENDER_USER_SCRIPTS="$out/scripts" BLENDER_USER_EXTENSIONS="$out/extensions"
bpy45() {
  uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$@"
}
bpy45 "$S/msfs_gauge45.py" "$src" "$out/gauge45"
bpy45 "$S/msfs_gauge_check.py" "$out/gauge45"
"$B" -b --factory-startup "$src/RJSM_Terminal.blend" --python-exit-code 1 -P "$S/structure.py" -- "$out/original.json"
cmp "$out/original.json" "$out/gauge45/structure.json"
cmp "$src/inspect.json" "$out/gauge45/inspect.json"
uv run --with numpy --with pillow python "$S/compare_terminal_gltf.py" "$src" "$out/gauge45"
