# 三沢の民航地区地表　候補F

## 既存の作業データを使わずに生成する

空の作業先で実行する。既存の F と同じ場所への再生成は避ける。DSFTOOL に外部の DSFTool の実行ファイルを絶対パスで指定する。看板と標柱は [Noto Sans JP](https://github.com/google/fonts/tree/295d98a7a0c17c68f1341eaeea354e7960ea70d3/ofl/notosansjp) の固定コミットを使う。初回だけ rjsm_inputs.py を明示実行して取得する。既存ファイルは上書きしない。オフラインでは RJSM_NOTO_JP で同じファイルを指定できる。いずれも SHA-256 を照合し、フォントは出力に含めない。

~~~sh
g=airports/RJSM/scenery/ground
r=airports/RJSM/work/ground/f
b=/Applications/Blender.app/Contents/MacOS/Blender
uv run --no-project python "$g/rjsm_inputs.py"
uv run "$g/generate.py" "$r" --dsftool "${DSFTOOL:?DSFTool のパスを指定してください}"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/preview.py" -- "$r" --models-only
"$b" -b --factory-startup "$r/projection.blend" --python-exit-code 1 -P "$g/inspect_layers.py"
uv run python "$g/verify.py" "$r"
uv run python -m airports.RJSM.export_furniture ground-f02 --dsftool "$DSFTOOL" --blender "$b"
~~~

地表F → 植栽を含むF02 → A01の順で生成する。F02の共通CLIはリポジトリ内の work/ground/f を直接読む。既存の出力名を再利用せず、別名にした場合は RJSM_F02_PAYLOAD に新しい payload を指定する。地表担当のスクリプトでは RJSM_WORK_ROOT で work の参照元を変更できる。共通CLIにはこの設定が及ばないため、F02を含む一括再生成は作業データを含まない別のソースコピーで行う。F02全体は変換検査用。XP既定P1との併用を意味しない。

モデルだけなら旅客棟は不要。試写と接合検査を行うときは --models-only を旅客棟の blend パスに置き換える。各区画の views.py で旅客棟を指定するには RJSM_TERMINAL、エプロンのXP用比較には RJSM_XP_TERMINAL を使う。未指定時は各候補の当初の試写先を参照する。

[空港公式の俯瞰写真](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/images/12_parkingarea_key.jpg)と[入口の写真](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/images/12_parking1_2.jpg)を参考に、二重区画線、道路補修跡、側溝、白柵手前の生垣・剪定木、街灯、入口看板を追加しました。撮影日、樹種、照度、点字ブロック・切り下げの実寸は未確認です。看板の画像生成にはハッシュを照合した NotoSansJP.ttf を使い、フォント本体を同梱しません。

- 試作Jの歩道（X±33 m）を避け、縁のY−20.864 mから車道まで長さ1.086 mの傾斜部を設けました。警告ブロックと柱脚の最小水平離隔は0.225 m。試写だけで歩道前の標高格子2行の中央付近を建物の接地面に合わせ、背景地形と反射光用の照明を加えました。実機の地形は変更しません。
- work/ground/f/ に昼・薄暮と検査結果があります。配列形式はDと同じで、既定では全件無効です。Lamp、Tree、Hedge、ParkingSign、Rampが増えました。立体Rampを使う場合は横断帯の歩道材のうち傾斜部に重なる平面を外します。実際の採用前にシム側の高さを測定してください。横断帯・停止線は個別に切り替えます。
- 立体7種類のLOD0〜3はprojection.blendのStreet_*とFurnitureにあります。WaveRailとKerbBlockのLOD0は従来のFurnitureに保持。各GLBはLOD0のみ。検査は保存後にレイヤー・LOD単位で実施し57件でエラーなし。平面の基礎30件と繰り返しUV31件は警告。地表のDSF読み戻しは30レイヤー901ポリゴン、最大差0.0164 m。標準投影GLBは45点。実機、正式なLOD切替と動的照明は未検証です。

---

# 三沢の民航地区地表　候補D

[空港全体の配置](../../layout.json)を変更せず、旅客棟の底面中心と真方位005°を使用しました。作業先は `airports/RJSM/work/ground/d/` です。初回AとDの同一カメラは `cockpit.png` と `curb.png`。Dの追加視点は `stand2.png`、`departure.png`、`arrival.png`、`overview.png`、`p1.png` です。旅客棟は試写時だけ別担当の作業ファイル（Aはd、Dはf）のLOD0をリンクしました。地表データには含みません。

## 形と資料

- [国交省の写真](https://www.pa.thr.mlit.go.jp/hachinohe/030/020/050/Ph6DSC01606.JPG)を参考にコンクリート目地、黒縁の黄線と停止標示、搭乗橋側の赤い斜線を作成しました。目地間隔5 m、各スポットの停止標示2本、カーブ、サービス車線は試作用の推定です。公示エプロン180×130 mに対して外周の舗装を含む写真推定範囲は192×149 mです。
- [空港公式の写真](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/images/12_parking1_1.jpg)と[工事図](https://misawa-airport.co.jp/wp-content/themes/misawa-airport/pdf/202607construction_notice.pdf)を照合し、波形柵、低い縁石、芝帯、2本の横断歩道を配置。工事中の到着側は CrossArrival で分離しました。第1駐車場の普通車283・車椅子用5・大型5台と区画寸法は[東京航空局](https://www.cab.mlit.go.jp/tcab/files/20241029_misawakoubo3.pdf)によります。区画の並び、点字ブロック、排水溝、縁石高13.5 cmは推定です。写真の撮影日は不明です。
- 2026年12月30日に[地理院標高API](https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php?lon=141.387777&lat=40.696502&outtype=JSON)から得た駐車場周辺28点（27.3〜30.2 m）と旅客棟・エプロン中央の値を site.json に記録。Aで一部埋没した区画線をB以降は舗装と同じ三角形格子に分割しました。Cで縁石表示の変更中に後続の横断帯が地形に追従しなかったため、Dでは処理対象を先に確定し、高さを自動検査しました。試写用標高は実機への固定標高に使いません。

## 再生成

リポジトリ直下から未使用の出力先を指定します。DSFToolはローカルの実行ファイルに合わせます。旅客棟の引数を省くと地表だけで試写できます。

```sh
g=airports/RJSM/scenery/ground
r=airports/RJSM/work/ground/review01
b=/Applications/Blender.app/Contents/MacOS/Blender
uv run "$g/generate.py" "$r" --dsftool "$DSFTOOL"
"$b" -b -t 5 --factory-startup --python-exit-code 1 -P "$g/preview.py" -- "$r" airports/RJSM/work/terminal/f/RJSM_Terminal.blend
"$b" -b --factory-startup "$r/projection.blend" --python-exit-code 1 -P "$g/inspect_layers.py"
uv run python "$g/verify.py" "$r"
```

## 出力と確認範囲

1. すべて初期状態は採用保留です。ground.geojson はWGS84の経度・緯度順。A8、Spine、Lead1〜3、Stop1〜3、BridgePaint、ServiceLinesは別々に選択します。既定の誘導路、標示、機種別の前脚位置、搭乗橋との整合を確認するまで有効にしません。停止標示は駐機位置の登録を伴いません。
2. X-Plane 12向けは xp/ 配下の各フォルダーが独立した[地形追従ポリゴン](https://developer.x-plane.com/article/draped-polygon-polfac-file-format-specification/)とDSFです。BaseColorのみを使用。細線の座標量子化による頂点重複を抑えるため分割数を32から128に変更。27レイヤー591ポリゴン、2,727頂点を逆変換して最大差0.0165 m未満。実景に対する精度は別です。
3. MSFS 2024向けは projected/ の平面GLBと projected.json を[ProjectedMesh](https://docs.flightsimulator.com/msfs2024/flighting/content-configuration/environment/scenery-objects/scenery-xml-properties/)の制作入力にします。配置は旅客棟中心、GLBの−Zが真方位005°。priorityの大きい標示を後に描く想定です。39点、2,192三角形、3,319頂点。接線・法線・UVと平面性を検査しました。SDK用の変換・ビルドと方位補正の確認は未実施です。
4. 立体の縁石220個と波形柵54枚は KerbBlock.glb、WaveRail.glb、furniture.json で別渡しします。各位置で地面に接地させます。立体縁石採用時は平面のKerbを外します。両シムとも立体物の正式出力、既定施設との干渉、昼夜・積雪、性能は未検証です。
5. projection.blend は投影用の編集データです。初回は全体を建物1棟として検査し11材質で上限超過。Dでは出力単位の27レイヤーと立体物を保存後に再読込し、tools/inspect_asset.py の building 基準で各1〜3材質、エラー0件。基礎のない平面27件と繰り返しUV28件の警告があります。建物用の全LOD検査は実施していません。CLIの結果は layers.json、verify.json、各ログを参照してください。

RJSM-ground-01、Mac、GPT-6.3 Astra Medium、2026-12-30 01:52:10〜01:58:48 JST。実作業と総経過は約6分38秒、長時間レンダリング待ち0分、使用量不明。全体6時間の並行区間です。`uv run --no-project python tools/check_airports.py`、`uv run ruff check .`、`uv run ruff format --check .`、`uv run pytest -q`（220件）が成功しました。
