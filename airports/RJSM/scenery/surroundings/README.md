# PLAN 第2段階・大屋根と下屋の外観 SR01

民航旅客棟から東約72 m、北約315 mの一画だけを独立モデルとした。既存の民航用入力や配置リストに追加していない。両シムとも初期無効。施設用途・内部・運用はモデル化しない。

## 根拠と仮定

- [地理院地図の航空写真](https://maps.gsi.go.jp/#18/40.699341/141.388630/&base=seamlessphoto)（出典・国土地理院、2026-12-30参照、個別撮影時期不明）。ズーム18の約0.453 m/画素で長辺約198画素、短辺約58画素。主屋根を90×26.16 m、南西側に奥行き約5 mの下屋と読んだ。長辺は真方位約42°、ローカル+Yは312°。基準は主屋根中心直下。画像の倒れ込みを含むため位置は数m単位の概算。
- [2022年12月の展望デッキからの写真](https://tanukineko.net/archives/128291)（DSC09066、DSC09071）。低い棟、暗い軒下、三分割に見える長辺と明るい下屋を優先。初稿より壁を暗くし、遠景でも妻面を閉じた。写真には積雪と手前の遮蔽がある。高さ約13.5 m、勾配5.6%、下屋約5 m、パネル・窓・縦材の数や色、背面の反復は推定。積雪や発光は焼き込まない。樹林帯・地面は試写専用。
- 国土地理院の標高API（2026-12-30、5 mレーザ）で中心27.7 m、ローカル座標 (±46,±14) と (−51,0) の5点で27.6〜27.7 m。AGL 0、主壁下端−0.9 m。整地・除外なし。実機では下屋端と四隅の浮き、既定屋根との二重化を確認する。標高値を絶対配置に使わない。

## 再生成

リポジトリ直下で未使用の出力先を指定する。Blender 5.3.1で検査。写真・他空港の素材・過去のworkは不要。

```sh
set -eu
g=airports/RJSM/scenery/surroundings
r=airports/RJSM/work/surroundings/review01
b=/Applications/Blender.app/Contents/MacOS/Blender
uv run "$g/textures.py" "$r"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$r"
model="$r/RJSM_Roofline.blend"
"$b" -b --factory-startup "$model" --python-exit-code 1 -P tools/inspect_asset.py -- --all-lods --profile-family building --strict-warnings --output "$r/qa.json"
"$b" -b --factory-startup "$model" --python-exit-code 1 -P "$g/edit.py"
"$b" -b --factory-startup "$model" -t 6 --python-exit-code 1 -P "$g/views.py"
```

引渡し対象は manifest.json、生成した直下のblendとtextures。editは編集試験専用、probeは中間出力。各LODで不透明材質1個、1024角の自作画像5枚を共用。LOD順に7,128 / 2,016 / 672 / 288三角形、glTFプリミティブ28 / 25 / 2 / 1。実機の描画回数や性能は未測定。双方で個別に既定景観を確認し、対象の屋根が欠ける場合だけ試験する。
