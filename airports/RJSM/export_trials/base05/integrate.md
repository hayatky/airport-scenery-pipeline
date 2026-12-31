# XP基地追加分のローカル比較用。導入と公開は保留

リポジトリ直下で次を実行。入力は各試験の固定ハンドオフを相対構造のまま置いた親フォルダー。Arc Dのみが基本。Gable C、East Bは各引数で追加し、外す際は該当引数を省いて新規先へ再生成する。モデルと除外は一体。Gableの灯柱離隔は未判定。
~~~sh
uv run python -m airports.RJSM.export_trials.base05.integrate "$inputs" "$DSFTool" "$fresh" [--gable] [--east]
~~~
使用したDSFToolは2.4.0-b1。xp-arc04/handoff、xp-gable-c01/handoff、xp-east-ab01の該当分のみ必要。配置は各selection.jsonと単独DSFに照合。placements.jsonは選択分、Arc/selection.jsonの他棟は従来の全下位調査の対照。検査資料はZIPに含めない。

## 別途承認後に限る確認手順

1. シム停止時、別経路で受け取るSHA256SUMSのSHAと全行を照合。ini・一覧と民間5パック31件を退避照合。既存の起動順、Global Airportsと下位メッシュの+40+141.dsfのSHA・DSFToolをwindows-xp-baseと比較。追加タイル、欠落、順序変更、別名の旧試験や同じ追加分があれば中止。全下位2件を同順に別先で逆変換し、成功を確認。ダンプはWindows内のみ。
2. base.zipを空の $expanded に展開、base-files.jsonと全件照合。検査資料のあるディレクトリで実行。
~~~powershell
uv run --no-project python -B check_base.py $expanded $globalDump $meshDump
if ($LASTEXITCODE) {throw 'STOP'}
~~~
3. 追加分のDSFも逆変換し、成功とdecoded.txtの全PROPERTY、OBJECT_DEF、OBJECTの照合、他の配置命令なしを確認。各棟のexclude_facと配置は各1件。個別候補と同じ比較視点で周囲・灯柱・民間部の維持を確認する。Gableはlamp_gap.pyを別途実施するまで保留。
4. 承認された場合のみCustom Scenery/RJSM_B05_Baseだけを追加。民間5件の相互順は維持し直下、Global Airportsより上。上書き不可。$expandedをXPルートに替えて再照合。起動前iniと起動後Log.txtを確認。不一致なら比較は無効。停止後は追加分を照合して撤去、iniと一覧・民間31件を復元照合。
