#!/bin/bash
set -euo pipefail
C=$(cd "$(dirname "$0")" && pwd)
W=${1:?restored source directory}
S=${2:?unused directory}
mkdir "$S"
unzip -q "$C/delta.zip" -d "$S"
while read -r hash key; do
    if [[ ! -e "$S/$key" ]]; then
        case "$key" in
            textures/*.png) src="$W/guard" ;;
            probe/*) src="$W/west03" ;;
            *) exit 1 ;;
        esac
        mkdir -p "$S/$(dirname "$key")"
        cp "$src/$key" "$S/$key"
    fi
done < "$C/input.sha256"
(cd "$S" && shasum -a 256 -c "$C/input.sha256")
cp "$C/input.sha256" "$S/SHA256SUMS"
