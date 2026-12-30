# integrated-xp-west03-guard　柱B専用

west03の歩道とguardの入口マットはそれぞれ単独実機で確認済み。**統合構成は実機未確認**。停止中に新規先へ資料をコピーし、SHA256SUMS全行とREADY（candidate.zipのSHA-256）を照合する。旧候補との併用禁止。起動は試験指示時のみ。

## 停止中の確認

$xp はXPルート、$tool はDSFToolの絶対パス。scenery_packs.ini、既存フォルダ、直近ログから下位の有効な同一タイルをベースメッシュまで全列挙する。下位タイルが増えていれば $others に全件追加する。確認できなければ停止。資料直下から次を実行する。

~~~powershell
$tile = 'Earth nav data/+40+140/+40+141.dsf'
$globalTile = Join-Path "$xp/Global Scenery/Global Airports" $tile
$mesh = Join-Path "$xp/Global Scenery/X-Plane 12 Global Scenery" $tile
$others = @($mesh)
uv run --no-project python -B select_pack.py --inventory-confirmed "$tool" .\selected "$globalTile" @others
if ($LASTEXITCODE) { throw 'Stop. Do not install.' }
~~~

column-xp02と共通の検査を使う。Global Airportsの対象は2015件中9ファサード、6列中白柱1列。ほかの対象列は0。Checked supplied tilesの件数と一覧、SELECTED.txtのB、files-B.jsonの31件を照合。失敗時は起動せず、ZIPや検査用DSFを直接導入しない。selected/Custom Scenery 以下だけを使う。

## 比較する視点

日180、03／12 UTC、晴天40 sm、機体灯消灯、水平65°、2560×1440。実カメラ位置・姿勢とPNGを記録。対照の補正後の視点に合わせる。

- windows-integrated-xp-west03 のwestwide、westline、westjoin、westback、westped、westwalk、run-33〜run-18を昼夜で比較。柱脚、送迎デッキ扉下、白縁、X−18付近の明暗、東端3断面の正逆と斜視で下抜けや光の筋を確認。
- windows-integrated-xp-guard とmat-views.jsonで両入口の正面・近接・斜視・前後±0.18 m・遠景を比較。青白い縁、反射、暗部、敷居・点字への色移りを確認。遠景の縁は見分けられなければ未判定。500 m・2 kmのLOD、通行、実段差は別判定。
