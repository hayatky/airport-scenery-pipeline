# B48を使う地表の比較手順（ローカル準備）

B48を統合対象にする。各地表の採否は別に決める。元プロジェクト、公式変換済みファイル、Packagesは変更しない。今回の手順ではSDKの実行やCommunityへの導入を行わない。

1. B48＋MS04-fullの公式変換とSDK照合に合格した作業先を $base とする。files.json と input、tools を残す。比較プロジェクトは元の検査結果・SHAと照合してから指定する。旧候補の変更やSDKキャッシュの再利用は禁止。
2. 未使用先に combine48.py、native08.py、stage_margin.py を同じ階層で用意して $code とする。$native は Native08 の yards-p1-p2/selection.json、$margin と $gate はそれぞれ公式変換済み project-margin06 と project-gate07 の絶対パス。$dest は全入力の外にある未使用の絶対パス。PowerShellでB48の展開済みtoolsを作業ディレクトリにする。

~~~powershell
Set-Location (Join-Path $base tools)
$opts = @('--native', $native)
# P1を交換する場合のみ $opts += @('--margin', $margin)
# P2を交換する場合のみ $opts += @('--gate', $gate)
& $uv run --no-project python -B -c "import sys,runpy;sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')" "$code/combine48.py" "$base/input" $dest @opts | Tee-Object "$dest.sources.json"
if ($LASTEXITCODE) { throw 'B48 assembly failed' }
~~~

3. 進入路は排他。上例は自作進入路3面と灯柱3基を外し、38投影・232立体（主棟込み）・9灯。既存の自作進入路を植生指定なしで残す場合は $opts = @()。別途対象木だけのMS06を選ぶ場合に限り $opts = @('--target', $targetXml) とし、対照なしの62cb3bbeed01で始まるXMLだけを使う。これは未採用の比較用。いずれも自作進入路を残すと41投影・235立体・12灯。対照面を含む診断用XMLは拒否する。
4. P1とP2は省略時にMS04を維持。Margin06はP1Marginのみ、Gate07はP2Gate・P2Aislesのみ。地表提供元の主棟、配置、定義、旧パッケージは取り込まない。画像は66枚、Gate07併用時のみ69枚。共有asphaltのファイル名・内容・XMLまで一致が必要。位置・索引が標準出力と一致しない、GUID重複、参照欠損、画像衝突の場合は中止。合成試験用出力を実機へ渡さない。
5. 将来の実施判断後に限り、新規プロジェクトでB48のSDK手順に従い、2回一致、警告・エラー0、layout、BGL、KTX2と読込名を確認する。B48のfront・behind・column・displayと各採用地表の比較視点を再使用。橋の動作・通行・性能を別判定する。
