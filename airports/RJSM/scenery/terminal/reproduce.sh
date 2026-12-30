#!/bin/bash
# Run from a clean destination. No inputs from earlier candidates.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$S/../.." && pwd)
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
out=${1:?Provide an unused absolute output path}
[[ $out == /* && $# -le 2 ]]
mkdir "$out"
D="$out/common"
py() {
  uv run --no-project --python 3.14 --with numpy==2.6.0 --with pillow==13.0.0 --with shapely==2.2.0 --with fonttools==4.69.1 python "$@"
}
blend() {
  "$B" -b --factory-startup "$1/RJSM_Terminal.blend" --python-exit-code 1 -P "$2" -- "${@:3}"
}
inspect() {
  blend "$1" "$R/../../tools/inspect_asset.py" --all-lods --profile-family showcase_terminal --strict-warnings --output "$1/inspect.json"
  blend "$1" "$R/export_probe.py"
}
py "$S/surfaces.py" "$D" "${FONT_W5:-/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc}"
py "$S/glyphs.py" "$D" "${FONT_W7:-/System/Library/Fonts/ヒラギノ角ゴシック W7.ttc}"
"$B" -b --factory-startup --python-exit-code 1 -P "$S/build.py" -- "$D"
inspect "$D"
blend "$D" "$S/diagnostics.py" faces
blend "$D" "$S/structure.py" "$D/structure.json"
py "$S/walk_check.py" "$D" > "$D/walk.json"
(cd "$D" && shasum -a 256 -c "$S/u.sha256")
E="$out/edit-common"
mkdir "$E"
cp -R "$D/textures" "$D/RJSM_Terminal.blend" "$E/"
blend "$E" "$S/edit_check.py" write
blend "$E" "$S/edit_check.py" verify
inspect "$E"
py "$S/report.py" "$D" > "$out/edit.json"
if [[ $# == 2 ]]; then
  X="$out/xp"
  "$B" -b --factory-startup --python-exit-code 1 -P "$S/xp_opening.py" -- "$2" "$D" "$X"
  inspect "$X"
  py "$S/walk_check.py" "$X" > "$X/walk.json"
  cmp "$D/walk.json" "$X/walk.json"
  py "$S/xp_check.py" "$2" "$D" "$X" > "$out/xp-audit.txt"
fi
