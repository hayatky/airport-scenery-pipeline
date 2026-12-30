# 統合試験専用 rjsm-b48-native-m06-g07

B48＋Margin06＋Gate07無延長＋Native08 yards-p1-p2。植生指定・診断対照なし。MS07が有効なら別構成で判断し、この入力は変更しない。実機起動は試験指示時のみ。

## 公式変換済みの3作業先から新規組立

シム停止中に設定・ログ（exe.xml、VFSTimings.csvを含む）とCommunity一覧を退避。NASの本資料一式を未使用のローカル先 $patch にコピー。以下はWindows上でSDK合格済みの各作業先。NASの検証ログだけでは組めない。全て絶対パスで指定。再変換と旧Packagesのコピーは不要。

- $base は terminal-b48-ms04-full（a5b1a7f50458）のfiles.json、input、toolsを含む親。主棟4 LOD、地表、定義の基準。
- $margin は terminal-b47-margin06（065f4287119a）の project-margin06。P1Marginと専用画像だけ使用。
- $gate は terminal-b47-gate07（d7a96d05747f）の project-gate07。P2GateとP2Aisles、edge07だけ使用。共有asphaltを照合。両提供元のB47・配置は使わない。

~~~powershell
if ((Get-FileHash "$patch/SHA256SUMS").Hash -ne (Get-Content "$patch/READY" -Raw).Trim()) { throw 'wrong manifest' }
Get-Content "$patch/SHA256SUMS" | ForEach-Object {
  $hash,$name = $_ -split '  ',2
  if ((Get-FileHash -LiteralPath (Join-Path $patch $name)).Hash -ne $hash) { throw $name }
}
$dest = Join-Path $patch project-integrated
Set-Location (Join-Path $base tools)
& $uv run --no-project python -B -c "import sys,runpy;sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')" "$patch/trial48.py" stage "$base/input" $margin $gate $dest | Tee-Object "$patch/sources.json"
if ($LASTEXITCODE) { throw 'assembly failed' }
& $uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 $dest
if ($LASTEXITCODE) { throw 'SDK failed' }
& $uv run --no-project python -B "$patch/trial48.py" audit $dest
if ($LASTEXITCODE) { throw 'integrated verification failed' }
~~~

入力209件、主棟と差替面の位置・索引、GUID・参照・画像を照合。配置SHAは60593dc9accfで始まる。建物除外1面のみ。45モデル、66 glTF、69 PNG、投影38、立体232（主棟込み）、9灯。SDK2回一致、警告・エラー0、layout、BGL 2、KTX2 69。audit は生成物の全SHAと各試験から選んだ69画像を照合。不一致時は停止し差分を記録。旧候補と同時導入しない。

## 指示時の既定Aと統合B

1. 同じPCでRJSM追加なしAと新規の Packages/rjsm-b48-native-m06-g07 のみのBを別起動。実ログ、パッケージSHA、他パックと駐機80件を照合。BBJ、GATE 1 – GATE SMALL直接駐機、晴天、日363、03 UTC。2560×1369、交通・GSX・画質・オンライン状態を揃え、変更しない。
2. **駐機性能を橋操作前に測る**。両エンジン停止、駐機ブレーキ100%、機体移動なし、未接続、操縦席カメラ2既定ズーム、視点リセット。同じ機体位置・方位（B47参考224.13°）と時刻・画角、天候、占有状況、画質を照合。performance01/windows.mdで展開した先から下記を各起動に分けて実行。前後画像とJSONを残し、前景・固定・非ポーズ、暖機60秒＋10秒×3、測定中は操作・撮影なし。

~~~powershell
# Aの起動中
& $uv run --offline --no-python-downloads --no-project python -E -S -m airports.RJSM.export_performance sample msfs gate1-park-day-1 default A.json
# A終了後、Bの起動中
& $uv run --offline --no-python-downloads --no-project python -E -S -m airports.RJSM.export_performance sample msfs gate1-park-day-1 rjsm-b48-native-m06-g07 B.json
& $uv run --offline --no-python-downloads --no-project python -E -S -m airports.RJSM.export_performance compare A.json B.json
~~~

既存の上空A（MSL 425 m）とは比較しない。開始UTC差60秒超・条件差・欠測時は判定保留。SimConnect報告FPSの区間中央値3個の中央値、範囲、通知間隔p95、上限・生成設定を記録。通知間隔と描画時間は別。各1起動は参考値。

3. **B48接続**。撮影用移動前、他機占有なしを確認。windows-terminal-b47-margin06/gate と同様に RequestJetwayData の ParkingIndex、JetwayObjectId、Status／Door／AttachedObjectId と時刻を保存。EFB JETWAYで接続・格納し、左前扉・柱・翼・脚・固定通路を側面、扉前、上方から確認。操作受理と再操作を分ける。IDは当回の自機と照合し別IDを自機再接続に数えない。受付裏・座席側・窓と下隅をB48のfront、behind、column、display、sillE/Wと比較。歩行は別判定。
4. **P2昼夜**。windows-terminal-b47-gate07/bridge の P2span、P2drain、P2entryFix、P2zoom、P2oblique、gOutLow と各 -night を03／12 UTCで再現。FreeCam 50%、白い門と排水で位置合わせ。砂利の反復・継ぎ目、法線、光沢、暗部、両方向の低い移動時の点滅を記録。夜の暗部は判読不能と消失を区別。既定地表の色から公道への物理接続を推定しない。
5. Margin06南端の白い車・緑の切れ込み・色差、西端細帯、両横断帯と点字を確認。Native08で北端(−20,−96)を南北から、従業員区画西端(−15,−119)を東西から目高約1.5 mで確認。主棟ローカルm。進入路3面・灯柱3基のみ撤去、北端自作横断帯は消失予定。P1の6灯、ヤード3灯、既定道路・木・隣棟を照合。終了後に今回分だけ撤去、設定・ログ・Community一覧と導入物のSHAを復元照合。異常終了時はログ保全と復元を優先。
