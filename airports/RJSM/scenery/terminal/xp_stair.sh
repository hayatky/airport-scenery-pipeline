#!/bin/bash
# Optional west stair pass for an already checked XP entrance build.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$S/../.." && pwd)
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[[ $# == 2 && $1 == /* && $2 == /* && -d $1/probe && ! -e $2 ]]
"$B" -b --factory-startup --python-exit-code 1 -P "$S/west_stair.py" -- xp-entry "$1" "$2"
model="$2/RJSM_Terminal.blend"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P "$R/../../tools/inspect_asset.py" -- --all-lods --profile-family showcase_terminal --strict-warnings --output "$2/inspect.json"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P "$R/export_probe.py"
diff -qr "$1/textures" "$2/textures"
uv run --no-project --with numpy --with shapely python "$S/west_stair_check.py" "$1" "$2" > "$2/stair.json"
