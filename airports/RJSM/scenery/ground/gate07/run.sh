set -eu
g=airports/RJSM/scenery/ground/gate07
b=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
uv run "$g/prepare.py" "$1" "$2" "$3"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$1" "$3" > "$3/build.log" 2>&1
"$b" -b --factory-startup --python-exit-code 1 -P "$3/msfs/export_projected.py" -- --probe > "$3/probe.log" 2>&1
uv run "$g/check.py" "$1" "$2" "$3"
