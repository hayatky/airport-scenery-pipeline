# 能登空港の搭乗橋 / RJNW Jetway

スポット3・4で共用する可動部です。固定廊下は旅客棟に含まれます。Blender の編集用モデルと、シミュレーター別の可動モデルを分けて生成します。[両シミュレーターでの接続結果と制約](../../README.md)を参照してください。

The editable source covers both bridges from the rotunda to the aircraft. The terminal owns the fixed piers. The commands below generate static previews, the XP12 animated object, and the MSFS SimObject source. Runtime docking and SDK compilation remain unverified.

## 寸法と参照元

- 1単位は1 mです。Blender は回転柱の地上中心が原点、機体側が +Y、上が +Z、階段側が +X です。OBJ8 と glTF は (x, z, −y) に変換します。方位0°のとき機体側は −Z、上は +Y です。MSFS の配置 XML に限り真方位に180°を足します。
- 柱脚は −0.80 m、回転床は4.00 m、ピッチ支点は前方1.30 mです。キャブ旋回軸の基準距離は11 m、ゴムバンパーはそこから約2.05 m先、車軸は3 m手前です。内筒に対し中筒と外筒がそれぞれ最大6 m移動します。23 mでの重なりは内筒と中筒が0.33 m、中筒と外筒が0.34 mです。
- [座標表](../coords.json) と現地環境の Global Airports の RJNW 1500 行を照合しました。標準 jetway_1g_3t_11-23.obj のアニメーション命令から軸、支点、伸縮比、車輪半径、階段長を確認しました。形状・画像・設定ファイルは抽出していません。
- [資料一覧](../../references/SOURCES.md) と作業用の commons_pbb.jpg、zenkei1.jpg、gsi_terminal_apron.png を参照しました。写真で確認できる白い枠、ガラス壁、交差する斜材、蛇腹、階段、二輪台車を造形しました。枠厚、意匠、内部機器の寸法は写真からの推定です。銘板は文字を描き直しています。

|スポット|緯度|経度|駐機方位|旋回軸まで|キャブ方位|MSFS GATE_SMALL|
|---|---|---|---|---|---|---|
|3|37.2948525|136.9573758|110.7°|11.63 m|107.0°|1|
|4|37.2950234|136.9579207|157.5°|10.64 m|156.2°|2|

スポット4では公称11 mを下回る待機位置を表すため、各段に追加で0.18 mの縮みを許しました。全可動域での干渉は未測定です。共通の静止配置は支点と方位を反映し、長さは11 mのままです。駐機長とキャブ角まで反映した個別ファイルは parked.py が出力します。

## 固定廊下との接続

固定部の Vestibule は床、屋根、外周の壁を持ちます。内側の Rotunda は内筒と一緒に旋回します。回転中心から内筒の始点までを2.40 mとし、全伸長時にも内筒と中筒が0.33 m重なるよう、内筒の終点を9.11 mにしました。駐機時は機体方向を0°として、−110°〜−23°と+23°〜+155°を白い曲面壁で囲みます。中央の±23°はトンネル側、残る背面は両ピアの進入方向（−133.93°と+179.27°）に合わせた開口です。床円盤の側面・下面を含む全体に金属を使い、金属・タイル・白い塗装の発光値をゼロにしました。伸縮式の閉鎖幕は再現していません。

terminal-v5 の両ピアの端に回転中心を合わせ、各駐機方位から−60°〜+60°を1°刻みで検査しました。Blender の BVHTree で、ピア中心と左右0.60 m、高さ4.10、4.90、5.60、6.10 mから中心までの3.50 mを調べました。各ゲートで全4段階を合計して5,808本とも遮蔽はなく、旅客棟LOD0のピアと InnerFrame の交差も0件でした。水平姿勢での検査です。

