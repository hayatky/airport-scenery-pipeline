# 能登空港の8施設と実機検証

8施設のモデル生成処理と施設ごとの固定 GUID、配置座標を登録しました。[Windows での再生成手順](../README.md)を参照してください。両シミュレーターで8施設の配置を確認しました。各施設の `verified_in_sim` は実機での確認を示し、以下の制約が残ります。

| 施設 | 制作範囲と確認事項 | QA プロファイル |
| --- | --- | --- |
| terminal | 旅客棟の主屋根、中央採光部、車寄せ、館内、駐車場への通路 | showcase_terminal |
| tower | 航空局庁舎と塔。庁舎と塔身の接合部を確認する | tower |
| jetway | スポット3・4の固定廊下、回転部、伸縮部。2基の接続先を個別に照合する | building |
| rescue | 消防庁舎と車庫の開口部 | building |
| cargo | 旅客棟東側の貨物棟候補。庇と建物本体を分ける | building |
| power | 西端の電源施設。初期設定ではガラスなし | building |
| garage | 西側の除雪車庫・倉庫候補。用途を確認する。初期設定ではガラスなし | building |
| hangar | 学園側の格納庫候補。写真上の屋根4区画と実際の棟数を照合する | building |

## 座標と配置

[座標表](coords.json)と[出典・測定方法](../references/SOURCES.md)を参照してください。WGS84 の空港標点（北緯37.2933333°、東経136.9622222°）を共通原点とし、空港標高718 ft（約218.9 m）を高さの基準にします。水平位置は東を +X、北を +Y、高さは上を +Z とし、単位は m です。滑走路07の公示真方位は66.77°、両端から計算した初期方位は66.755°です。

写真から求めた28地点の緯度経度は屋根や部品の中心です。幅方向の真方位は北から時計回りに測り、伸縮部は回転部から機体に向かう方向を採りました。多くの棟で幅方向を66.8°と仮定しています。施設の原点は接地面の中心に置き、モデルの +Y が指す真方位を各マニフェストに記録しています。MSFS の180°補正は出力時だけに適用します。

## 統合前の確認

リポジトリ直下で `uv run --no-project python tools/pipeline.py check --airport RJNW` と `uv run --no-project python tools/pipeline.py plan --airport RJNW` を実行します。両シミュレーターの統合には `--airport-config airports/RJNW/airport.json` と施設ごとの `--asset WORK MANIFEST` を指定し、出力先を分けます。

- X-Plane 12 では `--icao RJNW --package-name RJNW_Noto` を指定します。既定搭乗橋を置換する場合は、使用環境の apt.dat と DSF の両方で2基と確認したうえで `--global-data` と `--expected-jetways 2` を使います。
- MSFS 2024 では `--package rjnw-noto --title "RJNW Noto Satoyama" --creator RJNW` を指定します。

MSFS 2024 では滑走路本体を残し、搭乗橋を含む統合時に[誘導路と駐機位置](jetway/README.md#msfs-2024-の誘導路と駐機位置)を置き換えます。誘導路の灯火と路面の見え方は未検証です。昼夜の俯瞰で明らかな建物の重複はなく、両シミュレーターで2基の搭乗橋が接続しました。X-Plane の静止画では旅客棟の消失は見られませんでした。全フレームの連続性は未判定です。

## MSFS 2024 の夜間表示と搭乗橋の再検証（第3回）

[Windows の手順](../README.md)で全8施設を新しい作業先に生成し、MSFS 用に書き出します。管制塔の天井と操作卓は外装と同じ材質を使っています。生成時に MSFS 用の画像だけに室内用の領域を作り、公式書き出し時に該当部品の UV を移します。以前の画像や `pack_textures.py` 単体の出力に差し替えると対応が崩れます。旅客棟では入口床と車寄せの柱に共通するコンクリート、扉を含む枠、ブラインドなどの発光を変更しました。[SDK 専用の照明](https://docs.flightsimulator.com/msfs2024/flighting/models-and-textures/plugins/light-tools/)は追加していません。舗装への照射は実機で確認が必要です。

各施設の `qa.json` の `msfs_iteration_3` は macOS での検査です。夜景は Cycles で MSFS 用の発光画像、発光倍率、ガラスのアルファ係数を適用した近似です。768×432、8サンプル、同じカメラで撮影した変更前後の画像全体を Pillow の L に変換しました。実機の測定値と直接比較できません。第4回の実機画像では入口の看板と時計を識別できました。

[SDK の IK 例](https://docs.flightsimulator.com/msfs2024/retail/content-configuration/models/model-xml-examples/)は Bone07 から Bone09 までを使い、中間節を X 方向に移動します。RJNW の glTF では上が Y です。[親に対する位置の制約](https://docs.flightsimulator.com/msfs2024/retail/content-configuration/models/model-xml-properties/)を Y の −5〜−1 m として、昇降節を支持部から 3 m 下に置きました。上下各 2 m の可動幅と[車輪間の接地点](https://docs.flightsimulator.com/msfs2024/flighting/models-and-textures/modeling/landscape/jetways/)は維持しています。旧モデルでも LOD0 のタイヤ最下点は基準面上にありました。親と昇降節が同位置だったことが隙間の原因かは未確定です。第4回は GATE 1・2 の両方で Status 7 に到達しました。

## MSFS 2024 の再生成（第4回）

第3回の出力がある場合、Windows で新しい作業先に再生成するのは `jetway` と `tower` のみです。搭乗橋は可動モデルを再出力し、操舵中央での車輪の傾きと接地を確認してください。管制塔は操作盤と座席にも専用の UV 領域を追加したため、第4回の画像とモデルを必ず組み合わせてください。夜間に操作卓の前面と天板、操作盤、座席、赤色障害灯を確認します。第4回の実機検証で赤色障害灯と6画面を識別できました。操作盤と座席は暗く、車輪と影の間には両スポットで隙間が見えました。[測定値と実機画像](../README.md)を参照してください。
