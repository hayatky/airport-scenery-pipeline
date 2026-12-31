# ContextWest の再生成（MSFS の West B 用）

国土地理院の[2021年度](https://maps.gsi.go.jp/xyz/nendophoto2021/2/3/1.geojson)と[2024年度](https://maps.gsi.go.jp/xyz/nendophoto2024/2/3/1.geojson)の撮影範囲にある公開航空写真を参考に、前面の後退と低い反復屋根を概略化しました。高さ、窓、扉、庇は推定です。夜間発光は付けていません。west.json は外形と概略位置を保持し、自動配置は無効です。既定建物の除外と実行用パックの配置は別工程です。

## 手順

リポジトリのルートで実行します。生成先には未使用の名前を指定し、固定入力と分けてください。

```sh
S=airports/RJSM/scenery/base05_context
sh "$S/west/run.sh" generated
sh "$S/stage.sh" generated ready West
# 任意の試写。Blender 5.3.1 の実行ファイルを BLENDER で指定するか PATH に置く
sh "$S/west/views.sh" generated
```

uv と shasum を使います。atlas.py が RJSM の layout.json と west.json から配置を計算し、固定シードで画像5枚を生成します。build.py と親の qa.py は bpy 4.5.17 で実行します。検査には RJSM の export_probe.py とルートの tools 内の bundle_inputs、inspect_asset、asset_rules を使います。外部写真や既存モデルは不要です。試写の一覧は generated/overview.jpg に出ます。

ready/RJSM_B05ContextWest にはモデル、画像、manifest.json、SHA256SUMS のみを切り出します。[編集用の選択例](../packaging/README.md)ではこのディレクトリを input/MSFS の下に置きます。

## 再生成時の検査

空の作業先で生成し、全4段階で厳格検査、別コピーの編集・再読込、glTF 出力、試写を確認しました。三角形数は近景から 1008、624、324、252 です。中間 glTF でサンプラー共有の警告があります。画像ノードは共通の補間・繰返し設定です。各 LOD の bin は初回生成時と一致しました。

実機変換に使用した入力の .blend の SHA-256 は `50fce9ba282866d082d088716a203e0f28abc3a0b16435f55a8292994120737a` です。再保存で .blend のハッシュは変わります。manifest.json と PNG 5枚はバイト単位で一致しました。編集用梱包後の checks.json で geometry の MSFS/RJSM_B05ContextWest が `51153fb671368ec2e12bb3363ffe14f3ce0bfe175b8c068673ba1fd5a2fc3148` であることを確認しました。これは頂点・面・UV・変換・材質の接続などを含む検査値です。再生成品でのシミュレーター試験は行っていません。
