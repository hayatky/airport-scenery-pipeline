# SN01　除雪後の民航側を比較する試作

**両シムとも既定優先。常設しない。** 共通uとFを読み込む試写と、残雪だけの試験用glTFを分離。manifestはモデル識別用。blendの全区画を本体に配置すると夏にも白い形状が残る。配布対象や出力リストには登録しない。

## 公開写真と選択の根拠

[2022年12月の写真](https://tanukineko.net/archives/128291)のDSC09064・65では送迎デッキの塔屋付近に不連続な雪があり、ベンチ前には舗装が見える。DSC09039・50では車寄せの庇下、横断帯と車道の大部分で舗装が見え、駐車場寄りに雪がある。[空港の送迎デッキ案内](https://misawa-airport.co.jp/service/deck/)と[青森県観光情報の外観](https://aomori-tourism.com/access/detail_2698.html)を無雪時の参考とした。除雪の方法、積雪深、残る範囲と時期は特定できない。自作の凹凸と画像だけを使用。

|部品|uのローカル座標と目視確認|判断|
|---|---|---|
|Deck|床Z 8.273 m。塔屋西側・北側と柵際。全LODでY 7.5〜11 mの帯を空けた。青い座席、扉、柵際までの経路と壁の文字を確認。最大厚はLOD0で約15 cm。|既定で平坦な場合の第一試験候補。座席周りの泥・足跡や濡れによる反射は未再現。|
|Verge|X −12.49〜−5.65、Y −31.41〜−31.10 m。Fの出発側横断開口東端から約1.41 m離した。車道・歩道・誘導帯・灯柱には置かない。|既定駐車場との境界と標高が不明。地面の上下差や生垣との重なりを実機で確認するまでは無効。|
|Canopy|出発側の庇上Z 3.901 m、約12 cmまで。庇先と文字から退避。|写真では上面を確認できず、比較専用の推定。既定積雪を優先。|

試写は左が追加なし、右が全区画の強制表示。実機の雪面合成ではない。Fの地表は比較用に水平化し、建物と一部の樹木・低木・灯柱のみ表示。屋上の雪を増やし初稿の均一な細い帯を緩和した。夜は既存の発光を残し追加の光源なし。路肩は夜にほぼ識別できず、視線誘導に使わない。走行車両や歩行者の動的試験は未実施。

## 切替の判断（2026-12-30参照）

- XP12の[空港舗装の雪・氷](https://developer.x-plane.com/article/x-plane-12-flight-model-report/)に合わせ、車道やエプロンに白い舗装を重ねない。[OBJ8のANIM_show / ANIM_hide](https://developer.x-plane.com/article/obj8-file-format-specification/)はDataRefの値で表示を変えられる。[気象DataRefの地域値・機体位置の違い](https://developer.x-plane.com/article/weather-datarefs-in-x-plane-12/)から、機体周囲の気象だけでデッキの残雪を確定できない。対応する現地値と変化時の挙動が未確認のため自動化しない。
- MSFS 2024の[Scenery ObjectsのNo Snow](https://docs.flightsimulator.com/msfs2024/retail/devmode/editors/scenery-editor/objects/scenery-objects/)は対応する要素への雪を抑制する。残雪メッシュを無雪時に消す機能ではない。旅客棟全体への指定は避ける。雪の重複が見えた区画は外す。
- trial.pyは独立した出力先での事前比較に限定。12〜2月は冬試験の便宜的な範囲。現地に残雪がある区画の指定と既定との重複なしの確認がそろう場合だけ対象部品を出力する。日付変更、融雪、天候遷移には追従しない。冬用の出力を夏に再利用しない。シム別の引数は記録用で、出力形式は共通の中間glTF。どちらも通年運用は追加なしを推奨。

## 再生成

リポジトリ直下から未使用の作業先で実行。試写だけが別途生成した旅客棟uとFのモデル・画像に依存する。各生成方法は隣接するterminalとgroundの文書を参照。

~~~sh
set -eu
g=airports/RJSM/scenery/seasonal
w=airports/RJSM/work
r=$w/seasonal/review01
b=/Applications/Blender.app/Contents/MacOS/Blender
uv run "$g/textures.py" "$r"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$r"
model="$r/RJSM_SnowStudy.blend"
"$b" -b --factory-startup "$model" --python-exit-code 1 -P tools/inspect_asset.py -- --all-lods --profile-family building --strict-warnings --output "$r/qa.json"
"$b" -b --factory-startup "$model" --python-exit-code 1 -P "$g/edit.py"
"$b" -b --factory-startup "$model" --python-exit-code 1 -P "$g/views.py" -- "$w/terminal/u/RJSM_Terminal.blend" "$w/ground/f/projection.blend"
for sim in xp12 msfs2024; do
  "$b" -b --factory-startup "$model" --python-exit-code 1 -P "$g/trial.py" -- "$r/$sim-summer" --sim "$sim" --month 7 --residual Deck Verge Canopy --confirmed-clear-of-defaults
  "$b" -b --factory-startup "$model" --python-exit-code 1 -P "$g/trial.py" -- "$r/$sim-winter" --sim "$sim" --month 12 --residual Deck --confirmed-clear-of-defaults
done
~~~

最後の2ケースは重複なしを仮定した机上検査。実機確認の記録ではない。無雪は --residual を省略し、未確認は --confirmed-clear-of-defaults を省略する。