駐機時の曲面壁とトンネル開口は全LODで1°ごとに計4,240本の光線で確認しました。左側の中間壁（Curtain）は駐機時の−85°〜−55°を覆い、トンネルの半分の角度で動きます。X-Plane では剛体のまま回転し、MSFS では固定部と旋回部のボーンの重みを各50%にしたため、旋回角の半分の余弦に比例して半径が縮みます。両方式について、旋回角−60°〜+60°で高さ5 mからトンネル側の±23°を1°刻みで検査し、回転室の壁による遮蔽がないことを確認しました。旋回中は壁同士の継ぎ目に隙間が生じます。

MSFS の GATE_SMALL 1・2 の支点は上表のピア端と一致します。生成した配置XMLの緯度・経度と方位を検査し、空港標高を218.9 mに設定しました。両方で A320neo v2 の L1 に接続しました。

## MSFS 2024 の誘導路と駐機位置

リポジトリ直下で `uv run python -m airports.RJNW.scenery.jetway.taxiways` を実行すると、[座標表](../coords.json)の AIP と地理院写真の測定値から [taxiway_network.json](taxiway_network.json) を再生成します。滑走路両端を結ぶ線に、公共エプロン南側の辺の中点と日本航空学園の格納庫2からそれぞれ垂線を下ろし、交点で滑走路の経路を分割します。公共側の幅は23 m、滑走路の側辺からエプロンまでの距離は210 mです。経路名 A・J、停止位置、学園側の幅と駐機位置はシミュレーター用の仮定です。

スポット1・2は公示の INS 座標を使います。スポット3・4は真方位66.77°を +X、336.77°を +Y として、各 INS 座標からそれぞれ (−4, −18) m、(0, −20) m 移した点を GATE 1・2 の中心にしました。前輪用の T 字標示は中心から前方12 mです。機体の基準点が駐機中心に一致すると仮定し、L1 ドアを前方8.5〜13 m、左1.7 m、キャブ旋回軸をドアからさらに左2.05 mとして、既存モデルのピア端からの水平距離と待機方位からの旋回角を計算しました。両ゲートで距離は16.26〜20.45 m、旋回角の絶対値は最大27.45°です。他機種での停止位置と接続は未検証です。

## 再生成 / Rebuild

リポジトリのルートから実行します。未使用の作業名を指定してください。既存の編集を取り込む場合は作業用コピーで行います。

```sh
J=airports/RJNW/scenery/jetway
D=airports/RJNW/work/jetway-m2
B=/Applications/Blender.app/Contents/MacOS/Blender
uv run --with numpy python "$J/build.py" "${D##*/}"
"$B" -b --factory-startup --python-exit-code 1 -P "$J/parked.py" -- "$D"
uv run python "$J/export_xp12_movable.py" "$D"
"$B" -b --factory-startup --python-exit-code 1 -P "$J/export_msfs_movable.py" -- "$D"
uv run python "$J/test_jetway_defs.py" "$D"
"$B" -b --factory-startup --python-exit-code 1 -P "$J/check_rig.py" -- "$J/manifest.json" "$D"
"$B" -b --factory-startup --python-exit-code 1 -P "$J/check_clearance.py" -- "$D" airports/RJNW/work/terminal-v5/RJNW_Terminal.blend
```

- RJNW_Jetway.blend の 10_LOD0〜40_LOD3 を切り替えて編集します。Inner、Middle、Outer は順に内筒、中筒、外筒です。部品名が可動グループに対応します。source 以下に不透明部2048 px、ガラス512 pxの画像を置きます。ガラスのアルファは52/255です。ガラスの法線マップは平滑な板ガラスを表すため、全画素を RGB (128, 128, 255) にしています。支柱と円盤の側面は円周に沿って展開し、円周方向と高さ方向で同じ縮尺を使います。トリムのUVは同じ仕上げの面で共有し、固有AOには使いません。
- 5つの blend は共通の save_blend で保存し、test_jetway_defs.py でファイル全体に個人パスがないことを確認します。共通 workflow.run は manifest.json の profile を読みます。別コピーで柱径、灯器の位置、金属トリムを編集し、再読込・glTF・QAを確認します。review/review.png、review/lods.png、extended.png は Blender の確認画像です。最後の画像は23 m、キャブ相対角−18°です。
- RJNW_Jetway_Gate3.blend、RJNW_Jetway_Gate4.blend は配置前のローカル座標で駐機形状を固定します。シミュレーターで可動モデルと重ねて配置しないでください。

