set -eu
s=$(cd "$(dirname "$0")" && pwd)
b=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
"$b" -b --factory-startup "$1/RJSM_B05Context${2:-Row}/RJSM_B05Context${2:-Row}.blend" -t 6 --python-exit-code 1 -P "$s/views.py" -- "$1/views"
uv run --no-project --with pillow python "$s/sheet.py" "$1/views"
