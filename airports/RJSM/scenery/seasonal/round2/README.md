# SN02　送迎デッキの残雪と濡れた敷石

**比較専用、両シム既定無効。** 配置リストに追加しない。manifest.json の preview_only と deck_origin_z_m は試作用メモで、自動切替の実装ではない。変換・導入は行わない。SN01との同時表示も避ける。

[2022年12月の送迎デッキ写真](https://tanukineko.net/archives/128291)の DSC09064・65 では、塔屋側に雪がまとまって残り、ベンチの前は暗く所々に反射がある。SN01より残雪を広げ、雪と舗装の境界に半融けの暗い粒と濡れた目地を加えた。舗装の色と粗さを変え、雪の厚さ・法線・表面色を同じ分布から作った。写真は比較専用。最大約13 cmの厚さ、濡れ方、融雪の筋、除雪境界はいずれも推定。写真の足跡や汚れは個別に再現しておらず、夜の実景は未確認。

XP side01、MSFS B47、共通uのLOD0で敷石とベンチ、扉の段差の頂点位置を対象範囲で比較。敷石上面Z=8.287 mをローカルZ=0とし、XYは旅客棟と共通。歩行部分はその3 mm上に置き、底面は支持床の内部Z=8.185 mまで。北側と塔屋西側を別々に編集できる。自作2048×1024の5画像、1材質。試写の背景はside01。LOD比較は旅客棟をLOD0に固定し残雪だけを変更。旅客棟のLODが切り替わる場合の接地と、実機の深度精度によるちらつきは未検証。

## 雪のある時だけ表示できるか

2026年12月30日に公開仕様を確認。XP12の[OBJ8](https://developer.x-plane.com/article/obj8-file-format-specification/)は ANIM_show / ANIM_hide をDataRefで制御できる。[気象DataRef](https://developer.x-plane.com/article/weather-datarefs-in-x-plane-12/)の機体位置と地域の値は異なり、降雪が止んだ後のデッキの積雪・除雪状態を決める値は確認できなかった。MSFS 2024の[Scenery XML Properties](https://docs.flightsimulator.com/msfs2024/retail/content-configuration/environment/scenery-objects/scenery-xml-properties/)の NoSnow はオブジェクト上の積雪を抑止する設定で、無雪時にメッシュを消せない。両シムとも現行の静的な配置で実用的な切替を確認できず、日付や降水だけで表示しない。実機で無雪、降雪中、降雪後、融雪後を同じ視点で比較し、既定との重複がなく確実に消えるまでは保留する。

## 再生成

リポジトリ直下で未使用名に出力する。モデルと検査には旅客棟や写真は不要。最後の試写のみ既存の2モデルを読み取り専用で参照する。

```sh
set -eu
g=airports/RJSM/scenery/seasonal/round2
d=airports/RJSM/work/seasonal/round2/review01
b=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p "$(dirname "$d")"
mkdir "$d"
uv run "$g/textures.py" "$d"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$d"
m="$d/RJSM_DeckThaw.blend"
"$b" -b --factory-startup "$m" --python-exit-code 1 -P tools/inspect_asset.py -- --all-lods --profile-family building --strict-warnings --output "$d/qa.json"
"$b" -b --factory-startup "$m" --python-exit-code 1 -P "$g/edit.py"
"$b" -b --factory-startup "$m" -t 6 --python-exit-code 1 -P "$g/views.py" -- airports/RJSM/work/terminal/xp-side01/side01/RJSM_Terminal.blend airports/RJSM/work/seasonal/d/RJSM_SnowStudy.blend
```

views の末尾は -2 が無雪、-1 がSN01、0〜3 がSN02の各LOD。Blender 5.3.1で24,652 / 7,674 / 2,118 / 228三角形。4段階で厳格QAのエラー・警告・開放辺0。複製で西側を4 cm移動し、北側の高さ倍率と西側のUVを変更して保存・再読込・再検査・標準glTFでの反映を確認。独立した2回の生成で textures、probe と qa.json がバイト単位で一致した。
