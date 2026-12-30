# lit03 flat　再開用差分

差分はcandidate.zip内のT_RJSM_Terminal_Trim_LIT.pngのみ。これは制作入力のEmissiveと同じバイト列。基準のintegrated-xp-west03-guardは別途必要。リポジトリ直下から実行する。BASEは基準のREADY資料、WORKは同資料のresume/README.mdに従って復元したguardとwest03の親、Lはlit03のREADY資料、OUTは未使用先。Blender 5.3.1とDSFTool 2.4.0-b1を使用する。

~~~sh
set -e
R="$PWD/airports/RJSM"
mkdir "$OUT"
bash "$BASE/resume/restore.sh" "$WORK" "$OUT/flat"
unzip -p "$L/candidate.zip" 'Custom Scenery/RJSM_Misawa/objects/T_RJSM_Terminal_Trim_LIT.png' > "$OUT/flat/textures/T_RJSM_Terminal_Trim_Emissive.png"
cp "$L/resume/input.sha256" "$OUT/flat/SHA256SUMS"
(cd "$OUT/flat" && shasum -a 256 -c SHA256SUMS)
uv run python -m airports.RJSM.export_terminal "$OUT/terminal" --sim xp --input "$OUT/flat" --manifest "$R/scenery/terminal/manifest.json" --blender "$BLENDER" --dsftool "$DSFTOOL" --with-exclusions --facades "$R/local-only/resume-01/survey01/xp-fac.csv" --closed-join
uv run --with numpy --with shapely python -m airports.RJSM.export_trials.xp.lit03 "$BASE" "$OUT/flat" "$OUT/terminal/on.zip" "$OUT/ready"
cmp "$L/SHA256SUMS" "$OUT/ready/SHA256SUMS"
~~~
