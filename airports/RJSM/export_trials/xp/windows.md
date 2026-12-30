# XP12 統合試験　5パックを一組で比較

シム停止中にローカルの空フォルダへ全資料をコピー。設定、ログ、Custom Scenery一覧を退避。READYはcandidate.zipのSHA-256。SHA256SUMS全行を照合。性能のA/Bと柱のA/Bは別の記号。既定のみ→選択した統合1組だけの2起動とし、柱設定を2回試さない。

## 停止中に柱設定を選択

資料直下で実行。$toolはWindowsのDSFTool絶対パス、$xpはXPルート。scenery_packs.ini、直近ログ、実フォルダから下位の有効な同一タイルをベースメッシュまで全件確認する。同梱したcolumn-xp02だけを使い、旧audit.pyを呼ばない。

~~~powershell
$tile = 'Earth nav data/+40+140/+40+141.dsf'
$globalTile = Join-Path "$xp/Global Scenery/Global Airports" $tile
$mesh = Join-Path "$xp/Global Scenery/X-Plane 12 Global Scenery" $tile
$others = @($mesh)  # 下位タイルがほかにあれば全パスを追加
uv run --no-project python -B select_pack.py --inventory-confirmed "$tool" .\selected "$globalTile" @others
if ($LASTEXITCODE) { throw 'Stop. Do not install partial output.' }
~~~

全列挙を確認できないときは --inventory-confirmed を外してAに限定。主棟7件と西庁舎2件の合計9件（8矩形）が2015ファサードの全頂点検査に合格することが共通条件。不一致なら両方停止。共通条件合格後、柱照合が全件成功ならB、失敗時はA。BではGlobal Airports全6列の白柱1列だけ、他タイルは0列。Checked supplied tilesの件数を手元の一覧と照合し、不足時は別の空の出力先でAにする。SELECTED.txt、ログ、files-A/B.jsonの該当31件を記録。資料のDSF、ZIP、検査フォルダを直接導入しない。

## 統合回の優先順位を固定する（柱A・B共通）

1. XP停止中に Custom Scenery/scenery_packs.ini の元ファイルを試験先の外へ退避し、SHA-256、既存フォルダ一覧、直近のLog.txtを保存する。既存項目の順序・有効無効・表記を維持する。既存の同名フォルダ・登録や旧試作がある場合は上書きせず停止する。
2. 選択済み5フォルダをコピーし、iniの既存の有効なGlobal Airports行の**直前**に次の5行だけをこの順で挿入する。フォルダの自動登録に任せない。Global Airports行が特定できない場合は起動しない。

~~~text
SCENERY_PACK Custom Scenery/RJSM_Misawa/
SCENERY_PACK Custom Scenery/RJSM_Office/
SCENERY_PACK Custom Scenery/RJSM_Test_F02/
SCENERY_PACK Custom Scenery/RJSM_Test_BusPost/
SCENERY_PACK Custom Scenery/RJSM_Test_BusRoof/
~~~

3. 起動前にiniを読み直し、有効な5件が各1回で全てGlobal Airportsより上位、差分が上記5行のみ、実フォルダ31件が選択したハッシュと一致することを確認する。起動後は操作・撮影・計測の前に今回のLog.txtの読み込み順を保存し、5件が全てGlobal Airportsより小さい番号にあり、対象タイルの読み込みに失敗していないことを確認する。
4. 順序違い・欠落・重複・確認不能なら比較無効。起動前なら起動せず、起動済みなら計測せず終了し、ログを無効回として分離する。正常終了時も同様に、停止後に今回追加した5件のみ撤去し、退避したini・設定・ログを復元する。元のSHA-256とフォルダ一覧の一致を記録する。

## 既定と統合の両方で同じ順番

1. 既定回はRJSM追加なし。統合回は停止中に selected/Custom Scenery 内の RJSM_Misawa、RJSM_Office、RJSM_Test_F02、RJSM_Test_BusPost、RJSM_Test_BusRoof だけをGlobal Airportsより上に置く。旧主棟、庇灯、A01、東貨物、他試作なし。起動後にLog.txtの読込順・警告を確認する。
2. MSJ Gate 2、B738、駐機ブレーキ1。機体移動前に両ENGN_running=0、**左右N1とも0%で安定**を連続記録してから初回の sim/ground_ops/jetway を1回実行。残回転中は操作しない。機体、位置、扉、電源、エンジン停止条件を両回で統一。操作前と0/7/18/45秒に車輪・キャブ・左前扉を撮影し、同条件で格納も記録。jw_is_movingだけで判定しない。失敗時は再操作を別記し初回結果を残す。join01単独は初回左N1 2.41%で不成立、3回目に接続。原因未確定。
3. 格納後に機体固定、非ポーズ。performance配下で既定Aと統合Bを別々に採取。air01.json のVEHX [40.69814,141.38795,154,185,-34]、日180、UTC 03:04:37、水平65°、快晴40 sm、2560×1440、機体灯消灯。同じ設定と実カメラ姿勢を前後に記録。暖機60秒＋10秒×3は操作・撮影なし。下記の1行目は既定回だけ、2・3行目は統合回だけ。$idは integrated-xp01-fac7 または integrated-xp01-str1。別途パックハッシュを保存する。

~~~powershell
uv run --no-project python -m airports.RJSM.export_performance sample xp air01-day-1 default A.json
uv run --no-project python -m airports.RJSM.export_performance sample xp air01-day-1 $id B.json
uv run --no-project python -m airports.RJSM.export_performance compare A.json B.json
~~~

開始時刻差60秒超、設定差、欠測、読み込み継続時は性能判定保留。performance/airports/RJSM/EXPORT_PERFORMANCE.md参照。

4. 昼03 UTCにeast/windows.mdの15視点を両回で同一条件撮影。up・左右で庇と上屋、到着口・標柱・脚金具と歩行幅、edge両方向で東端3断面の段差を判定。機体高度推定と描画を区別する。office-views.jsonとforecourt-views.jsonで西玄関・隣棟・東貨物の既定車両と灯火、道路と車、P1既定表示を確認。
5. replay.jsonとwindows-terminal-xp-join01/mainの同名JSONでwall、in/out、approach、frame左右、shift±22/48 cmを昼と夜12 UTCに確認。旧来の大きな抜け・夜の漏光の再発、右内縁の細い帯と上角を区別する。帯は変更していない。post1〜9、front、inside、curb-wallでAは白柱9本の残存、Bは同列だけの消失と別列・灯柱・柵の維持を確認。床の連続性・通行は保留。終了後は停止中に撤去・設定復元、一覧・ハッシュ照合。既定タイルのダンプは共有しない。
