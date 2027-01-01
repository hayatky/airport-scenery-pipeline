# 三沢飛行場の南側の建物を再生成する

南側に並ぶ格納庫と、その背後に見える細長い建物の外観を作る手順です。[build.py](build.py) は編集用の Blender モデル、画像と施設ごとの設定を生成します。空港定義、既定棟の除外範囲、導入用の ZIP は生成しません。

## モデルと採用範囲

幅と奥行きは主壁の概算です。庇、軒先、樋などの張り出しは含みません。三角形数は1棟あたりの値です。

| モデル ID | 見分け方 | 幅 × 奥行き | LOD0 / 1 / 2 / 3 |
| --- | --- | --- | --- |
| `RJSM_B07SBow` | 白い曲面屋根と扉の上の横長の窓 | 58 × 54 m | 7,248 / 2,388 / 900 / 152 |
| `RJSM_B07SShed` | 灰色の切妻屋根と中央の柱で分けた扉 | 68 × 44 m | 4,560 / 2,596 / 796 / 112 |
| `RJSM_B07SRow` | 暗い屋根と3段の窓列、入口の庇 | 88 × 18 m | 10,848 / 5,664 / 2,168 / 272 |
| `RJSM_B07SIndigo` | 青灰色の切妻屋根と左右に分かれた扉 | 58 × 44 m | 4,080 / 2,332 / 748 / 112 |

[初期配置案](placements.json) は最初の3種類を各2か所で試すためのものです。[代替案](variant.json) は初期案の3か所目に対し、幅を10 m狭めた Indigo を使います。**両ファイルの全件を同時に配置しないでください。** 各モデルの `manifest.json` にある位置は試作用です。

X-Plane 12 の v0.7.0 では南側に4種類を各1棟追加しました。初期案の1か所目と4か所目はそれぞれ Bow と Shed の位置を調整し、2か所目は Row に変更、3か所目は Indigo に差し替えました。残る2か所への追加は見送りました。北側の追加13棟と旧パックから引き継いだ3棟を合わせて20棟です。

MSFS 2024 では Bow と Shed を各2棟、Row を1棟、[主塔](../base07_tower/README.md)を1棟追加しました。既定の黒い屋根と重なった場所には Row を追加していません。北側の追加24棟と従来の2棟を合わせて32棟です。

シミュレーターごとの採用範囲と試験結果は[三沢飛行場の説明](../../README.md)を参照してください。

## 生成と確認

macOS で uv を使い、リポジトリのルートから実行します。初回は Python 3.11、bpy 4.5.17、NumPy、Pillow を取得します。出力先に既存のディレクトリは指定できません。再実行時は `out` を変えてください。

```sh
set -eu
src=airports/RJSM/scenery/base07_south
out=airports/RJSM/work/south-rebuild
uv run "$src/build.py" "$out/common"
uv run "$src/build.py" "$out/indigo" --variant
```

各モデルのフォルダーにある `.blend`、`textures/`、`manifest.json` を一緒に複製して編集します。地面を Z=0、主壁の底面中心を原点とし、+Y が正面です。位置は [layout.json](../../layout.json) の空港標点から東・北・上の順に m で示し、方位は真北から時計回りに測ります。基礎は地面の下まで伸ばしています。近景は `10_LOD0`、遠景は順に `20_LOD1`、`30_LOD2`、`40_LOD3` を使います。

続けて Blender 5.3.1 で次のコマンドを実行すると、各モデルの全4段階を検査し、別コピーの庇の高さ、レールの寸法、軒の色を変えて保存後の状態と標準 glTF を照合できます。編集試験は未使用の出力先で1回だけ実行します。

```sh
blender=/Applications/Blender.app/Contents/MacOS/Blender
for dir in "$out"/*/RJSM_B07S*; do
  model="$dir/${dir##*/}.blend"
  "$blender" -b --factory-startup "$model" --python-exit-code 1 \
    -P tools/inspect_asset.py -- --all-lods --profile-family building \
    --strict-warnings --output "$dir/qa.json"
  "$blender" -b --factory-startup "$model" --python-exit-code 1 \
    -P "$src/../base05_main/edit.py"
done
```

検査結果は `qa.json`、編集前後の比較は `edit.json` に保存します。シミュレーターへ組み込む場合は、[追加建物の変換手順](../../export_trials/base07/README.md)の `--models` に北側の生成先、[主塔の生成先](../base07_tower/README.md)（`input/`）、上記の `"$out/common"`、`"$out/indigo"` を渡します。配置と除外範囲は別途指定します。

## 出典と推定した範囲

[国土地理院の全国最新写真](https://maps.gsi.go.jp/#14/40.70306/141.36833/&base=seamlessphoto)を参照した[前列の外観調査](../base05_main/README.md)と[背後の建物の調査](../base05_context/README.md)、提供された俯瞰画像を参考に、屋根の大小や明暗、並び方を概略化しました。曲面屋根や扉の形は前列の調査で参照した東北防衛局の公開資料も手掛かりにしています。個々の建物との対応は確認していません。

幅や高さ、窓割り、扉の奥行き、夜間の点灯と色は景観用の推定です。内部や運用は再現していません。表面は[自作の金属板・コンクリートの生成処理](../base05_main/candidates/atlas.py)を使い、棟ごとに仕上げや窓の表現を変えました。1棟につき不透明材質1個と1,024 × 1,024画素の画像5枚を使います。参考写真、地図やシミュレーターの既定素材は収録していません。
