# MSFS B区画　固定入力受領後の検査と公式変換

**未承認の間は実行不可。** Bは通路と待合室をつながない区画。歩行判定は常にpending。gauge46・旧固定橋・内装検討用・XP用は対象外。既定橋、駐機、サービスを維持し、GSX設定や空港定義を編集しない。計測値を開口寸法に転記しない。

## Windowsでの新規作業先

シム停止中に手順書とfiles.jsonを置いた新しいローカル先を $base とする。READYの候補ZIPハッシュとSHA256SUMS全行を確認。candidate.zipを $base/input、tools.zipを $base/tools に展開。入力全件をfiles.json、ツール全件をtools-files.jsonと照合する。再利用・上書きはしない。$blender は4.5.17、$uv は既設実行ファイルの絶対パス。公式拡張を初期無効にし、保存し直さない。

~~~powershell
$root = Join-Path $base input
$term = Join-Path $root terminal
Set-Location (Join-Path $base tools)
& $blender -b --factory-startup --python-exit-code 1 -P check_b.py -- $term
if ($LASTEXITCODE) { throw 'B preflight' }
& $blender -b --factory-startup --python-exit-code 1 "$term/RJSM_Terminal.blend" -P targets/msfs2024/export_gltf.py -- "$term/manifest.json"
if ($LASTEXITCODE) { throw 'B official' }
& $uv run --no-project python airports/RJSM/export_lod_counts.py "$term/official/RJSM_Terminal"
if ($LASTEXITCODE) { throw 'B LOD' }
& $blender -b --factory-startup --python-exit-code 1 -P "$root/export_projected.py"
if ($LASTEXITCODE) { throw 'P1 official' }
& $uv run --no-project python stage_b.py $root
if ($LASTEXITCODE) { throw 'B and P1 references' }
~~~

全LODの三角形・POSITION・索引、区画壁と見切り、ガラス、発光・接線・DirectX、元画像と公式参照を確認。投影27面、立体227件、主棟1件。33モデル・51 glTF・45 PNGと画像XML、1プロジェクト、建物除外3属性だけ。異常時はビルドしない。

~~~powershell
& $uv run --no-project --with pillow python -m tools.sim_capture.msfs2024 "$root/project"
if ($LASTEXITCODE) { throw 'SDK audit' }
~~~

SDK2回のログ、BGL、KTX2、layout、内容一致を確認。windows.mdの性能Bと高度・外周確認を先に実施。以下は同じ起動中、昼の記録後に同一視点で夜を再現する。

## 接合部と室内の判定

- gauge46のgeometry.txt、keys.txt、同名JSONと画像を対照に、FreeCam 33、2560×1369。実カメラと機体位置を区別。overview・roof・fixedで既定の固定部と可動部の重複や欠落を確認。wallA/B、wallLow/Highに倣い東西の斜視と上下1 m差で外壁上段、庇、下枠、左右の見切りの貫通と点滅を調べる。昼は背景の抜け、夜は光の筋と壁裏の照り返しを同じ露出で比較。
- 室内は待合室の目線から区画西面、背面、ガラス端、天井、受付前を左右に移動。既定の側板・入口板や暗い端面の突出、床の穴・重複、見切りからの漏光、座席や受付との干渉を確認。階下から天井と床下も確認。意図した閉鎖を維持し、切欠きや計測目盛りが見えた場合は不合格。区画内の観察は診断専用。既定の入口板Y約0.90、奥の青い面Z約4.10は画像推定。設計床Z4.50との接続・歩行は判定しない。
- 道路側は両入口、歩道の傾斜・点字、庇下と横断帯、外壁下端、室内灯、ガラス反射を昼夜で確認。遠近を往復し、区画がLOD切替で透けないか確認。駐機80件全項目と既定橋・サービスの外観、作動の可否を別記する。静止画だけで作動や通行を合格にしない。撤去後に退避物と一覧を照合する。

固定入力は b/B46、SHA256 e6513f40b0db4aab5be3cb0c4d0f0a8eaedeccfeb2748ffaf8e6186ad69913ee。三角形111934/32662/4794/594、標準POSITION 227686/66590/9582/1182。見切りは主棟ローカルX20.327〜22.687、Z4.275〜7.175、Y15.12〜15.20付近。既定橋との重なり、左右・上下の光漏れを重点確認。歩行はpendingのまま。主棟単独パックは作らない。プロジェクト名rjsm-trial-terminal-p1。性能比較用のAは既存の windows-ground-ms02-p1/performance-A/A.json を使用する。
