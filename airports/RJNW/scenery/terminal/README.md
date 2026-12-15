# RJNW 旅客ターミナル

[施設設定](manifest.json)の GUID を保ったまま、旅客棟と固定廊下、車寄せ、駐車場への屋根付き通路をひとつの施設として生成します。可動搭乗橋と屋外の地面は別の施設です。シミュレーターでの検証は未実施です。

## 寸法と位置

主棟屋根の推定中心（北緯 37.295226°、東経 136.957302°）を原点にしています。単位は m、+X は真方位 66.77°、+Y は駐車場側の 336.77°、−Y はエプロン側です。基礎と柱脚は地表から 0.8 m 下まで延ばしました。

[資料一覧](../../references/SOURCES.md)と[座標表](../coords.json)で、航空写真から推定した値と X-Plane 12 の支点を区別しています。主棟は 75.1 × 41.2 m、屋根面は地上 17.47 m、中央の天窓は 40 × 12 m です。車寄せは 105.5 × 8.1 m です。幅 7.6 m、長さ 35.5 m の駐車場通路は、折板屋根の外縁と接するように写真判読位置から +Y に 3.3 m ずらしています。

固定廊下は 2 階の床（5.05 m）から搭乗橋モデルの回転部（4.00 m）まで下ります。4 番には東側への短い接続部分があります。各 LOD の glTF から先端の床上面の左右端を読み、中心の緯度経度を以下の支点と照合します。

| スポット | 北緯 | 東経 | ローカル X | ローカル Y |
|---|---|---|---|---|
| 3 | 37.2948525° | 136.9573758° | −10.3366 m | −40.6726 m |
| 4 | 37.2950234° | 136.9579207° | 41.5420 m | −42.2994 m |

