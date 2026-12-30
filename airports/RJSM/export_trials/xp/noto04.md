# Noto v2 試験専用・柱Bのみ

シム停止中に全資料を新規先へコピー。直下READYはSHA256SUMSのSHA、input/READYはcandidate.zipのSHA。ローカルの資料直下で実行。$xpと$toolはXPルートとDSFTool 2.4.0-b1の絶対パス。ini、実フォルダ、ログで下位タイルを全列挙し、追加分は必ずothersに含める。未確認なら停止。

~~~powershell
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash $p).Hash -ne $h) {throw $p} }
$tile='Earth nav data/+40+140/+40+141.dsf'
$globalTile=Join-Path "$xp/Global Scenery/Global Airports" $tile
$others=@((Join-Path "$xp/Global Scenery/X-Plane 12 Global Scenery" $tile))
& $uv run --no-project python -B verify04.py noto input $tool selected $globalTile @others --inventory-confirmed
if ($LASTEXITCODE) {throw 'stop'}
~~~

SELECTED B、input/files-B.json と31件を照合。selected/Custom Sceneryだけを使用。起動は試験指示後のみ。lit03からTrimのOBJ、昼画像とLITだけ変更。日180、03/12 UTC、晴天40 sm、65°。道路・エプロン双方の立体文字、案内板を正面・斜視・LOD切替で比較し、つぶれ・欠字・発光を記録。depart/arrival、grade-top、grade-across、westlineでマット、歩道の目地と夜の暗い筋、橋・柱も確認。実ログと画像を残す。
