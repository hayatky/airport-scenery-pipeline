# 三沢空港旅客棟　共通試験候補 u

[空の作業先から共通uを生成し、検査・編集する手順とXP専用入力](REPRODUCE.md)

2026-12-30 JST。qを固定し、外観と受取所の材質を更新した。新候補は空港直下の work/terminal/u/RJSM_Terminal.blend と textures 一式。共通の開口、固定通路、地表と歩道の位置、灯具中心、GUIDを維持。実機未確認。q以前の記録と共通再生成手順は後段に残した。出力は必ず未使用のフォルダーに行う。

## 比較して選んだ表現

- [県の空港紹介](https://aomori-tourism.com/access/detail_2698.html) と [2022年の道路側・屋上の写真](https://tanukineko.net/archives/128291) では、白い壁面に細い目地が見える。隅や庇に強い錆や汚れを描く根拠は乏しい。長い壁の面を分けて画像を繰り返し、目地の色と法線を揃えた。弱い雨筋、柱脚下端の汚れ、窓の汚れは材質の推定表現。個々の汚れや割付寸法は未測定。LOD0で庇の照明枠、柱脚の金物、屋上ハッチ・アンテナの足元、塔屋の笠木を追加。設備の詳細は推定。車両、広告、季節の積雪は含めていない。
- 正面の窓枠の奥行きを170から204 mmにし、ガラスを57 mm奥に寄せた。道路側には押縁と水切りを追加。外窓のアルファを23から中央約43、端約62へ変更し、内窓は23を維持した。外窓の粗さは中央で約24/255。各数値は画像値。昼の見上げでガラスと框を見分けやすく、夜も桃色と青の座席が見える。道路側の文字は奥行き131から164 mmに変更し、側面の発光を外した。外壁の階段棟と屋上の手すり、窓の反射量は写真と差がある。
- rは照り返しを表す板が昼に青く見えたため不採用。uでは庇の前面自体に明かりを描き、軒裏とエプロン側は個別に減衰を設定。操縦席相当と地上目線で光源・空・間接光を除いた発光画像のみを比較した。8ビットのグレー平均でq→uはエプロン庇裏69.55→70.18、柱64.00→64.00、道路側軒先81.75→51.59、待合窓87.11→79.24。範囲は u/measure.py に記録。物理的な照度ではない。[夜の機窓写真](https://naogoo.net/2026/01/02/20251231%E3%80%80jal158%E3%80%801/) と比べ西側の明るい帯を維持。写真より点灯する待合窓が多く、灯具の個別制御はない。
- [公式の受取所写真](https://misawa-airport.co.jp/flight-arrival/) を参照。床の粗さの平均は47.63から31.63、側板の金属度は0から174、粗さは205.32から88.47に変更。sは側板の縦方向の反射が区切れていた。uは側面だけ法線をつなぎ、上下の縁を別の金属仕上げに戻した。床の光沢差は試写では小さく、実際の映り込みはシムの環境反射に依存する。
- work/terminal/u の day.jpg と night.jpg は同じカメラと露出で左q、右u。emission.jpg は発光画像のみ。revision.jpg はrとu。metal.jpg 最下段はsとu。review.jpg は面向き、チェッカー、ワイヤー。lod.jpg は強制切替。写真比較は local-only/terminal/real-u.jpg のみ。視点は写真からの近似。屋上機器と外壁の細部はLOD2以遠で省略する。

## 検査と画像予算

- 画像PBRは2材質、Trim 2048角とGlass 512角に各5画像を維持。PNG合計は11,696,782→11,616,075バイト。元のチャンネル構成で展開すると47 MiB、全てRGBA8と仮定すると85 MiB。ミップマップ、シム固有の圧縮、VRAM実測を含まない。qから画像数・解像度の増加なし。実機での昼間の発光、透過順、反射、負荷は未検証。
- 全LODの三角形数は113062 / 34030 / 4914 / 594。LOD0の標準glTFは229942頂点、489プリミティブ。元のuと別フォルダーに移したedit-uで厳格QAが全段階エラー・警告なし。窓枠奥行き0.204→0.2448 m、屋上Iを0.25 m上げ、外装帯のUVを暗い金属へU方向0.25移動。保存と再読込後、再出力したglTFの位置・UVと相対画像参照を検査。regenerate-uで再生成し、10画像と4段階のglTFバイナリが一致。qとuで歩道と固定通路・接続部の頂点座標差0。
- 共通モデルを新規生成する手順は下の「再生成」を使う。追加の試写名は street-day edge-day front-day frame-day ramp-day plant-day belt-day polish-day street-night edge-night glass-night。発光画像のみの試写は emission.py に front-raw angle-raw street-raw edge-raw glass-raw を渡す。編集試験は edit- で始まる別フォルダーにblendとtexturesを複製し、edit_check.py の write、verify を別プロセスで実行。両方を export_probe.py で書き出して report.py に未編集のフォルダーを渡す。

---

# 三沢空港旅客棟　共通試験候補 q

2026-12-30 02:14〜02:23 JST。nのモデル・画像・GUIDを固定し、内装を更新した。作業中の長いレンダー待ちなし。使用量不明。試験候補は空港直下の work/terminal/q/RJSM_Terminal.blend と同階層の textures。生成手順は下の「再生成」と同じで、試写の引数に arch-day claim-day desk-day aisle-day room-day を追加できる。既存の試験出力を上書きしない。

## 写真と見比べた結果

- [三沢空港の到着案内](https://misawa-airport.co.jp/flight-arrival/) の2枚を分け、受取所と出口を別々のカメラで照合した。直線だった荷物搬送面をS字に修正。61枚のゴム板、金属縁、蹴込み、床の緑の帯、荷物案内、出口のガラス、赤いトレー、奥のベンチと天井の照明を加えた。oの試写では出口手前で床材が切り替わる位置が早く、pでは案内板の脚が搬送面上にあった。qで床の切替を扉へ寄せ、案内脚を床に移した。側面の金属感、帯の連続性、床反射は写真より弱い。搬送面の半径、見えない側の経路、案内位置、奥の窓・搬送口の形状は未測定。機構や動作は再現しない。
- [2022年の搭乗記](https://tanukineko.net/archives/128291) と [2024年3月公開の館内写真](https://watabimaruga.hatenablog.com/entry/2024/03/11/170000) のカウンターに合わせ、白い発光帯と濃色の手続案内、背面の青い掲示、吊りモニター、カウンターの透明板、丸い列整理台、天井吹出口と時計を追加。文字や山の図は独自作成。人物、広告、航空会社のロゴや写真は複製していない。
- [八戸港湾・空港整備事務所の施設写真](https://www.pa.thr.mlit.go.jp/hachinohe/030/030/100/20200101200000.html) を見て待合室の中央通路に向く座席列と横向きの列を組み合わせた。背の上端を細め、座面を湾曲させ、桃色と青色の明度、粗さを修正した。色順、脚間隔、列数は推定。写真との比較は local-only/terminal/interior-q.jpg に限定。撮影位置と焦点距離は近似。
- nとの同画角比較は work/terminal/q/before-after.jpg、細部は inside.jpg、面向き・UV・ワイヤーは review.jpg、強制切替は lod.jpg。出口、受付と座席の概形はLOD1に残し、ゴム板や細い見切り、奥の掲示、ベントはLOD0に限定。LOD1の搬送面は遠方から見える直線部のみ。LOD2以降は深部を省略。三角形数は110954、34222、4914、594。n比で+13704、+312、0、0。標準glTFのLOD0は225726頂点、471プリミティブで、実機の負荷は未計測。
- 元のqと別フォルダーでの実編集コピーが全LOD厳格QA通過。窓枠の奥行き、外壁帯の色を選ぶUV、屋上Iの高さの変更を保存・再読込・再出力して照合した。別の空ディレクトリで画像生成からやり直し、10画像のSHA-256と各LODの標準glTFのbinが全て一致した。歩道の領域検査はnと同一。固定通路Y15〜45、開口X22、床Z4.50を維持した。公式SDK・実機は未確認。

---

# 三沢空港旅客棟　試験候補 n

2026-12-30 JST。作業開始 01:46:55、n の試写完了 02:13 頃。主試写は約126秒、検査と記録を並行し、長いレンダー待ちのみの時間はなし。GPT-6.3 Astra Medium、使用量不明。試験用の共通 Blender データ。両シムの公式変換、実機での描画順・接地・負荷は未確認。公開用ではない。

## 使う組み合わせ

- 空港直下の `work/terminal/n/RJSM_Terminal.blend` と同階層の `textures/` を一緒に使う。SHA256SUMS にモデルと10画像を記録。GUID・設定はこのフォルダーの manifest.json を維持。f・j は固定。地表側は旅客棟前の4面を除いた F02 に限る。
- 原点は layout.json の主棟中心、真方位005°が +Y、地面が Z=0。固定通路は X=22、Y=15→45、床 Z=4.5 m。可動橋や車両、外部地面を含めていない。通路内の幅1.2 m、床上0.08、0.86、1.85 mを4区間で検査。支点・開口は暫定。
- エプロン側6灯、西側3灯、道路側9灯の灯具中心を lighting.json に記録。下向きの照明を地表側で検討するための推定位置。地表に投影される明かりや追加の平面は含まない。

## 資料と修正

- [空港公式の館内図](https://misawa-airport.co.jp/service/#floor)、[出発](https://misawa-airport.co.jp/flight-departure/)、[到着](https://misawa-airport.co.jp/flight-arrival/)、[送迎デッキ](https://misawa-airport.co.jp/service/deck/) を基に出発側と到着側、レンタカー、保安検査後の待合、デッキの関係を確認。[国交省の施設紹介](https://www.pa.thr.mlit.go.jp/hachinohe/030/030/100/20200101200000.html) と [2022年12月の搭乗記](https://tanukineko.net/archives/128428) で淡い青・桃の連結座席、窓枠、天井照明を照合した。座面を丸め、端の縫い目と表面の粒子、窓の押縁・ゴム・水抜きを追加。座席の列数、向きと間隔は実測していない。
- [同日の館内・屋上写真](https://tanukineko.net/archives/128291) にある白い建屋の壁付け赤文字、給排気口、アンテナ、青いベンチ、受付の天井灯と赤い列整理ベルト、黄色のレンタカー案内を反映。j の独立文字を建屋に取り付け、l の試写で柵と重なった文字と建屋天端を約0.68 m上げた。正面で文字を確認できる。近い斜め下からは屋上が隠れる。排気筒の傾斜、ベンチ数、文字の書体・色、外壁の割付には差がある。写真の雪は対象外。
- [県の観光案内](https://aomori-tourism.com/access/detail_2698.html) で道路側の連窓と看板を照合。ガラスの奥に受付、発券機、案内板、到着口とガラス越しの手荷物受取設備を追加。設備の寸法・表示内容・作動しない自動扉とセンサーは推定。広告やロゴ、人物は使っていない。実景の曲がった手荷物搬送部は直線で簡略化し、受取室の壁面や床は写真より単純。案内モニターは固定表示。文字は手作業の輪郭または macOS のヒラギノから生成。フォントファイルは同梱しない。公開前に字形利用条件を確認する。
- [2025年12月31日の機窓](https://naogoo.net/2026/01/02/20251231%E3%80%80jal158%E3%80%801/) を夜の明暗分布の参考にした。西側と待合の点灯域、消灯窓は参考写真の一時点に基づく。公式画像など撮影日不明の資料を含み、現況の寸法、照度や点灯時刻は未確定。画像の転載・貼付けなし。写真比較は空港の local-only/terminal/roof-lobby.jpg と photo-n.jpg に限定。写真と視点は目視で近似し、カメラは未較正。

## 地表 F02 との接合

歩道の上面を分割し、同じ頂点で4領域を構成した。地表 F の 300 mm 単位のUVを旅客棟のアトラスへ変換し、警告は5列×5列の点、誘導は4本の線を1単位として再作画。両側とも X 中心は ±16.65 m。警告は幅2.40 m、Y −20.78〜−20.18、Z 0.129766〜0.128095。誘導は幅0.30 m、Y −20.18〜−15.08、Z 0.128095〜0.113890。歩道全幅は66 m。Y −20.864 の Z 0.130から Y −14.94 の Z 0.1135 へ直線でつなぐ。初回 m で誘導先が窓やマットにぶつかったので扉中心を両方とも誘導軸に合わせ、マットを左右に分けた。写真で正確な位置は確定できない。

4段階の標準glTFからUVと三角形を読み戻し、F02の指定矩形と輪郭差0.01 mm未満、上面の面積重複なし。柱脚との最小X方向余裕は警告0.225 m、誘導1.275 m。試写だけに地表Fの Ramp.glb を X=±16、Y=−21.407 で読み込み、両側とも切り下げ上端と歩道端のYZが一致。join.log、joint.jpg、walk.json を参照。静止画では面の競合を認めず、移動中のちらつきや起伏の影響は実機で要確認。

## 再生成

リポジトリ直下から macOS、Blender 5.3.1 で実行。D には未使用の出力先を指定。生成処理は他の work 成果物や写真を参照しない。

```sh
set -e
B=/Applications/Blender.app/Contents/MacOS/Blender
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
D="$R/work/terminal/new-run"
test ! -e "$D"
uv run --with numpy python "$S/surfaces.py" "$D" /System/Library/Fonts/*W5.ttc
uv run --with shapely --with fonttools python "$S/glyphs.py" "$D" /System/Library/Fonts/*W7.ttc
"$B" -b --factory-startup --python-exit-code 1 -P "$S/build.py" -- "$D"
model="$D/RJSM_Terminal.blend"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P tools/inspect_asset.py -- --all-lods --profile-family showcase_terminal --strict-warnings --output "$D/inspect.json"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P "$R/export_probe.py"
uv run --with shapely python "$S/walk_check.py" "$D" > "$D/walk.json"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P "$S/views.py" -- ramp-day slope-night front-night pent-day door-day ticket-day atrium-day close-day carousel-day
"$B" -b --factory-startup "$model" --python-exit-code 1 -P "$S/emission.py" -- front-raw angle-raw curb-raw room-raw entry-raw
for mode in faces checker wire; do
  "$B" -b --factory-startup "$model" --python-exit-code 1 -P "$S/diagnostics.py" -- "$mode" front-day room-day curb-day ramp-day
done
```

## QA と残件

- n と別フォルダーに複製した edit-n の全4LODが strict でエラー・警告0。全画像が展開先内の相対パス。edit_check.py の write と verify を別プロセスで実行し、再出力した glTF の窓枠奥行き0.17→0.204 m、屋上 I の高さ＋0.25 m、外壁の色を選ぶU座標＋0.75を report.py で照合。n-report.json の before は初期 f。全プリミティブに接線・法線・UVがある。Blender のノードAPI廃止予告、複数テクスチャのサンプラー選択に関するログは残る。標準glTFの各段階にはサンプラー1種。
- before-after.jpg は j と n の同画角。emission.jpg は光源・空・間接光と試写地面を除き発光画像だけを同一露出で表示。light.json に領域を記録。8ビットの平均輝度で庇裏0.09→69.55、軒先0.08→78.15、道路側0.07→66.18。隣の柱63.99→64.00、シャッター49.20→49.21。物理照度ではない。一般の昼夜試写は発光材からの間接光もある。実機の昼間発光と夜間の倍率、ガラス越しの描画順を要確認。
- review.jpg に面向き、UVチェッカー、ワイヤー。detail.jpg に固定通路・待合など。lod.jpg は切替比較。LOD2で扉や座席の細部を省き、LOD3では600三角形以内で歩道を保つため窓とシャッターを帯に集約。近距離で強制表示すると明暗と窓割りが変わる。実機での切替距離は要調整。
- ルートで uv run --no-project python tools/check_airports.py、uv run ruff check .、uv run ruff format --check .、uv run pytest -q が成功。220件通過。配布物の変更なし。両シムの実機確認なし。
