# 能登空港の施設計画

8施設のモデル生成処理と施設ごとの固定 GUID、配置座標を登録しました。[Windows での再生成手順](../README.md)を参照してください。シミュレーターでの配置は未検証です。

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

MSFS 2024 では滑走路本体を残し、搭乗橋を含む統合時に[誘導路と駐機位置](jetway/README.md#msfs-2024-の誘導路と駐機位置)を置き換えます。誘導路の灯火と路面の見え方は未検証です。既定建物の除外範囲、搭乗橋の置換、接地、昼夜の見え方、LOD の切り替え、描画負荷は両シミュレーターで未検証です。
