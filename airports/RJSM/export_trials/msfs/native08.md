# Native08 yards-p1-p2　MS07後に実施判断

B47＋MS04-fullから進入路の舗装、白線（北端の横断帯を含む）、排水と専用灯柱3基を除く。植生指定なし。戸外の木や既定道路は消さない。P1、東西ヤード、従業員駐車場、第2の門・排水と無延長の入口はMS04のまま。Margin06、Gate07、B48、MS05～07は併用不可。

## Windowsでの独立コピー

シム停止中、未使用のローカル先 $patch にコピー。$old は公式変換済みB47＋MS04-fullの作業先（候補ZIP 6390051d04da、files.jsonとinputとtoolsが必要）。設定・ログ、exe.xml、VFSTimings.csv、Community一覧を退避。旧入力は変更しない。

~~~powershell
Get-Content "$patch/SHA256SUMS" | ForEach-Object {
  $hash,$name = $_ -split '  ',2
  if ((Get-FileHash -LiteralPath (Join-Path $patch $name)).Hash -ne $hash) { throw $name }
}
if ((Get-FileHash "$patch/placement.xml").Hash -ne (Get-Content "$patch/READY" -Raw).Trim()) { throw 'wrong XML' }
$dest = Join-Path $patch project-native08
Set-Location (Join-Path $old tools)
& $uv run --no-project python -B "$patch/native08.py" stage "$old/input" $dest
if ($LASTEXITCODE) { throw 'Native08 source check' }
& $uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 $dest
if ($LASTEXITCODE) { throw 'Native08 SDK' }
~~~

元入力209件を照合。再変換なし。45モデル、66 glTF、66 PNG、38投影、立体231＋主棟、灯柱9基（P1に6、ヤードに3）。灯柱4 LODと共用画像は残す。SDK2回一致、警告・エラー0、layout、BGL 2件とKTX2 66件を確認。windows-terminal-b47-ms04-full/input/project/verification.json と画像のSHAを比較。BGLは両方変更を見込む。旧Packagesを混ぜない。

## 実機指示が出た場合だけ

新規の Packages/rjsm-b47-native08 のみ導入。セッションと読込内容を記録。BBJ、日363、晴天03 UTC、2560×1369、FreeCam。左に windows-terminal-b47-ms04-full/bridge の同名PNG・JSONを置き、右に今回の画面。windows-b47-round2/bridge/P1all は進入路が既定の参考。前後で目印・機体位置・時刻を記録し、FreeCam実座標の不確かさを残す。

1. driveN、jointN、driveMid、eastParkingで位置合わせ。以下は新規の低視点目標（主棟ローカルm、目高約1.5 m、水平）。往復で各1枚以上。可能なら両側から接近し、俯瞰も残す。
2. 北端は (−20,−96) 付近。周回路側から南、進入路側から北を向き、既定道路の曲線、周回路の段差・隙間・重なりと白線の切れ方を見る。北端の自作横断帯消失は予定どおり。P1の出発・到着横断帯とAccess舗装を確認。
3. 従業員駐車場西端は (−15,−119) 付近。区画内から西、道路側から東を向き、既定道路との間の土・草・車画像、浮き、白線端、夜間の暗さを確認。周回路までの11.32 mは欠損長ではない。両地点の不連続は別々に記録し、他構成に切り替えない。
4. treeA・trunkOppで車線と木の関係、東西ヤードとP1の灯柱9基、既定灯との重複、P2entryFixとP2publicTopで無延長の接続を確認。12 UTCは補足。駐機80件と隣棟を照合。正常終了後は今回分だけ撤去し、導入物・設定・ログのSHAとCommunity一覧の復元を確認。
