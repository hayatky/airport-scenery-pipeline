# 主塔B候補。公式変換のみ。実機導入不可

Aの除外、目印、他の建物は含まない。別先でREADYとSHA256SUMS、全行を照合し、Blender 4.5.17公式拡張で変換。保存し直さない。SDKビルドとCommunity導入は行わない。
~~~powershell
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash -LiteralPath $p -ErrorAction Stop).Hash -ne $h) {throw $p} }
~~~
~~~powershell
Set-Location ms
$plan=Get-Content plan.json -Raw | ConvertFrom-Json
foreach ($asset in $plan.models.PSObject.Properties.Name) {
  $d=(Resolve-Path $asset).Path
  & $blender -b --factory-startup --python-exit-code 1 "$d/$asset.blend" -P targets/msfs2024/export_gltf.py '--' "$d/manifest.json"
  if ($LASTEXITCODE) {throw 'official'}
}
uv run --no-project python -B stage.py .
if ($LASTEXITCODE) {throw 'stage'}
~~~
変換確認用のprojectは配置1件、除外0件。counts.json、公式出力4LODの三角形652/336/192/124と画像4件を確認。Aで対象だけ消え周囲・機能が維持された場合のみ後続の判断。Aと同時導入しない。
