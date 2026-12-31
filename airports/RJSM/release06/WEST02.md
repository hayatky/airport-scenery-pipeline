# MSFS 2024 の旅客棟西側の舗装を再生成する

[民間地区の Blender ZIP](README.md#入力と実行環境) を `airports/RJSM/work/civil/` に展開します。`MSFS/Ground/` 内の未編集の `RJSM_Ground.blend`、`layers.json`、`textures/` を使います。Blender 5.3.1 と uv を使い、リポジトリのルートで実行します。出力先には未使用のディレクトリを指定してください。

```sh
set -eu
blender=/Applications/Blender.app/Contents/MacOS/Blender
work=airports/RJSM/work
code=airports/RJSM/release06
out="$work/west-rebuild/MSFS/Ground"
"$blender" -b --factory-startup "$work/civil/MSFS/Ground/RJSM_Ground.blend" --python-exit-code 1 -P "$code/west02.py" -- "$out"
uv run --no-project --with pillow python "$code/west_maps.py" "$out"
"$blender" -b --factory-startup "$out/RJSM_Ground.blend" --python-exit-code 1 -P tools/inspect_asset.py -- --collection WestYard_asphalt --profile building --output "$out/qa.json"
"$blender" -b --factory-startup --python-exit-code 1 -P "$out/payload/export_projected.py" -- --probe
```

## 出力と検査

[west02.py](west02.py) は入力モデルの SHA-256 を照合します。制作時の102三角形の `WestYard_asphalt` と、配布用の108三角形の両方に対応します。後者では追加した6三角形を一度取り外し、既存の端の2頂点を共有して作り直します。他の37レイヤーは変更しません。編集時は出力先の `.blend`、`layers.json`、`textures/` を一緒に使います。

地表への投影用に Z=0 とし、舗装画像を8 m周期で繰り返しています。このため建物向けの検査では、地中への延長と UV 範囲について警告が出ます。検査結果は `qa.json` に保存されます。

[west_maps.py](west_maps.py) は `payload/` に変更したレイヤーの変換入力を用意します。ALBD と NORM は MSFS 用の画像を維持し、COMP の赤チャンネルを255、緑を粗さ、青を金属度に設定します。再生成した GLB は材質を含まず、公式変換時に `maps/` の3画像を割り当てます。

両入力から再生成した結果を実機試験に使った GLB と比較し、頂点位置、面の順序、法線、接線の一致を確認しました。UV の最大絶対差は約 6 × 10⁻⁸ で、3画像の SHA-256 は一致しました。材質の格納方法が異なるため GLB 自体のバイト列は異なります。

## MSFS 2024 への変換と実機での確認範囲

`--probe` は標準 glTF の検査です。公式変換には Asobo 拡張を導入した Windows の Blender 4.5.17 で、同じ `export_projected.py` を `--probe` なしで実行します。統合時は既存の配置と GUID を維持します。3画像の SHA-256 を既存画像と照合し、glTF の画像参照を既存名に合わせてください。特に COMP の既存名は `RJSM_A01_asphalt_COMP-1.png` です。民間プロジェクトのコピーには `RJSM_A01_WestYard_asphalt` の LOD0 glTF と BIN だけを反映します。この手順では空港全体や SDK ビルド済みパッケージは生成しません。

MSFS 2024 1.9.37.0 で Visual02 と West02 を昼夜に比較し、西壁際と庇下に写っていた青い面が灰色の舗装と影に変わることを確認しました。地表に近い視点では舗装外周に短い黒い縁が見えます。移動映像の連続12フレームでは縁が消えたり現れたりする様子は見られませんでした。段差の高さは未計測です。駐車場外周の車列が伸びて見える地表画像は残ります。
