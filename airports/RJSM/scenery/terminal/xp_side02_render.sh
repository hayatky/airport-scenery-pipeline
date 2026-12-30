#!/bin/bash
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[[ $# == 3 && $1 == /* && $2 == /* && $3 == /* ]]
mkdir "$3"
for name in before after; do
    src=$1
    if [ "$name" = after ]; then src=$2; fi
    "$B" -b --factory-startup "$src/RJSM_Terminal.blend" --python-exit-code 1 -P "$S/xp_side02_views.py" -- "$3/view-$name" a-day b-day c-day d-day d-night low-day along-day reverse-day road-day west-day low-night d3-day
done
uv run --no-project --with pillow python "$S/xp_side02_sheet.py" "$3/view"