配置の `approximate: false` はこの支点に合わせた設定です。建物中心の測量精度、実際の階高、傾斜、地形との接地、搭乗橋の可動範囲は保証しません。内装は石川県の写真と空港の階別案内を参考に、吹き抜け・待合室・カウンターなど窓越しに見える範囲を制作しました。事務室の個別間仕切りや家具の数量は推定です。展望デッキは[風防と双眼鏡の写真](https://www.amaretter.com/Photo/air/airplane/other-apo/noto/ntq-noto-deck2-9515nx-dai.jpg)も参照しました。参考画像はモデルにもテクスチャにも収録していません。

## 既定施設の除外

X-Plane 12 では北緯 37.29484〜37.29576°、東経 136.95696〜136.95796° の範囲でファサードとオブジェクトを除外します。対象は `term_building_Levels_02.fac`、`term_building_Ground_02.fac`、`term_building_Ground_01.fac`、`term_bridge_02.fac` 3 件、`column_4m_80b.obj` 8 件です。範囲内の同種の施設にも作用するため、周辺施設が消えないか実機で確認が必要です。

MSFS 2024 では旅客棟と固定廊下を囲む反時計回りの四角形を設定し、その周囲に汎用建物と SimProp を含む除外矩形を指定しました。変換処理に合わせて緯度・経度の上下限と `excludeGenericBuildingObjects`、`excludeSimPropContainer` を用いています。DSF 用のテキストと XML の生成まで確認しました。

## 生成と再検査

リポジトリ直下で、未使用の作業名を指定します。Blender、NumPy、Pillow、日本語フォントが必要です。共通処理はマニフェストから `showcase_terminal` を読み取ります。

```sh
uv run --with numpy --with zstandard python - <<'PY'
from airports.RJNW.scenery._common.workflow import run
from airports.RJNW.scenery.terminal.verify import record
work = run("airports/RJNW/scenery/terminal/build.py", "terminal-next")
record(work)
PY
```

生成先は `airports/RJNW/work/terminal-next/` です。Blender ファイルは `source/` と一緒に移動します。`review/` に昼・車寄せ・薄暮・夜・UV・面の向きと LOD の比較画像が残ります。地上と室内から追加で撮影するには、同じ作業名で次のコマンドを実行します。

```sh
w="$PWD/airports/RJNW/work/terminal-next"
/Applications/Blender.app/Contents/MacOS/Blender -b "$w/RJNW_Terminal.blend" --python-exit-code 1 -P airports/RJNW/scenery/terminal/details.py -- "$w/details"
uv run python - "$w/details" <<'PYTHON'
import sys
from pathlib import Path
from airports.RJNW.scenery._common.workflow import montage
montage(Path(sys.argv[1]), "entrance apron atrium lounge terrace curb parking east checkin roof".split(), "closeups")
PYTHON
```

[検査処理](verify.py)は生成直後と編集後の検査結果および両廊下の接続位置を確認し、配置と `qa.json` を更新します。編集用コピーでは入口の縦枠を 40% 広げ、外壁の帯を青灰色に変え、屋上の空調機 1 台を +X に 0.7 m 移動します。再読込後の寸法、再出力した glTF の範囲、外壁テクスチャの色を共通処理で確認します。

## 編集箇所

- [建築形状](build.py)の `shell` は各階と外装、`vault` は天窓、`atrium` は内装、`deck` は展望デッキです。`piers` と `grade` で廊下の高さを調整します。`porte`、`walkway`、`rooftop` は車寄せ、通路と時計、屋上設備と立体文字です。
- [仕上げと UV](maps.py)の `FINISH` と `layouts` が色と領域を定義します。屋根と外壁は各 4096 px、金物と家具は 2048 px、ガラスは 512 px、遠景用の不透明材質は 1024 px 四方です。[Cycles のベイク処理](bake.py)が立ちはぜ、縦リブ、笠木の断面を接線空間の +Y 法線に変換します。色むら、目地、粒子、粗さ、金属度、局所的な AO と夜間の発光は数値から生成します。
- LOD1 は大きな立体文字と座席の列を残し、双眼鏡や階段の細い支柱を省きます。LOD2 は外形と窓の奥の壁を残します。LOD3 は窓と発光を含む単一の不透明材質を使います。

## Blender 5.3.1 での確認結果

`terminal-v5` の自動検査結果は [qa.json](qa.json) に保存しています。編集前後ともエラー、警告、開放境界辺はすべて 0 件です。glTF の全プリミティブに接線があります。Blender の書き出し時には複数の画像ノードからサンプラーを選ぶ旨の警告が出ます。出力側では全 LOD の拡大フィルターが 9729、縮小フィルターが 9987 で一致しました。

| LOD | 三角形 | glTF 頂点 | プリミティブ | 材質 |
|---|---:|---:|---:|---:|
| 0 | 84,528 | 160,987 | 52 | 4 |
| 1 | 31,348 | 59,886 | 48 | 4 |
| 2 | 5,584 | 10,984 | 32 | 4 |
| 3 | 568 | 1,136 | 1 | 1 |

## 写真との照合と検査範囲

- [駐車場からの外観](https://www.amaretter.com/Photo/air/airplane/other-apo/noto/ntq-noto1-9542nx-dai.jpg)を参考に、色付きの標柱を東西の 2 組に分けました。時計の四面には数字を描き、上に細い尖塔を付けています。車寄せは濃い茶色の軒裏と、コンクリート柱から四方に広がる鋼製の方杖で構成しています。
- 通路のステンレス柱は粗さ約 0.28、金属度約 0.85 です。通路の照明はトラス下の器具に移し、柱と自動ドアの安全帯の発光をなくしました。屋上の和文・英文の切り文字は正面だけを発光させます。LOD0・1 の glTF で各三角形の重心に対応する発光画像の画素を検査し、通路のガラスとトラスでは各辺の実長と UV 長の比を照合します。
- 天窓のエプロン側に太陽光パネルを並べ、空調機は小型の 3 台に変更しました。パネルの割り付けと設備の寸法・台数は推定です。LOD2 の天窓は弓形の断面を閉じ、LOD3 は折板の山形を残して淡い緑の屋根から細かな立ちはぜの法線を省きました。
- 展望デッキは風防の上半分を建物側に傾け、双眼鏡の台座と子ども用の踏み台、白いタイルの柱を加えました。吹き抜けには波形の木製ルーバーとピンクの座面のベンチ 3 台を設け、待合室の照明は白い天井面に埋め込みました。[チェックインカウンターの写真](https://www.amaretter.com/Photo/air/airplane/other-apo/noto/ntq-noto4-9519nx-dai.jpg)に合わせて青と白の帯を加えました。

Blender のファイルブラウザーがホームディレクトリを記憶するため、保存前に表示先を相対パスに戻します。出力と編集用コピーを展開し、個人ディレクトリとローカルフォントへのパスが残っていないことを確認しました。

`terminal-v5` では [検査結果](qa.json)に記録したとおり、編集前後の全 LOD で両廊下の床上面は 4.00 m、支点との最大誤差は約 0.0000011 m でした。これは指定座標に対するモデルの誤差です。現地での測量精度を表すものではありません。

`review/review.png`、`review/lods.png`、`details/closeups.png` を目視し、天窓の側面が閉じていること、遠景でも車寄せの山形が残ること、夜のエプロン側に和文看板の発光が見えないことを確認しました。駐車場側の夜景ではトラスの下に照明が並び、柱は暗い金属のままです。実写より通路の路面は暗めです。周辺の駐車場灯や路面はこの施設に含めておらず、両シミュレーターでの照度と反射の見え方は未確認です。
