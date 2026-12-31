# 三沢の基地地区を再構築する

リポジトリ直下で実行する。過去の作業フォルダー、NAS、試験ZIP、既定シーナリーのタイル、他空港の作業ファイルは不要。出力先には未使用のディレクトリを指定する。民間地区やシムへのコピーは行わない。

## 残した設定と外部入力

- 従来の単棟指定5件、各モデルで変換後に使っていたmanifest、4段階の形状・画像の照合値を `models.json` に集約した。XPはArc D、Gable D、East C。MSはArc B（ready03）、West B。Arcの形状はシム間で異なる。基準のblendのSHAは識別用で、再保存により変わる。再生成時は全LODの厳格QA、標準glTFの各binと入力5画像、シム別出力を照合する。
- XPの `overlay.txt` は3棟だけを配置する自作テキスト。下位景観との干渉検査で決めた小さなfac除外3件を保持し、既定の配置行や素材は含めない。`base-files.json` は13件の照合値。モデルの配置台帳だけからはこれらの除外と並び順を復元できない。
- MSの `placement.xml` は単独試験Bの建物限定Polygonと配置をArc、Westの順にまとめたもの。GUIDと向きを公式変換後の自作2棟と照合する。民間地区、他棟、地表、目印、空港定義は含めない。
- 共通ツールはリポジトリの `tools`、`targets`、RJSMの変換処理を使う。外部にuv、Blender 5.3.1、XPではDSFTool 2.4.0-b1、MSではWindowsのBlender 4.5.17と公式Asobo拡張、MSFS 2024 SDKが必要。モデルを作り直す場合の依存は各制作担当の手順を参照。文書は `scenery/base05_context/packaging` から生成する。
- 配布前の民間併用・撤去の模擬検査には別途、確定した民間用ZIPを指定する。既定景観が変わった場合は全下位・周囲の再確認が必要。再構築だけで過去の実機判定は引き継がない。

## モデルから生成する

`MAIN` は前列担当の `scenery/base05_main/candidates/rebuild.py` の出力先、`WEST` は遠景担当の `scenery/base05_context/west/run.sh` の出力先。各引数は対象blendとtexturesを直接含むディレクトリに置き換えられる。制作担当の初期無効の配置指定を変更しない。

~~~sh
R=airports/RJSM
M=airports.RJSM.export_trials.base05
P=$R/scenery/base05_context/packaging
S=$R/export_trials/base05/rebuild
uv run python -m "$M.reconstruct" xp "$XP" --blender "$BLENDER" --dsftool "$DSFTOOL" \
  --arc-d "$MAIN/XP-Arc-D/RJSM_B05MainArc" --gable-d "$MAIN/XP-Gable-D/RJSM_B05MainGable" \
  --east-c "$MAIN/XP-East-C/RJSM_B05MainEast"
uv run python -m "$M.trial_zip" xp "$XP/base.zip" "$S/base-files.json" "$P" "$CIVIL_XP_ZIP" "$XP_DOC_OUT"
uv run python -m "$M.reconstruct" ms "$MS" --blender "$BLENDER" \
  --arc-b "$MAIN/MS-Arc-B/RJSM_B05MainArc" --west-b "$WEST/RJSM_B05ContextWest"
~~~

XPで実行13件に加えてZIP自体のSHAも照合する。圧縮環境による差が出た場合は中身を再照合し、同一ファイルとして扱わない。MSでは2棟の入力ができる。変換先に渡すのは各モデルのblend、textures、manifest.json、packedのみ。Windows側の同じリポジトリで次を実行する。MSは未使用の変換先を指す絶対パス、blender45は公式拡張が使える実行ファイル。

~~~powershell
foreach ($asset in 'RJSM_B05MainArc','RJSM_B05ContextWest') {
  $d = Join-Path $MS $asset
  & $blender45 -b --factory-startup --python-exit-code 1 "$d/$asset.blend" -P targets/msfs2024/export_gltf.py '--' "$d/manifest.json"
  if ($LASTEXITCODE) {throw 'official'}
}
uv run python -m airports.RJSM.export_trials.base05.reconstruct ms-stage $MS
if ($LASTEXITCODE) {throw 'stage'}
uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 "$MS/project"
if ($LASTEXITCODE) {throw 'SDK'}
~~~

`ms-stage` 成功後のみSDKに進む。途中停止したprojectは使わない。SDK2回一致、警告・エラー0、KTX2 8件を確認。実機評価後、`project/Packages/rjsm-b05-pair` だけをフォルダーごとZIP直下に入れ、同じビルドのverification.jsonと照合する。下記は上記のシェル変数を使用する。

~~~sh
uv run python -m "$M.trial_zip" msfs "$MS_RUNTIME_ZIP" "$MS_VERIFY" "$P" "$CIVIL_MS_ZIP" "$MS_DOC_OUT"
~~~

文書付きの実行用ZIPに入るのはシム用ファイルと6文書だけ。再構築用の設定、作業先全体、検査資料を追加しない。
