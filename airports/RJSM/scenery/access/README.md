# 三沢空港の進入路と第2駐車場

候補 E の出力名は A01。旅客棟 n、付属棟 C、地表 F02 は変更しない。独立した常設用レイヤーで、空港の誘導線、既定道路網、車両経路、除外領域は変更しない。

## 配置の根拠

2026年12月30日参照。[空港公式案内](https://misawa-airport.co.jp/access/parking/)では普通車約200台の第2は公道側の専用出入口から利用する。第1とは公道と周回路入口を経由して接続する。[第2入口の写真](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/images/12_parking2_1.jpg)と[看板の写真](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/images/12_parking2_2.jpg)を参考に、門の袖壁、縦看板、横断排水溝、植栽、表面の色むらを作成した。撮影時期は不明。看板の文字を自前で組み、標章は省いた。第1の看板を仮置きした B と比較して C で専用モデル、D で文字の見切れ、E で公道との干渉を修正した。

[地理院の航空写真](https://maps.gsi.go.jp/#18/40.69554/141.38876/&base=seamlessphoto)を旅客棟座標へ回転し、南の交差点、車列、庁舎と貨物棟の屋根を基準にした。第2の従来の概略範囲には従業員駐車場が含まれていた。今回の第2は南西端を (60, −157) m、長辺を +X から反時計回り25度とし、約116×64 m の輪郭を一部切り欠いた。E は公道から塀を離すため D より北へ5 m移動した。航空写真の車列から通路を推定し、舗装と砂利状の地面を分けた。写真では明瞭な白線を確認できないため200台分の区画線は描いていない。従業員用は別レイヤー。東の進入路は貨物棟前までとし、公道への通り抜けは想定しない。西の車庫群と庁舎前は周回路の西端と接続した。道路幅、塗装、舗装材、植栽、灯具と夜間の明るさは推定。航空写真は外形照合だけに使用した。

[工事案内](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/pdf/202607construction_notice.pdf)の2026年7月6日から2027年3月下旬ごろまでの到着側横断歩道の閉鎖、施工範囲、東の臨時駐車場は含めていない。試写は常設想定。工事期間の再現には F02 側の CrossArrival の選択を別途調整する。

## 候補 E の検査

- work/access/e/plan.png の灰色は既存地表、濃い灰色は道路、茶色は第2の駐車面、橙色は経路の確認点。audit.py は F02 の Loop、Access、P1 の GLB と地表 F の同名 GLB の SHA-256 一致を確認し、実際の三角形から道路面を合成する。路面を周囲から1.55 mずつ縮めても15点が同じ領域に含まれた。第1の歩道、エプロンを経路に含めていない。追加基層同士の重複は0 m²、F02 の3面との重複は 1.4×10⁻¹³ m² 未満。車の旋回半径、進行方向やシム内交通の検証は別途必要。
- survey.json は[地理院標高 API](https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php?lon=141.387777&lat=40.696502&outtype=JSON)の180点。旅客棟座標で x を列、y を行とする標高 m。補間値は旅客棟進入路24.71〜28.00 m、第2通路24.20〜26.93 m。入口の壁脚は4点で最低約0.55 m地中。西端の WestGarage、WestUtility は粗い格子で基準面より最大1.22、1.41 m高く、C の四隅の個別取得値との差が大きい。試写では棟周囲の一部の格子点を接地高に合わせた。補正値は出力しない。現地形を保つ投影方式のため、シムで扉の埋没、勾配、壁脚と排水溝を確認する。
- 昼夜の oblique、approach、gate、cargo、west、distant で確認。F の地表を F02 の選択に合わせて再分割し、旅客棟側の重複する誘導面を省いた。背景の草地、エプロン、補助光は試写限定。周辺市街地と公道端から先は既定景観に依存する。遠景は接続の確認用で、実機 LOD 切替や光量の確認は未実施。
- 16投影面、885三角形、152ポリゴン、58配置。保存後の検査で投影面に基礎なしと UV 反復の警告が各16件。門と看板は4 LOD で356、220、116、60三角形、警告なし。DSF の分割数を128から256に変更した。全層統合後の最大座標差は約1.39 cm。通常の glTF で接線、法線、UV、三角形数を検査した。MSFS SDK ビルドと両シムの実機確認は未実施。

## 出力の選択

work/access/e/native-road/payload を優先。公道を既定のまま残す14面の候補。switch.json は接続部の両端を経度、緯度順で記録する。開口幅は周回路側約19.66 m、第2側約8.37 m。既定環境の俯瞰画像だけでは道路端の座標が確定できない。両シムで隙間と重複を調べ、必要な場合だけ with-road/payload の16面を比較する。後者は公道舗装と白線を含み、道路両端は network.json に示した区切りで止まる。両方を同時に有効にしない。既定道路の削除や除外は行わない。

XP12 は payload/xp 以下の独立した試験パッケージ。MSFS は payload/project と maps、projected、street.json、export_projected.py 等の変換入力。既存の地表出力と同様に Windows の SDK 環境で変換が必要。MSFS では Tree、Hedge、Lamp の GUID を F02 から参照するので植栽を含む F02 と組み合わせる。F02 の植栽なし構成では流用した植栽の参照を外す必要がある。第2入口は独自 GUID。A01 は施設を除外しないので両端の既定舗装、建物、樹木との重複確認を優先する。

## 再生成

リポジトリのルートから未使用の出力先を指定する。先に[地表FとF02](../ground/README.md)を生成する。共通の看板用フォントと F の素材を使い、audit と handoff は植栽付き F02 の payload を参照する。試写が必要な場合だけ --models-only を外し、付属棟 C と旅客棟 n または RJSM_TERMINAL を用意する。

```sh
g=airports/RJSM/scenery/access
r=airports/RJSM/work/access/e
d="${DSFTOOL:?DSFTool のパスを指定してください}"
b=/Applications/Blender.app/Contents/MacOS/Blender
uv run "$g/access.py" "$r" "$d"
"$b" -b --factory-startup -t 6 --python-exit-code 1 -P "$g/views.py" -- "$r" --models-only
"$b" -b "$r/projection.blend" --python-exit-code 1 -P "$g/inspect_access.py"
uv run python airports/RJSM/scenery/ground/verify.py "$r"
uv run "$g/audit.py" "$r"
uv run python "$g/handoff.py" "$r" --dsftool "$d"
uv run python "$g/handoff.py" "$r" --dsftool "$d" --public-road
```


MSFS は新規生成した payload のみを使う。両区画とも RJSM 直下の共通 export_projected.py をコピーする。Windows 側では Blender の --factory-startup --python-exit-code 1 -P payload/export_projected.py で通常の GLB を先に読み、続いて Asobo を有効化する。旧出力先のスクリプトを再利用しない。自動の --probe は標準 glTF の検査に限る。
