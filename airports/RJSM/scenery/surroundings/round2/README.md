# SR02　民航側から見える南西の下屋

**XP12・MSFS 2024とも統合保留。** 大屋根や樹林は既定を維持する。[SR01](../README.md) は下屋を含むため併用しない。SR02は位置を登録していない独立候補で、除外・整地・灯火の変更はない。

- [国土地理院の全国最新写真](https://maps.gsi.go.jp/#18/40.699015/141.388256/&base=seamlessphoto)（2026年12月30日に保存済み画像を再確認、撮影時期不明）。北を上にした画像を反時計回りに42°回して下屋を読み直した。約57〜58×12〜13画素、約0.453 m/画素から屋根25.8×5.7 mと推定。SR01の主屋根座標系で (−48.1, −0.7) m、下屋の中心直下を原点とし、+Yは主屋根へ真方位042°。写真の倒れ込み等で数mの誤差を見込む。基礎は−0.9 m。既定の壁面位置や地形との接合は未測定。
- [2022年12月の展望デッキの写真](https://tanukineko.net/archives/128291)（DSC09066、DSC09071）では、手前の低い明色の屋根と軒下の暗い帯が目立つ。手前に遮蔽物があり、軒高約5.3 m、勾配9.2%、6区画の窓状パネルと金物・色は推定。非発光、不透明の外観のみ。雪や影を固定せず、画像はすべて自作。参考画像・既定データはビルドに使わない。
- XP12のair-base-roadでは低い張り出しが見える。MSFSのn01の北北東向き画像では明るい妻壁が接地まで続いて見えるが、対応する屋根端と余白は確定できない。MSFSで同じ壁面を斜め・真上から確認でき、既定の屋根・壁と干渉せず接続できる場合だけ単体で再評価する。

## 再生成

リポジトリ直下で未使用の出力名を指定する。Blender 5.3.1で確認した。

```sh
set -eu
g=airports/RJSM/scenery/surroundings/round2
d=airports/RJSM/work/surroundings/round2/review01
b=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p "$(dirname "$d")"
mkdir "$d"
uv run "$g/textures.py" "$d"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$d"
m="$d/RJSM_LowWing.blend"
"$b" -b --factory-startup "$m" --python-exit-code 1 -P tools/inspect_asset.py -- --all-lods --profile-family building --strict-warnings --output "$d/qa.json"
"$b" -b --factory-startup "$m" --python-exit-code 1 -P "$g/edit.py"
"$b" -b --factory-startup "$m" -t 5 --python-exit-code 1 -P "$g/views.py"
```

共通入力はこのディレクトリの manifest.json、生成した blend と textures のみ。各LODで1材質と2048角の画像5枚を共用する。アトラスは上から屋根、壁、基礎と窓・金物、軒下と見切りの順。直下の edit と probe は検査専用。views の大きい棟は形状差を見るための仮の背景で、既定建物の再現ではない。

4段階で3,644 / 1,328 / 668 / 272三角形。全LODで厳格検査のエラー・警告・開放辺は0。コピーで雨樋を4 cm上げ、水切りの厚さを1.2倍にし、鼻隠しのUVを別の色へ移した。保存後に開き直し、全LODの再検査と標準glTF再出力で変更を確認した。両シム向けの変換、実機での接地・重複・夜間表示・負荷は未検証。
