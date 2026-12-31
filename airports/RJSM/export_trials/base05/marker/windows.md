# MSFS 使い捨て目印。診断専用で配布禁止

実機導入は別指示。民間144件を保持し、Arc・West・他試験と併用しない。主塔・除外・地形・空港定義・灯火・SimObjectなし。下記はBlender 4.5.17公式変換とSDK検査。シム停止中の新規先で実行し、元のblendを保存し直さない。

~~~powershell
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash -LiteralPath $p -ErrorAction Stop).Hash -ne $h) {throw $p} }
Push-Location ms
$plan=Get-Content plan.json -Raw | ConvertFrom-Json
foreach ($asset in $plan.models.PSObject.Properties.Name) {
  $d=(Resolve-Path $asset).Path
  & $blender -b --factory-startup --python-exit-code 1 "$d/$asset.blend" -P targets/msfs2024/export_gltf.py '--' "$d/manifest.json"
  if ($LASTEXITCODE) {throw 'official'}
}
uv run --no-project python -B stage.py .
if ($LASTEXITCODE) {throw 'stage'}
uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 project
if ($LASTEXITCODE) {throw 'SDK'}
Pop-Location
~~~

2モデル×4LOD各12三角形、配置13件のみ。preview.xml と project/PackageSources/scene/placement.xml の配置属性を照合。SDK2回一致、警告エラー0、KTX2 8件。動作確認が別途承認された場合だけCommunity一覧・設定・民間144件を退避照合して rjsm-diagnostic-only-markers のみ一時追加する。実行用や配布物には入れない。

## 1起動の撮影

晴天日181、03:00 UTC、自由カメラ状態33、ズームを固定。views.json は windows-ms-base/scene.py の目標値形式。既定の水色棟、右隣の大屋根、舗装、草地と目印が同時に写るよう調整。markTop → markLeft → markRight → markBack → markTopRepeat の順。各視点で少し待って原寸PNGとJSONを保存。機体位置はカメラ位置として使わない。左右の斜視で同じ接地角が読めないときは、同じ起動でさらに高い斜視を追加。建物・影で隠れた印を推定しない。終了後は目印だけ撤去し、設定・一覧・民間144件を再照合。終了時の例外・ログも記録する。

## 撮影後の判定

ids.png は南向きの模式図。ピンクFは位置合わせ用8点、青緑Tは独立検査用5点。各2.4 m角、中央の黒い点は地面より6 cm上。画像左上から右・下を正とする原寸ピクセルで中心を記録。見えない点はキーごと省く。各視点でFを5点以上、Tを2点以上必要とし、対象の周囲に分散していない場合は保留。Tは変換に使わない。読取はMac側で可。obs.jsonの構造例（点数を省略）は次の通り。

~~~json
{"markLeft":{"F1":[100,100],"T1":[150,180],"ground_blue_corner":[220,280]}}
~~~

uv run fit.py obs.json で視点別に射影変換し、点ごとの残差と同じground_名の最大視点間差を得る。points.json の単位はmで、診断用の仮原点から右方向と前方向。地面と接する同じ壁角を両斜視で読む。直上は目印の配置、繰り返しずれ、屋根の重なり確認用。屋根を地面に投影して基部にしない。Tの最大残差、視点間差、ピクセル読取幅と6 cmの面高差による視差（0.06 m÷tan俯角）、地形の非平面性、軒の張り出しを別々に記録する。総誤差2 m以内が目安。残差だけで総誤差は保証できない。視点間の同一点対応が取れない、接地角がFの凸包外、地面高差不明で誤差を抑えられない場合は保留。位置の計算で除外を自動生成しない。
