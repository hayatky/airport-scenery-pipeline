# 三沢飛行場の民航側付属棟

候補 C は単独で配置できる6棟。旅客棟 J と地表 F は試写時にだけ読み込む。各棟の原点は主矩形の中心直下、地表面を z=0 とする。棟ごとの manifest.json の GUID は再生成しても維持する。既定建物を確認するまでは全棟を無効にする。

## 根拠と推定範囲

2026年12月30日に[国交省の施設配置図と写真](https://www.pa.thr.mlit.go.jp/hachinohe/030/030/090/20200101201000.html)（2020年9月25日更新）、[三沢市のバリアフリーマップ](https://www.city.misawa.lg.jp/index.cfm/12%2C39251%2Cc%2Chtml/39251/20210330-125447.pdf#page=4)（2021年3月）、[地理院地図の航空写真](https://maps.gsi.go.jp/#18/40.696502/141.387777/&base=seamlessphoto)を照合した。写真の撮影日は未確認。地理院タイルのズーム18で約0.453 m/画素として屋根の外形を概算した。各棟の寸法と位置は測量値ではない。

|識別子|確認した特徴とモデルへの反映|未確認・推定|
|---|---|---|
|Cargo|東の貨物ビル。航空写真の青い長屋根は約130×37画素。北側の突出部を別に作り、庇を含めた屋根を約59×16.8 mに補正した。[国交省写真](https://www.pa.thr.mlit.go.jp/hachinohe/030/030/090/f14_05.jpg)の柱と広い開口を参考にした。|緩い切妻の勾配、外壁色、シャッターの数と割付、庇の奥行き|
|Office|西の東京航空局三沢空港事務所。[空港公式の第1駐車場写真](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/images/12_parking1_2.jpg)と同方向の parking.png、office.png で比較。初案の等間隔の窓を連窓と細窓に変更し、陸屋根の立ち上がり、車庫扉、屋上設備とマストを追加。根拠のない文字は削除した。|エプロン側の開口、屋上設備の細部|
|SmallGarage、WestGarage、WestUtility|庁舎の東の小棟と西の横長・縦長の建物。配置図には電源局舎、医療資器材車庫、除雪車庫、救難照明車庫がある。|個々の用途との対応は未確定。識別子は制作上の呼称。開口と屋根断面を推定した。|
|Service|旅客棟西の細長い棟。北側に西へ張り出す翼を加えた。|用途、外装、開口|

全棟の高さと夜の点灯状態は推定した。夜間の実景写真は未確認。画像は自作の BaseColor、Normal（+Y）、Roughness、Metallic、Emissive。外部写真をテクスチャに使っていない。

dimensions.json は旅客棟座標の x、y、主矩形の幅、奥行き、軒高（m）の順。+Y の真方位は5度。elevations.json は[地理院の標高取得 API](https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php?lon=141.38903664&lat=40.696425&outtype=JSON)から得た中心、局所座標の南西、南東、北東、北西の順の標高（m）。中心に置いたとき、地中へ0.8 m延ばした基礎は四隅の最低標高より全棟で0.4 m以上低い。突出部を含む全面の地形追従やシム上での接地は未確認。

## 再生成と選択

リポジトリのルートで未使用の出力先を指定する。試写には work/ground/f/projection.blend と work/terminal/j/RJSM_Terminal.blend が必要。

```sh
g=airports/RJSM/scenery/annexes
r=airports/RJSM/work/annexes/review01
b=/Applications/Blender.app/Contents/MacOS/Blender
uv run "$g/textures.py" "$r"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$r"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/inspect_all.py" -- "$r"
uv run python "$g/handoff.py" "$r" > "$r/handoff.json"
# 任意の合成試写。地表と建物を用意してから実行する。
# "$b" -b --factory-startup -t 6 --python-exit-code 1 -P "$g/views.py" -- "$r"
uv run python "$g/handoff.py" "$r" --enable Cargo --enable Office > "$r/selected.json"
```

最後の行は2棟を選ぶ例。出力担当はシム別に選択結果を作り、enabled が true の棟だけを渡す。選択ファイル自体に配置処理はない。manifest の相対パスはこのディレクトリ基準。通常の scenery/*/manifest.json 自動探索より一階層深いため、各棟の入力と manifest を明示する。例として Cargo は `--input "$r/Cargo" --manifest "$g/Cargo/manifest.json"` を使う。既定物の除外範囲と重複を各シムで確認する。誘導線、停止位置、搭乗橋の接続情報は含めない。

## 候補 C の検査

Blender 5.3.1 で保存後に開き直し、tools.inspect_asset の厳格検査と標準 glTF の UV、法線、接線、材質を6棟×4段階で確認した。三角形数の合計は近距離から21,684、10,716、2,652、792。各棟の qa.json と全体の summary.json に記録。glTF 変換時に粗さと金属度をまとめる際のサンプラー選択警告が出る。両画像は同じ既定設定。handoff.py では GUID、座標変換、基礎、画像一式、6棟間の平面範囲を検査した。Cargo だけを選ぶ動作も確認した。

work/annexes/c の cockpit、oblique と各 -night の PNG は合成試写。地表 F の投影用メッシュに簡略な起伏を加え、縁石を非表示にし、作業用の舗装と夜間の補助光を加えた。候補 B でエプロンを覆っていた補助地面を修正した。補助光、地面、舗装は付属棟の出力に含まれない。両シムへの変換、実際の夜間照度、既定物との重複、性能は未検証。
