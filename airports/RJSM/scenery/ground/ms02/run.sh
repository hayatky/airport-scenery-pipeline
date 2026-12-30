set -eu
g=airports/RJSM/scenery/ground/ms02
b=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
uv run "$g/prepare.py" "$1" "$2" "$3"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$2" > "$2/build.log" 2>&1
for part in p1 p2 access; do
 "$b" -b --factory-startup --python-exit-code 1 -P "$2/$part/msfs/export_projected.py" -- --probe > "$2/$part/probe.log" 2>&1
done
uv run "$g/check.py" "$1" "$2"
