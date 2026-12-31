# RJSM 追加外観の比較試験

民間区画は保全。シム停止中にローカル新規先へコピー。直下でREADYとSHA256SUMSの全行を確認。試験指示のあるシムだけを実行。既定と重複したら採用せず追加分を外す。設定・順序・既存一覧の退避と復元を記録。

~~~powershell
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash -LiteralPath $p -ErrorAction Stop).Hash -ne $h) {throw $p} }
~~~

XPはxp.zipを空展開しxp-files.jsonと全件照合。追加1パックだけを既存民間5件の下、Global Airportsより上位に置く。起動前のini・起動後ログとDSFを照合。MSFSは公式拡張対応のBlender 4.5.17で以下を実行。元ファイルの保存禁止。

~~~powershell
Set-Location ms
$plan=Get-Content plan.json -Raw | ConvertFrom-Json
foreach ($asset in $plan.models.PSObject.Properties.Name) {
  $d=(Resolve-Path $asset).Path
  & $blender -b --factory-startup --python-exit-code 1 "$d/$asset.blend" -P targets/msfs2024/export_gltf.py '--' "$d/manifest.json"
  if ($LASTEXITCODE) {throw 'official'}
}
& $uv run --no-project python -B stage.py .
if ($LASTEXITCODE) {throw 'stage'}
& $uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 project
if ($LASTEXITCODE) {throw 'SDK'}
~~~

SDK2回一致、警告・エラー0、counts.jsonとverification.jsonを保存。Packages内のplan指定分のみ追加。民間部だけの基準と同じ画角の昼・薄暮で屋根、壁、接地、重なり、誘導標示、照明、遠近の切替を確認。機体座標をカメラ座標扱いしない。追加分のみ撤去して民間区画と設定の一致を確認。