## X-Plane 12

共通の bundle.py は xplane12_movable_jetway の指定に従って xp12 の OBJ と3枚のPNGを objects に取り込みます。ローカルの apt.dat の種別 1500 のレコードを保持し、その直後に種別 1501 のレコードを追加します。既定の搭乗橋のファサードを除外し、静止モデルの二重配置を避けます。[Gateway 由来の空港データ](../../../../LICENSING.md)には GNU GPL 2.0 を適用します。第2回の X-Plane 12 では W/OBJ は0件でした。標準737-800で Gate 3 は起動直後に接続できず、西へ4 m 移して戻した後の再操作で接続しました。Gate 4 は同一セッションで移動せずに接続し、格納後の再接続も確認しました。両基の車輪は撮影時に接地していました。

OBJ8 は不透明部、透過部の順で描画し、通常のアルファを使用します。0、500、2000、8000、16000 mでLODを区切ります。11種類のDataRefとコマンドの入れ子、全三角形の向き、インデックス、テクスチャを検査します。階段と足元のキャスターはそれぞれ独立して回転します。静止モデルの出力だけが必要な場合は次のコマンドを使います。

```sh
uv run python targets/xplane12/scaffold.py "$D" "$J/manifest.json"
"$B" -b "$D/RJNW_Jetway.blend" --python-exit-code 1 -P targets/xplane12/export_obj.py
```

## MSFS 2024

[SDKの搭乗橋の説明](https://docs.flightsimulator.com/msfs2024/flighting/models-and-textures/modeling/landscape/jetways/) と [IKの例](https://docs.flightsimulator.com/msfs2024/retail/content-configuration/models/model-xml-examples/) に合わせました。RJNW_Jetway_Rig.blend のボーン階層は全LODで共通です。主系統は Rotation_Base から Pivot、キャブは Cabin_Rotation から Contact、車輪は Wheels_Support から Wheels_Ground までです。剛体部品はボーンの子にし、蛇腹と中間壁をスキニングします。IKはシミュレーターが解きます。フードの左右の展開と曲げ、上面の前後と上下、車輪の回転と操舵の計8アクションを0〜100フレームで作成します。階段はMSFSでは外筒に固定され、傾斜時に下端が地表を追従しません。

Windows の Blender 4.5.17 と Asobo 5.4.7 用の手順です。[互換修正済みのアドオン](../../../ROMY/scenery/smoke_test/README.md)を用意し、未使用の作業先で画像とモデルを生成します。標準glTFの試験出力と公式出力は別ディレクトリにします。

```powershell
$J = "airports/RJNW/scenery/jetway"
$D = "airports/RJNW/work/jetway-win"
$B = "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe"
$env:BLENDER_BIN = $B
uv run --with numpy --with zstandard python "$J/build.py" jetway-win
if ($LASTEXITCODE) { throw "Jetway build failed" }
& $B -b --python-exit-code 1 -P "$J/export_msfs_movable.py" -- "$D" --official
```

PackageSources/SimObjects/Landmarks/RJNW_Jetway を SimObject グループに含めます。sim.cfg、model/model.cfg、model/RJNW_Jetway.xml、4段階のglTFとtextureを出力します。公式出力時はDirectX法線とCOMPを用い、TextureLibを呼びます。jetway-airport.xml の DeleteAirport 属性と2つの Jetway を既存のRJNW Airport要素に統合します。共通の bundle.py は simobject ディレクトリから可動モデルを取り込みます。配置には GATE_SMALL の1番と2番を使います。scaffold.py の scenery_object が真方位に180°を一度加え、配置XMLの方位は290.7°と337.5°になります。固定モデルを別途配置しないでください。第4回の SDK ビルドは2回ともエラー・警告0件でした。両ゲートで待機、伸長、接続（Status 7）を確認しました。低い視点では全3状態で車輪と影の間に路面が見えます。夜間の回転部の円盤に自発光は見られませんでした。
