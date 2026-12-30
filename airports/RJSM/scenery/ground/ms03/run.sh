set -eu
g=airports/RJSM/scenery/ground/ms03
b=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
uv run "$g/prepare.py" "$1" "$2"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$2" > "$2/build.log" 2>&1
"$b" -b --factory-startup --python-exit-code 1 -P "$2/p1/msfs/export_projected.py" -- --probe > "$2/p1/probe.log" 2>&1
uv run "$g/check.py" "$1" "$2"
