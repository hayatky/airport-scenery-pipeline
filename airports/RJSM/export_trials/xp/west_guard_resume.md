# 西側歩道とマットの再生成・試験記録

非公開の再開用差分。シムへの導入対象外。resume-round2 の guard と resume-west03 の west03 が復元済みのフォルダを WORK とする。guardの画像10件、west03の検査用glTF 4件とLOD2・3のbin 2件を再利用し、delta.zipのblendとLOD0・1のbinだけを補う。既存の単独候補や他担当のモデルを変更しない。

リポジトリ直下で実行。Cはこの資料のあるフォルダ、Aはairports/RJSM/local-only/resume-01。WESTとGUARDは各単独候補 integrated-xp-west03 と integrated-xp-guard のREADY資料一式。BLENDERは5.3.1、DSFTOOLは2.4.0-b1。OUTには未使用の絶対パスを指定する。

~~~sh
set -e
R="$PWD/airports/RJSM"
A="$R/local-only/resume-01"
mkdir "$OUT"
bash "$C/restore.sh" "$WORK" "$OUT/guard-check"
uv run python -m airports.RJSM.export_terminal "$OUT/terminal" --sim xp --input "$OUT/guard-check" --manifest "$R/scenery/terminal/manifest.json" --blender "$BLENDER" --dsftool "$DSFTOOL" --with-exclusions --facades "$A/survey01/xp-fac.csv" --closed-join
uv run --with numpy --with shapely python -m airports.RJSM.export_trials.xp.west_guard "$WEST" "$GUARD" "$OUT/terminal/on.zip" "$OUT/guard-check" "$OUT/final"
(cd "$OUT/final" && shasum -a 256 -c SHA256SUMS)
~~~

候補ZIP SHA-256 は 91947b172ff0cb04d30d6774d06f2af5d1956681690ea11a9c906502a9045c02。シム停止中の下位タイル全件照合はwindows.mdに従う。

2026-12-30 JST。windows-integrated-xp-west03 は西端の赤い舗装と白縁の連続、東端の下抜け解消を確認。windows-integrated-xp-guard は両入口の昼の青白い縁と夜間反射を近接で改善。遠景の縁は未判定。統合は実機未確認。4 LODの位置と法線はwest03、UVと画像はguardに一致。西側以外の形状とマット以外のUV、DSFと他4パックは両単独候補と同じ。
