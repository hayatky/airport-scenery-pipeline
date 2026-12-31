# 三沢の遠景建築　前列の比較用外観

民航側から見る外観の候補。既定の建物との重複を避けるため、配置はすべて初期無効。民間区画の配布候補には含めない。内部・用途は再現しない。

## 形の根拠

- [国土地理院 全国最新写真](https://maps.gsi.go.jp/#14/40.70306/141.36833/&base=seamlessphoto)（2026年12月31日参照、各撮影時期不明）。南は約0.91 m/画素で、横約80画素と約64画素の明色の屋根、前縁の弓形の影から二つの規模を仮定した。北は約1.81 m/画素で暗色の小さな曲面を読み取った。航空写真から扉や階数は決められない。
- [東北防衛局の施工紹介 p.17](https://www.mod.go.jp/rdb/tohoku/effort/construction/20210901.pdf#page=17)（2020年11月完成）の三沢の外観から、浅い弓形の棟、淡い側棟と上下二列の窓、奥に入る扉、軒上の突出物を参考にした。[東北のかなめ第8号 p.7](https://www.mod.go.jp/rdb/tohoku/pr/kaname/kaname8.pdf#page=7)（2009年のPDF）でも曲面屋根、矩形の扉枠、低い側棟が見える。後者は濃い色で弓形の面に窓帯があり、曲率も異なる。外観の類型を裏付ける範囲で用いた。**いずれも候補地点と同じ棟かは未確認**。色、窓数、扉幅、高さ、裏面は推定。MainBow は幅を縮め、屋根の起伏を抑えた派生形。
- [東北のかなめ第67号 p.12](https://www.mod.go.jp/rdb/tohoku/pr/kaname/pdf/kaname67.pdf#page=12)（2025年1月）にある緑灰色の正面、深い扉枠、縦目地を北の比較案に使用。同一棟との裏付けはない。写真より屋根頂部が正面から見える。写真・地図・既定データを素材として使っていない。

## 仕様と選択

建物底面中心、+Z上、地面0 m、基礎は約0.9 m下まで。+Yを正面とし真北から時計回りに測る。設計寸法は上限矩形で軒などの出を除く。個別の設置は実機比較後に判断する。

|候補|幅×奥行きの概算|+Y|三角形数 LOD0 / 1 / 2 / 3|
|---|---|---|---|
|MainArc|72×58 m|005°|6204 / 3156 / 1176 / 216|
|MainBow|58×56 m|005°|6036 / 2988 / 1176 / 216|
|MainVault|26×40 m|185°|5004 / 1596 / 744 / 240|

XP既定との比較では南のMainArcだけを単独置換試験の候補とする。既定の長い開口とモデルの建物全幅が概ね同じ見かけ幅。モデルの扉幅42 mとは別。既定の一体部分を特定できず、隣の低い張り出し、青枠の建物、反対側の棟間の抜けに影響が出る場合は見送る。北は既定を維持する。MSFSは別判定。上乗せ、除外の自動生成、地形変更は行わない。

## 再生成と検査

リポジトリ直下で未使用の出力先を指定する。生成は bpy 4.5.17、検査・試写は Blender 5.3.1。各棟の manifest.json で GUID を固定する。

```sh
set -eu
g=airports/RJSM/scenery/base05_main
d=airports/RJSM/work/base05/main/rebuild01
for n in MainArc MainBow; do sh "$g/run.sh" "$d" "$n" --windows; done
sh "$g/run.sh" "$d" MainVault
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup "$d/RJSM_B05MainArc/RJSM_B05MainArc.blend" -t 4 --python-exit-code 1 -P "$g/views.py" -- --transition
```

各棟の SHA256SUMS に記載した blend・manifest・自作の1024角画像5枚のみを渡す。試写背景は出力外。全LODで不透明1材質、発光は黒。南2棟は --windows で側面の窓帯を既存アトラスに描き、LOD3のみ該当面のUVを変更する。省略すると初回比較用。全LOD厳格検査後、別コピーで上端部を4 cm上げ、扉上の部材厚を1.2倍にし、軒のUVを移動。再読込後の検査とglTF再出力で確認する。標準glTFの粗さ・金属度の統合で先頭サンプラー使用の警告が出るが、両者の画像設定は同一。実機の採否・負荷は未確認。

### MainArcの全幅屋根候補

国土地理院の年度別写真（2021年6〜11月、2024年4月）では、浅い弓形の影とほぼ全幅に続く明色の屋根が見える。左右の屋上突起は判別できない。比較用に、下部壁と扉の幅を変えずに屋根を60 mから72 mへ延長し、側棟上の突起を取り除いた。側面窓の意匠は推定。旧案と同じGUIDで排他的に試す。実機未確認。

```sh
sh airports/RJSM/scenery/base05_main/run.sh airports/RJSM/work/base05/main/rebuild03 MainArc --windows --full-span
```

この指定でのみ三角形数は6096 / 3048 / 1188 / 228。編集試験では側面の軒を4 cm移動する。

### MainArc 基壇の比較案

全幅屋根候補のXP12試験では左袖の帯上端に細い明線が出た。帯の色と接地幅を保ち、左右の袖壁と基壇を連続面にした比較案を別に生成できる。LOD0〜2で8 cmの張り出しの水平上面をなくし、壁の上端で元の位置に戻す。LOD3にこの水平面は元からない。旧候補と同時には使用しない。修正案の実機での効果は未確認。

```sh
sh airports/RJSM/scenery/base05_main/run.sh airports/RJSM/work/base05/main/rebuild04 MainArc --windows --full-span --flush
```

三角形数は6088 / 3040 / 1180 / 228。地形・配置・質感画像を変更しない。

## 実機試験に使った入力と主塔候補の再生成

上記は初期案と比較時の記録です。次のコマンドで、シムごとに選んだ外観モデルを別々に生成します。リポジトリ直下で実行し、出力先には存在しないディレクトリを指定してください。既存の出力先には書き込みません。

```sh
uv run airports/RJSM/scenery/base05_main/candidates/rebuild.py ./rjsm-b05-inputs
```

1件だけなら末尾に `--only XP-Gable-D` などを付けます。初回は uv が Python 3.11、bpy 4.5.17、NumPy 1.26.4、Pillow 13.0.0 を取得します。キャッシュがあれば `uv run --offline` でも実行できます。Blenderアプリ、作業履歴、写真、外部ストレージ、シム本体は不要です。

|指定名|外観と選択条件|
|---|---|
|XP-Arc-D|全幅屋根、窓帯、基壇上面の明線を抑えた連続面|
|XP-Gable-D|屋根の細線は画像で表現。既定灯柱を残すため正面向かって左だけ壁を2 m、屋根端を2.75 m短縮|
|XP-East-C|両屋根の立体の継ぎ目82本を省き、画像の濃淡を保持|
|MS-Arc-B|全幅屋根、窓帯。基壇はXP用の修正前の形状|
|MS-Tower|推定高さ約28 mの外観候補。上面に赤褐色のむらを追加。配置や採用は別判断|

Arcは既存の `build.py`、`textures.py`、`MainArc/manifest.json` を共用します。他の3棟は [candidates](candidates) 内の形状・画像生成処理と棟別JSONを使います。検査にはリポジトリの `tools/inspect_asset.py` と `tools/asset_rules.py` を使うため、ディレクトリ階層は保持してください。

各指定名の下の建物フォルダーに、4 LOD入りの編集用blend、相対参照のPNG 5枚、manifest.json、SHA256SUMSを出力します。隣の qa.json は全LODの厳格検査、signature.json は固定入力との比較用です。保存時の端末パスを除き、再読込後に各LODの物体名・変換行列・頂点・面・材質割当・UVと、画像・設定のSHA-256を [expected.json](candidates/expected.json) と照合します。すべて一致すると各候補に MATCH を表示します。blend全体のバイト列は保存環境で変わります。検査失敗時は途中出力を採用しないでください。

この処理は編集用モデルまでです。シムへの変換、除外、配置、パッケージ作成、実機導入を行いません。同じGUIDを使うArcの2案はシムごとに選択し、同じパッケージに同時登録しないでください。
