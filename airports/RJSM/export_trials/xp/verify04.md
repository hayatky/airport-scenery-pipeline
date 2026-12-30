# XP04 既知の地面追従DSFの独立再検査

シム停止中に本資料をローカルの新規先へコピー。READYはSHA256SUMSのSHA-256。全行を照合する。旧試験フォルダを変更せず、NAS integrated-xp-west03-guard と integrated-xp-lit03 の各入力一式（candidate.zip、column-xp02 などを含む）を別々の新規ローカル先に用意。各READYは従来どおりZIPのSHA。旧select_pack.pyのCLIは実行しない。verify04.pyが旧資料の全ハッシュ、検査関数、選択処理を使う。

scenery_packs.ini、フォルダ、実ログで有効な下位+40+141を標準メッシュまで全列挙。先頭Global Airports、追加下位があれば $others に順に含める。漏れが疑われる場合は停止する。$check は本資料、$west と $lit は各資料ルート、$tool は前回DSFTool 2.4.0-b1、$xp はXPのルート。全て絶対パス。各1回、標準出力とエラー、全ダンプを保存。

~~~powershell
Set-Location $check
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash $p).Hash -ne $h) {throw $p} }
$tile='Earth nav data/+40+140/+40+141.dsf'
$globalTile=Join-Path "$xp/Global Scenery/Global Airports" $tile
$others=@((Join-Path "$xp/Global Scenery/X-Plane 12 Global Scenery" $tile))
& $uv run --no-project python -B verify04.py west03-guard $west $tool "$check/west" $globalTile @others --inventory-confirmed
if ($LASTEXITCODE) {throw 'west stopped'}
& $uv run --no-project python -B verify04.py lit03 $lit $tool "$check/lit" $globalTile @others --inventory-confirmed
if ($LASTEXITCODE) {throw 'lit stopped'}
~~~

旧検査で止まったI／0を含め、固定SHAのA・Bでのみ3成分・2点、SCAL 24バイト、全命令、基準との全行一致、HEIGHTSの幅・下限・上限の組を確認。WindowsはI、下限0または−1と対応する上限に限定。変更したDSF、別の高度指定、余分な行、他の差異は停止。既存の全下位ファサード・列検査を保持。再実行による選別、Aへの代替、上書き不可。合格時だけSELECTED.txtと31件が出る。旧失敗は記録のまま残す。導入・実機は別の指示まで保留。lit03の採否は独立検査と実機比較の双方を要する。

xp-height04b を使用。旧 xp-height04 は使用禁止。両候補のZIP内もB専用。展開前に31件を各 files-B.json と直接照合する。Macで実ZIP・保存した初回ダンプと合成下位タイル（外部デコードとタイルSHAのみテスト用置換）で選択まで確認。Windowsの実DSFTool・実タイルと有効順は未確認のため上記手順が必要。
