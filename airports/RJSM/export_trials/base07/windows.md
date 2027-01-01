# MSFS 2024 PC　基地用の独立プロジェクト

新規の短いローカル作業先へ ms 全体をコピーし、その直下で実行する。変数 $donor に既存の SDK プロジェクトのパスを設定する。ドナーは Base v0.6.0 と同一の手元の準備済みプロジェクト。公式拡張のある Blender 4.5.17 を $blender45 に指定。変換データは模型ごとの .blend、textures、packed/msfs2024、manifest.json と全LOD検査記録。plan.json の active だけを配置。旧 modelLib 34件、設定は変更不可。旧配置XMLは先頭4要素を維持し、自作建物と建物限定の小さな除外だけを追加する。

~~~powershell
$ErrorActionPreference='Stop'
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash -LiteralPath $p).Hash -ne $h) {throw $p} }
foreach ($asset in (Get-Content plan.json -Raw | ConvertFrom-Json).models.PSObject.Properties.Name) {
  $d=(Resolve-Path $asset).Path
  & $blender45 -b --factory-startup --python-exit-code 1 "$d/$asset.blend" -P targets/msfs2024/export_gltf.py '--' "$d/manifest.json"
  if ($LASTEXITCODE) {throw $asset}
}
uv run --no-project --with pillow python -B windows.py stage "$donor"
if ($LASTEXITCODE) {throw 'stage'}
uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 project
if ($LASTEXITCODE) {throw 'SDK'}
uv run --no-project --with pillow python -B windows.py sdk
if ($LASTEXITCODE) {throw 'SDK verification'}
~~~

試験では rjsm-b05-pair は旧フォルダーを外して1件だけ使用する。民航 v0.6.1 は維持。既定の建物と隣棟・木の欠落、重複、低空の接地、距離と昼夜による表示差を変更前と比較する。SDKログ・設定等を退避復元し、counts.json、sources.json、project/verification.json、試験用実行ZIPと配置時のハッシュを返す。
