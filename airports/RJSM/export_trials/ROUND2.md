# 第2回の統合試験

リポジトリ直下から実行する。OUT は未使用の作業フォルダ、BLENDER は Blender 5.3.1、DSFTOOL は DSFTool 2.4.0-b1 の絶対パス。既存プロジェクトと入力を変更しない。

## integrated-xp02

~~~sh
set -e
R="$PWD/airports/RJSM"
A="$R/local-only/resume-01"
S="$R/work/terminal/xp-side02/side02"
mkdir "$OUT"
uv run python -m airports.RJSM.export_terminal "$OUT/side02" --sim xp --input "$S" \
  --manifest "$R/scenery/terminal/manifest.json" --blender "$BLENDER" --dsftool "$DSFTOOL" \
  --with-exclusions --facades "$A/survey01/xp-fac.csv" --closed-join
uv run --with numpy --with shapely python -m airports.RJSM.export_trials.xp.side \
  "$A/terminal-xp-join01/xp/on.zip" "$OUT/side02/on.zip" "$R/work/terminal/xp-seam/join01" "$S"
uv run --with numpy --with shapely python -c 'from pathlib import Path; import sys; from airports.RJSM.export_entry import inspect; inspect(*map(Path,sys.argv[1:]))' "$OUT/side02" "$S"
uv run python -m airports.RJSM.export_trials.xp.prepare --side02-views "$S/../views.json" \
  --out "$OUT/integrated-xp02" --terminal "$OUT/side02/on.zip" --dsftool "$DSFTOOL" \
  --office "$A/office-xp01/transfer/candidate.zip" --forecourt "$A/forecourt-xp04/out/candidate.zip" \
  --references "$A/integrated-xp01/transfer"
~~~

主棟は SHA-256 `7fb906984acf90a71482d64cf3008e462780ad30a01dcaa465faf1490a33c403`。比較には両制作フォルダの probe が必要。OBJ検査でWalkの側面・底面を区別し、それ以外は法線・UVを含む三角形列を照合する。東端12 cmと車道側長辺6 cmのみ下端をZ−0.50 mまで延長し、底面の再分割を許容した。統合ZIPは `fc132a7cfe138da166dd37684e0c686f477d5108b550dd768909bd289e09ac7e`。柱設定ごとの比較は同じ設定の旧統合を使う。停止中の照合と優先順は同梱の windows.md、撮影は side.md を優先する。

## B47に地表を組み合わせるローカル検査

BASE は [B47復元手順](../EXPORT.md) の復元先（input と terminal-b47-ms03/files.json がある階層）。P1 と P2 は各区画の msfs フォルダを指定する。組み合わせごとに新規先を使う。

~~~sh
uv run --with numpy --with shapely python -m airports.RJSM.export_trials.msfs.parking \
  "$OUT/parking" --base "$BASE" --p1 "$P1" --p2 "$P2"
~~~

- 各引数を省略すると該当区画を外す。公道側のP2Linkを含まない入力は --p2 の代わりに --p2-native で指定する。進入路は含めない。
- B47主棟の入力、既定建物の除外、投影185°、AGL 0、LOD参照、画像、区画間の投影重複を確認する。MS03のP1とMS02のP2から配置変更を許すのはP1Marginの材質名変更と公道側のP2Link省略だけ。同じGUIDで差し替える旧区画を併用しない。各構成は排他とし、旧プロジェクトや別候補のmodelLibを混ぜない。
- plan.json はローカルの選択・配置検査結果。NOT_BUILDABLE のまま扱う。MS04の確定候補だけを下記の手順で別に梱包する。旧B47のstage_b.pyはMS03専用のため、新構成には使わない。

## B47＋MS04の試験用入力を再生成する

BASEは上記と同じ。Fは[地表担当の固定入力](../scenery/ground/ms04/README.md)で、各区画のprobeも比較用に必要。OUTは空のローカル先を使用する。

~~~sh
set -e
F="$PWD/airports/RJSM/work/forecourt/ms04/final"
for k in full p1; do
  mkdir "$OUT/$k"
  set --
  if [ "$k" = full ]; then
    set -- --access "$F/access/msfs" --p2-native "$F/p2-native/msfs"
  fi
  uv run --with numpy --with shapely python -m airports.RJSM.export_trials.msfs.parking \
    "$OUT/$k/input" --base "$BASE" --p1 "$F/p1/msfs" "$@"
  (cd "$OUT/$k/input" && uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python export_projected.py --probe)
  uv run python -m airports.RJSM.export_trials.msfs.ms04 "$OUT/$k/input" "$F" \
    "$BASE/terminal-b47-ms03" "$OUT/$k/ready"
done
~~~

提出対象は各 ready 以下だけ。full は terminal-b47-ms04-full（先行）、p1 は terminal-b47-ms04-p1（切り分け）。SDKプロジェクト名は rjsm-b47-ms04-full と rjsm-b47-ms04-p1。施設GUIDが共通のため必ず片方だけ使う。ツール同梱時に stage_ms04.py を stage_b.py として収録する。公式変換後の期待値は主棟込みで順に69／51 glTF、66／48 PNG。手順は各 conversion.md と windows.md に従う。

## XP02と入口マットだけを比較する

XP02 は上記の integrated-xp02 出力先を指定する。R と A は同じ設定。新しい OUT で実行する。旧シーナリーと同時導入しない。

~~~sh
S="$R/work/terminal/xp-finish01/guard"
uv run python -m airports.RJSM.export_terminal "$OUT/guard" --sim xp --input "$S" \
  --manifest "$R/scenery/terminal/manifest.json" --blender "$BLENDER" --dsftool "$DSFTOOL" \
  --with-exclusions --facades "$A/survey01/xp-fac.csv" --closed-join
uv run --with numpy --with shapely python -m airports.RJSM.export_trials.xp.finish \
  "$XP02" "$OUT/guard/on.zip" "$S" "$OUT/integrated-xp-guard"
~~~

入力blendは SHA-256 `6b03b177b82b38e1bf1b21e0b22ac9de0ff8addf7c53a78593dfc4747a898d34`。guardのprobeからMatを特定し、OBJ内でUVが変化した面と照合する。XP02のSHA256SUMSは `3fab853777e34838422a1a8d1ca0794a2ab6290e6c9143b3be2cfe4e4da5df50`。比較用ZIPは `e4a3c8d8e31ae06b7ba8a1cdeb1c6a651386e24d5c936870d8267ff0e515bb3f`。両候補で同じmat-views.jsonを使う。[手順](xp/guard.md)を参照。
