# ContextLight 単独。公式変換とSDK検査のみ

新規ローカル先で実施。追加写真の確認前はCommunityに入れない。XP用入力・除外・地表・他棟なし。Blender 4.5.17の公式拡張を使用。保存し直さない。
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
& $uv run --no-project python -B stage.py .
if ($LASTEXITCODE) {throw 'stage'}
& $uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 project
if ($LASTEXITCODE) {throw 'SDK'}
~~~

LOD順1272/664/312/116三角形、配置XMLは標高AGL 0 m・方位185°の1棟のみ。SDK2回一致、警告エラー0、KTX2 4枚、counts.json・verification.jsonを記録。

## 追加写真の条件

民間144件だけの既定状態で先に確認。windows-ms-base の scene.py と同じ views 形式。views.json はARPから東・北m、対地高m、真方位°、俯角°の順。晴天日181、03:00 UTC、2560×1440、ズーム一定。数値は目標値で実カメラの測定値ではない。視野に入らなければ円形広場と科学館の長い屋根を東の目印に調整し、変更値と写真を残す。

1. lightWide と lightMuseum で科学館の西隣の明色屋根を探す。28-dayも対照にし、近景だけ出る棟の有無を切り分ける。
2. lightTop で南側の舗装端、北の道路、林際と隣の小屋根を一緒に写す。試作は幅90 m、奥行き46 m、配置推定誤差10 m。既定の屋根や樹冠・道路が重なる場合、または余裕が判断できない場合は保留。
3. lightPaving で南側の基礎と舗装の境、lightTrees と lightRoad で樹冠・道路・軒の前後関係を反対方向から確認。遮蔽される場合は高度を上げて実施条件を残す。

将来試験が承認された場合だけ同じ視点で追加前後を比較する。既定の木や道路を除外しない。
