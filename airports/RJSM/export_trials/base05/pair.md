# MSFS Arc B＋West B 統合専用

別指示後のみ。停止中、新しい先で全SHAを照合。既存の公式変換済みms-arc-ab02とms-west01の各Bのprojectを読み取り専用入力とする。各単独のverification.jsonと実行ファイルの照合後に実行。
~~~powershell
uv run --no-project python -B pair_ms.py $arcProject $westProject
if ($LASTEXITCODE) {throw 'STOP'}
uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 project
if ($LASTEXITCODE) {throw 'STOP'}
~~~
PASS Arc B + West B、SDK2回一致、警告エラー0、KTX2 8、配置とPolygon各2件。民間144件と一覧を退避・照合。個別試験・目印・水色棟Aとの併用禁止。承認時にproject/Packages/rjsm-b05-pairのみ追加。晴天日181、03:00と10:30 UTC、S・taxi・bowで5秒と25秒の張出し、SE、SW-high、aboveExtra、frontExtraで重複、背後小棟、赤茶色の地表、接地、周辺維持と駐機80件を単独と比較。停止後は追加分だけ撤去し一覧・民間144件を復元照合。
