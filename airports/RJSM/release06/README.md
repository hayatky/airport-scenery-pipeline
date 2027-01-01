# 三沢飛行場の旅客棟・格納庫・西側舗装を再生成する

MSFS 2024 の旅客棟西側と庇下の舗装は、[西側舗装の再生成手順](WEST02.md)に沿って民間地区の地表モデルから書き出します。

v0.6.1 の MSFS 2024 用旅客棟には、Gate 1 の[固定通路の外装](FIXED_LINK.md)が加わります。v0.6.0 の旅客棟から外装を追加する場合も、リンク先の手順を使います。

以下では、旅客棟と曲面屋根の格納庫を、各シミュレーターの編集用モデルから1棟ずつ別の作業先に書き出します。空港全域の配置、既定施設の除外、搭乗橋の設定や配布 ZIP は生成しません。

## 入力と実行環境

民航地区は [v0.6.1](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.6.1)、基地地区は [v0.6.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.6.0) の Blender ZIP を使います。民航地区も v0.6.0 を再現する場合は、同じ v0.6.0 のリリースから取得します。各タグの [airport.json](../airport.json) でファイル名と SHA-256 を確認してください。次の例では `airports/RJSM/work/` の下に民航地区を1バージョンだけ展開します。

| ZIP | 展開先 | 施設ディレクトリ |
| --- | --- | --- |
| `RJSM_Misawa_Civil_Blender_v0.6.1.zip` または `RJSM_Misawa_Civil_Blender_v0.6.0.zip` | `civil/` | `XPlane/Terminal/` と `MSFS/Terminal/` |
| `RJSM_Misawa_Base_Blender_v0.6.0.zip` | `base/` | `XPlane/RJSM_B05MainArc/` と `MSFS/RJSM_B05MainArc/` |

`.blend` と隣の `textures/` を一緒に展開してください。元の ZIP のハッシュを照合し、未編集のコピーを使います。[model.py](model.py) は施設と対象シムごとに入力モデルの SHA-256 を照合します。MSFS の旅客棟は入力と同じバージョンの形状を生成します。X-Plane の旅客棟は両 ZIP で共通です。

v0.6.0 の制作時の旧入力でも実行できます。旧入力では壁の位置や窓の高さを補正し、補正済みのモデルでは同じ移動を繰り返しません。窓台、窓枠、シャッター部品は寸法から組み直します。

macOS で uv と Blender 5.3.1 を使います。MSFS 用旅客棟と両シムの格納庫の保存には、[rebuild.py](rebuild.py) が Python 3.11、bpy 4.5.17、NumPy 1 系の隔離環境を用意します。初回はパッケージの取得が必要です。

## リポジトリのルートで実行する

```sh
set -eu
build=airports/RJSM/release06/rebuild.py
work=airports/RJSM/work
blender=/Applications/Blender.app/Contents/MacOS/Blender
for sim in XPlane MSFS; do
  uv run python "$build" "$work/civil/$sim/Terminal" \
    "$work/rebuilt/$sim/Terminal" --blender "$blender"
  uv run python "$build" "$work/base/$sim/RJSM_B05MainArc" \
    "$work/rebuilt/$sim/RJSM_B05MainArc" --blender "$blender"
done
```

片方の地区だけを扱う場合は、必要な行だけを実行します。出力先がある場合は停止します。再実行時は未使用のフォルダー名に変えてください。各出力先に編集用モデル、画像、全4段階の厳格検査結果 `inspect.json`、比較用の標準 glTF `probe/`、変換後の画像 `packed/` ができます。

### X-Plane 12

`xplane12/Custom Scenery/<施設名>/objects/` に OBJ8 と画像を書き出し、描画範囲、三角形数、画像の参照先を検査します。配布物との照合には旅客棟の `RJSM_Misawa/objects/`、格納庫の `RJSM_B05_Base/objects/` を使います。出力した施設フォルダー単体には配置用の DSF がありません。

