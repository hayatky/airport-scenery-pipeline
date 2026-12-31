# Arc B・West Bの再生成比較のみ

現行の統合試験を優先。試験終了後、シム停止中に未使用の短いローカルパスへ全体をコピーする。参照先 $ref はWindowsで生成した元のms-pair01のproject（PackageSources、Packages、verification.jsonあり）。参照先、Community、設定は変更しない。生成パッケージの導入・差替えは禁止。

~~~powershell
$ErrorActionPreference='Stop'
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash -LiteralPath $p).Hash -ne $h) {throw $p} }
foreach ($asset in 'RJSM_B05MainArc','RJSM_B05ContextWest') {
  $d=(Resolve-Path $asset).Path
  & $blender45 -b --factory-startup --python-exit-code 1 "$d/$asset.blend" -P targets/msfs2024/export_gltf.py '--' "$d/manifest.json"
  if ($LASTEXITCODE) {throw 'official'}
}
uv run --no-project --with pillow python -B replay_pair.py stage $ref
if ($LASTEXITCODE) {throw 'source differences'}
uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 project
if ($LASTEXITCODE) {throw 'SDK'}
uv run --no-project --with pillow python -B replay_pair.py sdk $ref
if ($LASTEXITCODE) {throw 'review sdk-diff.json'}
~~~

$blender45は公式拡張有効の4.5.17。上書き保存しない。元の2棟の4LODずつについてbin（形状・UV等）、glTF（材質・ノード・参照等）、画像8枚・画像設定・モデル定義・配置XMLの計35件を比較する。glTFの表記差とasset.generator差は記録して続行し、その他の入力差は停止する。公式変換直後の一時ファイル名はSDK入力時に正規化される。SDKは各2回一致・警告エラー0・KTX2 8件と全22件のハッシュを確認する。差があればBGL・画像とJSONの差を分ける。JSONのfieldsが空の場合は解析後の値が同一。差が残れば同一扱いにしない。

返却はcounts.json、stage-diff.json、sdk-diff.json、project/verification.json、使用バージョンと失敗時の概要。実機試験パックや作業ディレクトリ全体は送らない。
