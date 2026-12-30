#!/bin/bash
# Optional two-row layout. Always save a separate model and inspect it on reload.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
[[ $# == 3 && $2 == /* && $3 == /* && -d $2/probe && ! -e $3 ]]
case "$1" in
  xp)
    B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
    run_scene() { "$B" -b --factory-startup --python-exit-code 1 -P "$1" -- "${@:2}"; }
    ;;
  msfs)
    config=$(mktemp -d "$(dirname "$3")/lights-config.XXXXXX")
    export BLENDER_USER_CONFIG="$config/config" BLENDER_USER_SCRIPTS="$config/scripts" BLENDER_USER_EXTENSIONS="$config/extensions"
    run_scene() { uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$@"; }
    ;;
  *) exit 2 ;;
esac
run_scene "$S/lounge_lights.py" "$@"
run_scene "$S/lounge_reload.py" "$3"
diff -qr "$2/textures" "$3/textures"
uv run --no-project --with numpy --with shapely python "$S/lounge_lights_check.py" "$2" "$3" > "$3/lounge.json"
