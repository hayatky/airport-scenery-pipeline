#!/bin/bash
# Input: test|measured, local JSON, u-entry-b directory, unused absolute output.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$S/../.." && pwd)
[[ ( $# == 4 || $# == 5 ) && $4 == /* && ! -e $4 ]]
isolation=$(mktemp -d "$R/work/terminal/bpy-config.XXXXXX")
export BLENDER_USER_CONFIG="$isolation/config" BLENDER_USER_SCRIPTS="$isolation/scripts" BLENDER_USER_EXTENSIONS="$isolation/extensions"
bpy45() {
  uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$@"
}
bpy45 "$S/msfs_portal45.py" "$@"
if [[ $1 == test ]]; then
  test ! -e "$4"
else
  bpy45 - "$4" "$R" <<'PY'
import sys,runpy
from pathlib import Path
import bpy

out,airport=map(Path,sys.argv[1:])
bpy.ops.wm.open_mainfile(filepath=str(out/'RJSM_Terminal.blend'),load_ui=False,use_scripts=False)
assert bpy.context.scene.render.engine=='CYCLES'
for i in range(4):
    c=bpy.data.collections[f'{(i+1)*10}_LOD{i}']
    names={o.name.removeprefix('RJSM_Terminal_').split('_LOD')[0] for o in c.objects}
    assert not any(n.startswith(('Gauge','Link','Corridor')) or n in {'SurveyClosure','Trestle','Brace','Headstock','Passage','Plinth'} for n in names)
    if i<3:
        assert {'MeasuredHead','MeasuredEast','MeasuredWest'} <= names
sys.argv=['blender','--','--all-lods','--strict-warnings','--profile-family','showcase_terminal','--output',str(out/'inspect.json')]
assert runpy.run_path(str(airport.parents[1]/'tools/inspect_asset.py'))['main']()==0
runpy.run_path(str(airport/'export_probe.py'))
PY
fi
