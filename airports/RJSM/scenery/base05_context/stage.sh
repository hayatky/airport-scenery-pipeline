# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
src="$1/RJSM_B05Context${3:-Row}"
name=$(basename "$src")
target="$2/$name"
mkdir -p "$2"
mkdir "$target"
cp -R "$src/$name.blend" "$src/manifest.json" "$src/textures" "$src/SHA256SUMS" "$target/"
(cd "$target"; shasum -a 256 -c SHA256SUMS)
