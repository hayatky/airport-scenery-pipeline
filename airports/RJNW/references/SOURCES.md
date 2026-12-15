# 能登空港の配置・建築資料

2026年12月16日（日本時間）に参照した資料と、[座標表](../scenery/coords.json)の読み方を記します。航空図や写真は形状と配置の照合に使い、画像や本文は収録していません。座標はシーナリー制作用で、航法には使用できません。

## 空港の基準点とシミュレーターの配置

- 国土交通省航空局 [AIP Japan, RJNW（非公式ミラー）](https://nagodede.github.io/aip/japan/documents/RJNW_full.pdf) の AD 2.2 から空港標点と空港標高、AD 2.8 からスポット1〜4の INS 座標、AD 2.12 から滑走路両端の座標・標高・真方位を採りました。ADC-1（2024年12月26日発効）で施設の位置関係とエプロン寸法を照合しました。最新の改訂状況は未確認です。
- 度分秒を十進度に変換した値を `aip` に、滑走路両端から WGS84 楕円体上で求めた距離と初期方位を `derived_from_thresholds` に記録しました。INS 座標は駐機位置の基準で、搭乗橋の接続位置には使いません。
- X-Plane 12 の Global Airports にある RJNW の apt.dat（行種別 1500）に由来する支点2か所を、提供された値に基づいて `xplane12` に記録しました。インストール環境のバージョン、DSF 内の搭乗橋数、現地の回転中心との一致は未確認です。

## 航空写真から推定した値

出典は国土地理院の[地理院地図（全国最新写真）](https://maps.gsi.go.jp/#18/37.295226/136.957302/&base=seamlessphoto&ls=seamlessphoto&disp=1)です。[地理院タイル](https://maps.gsi.go.jp/development/ichiran.html)の seamlessphoto、ズーム18、X 230799〜230810、Y 101762〜101768 の84枚を北が上になるように結合し、Web メルカトルの画素座標から緯度経度を求めました。地上では約0.475 m/画素です。[西端](https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/18/230797/101769.jpg)と[東端](https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/18/230812/101763.jpg)の写真でも滑走路末端を照合しました。

写真上のエプロンは約200.11 × 90.05 m で、ADC の寸法との差は約0.11 m と0.05 m です。四隅の公示座標がなく、位置の誤差は未確定です。屋根の張り出しや影によって建物中心が数 m ずれる可能性があります。撮影時期は未確認で、地震による変位も補正していません。高さは造形の仮定です。

## 建築と施設の用途

- 石川県の[能登空港の建築紹介](https://www.pref.ishikawa.lg.jp/eizen/noto/airport/airport.html)と[営繕資料（誌面50ページ）](https://www.pref.ishikawa.lg.jp/eizen/tsuchioto/documents/tsuchioto4_50.pdf)で旅客棟の外観、吹き抜け、内装を確認しました。
- 石川県の[空港脱炭素化推進計画](https://www.pref.ishikawa.lg.jp/shink/kuukou-k/documents/datsutanso_keikaku.pdf)の4〜5ページを施設用途と庁舎・塔の関係の参考にしました。延床面積は屋根の投影面積と区別します。
- [のと里山空港の館内案内](https://www.noto-airport.jp/facilities/)を各階の用途と動線の参考にしました。
- Wikimedia Commons の[搭乗橋側](https://commons.wikimedia.org/wiki/File:Noto_Airport_2.jpg)、[正面](https://commons.wikimedia.org/wiki/File:Noto_Airport_20160528.jpg)、[夜間の駐車場](https://commons.wikimedia.org/wiki/File:Noto_Airport_2024-02-16(3)_as.jpg)を外観の比較に使いました。撮影者と利用条件は各リンク先に記載されています。
