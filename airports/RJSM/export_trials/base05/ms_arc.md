# MSFS 南の単棟のみ。試験用、AとBは排他

シム停止中に新規先へコピーし直下で実行。Community一覧と民間144件を退避・照合。北・地表・追加の除外なし。Aは中央40×20 mの建物用Polygonだけ。A専用のSDK検査は画像0件を要求。Bは従来の画像検査を使う。

~~~powershell
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash -LiteralPath $p -ErrorAction Stop).Hash -ne $h) {throw $p} }
uv run --no-project --with pillow python -B -m tools.sim_capture.arc_a A
if ($LASTEXITCODE) {throw 'A'}
~~~

SDK2回一致、警告エラー0、scene BGLとKTX2数0を確認。A/Packages/rjsm-b05-arc-aだけを新規追加。windows-ms-baseの晴天・日181、03:00 UTCのS・taxi・SEを静止比較。画角は近似、連棟→濃灰→明色小型単棟の順で位置合わせ。濃灰だけ消え、左右の棟、背後、航空機、舗装・標示・灯火・植生、民間側駐機80件が維持された場合のみ合格。残留・周囲消失・判断不能ならB中止。停止してAだけを撤去し一覧と民間144件の復元を確認。

A合格後のみ、$arcMs は既存ms-arc03の公式変換済みmsフォルダ。保存済み入力を変更しない。B.xmlはAと同じPolygon＋Arc03 1件。PASS B必須。
~~~powershell
uv run --no-project python -B stage_arc.py $arcMs
if ($LASTEXITCODE) {throw 'B stage'}
uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 project
if ($LASTEXITCODE) {throw 'B'}
~~~
SDK2回一致、警告エラー0、KTX2 4件。project/Packages/rjsm-b05-arc03だけ追加。同じ3方向で昼と10:30 UTC薄暮の屋根・扉向き・左右の隙間・接地・残留物を比較。停止後に追加分だけを撤去し一覧と民間144件を再照合。
