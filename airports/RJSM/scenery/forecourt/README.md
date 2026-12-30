# 三沢空港　東側バス乗り場　候補D

2026年12月30日 JST。民航の車寄せから東へ続く区画だけを作成。旅客棟u、F02、A01、付属棟Cの入力とシム側の既定施設は変更しない。全点を個別に試せる。初期状態は全点無効。

## 実景と制作判断

[空港公式のバス案内](https://misawa-airport.co.jp/access/bus/) で、建物を出て左がコミュニティバスの乗り場。[連絡バスの写真](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/images/20_bus_img5.jpg)、[標柱の写真](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/images/20_bus_img6.jpg)、[みーばす乗り場](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/images/mibus_noriba.jpg) を参照した。撮影日不明。茶色の二脚標柱、曲面で折り返す片持ち屋根、細長い灯具、白い下板と灰色の上板、赤い舗装と明るい帯を観察。乗り場の標柱数や共用関係は不明で、写真に共通する1基のみ。文字とピクトグラムは自作した。掲示欄は文字量だけを表す模様で、運行情報を記載していない。

[タクシー案内](https://misawa-airport.co.jp/access/taxi/) から乗り場の存在は分かるが案内板の意匠が不明。道路の文字、工事仮設、実車、投光柱、標識、動的照明は含めない。A01には第2入口の看板があり重ねない。エプロン側は既定灯火、車両動線と橋を優先する。

| 試験順 | 部品 | 再現と仮定 |
|---|---|---|
| 1 | BusPost | 高さ約2.16 m。標柱の向きは歩道からの見通しで推定 |
| 2 | BusRoof | 長さ16 m、支柱6本、灯具5本。柱間と照度は推定。既存壁と脚が重なる場合は外す |
| 3 | BusPlatform | 幅約2.94 m、長さ16.56 m。硬い平面なので段差や埋まりを現地形で確認できる場合だけ使う |
| 4 | BusScreen | 高さ2.48 m、長さ16 mの目隠し。既定壁のある環境では使わない |

配置は旅客棟原点のローカルmで推定し、固定GUIDとWGS84の配置値を各 manifest.json に記録。単独原点・4 LOD・各1材質。画像は1024角の色、粗さ、金属度、法線、発光。法線は作業用 +Y。出力側で各シムの規約に変換する。各部品の blend と textures をペアで使用し、probe は標準glTF検査専用とする。

## 試写と検査

Aの標柱は下段の掲示が白く、Bで線と掲示量を補った。Cで床を西に延ばし、縁石との重なりを解消。DはCと同形状で、非表示だった各LODを検査前に表示してワールド座標を更新した。16件の自動QAでエラー・警告なし。総三角形数は 5220 / 1848 / 804 / 240。標準glTFで全プリミティブのUV・接線・法線と材質を検査した。粗さと金属度を結合する際のサンプラー警告あり。両画像は同一の補間とUVを使用。

全LODの外接矩形で、旅客棟歩道と床の水平隙間は2 cm、F02縁石と床は4.93 cm。付属棟まで29.71 m以上、A01の貨物側等の進入舗装まで6.97 m以上。車道側を y ≤ −21.2 m と仮定した区間で床まで約49 cm、上屋まで約56 cm。実車の旋回・ミラー・既定壁と車両・高さ・降雪・シム内LODは未検証。上屋と床の間には標柱と支柱を置く。歩行者が通る帯に既定の壁が残る場合は設置を見送る。F02の歩道に合わせた比較用高さ、地形の平滑化、照明は試写限定。

## XP04 の再生成

XP12専用。候補Dの生成時に [build.py](build.py) の `--xp04` を指定すると、BusRoof の支柱・脚金具・リブ・曲面を車道側へ12 cm寄せ、平屋根と腕、継ぎ目の後端を同量短縮する。軒先、灯具、標柱、各施設の原点とGUIDは維持する。MSFSや候補Dにはこの引数を付けない。

リポジトリ直下で実行する。空の作業先を新設し、過去の作業用モデル・既定シムのデータを読まない。フォントが手元にある場合は [フォント設定](../ground/README.md) に従って RJSM_NOTO_JP を指定できる。

~~~sh
(
set -eu
g=airports/RJSM/scenery/forecourt
r=airports/RJSM/work/forecourt/xp04-new
b=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p "$(dirname "$r")"
mkdir "$r"
uv run --no-project python airports/RJSM/scenery/ground/rjsm_inputs.py
uv run "$g/textures.py" "$r"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- --xp04 "$r"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/inspect_all.py" -- "$r"
)
~~~

出力担当には BusRoof/RJSM_BusRoof.blend と BusRoof/textures、[屋根の設定](BusRoof/manifest.json)を渡す。標柱は同じ作業先の BusPost と[標柱の設定](BusPost/manifest.json)を使う。BusPlatform と BusScreen は生成しても配置しない。地表はXP03のF02の中央破線だけを維持し、A01は外す。既定壁・植生・住宅の除外や発光の追加はない。出力先の summary.json と各部品の qa.json で4段階のLODを確認する。試験用の固定済みXP04を上書きしない。

## 候補Dの再生成

合成試写の参照先は[地表の入力設定](../ground/README.md)で変更できる。

ルートから未使用の作業先を指定。NotoSansJP.ttf は初回に下記の手順で用意する。試写は work/terminal/u、work/annexes/c、work/ground/f と work/access/e の確認用メッシュを読む。F02+A01全景での幾何比較用で、シム別の選択状態を示さない。

~~~sh
g=airports/RJSM/scenery/forecourt
r=airports/RJSM/work/forecourt/review01
b=/Applications/Blender.app/Contents/MacOS/Blender
uv run --no-project python airports/RJSM/scenery/ground/rjsm_inputs.py
uv run "$g/textures.py" "$r"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$r"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/inspect_all.py" -- "$r"
# 離隔検査だけは、先に地表Fと進入路Eを生成する。
uv run "$g/audit.py" "$r"
# 任意の合成試写。地表と建物を用意してから実行する。
# "$b" -b --factory-startup -t 6 --python-exit-code 1 -P "$g/views.py" -- "$r"
~~~

selection.json は初期無効の配置と離隔、summary.json は各LODの検査値。wide と wide-before は有無の比較、queue、post、road は歩道、標柱、車路側の視点。各夜景に -night を付けた。既定シム比較記録はローカルのみ。