| OBJ8 | 制作時の SHA-256 |
| --- | --- |
| `RJSM_Terminal_Trim.obj` | `0791a4355340f2370a19d796b1b78f87fe3f79d9812e409aac7adc28ccdf2da6` |
| `RJSM_Terminal_Glass.obj` | `9bbd33c1ff26d8a00258a933e8119a172f431240ab57fc2018c1a3de0a5b4db0` |
| `RJSM_B05MainArc_Opaque.obj` | `e7e59de2874ab2cb4975772270ad22780af559687393bd4d23da7dce6fd991c6` |

### Microsoft Flight Simulator 2024

`MSFS/` の各出力先には公式変換用の `manifest.json` も保存します。Windows 側に施設ごとの出力先を丸ごとコピーします。リポジトリのルートで、Asobo 拡張を有効にした Blender 4.5.17 の実行ファイルを `$blender45`、コピーした `MSFS` フォルダーの絶対パスを `$models` に指定します。

```powershell
foreach ($folder in 'Terminal','RJSM_B05MainArc') {
  $dir = Join-Path $models $folder
  $asset = (Get-Content "$dir/manifest.json" -Raw | ConvertFrom-Json).asset
  & $blender45 -b --factory-startup --python-exit-code 1 "$dir/$asset.blend" -P targets/msfs2024/export_gltf.py '--' "$dir/manifest.json"
  if ($LASTEXITCODE) { throw 'glTF export failed' }
  uv run --no-project python airports/RJSM/export_lod_counts.py "$dir/official/$asset" --asset "$asset"
  if ($LASTEXITCODE) { throw 'LOD check failed' }
}
```

検査時は各施設の manifest.json にある施設名を `--asset` に渡します。省略時は旅客棟（`RJSM_Terminal`）を検査します。

公式変換後のファイルは `official/<施設名>/` にできます。標準 glTF の `probe/` は比較専用です。SDK ビルドと実機での確認は別工程です。統合プロジェクトには既存の配置 XML、除外範囲と他の施設も必要です。[書き出しと実機確認の手順](../../../docs/WORKFLOW.md)を参照してください。

## 形状と確認箇所

| 施設 | シム | LOD0 / 1 / 2 / 3 の三角形数 |
| --- | --- | --- |
| 旅客棟 | X-Plane | 109114 / 32158 / 4264 / 600 |
| 旅客棟 v0.6.1 | MSFS | 114374 / 34490 / 5254 / 586 |
| 旅客棟 v0.6.0 | MSFS | 112126 / 32422 / 4902 / 594 |
| 格納庫 | X-Plane | 6088 / 3040 / 1180 / 228 |
| 格納庫 | MSFS | 6096 / 3048 / 1188 / 228 |

- 旅客棟は東西の外壁を床や屋根の端から離しました。東側から横移動して、階間と屋根直下に黒い帯が出ないか、窓と目地が壁に埋もれないかを確認します。
- エプロン西側の1階は、夜の写真で見える腰壁に合わせ、光る窓の下端を約 0.54 m から約 1.26 m に上げました。近景には窓台、枠、水切りを加え、中央から東のシャッターにはガイドと引き手を加えました。寸法や細部は外観からの推定です。駐機場から昼夜の窓と庇の見え方を確認します。
- 格納庫は中央棟と両翼が背面で各 0.20 m 重なる部分をなくし、正面の換気口の覆いを左右に 0.045 m ずつ広げました。背面両端の縦帯と、正面を斜めから見たときの換気口の縁を確認します。

v0.6.0 の制作時には変更前の入力と修正後の編集用モデルから別々に再生成し、両経路で4モデルの標準 glTF、バイナリ、画像、OBJ8 など合計110件が試験用出力と一致しました。保存時に変わる Blender ファイル自体のバイト列は比較対象から外しています。実機での確認範囲は[三沢の記録](../README.md)を参照してください。
