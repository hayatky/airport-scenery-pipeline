set -eu
s=$(cd "$(dirname "$0")" && pwd)
d="$1"/RJSM_B05Context${2:-Row}
ms(){ uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$@"; }
uv run "$s/atlas.py" "$1" "${2:-Row}"
ms "$s/build.py" "$d"
ms "$s/qa.py" "$d"
(cd "$d"; shasum -a 256 RJSM*.blend manifest.json textures/*.png >SHA256SUMS)
