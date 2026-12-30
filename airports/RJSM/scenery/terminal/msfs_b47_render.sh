#!/bin/bash
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
[[ $# == 3 && $1 == /* && $2 == /* && $3 == /* ]]
mkdir "$3"
export BLENDER_USER_CONFIG="$3/config" BLENDER_USER_SCRIPTS="$3/scripts" BLENDER_USER_EXTENSIONS="$3/extensions"
for mode in witness clean; do
    for side in before after; do
        src=$1
        [[ $side = after ]] && src=$2
        views=(reception-day reception-night near-day west-day east-day)
        if [[ $mode = witness ]]; then views+=(oblique-day west-night east-night); fi
        "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b --factory-startup "$src/RJSM_Terminal.blend" --python-exit-code 1 -P "$S/msfs_b47_views.py" -- "$3/$mode-$side" "${views[@]}"
    done
done
uv run --no-project --with numpy --with pillow python "$S/msfs_b47_sheet.py" "$3" > "$3/visibility.log"
