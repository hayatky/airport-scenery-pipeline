# 採用候補 u を空の作業先に作る

リポジトリ直下で実行する。出力先は親が存在する未使用の絶対パス。既存フォルダーがあれば停止する。共通だけなら第2引数は不要。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
mkdir -p "$R/work/terminal"
bash "$S/reproduce.sh" "$R/work/terminal/new-common"
# 共通とXP専用移設案を別々に作る場合
bash "$S/reproduce.sh" "$R/work/terminal/new-pair" "$R/local-only/terminal/xp-u.json"
```

## 入力と検査

- 必要なファイルはこのディレクトリ、空港直下の layout.json と export_probe.py、リポジトリの tools/inspect_asset.py と tools/asset_rules.py。manifest.json の固定GUIDと配置を保持する。過去の生成物、NAS、写真は読まない。
- macOS、Blender 5.3.1、uv、Python 3.14.6 で確認。依存パッケージのバージョンは reproduce.sh に指定した。初回の取得には通信が必要な場合がある。BLENDER、FONT_W5、FONT_W7 で実行ファイルとヒラギノ角ゴシックの各フォントを指定できる。フォント本体は同梱しない。フォントやBlenderの違いで照合に失敗した場合は基準値を更新する前に差分を確認する。
- common に生成した標準glTF 4組、PNG 10枚、文字形状、歩道、通路検査、編集可能な構造の計22ファイルを u.sha256 と照合。構造の比較では辺を両端の頂点番号で正規化する。保存した .blend のバイト列や辺の格納順は固定しない。qa.json の .blend ハッシュは採用時のファイルを識別するもの。
- edit-common は別コピー。窓枠の奥行きを1.2倍、屋上文字を0.25 m上げ、外装帯のUを0.25移動。保存後に別プロセスで再読込し、相対参照と変更を確認。共通と編集後の全LODを厳格検査し、再出力差分を edit.json に記録する。夜景も比較するときだけ report.py に比較先ディレクトリを第2引数として渡す。両方に front-night.png が必要。昼夜・発光・面向きの試写コマンドは README.md の「再生成」を参照。
- 比較用に構造だけを抽出するには Blender で対象を開き、バックグラウンド実行の引数に `--python-exit-code 1 -P "$S/structure.py" -- "$out/structure.json"` を指定する。既存の検査結果は上書きしない。

## XP専用の入力

既定橋を丸ごと残す場合だけ第2引数にJSONを渡す。値は利用者が確認した設置環境に依存するため、空港の local-only/terminal に保存する。既定のファサードやテクスチャは不要。MSFSへは common を渡す。xp は共通と同時配置しない。

入力は下記6キーを持つJSONオブジェクトで、値は旅客棟ローカル座標の数値（m）。既定橋の建物側ノードと支点を layout.json の主棟原点と真方位でローカル座標に直す。既定橋の中心線と主棟の外壁 Y=15 の交点を求める。以下の丸めは今回の窓割りと開口枠に限る。

|キー|求め方|
|---|---|
|center_x_m|交点のXを小数3桁に丸めた値 C|
|inside_y_m|建物側ノードのYを小数4桁に丸める|
|beam_end_x_m|C から枠半幅 1.357 を引き小数2桁に丸める|
|closure_start_x_m|C に枠半幅 1.357 を加え小数2桁に丸める|
|remove_after_x_m|梁の端から0.08引いた窓枠・灯具の撤去境界|
|desk_shift_m|C に1.297を加え、既存受付の基準X 16を引き小数2桁に丸めた東への移動量|

xp/route.json は旧開口の閉鎖と移設先の通過を検査する。xp-audit.txt は自作通路・支柱の残存、幅2.40 m、Z4.54〜6.85 mの仮定区間の干渉を記録する。LOD3は遠景の閉鎖壁。実寸・床の重なり・光漏れは実機で確認する。ノード位置が窓1区画を越えて変わる場合は窓、受付、座席の選択も見直す。

## 過去候補の扱い

README.md の過去記録と work/terminal/source-f、source-j、source-n、source-q、source-u は保存した。過去候補の再作成は任意の別の作業先に airports/RJSM/scenery/terminal の階層を作り、該当する source-* の内容をコピーする。空港階層には対応する layout.json を置く。各時点の生成手順を用い、出力先を新しくする。f は glyphs.py を使わない。旧 report.py が比較画像を要求する場合は当時の比較先を用意する。現在の u.sha256 は過去候補には適用しない。今回の検証対象は共通uとXP移設案。

## XPで既定P1を残す試験用の歩道

実景で確認した配置ではない。XP専用の代替表現として、両扉を庇下で接続する。車道や対岸へ誘導する経路は置かない。共通・MSFSには使用しない。

上記の new-pair を生成後、リポジトリ直下で次を実行する。既定橋の外部入力は最初の生成と開口検査でのみ使う。既定P1の画像や座標を歩道生成に読み込まない。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
PAIR="$R/work/terminal/new-pair"
OUT="$R/work/terminal/new-walk"
bash "$S/xp_walk.sh" "$PAIR/xp" "$OUT"
uv run --with numpy python "$S/xp_check.py" "$R/local-only/terminal/xp-u.json" "$PAIR/common" "$OUT" > "$OUT/portal.log"
```

xp_walk.sh の第1引数には標準glTFの probe を含む開口移設案、第2引数には未使用の絶対パスを指定する。Blender 5.3.1、macOSで確認。歩道のメッシュだけを差し替え、厳格QA、標準glTF出力、昼夜試写、全LODの検査を実行する。walk.json の clearances は各部品の三角形を囲む矩形までの水平距離を、誘導面、幅1.5 mの仮想通行範囲の順に示す。閉じた扉と敷居は経路の終端、マットは通行範囲内にある。歩道上面の重複や元の横断方向の模様がないことをUVと面積から検査する。共通向け walk_check.py は横断方向の接続を検査するので、ここでは xp_walk_check.py を使う。

## XPで両扉の床をすり付ける候補

上記の new-walk を入力にする。空の出力先を指定し、共通モデルおよびMSFSには適用しない。既定橋のデータは最初の移設と検査のときだけ外部から与える。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
ENTRY="$R/work/terminal/new-entry"
bash "$S/xp_entry.sh" "$R/work/terminal/new-walk" "$ENTRY"
uv run --with numpy python "$S/xp_check.py" "$R/local-only/terminal/xp-u.json" "$R/work/terminal/new-pair/common" "$ENTRY" > "$ENTRY/portal.log"
```

xp_entry_check.py は標準glTFから両扉の断面、歩道の重複と誘導範囲、閉扉部品を除いた通行空間を検査する。sections.json の approach、old_sill、seal の各行は Y始点、Z始点、Y終点、Z終点の順で単位はm。断面は各扉の中心からX方向に −0.74、−0.51、+0.023、+0.51、+0.74 mで検査し、代表として+0.023 mを記録する。LOD2は固定ガラスの内外、LOD3は閉鎖壁までの歩道のみ。入口位置と点字はXP向けの仮定で、実際の敷居寸法やバリアフリー基準への適合を示すものではない。

## 共通uから横断帯を保った入口候補を作る

共通の new-common/common を入力にし、出力先を新しくする。XP移設案やMSFS計測用モデルは入力にしない。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
bash "$S/common_entry.sh" "$R/work/terminal/new-common/common" "$R/work/terminal/new-common-entry"
```

common_entry.sh は共通モデルから別の .blend と画像一式を作り、厳格QA、標準glTF、昼夜とLODの試写、sections.json の作成を行う。common_entry_check.py は xp_walk_check.py の汎用glTF読み込み関数だけを使用し、既定データは不要。従来の walk_check.py は歩道全面を一定勾配と仮定するため、この候補には使わない。確認対象は横断帯側の全頂点、点字のXY範囲、各扉5断面、直進幅、変更を許した部品以外の標準glTFのジオメトリと配置。入口の仮定寸法、列整理ポールの移動は実測に基づくものではない。実機での地形との接合は未確認。

## MSFS変換用にBlender 4.5.17で作り直す

共通の入口修正候補を基準にする。macOS arm64、Python 3.11、uv、Blender 5.3.1で確認。既存アプリの設定を変更しない。入力は .blend、textures、lettering.json、inspect.json、probe を含む共通入口候補。作成先は未使用の絶対パス。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
bash "$S/msfs45_input.sh" "$R/work/terminal/new-common-entry" "$R/work/terminal/new-msfs45"
```

出力担当は new-msfs45/native45/RJSM_Terminal.blend と textures を一組で使う。raw45 は入口修正前の中間生成物。uv の隔離環境で bpy==4.5.17 を起動し、画像と文字の形状を引き継ぎ、build.py と common_entry.py で再構築する。5.3の .blend は5.3側で比較に読むだけ。4.5では新しいファイルを開いて保存し直す工程がない。両者に共通の CYCLES を設定し、試写用カメラやライトを含めない。独立プロセスで再読込し、固定名の4コレクション、全LODの厳格QA、構造、標準glTFを比較する。手編集で元と再生成結果が異なる場合は比較が失敗するため出力を止める。

WindowsではMSFS変換用の独立した起動条件で、開いた直後にエンジンとコレクション名、所属オブジェクト、画像の相対参照を確認する。10_LOD0、20_LOD1、30_LOD2、40_LOD3が各1個で、末尾 .000 などの重複や改名がないこと。検査ツールには .000 への代替処理があるので、検査の合否だけで判断しない。エンジンエラー、改名、メッシュ・材質・参照画像の欠落、接線・法線の差を検知した場合は未保存のまま止め、アドオン等の起動条件と診断ログを記録する。マテリアルの公式変換とSDKの検証は別工程。

## MSFS 通常変換用の遠景改善

リポジトリ直下で次を実行する。出力先には未使用の絶対パスを指定する。過去候補、work 内の入力、NAS、Blender アプリは不要。uv の Python 3.14 で画像と文字を生成し、隔離した Python 3.11 と bpy 4.5.17 で造形、保存、再読込、厳格QA、標準glTFの出力を行う。フォントは上記と同じ W5 と W7 を使用する。

```sh
R=$PWD/airports/RJSM
S=$R/scenery/terminal
W=$R/work/terminal
bash "$S/msfs_lod45.sh" ms-fitted "$W/normal-new"
```

通常変換には normal-new/ms-fitted 内の RJSM_Terminal.blend と textures を一組で渡す。raw45 は入口修正前の中間生成物。旧試作を再現する場合は第1引数を ms-next に変更し、別の出力先を指定する。両者ともLOD2にシャッター、案内灯、階段室を残し、LOD3の道路側窓帯のUVを変更する。ms-fitted はLOD2でこれらの部材を壁、庇、屋根に接続する。従来の msfs45_input.sh は互換性比較用 native45 を維持する。通常用は自作通路を含む。既定通路が残るときは [外部計測経路](MSFS_SURVEY.md) を使用する。

## 西階段棟を選択適用する場合

XPでは上記の reproduce.sh（XP用の外部入力あり）、xp_walk.sh、xp_entry.sh の順で作った入口修正済みのディレクトリを渡す。既存の xp-u-entry も同じ入力として使える。階段棟を変更しない場合はこの工程を省く。従来の候補や比較用の試作スクリプトは不要。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
W="$R/work/terminal"
ENTRY="$W/new-entry"
OUT="$W/new-entry-stair"
bash "$S/xp_stair.sh" "$ENTRY" "$OUT"
```

入力には入口検査後の sections.json、route.json、probe、lettering.json、textures、RJSM_Terminal.blend が必要。出力は未使用の絶対パスに限定する。出力担当には OUT 内の RJSM_Terminal.blend と textures を一組で渡す。GUIDと配置は既存のまま。検査は Blender 5.3.1 で再読込、全LODの厳格QA、標準glTF出力、入力と画像の比較、west_stair_check.py の順。stair.json に変更部品と三角形増分を記録する。別の検査済み出力と比較するときは次を実行する。

```sh
uv run --no-project --with numpy --with pillow python "$S/compare_terminal_gltf.py" "$REFERENCE" "$OUT"
```

REFERENCE は比較する西階段適用済みのディレクトリ。保存日時などを含む blend のバイト一致を前提にしない。変更対象は LOD0/1 の StairLight、TowerLamps、TowerFloods のみ。三角形増分は360/120、LOD2/3は変更しない。[2022年の道路側写真](https://tanukineko.net/archives/128291)を基に、窓枠、水切り、屋根西縁の器具、縦管と壁面機器を表現した。寸法と機器の仕様は推定。既存の不透明な画像を使い、夜間の追加照明は設けない。

MSFSは開口確定まで適用しない。計測モデルと自作固定通路付きの通常モデルは対象外。今後、[実測開口の手順](MSFS_SURVEY.md)で measured の検査に通った出力だけを使い、同じ隔離環境の bpy 4.5.17 で west_stair.py に msfs-measured、実測開口の出力元、新規出力先の順で渡す。開口部品3種をLOD0〜2で確認してから適用する。再読込後に開口検査、厳格QA、標準glTF出力、west_stair_check.py による差分検査を行う。実測入力への適用は未検証。

## 搭乗待合室の照明を2列にする場合

[八戸港湾・空港整備事務所の待合室写真](https://www.pa.thr.mlit.go.jp/hachinohe/030/030/100/20200101200000.html) と [空港の出発案内](https://misawa-airport.co.jp/flight-departure/) を参考に、時計と避難口表示を挟む2列を採用した。器具の実寸と全数は未確認。必要な場合だけ、直前の工程で検査と標準glTF出力を終えたモデルに1回適用する。適用しなければ従来の3列を維持する。

リポジトリ直下から実行する。入力は RJSM_Terminal.blend、textures、lettering.json、probe を含むディレクトリ。出力には未使用の絶対パスを指定する。XPでは上記の xp_stair.sh で作った西階段付きモデルを渡す。既定橋の情報は生成前段だけで使い、照明処理には渡さない。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
W="$R/work/terminal"
OUT="$W/new-xp-stair-lounge"
bash "$S/lounge_lights.sh" xp "$W/new-entry-stair" "$OUT"
uv run --no-project --with numpy python "$S/xp_check.py" "$R/local-only/terminal/xp-u.json" "$W/new-pair/common" "$OUT" > "$OUT/portal.log"
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup "$OUT/RJSM_Terminal.blend" --python-exit-code 1 -P "$S/views.py" -- room-day gate-day glass-night
```

MSFSの互換性比較には前段の msfs45_input.sh で生成した native45 を使用する。次の例は自作通路付きで既定橋が残る実機には投入しない。計測用には適用禁止。実測後は開口を確定し、西階段の適用と開口検査、標準glTF出力を終えた別コピーを入力とする。実測開口との組合せは実測後に再検査する。

```sh
bash "$S/lounge_lights.sh" msfs "$NATIVE_DIR/native45" "$W/new-ms-lounge"
```

NATIVE_DIR は msfs45_input.sh に渡した作成先。XPは Blender 5.3.1、MSFSは隔離した bpy 4.5.17 で確認。過去の work 内のプログラムやNASは不要。両方とも lounge_lights.py が新規保存し、別プロセスの lounge_reload.py が再読込、全LODの厳格QA、編集構造の記録、標準glTF出力を行う。続く lounge_lights_check.py が入力との差分と干渉を lounge.json に記録する。

LOD0/1で梁と重なる列を外し、残りをY12.72、8.81 mに配置する。既存Xと橋側に確保した欠番は維持する。XPは32灯から21灯、native45は33灯から22灯。各段階で264三角形、標準glTFの528頂点を削減。器具の箱と周囲三角形の境界を照合し、取付面の天井と器具自身を除いて干渉がないことを検査する。LOD0/1の Diffusers、Recesses 以外の形状、属性、位置、LOD2/3全体、材質、画像に差があれば停止する。出力担当には新規出力の blend と textures を組で渡す。

## XP の固定橋を残して室内側を閉じる場合（join01）

XPで既定の固定部と可動部を両方残す試験に限る。既定橋の室内端に暗い面があり、左右と上から外が見えるため、待合室側に不透明な閉扉と袖壁を設け、外壁側に左右・上部の見切りを加える。扉は代替表現。既定橋のノードや下面から歩行面を推定せず、床・敷居・通路は追加しない。開口中心は入力の XPJamb から読み取る。既定の設置情報は前述の XP 専用入力だけに置く。

リポジトリ直下から空の作業先に生成する例。以前の候補、試作スクリプト、NASは不要。すでに西階段と2列照明を適用し検査したXP入力がある場合は、最後の xp_join.sh にそのディレクトリと新しい出力先だけを渡してもよい。

```sh
set -e
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
mkdir -p "$R/work/terminal"
T=$(mktemp -d "$R/work/terminal/join01.XXXXXX")
bash "$S/reproduce.sh" "$T/pair" "$R/local-only/terminal/xp-u.json"
bash "$S/xp_walk.sh" "$T/pair/xp" "$T/walk"
bash "$S/xp_entry.sh" "$T/walk" "$T/entry"
bash "$S/xp_stair.sh" "$T/entry" "$T/stair"
bash "$S/lounge_lights.sh" xp "$T/stair" "$T/lounge"
bash "$S/xp_join.sh" "$T/lounge" "$T/join01"
```

出力担当には join01 の RJSM_Terminal.blend と textures を一組で渡す。既存の旅客棟の manifest.json と配置を維持し、元の主棟と重ねない。入力には lounge.json、probe、lettering.json、textures、RJSM_Terminal.blend が必要。既存の出力先や計測モデルは使えない。

xp_join.sh は別プロセスで保存と再読込を行い、inspect.json、structure.json、標準glTF、portal.log、SHA256SUMS を出力する。閉扉前の xp_check.py は開放を前提にしているため、閉扉後は xp_join_check.py で検査する。元の全メッシュ・材質・画像を維持し、LOD0〜2の追加分は492、396、204三角形。LOD3は変更しない。室内側の遮蔽、見切りの正面投影、部材の干渉、見切り内側の幅1.79 mの空間を調べる。この幅は実際の通行幅を示さない。

近接試写は次のコマンドで作る。比較先がある場合に限り、末尾の照合コマンドで全LODの展開後の位置・法線・UV・接線と材質・画像を比較する。保存時の .blend のハッシュは再生成ごとに変わり得る。試写に既定橋は含まれない。XP実機では両脇と上辺の光漏れ、側板の突出、受付との干渉、Gate 2での接続と退避を確認する。

```sh
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
"$B" -b --factory-startup "$T/join01/RJSM_Terminal.blend" --python-exit-code 1 -P "$S/xp_join_views.py" -- wall-day wall-night side-day side-night join-day join-night wide-day wide-night
if [ -n "${REFERENCE:-}" ]; then
  uv run --no-project --with pillow --with numpy python "$S/compare_terminal_gltf.py" "$REFERENCE" "$T/join01"
fi
```

## XP の歩道東端と車道側の下を閉じる場合（side02）

上の join01 をリポジトリ直下から生成後、同じ S と T で実行する。過去の side01 や work 内のスクリプトを必要としない。既に生成済みなら、検査用 probe、textures、lettering.json、RJSM_Terminal.blend の揃った join01 を絶対パスで指定する。出力先は未使用のものを選ぶ。

```sh
bash "$S/xp_side02.sh" "$T/join01" "$T/side02"
bash "$S/xp_side02_render.sh" "$T/join01" "$T/side02" "$T/side-views"
```

変換入力は side02 の RJSM_Terminal.blend と textures。既存の配置・GUID・除外を維持して主棟のみを置き換える。xp_side02.py は Walk の上面を保持し、東端の内側12 cmと車道側の内側6 cmだけを Z−0.50 m まで垂直に延長する。下端は遮蔽試験の仮値。航空機高度から描画路面の段差を推定せず、路面やスロープも追加しない。下面の分割を調整し、各LODで join01 に対し6三角形増える。LOD3は上限の600三角形。

inspect.json は全LODの厳格QA、side.log は東端3断面と長辺の被覆、旅客棟内の干渉、ほかのメッシュと材質の差分、surface.log は歩道上面全頂点の位置、法線、UV、接線を検査する。試写は任意。side-views/view-road.jpg は長辺と角の斜視、view-end.jpg は東端の水平3断面と逆方向。左が指定した比較入力、右が side02。試写用平面の Z−0.27 m は仮定。XPで両方向から上屋脚と長辺の接地、ちらつき、視点移動時の抜けを再確認し、歩行は別途判定する。

## MSFS 既定橋を残す実機比較用 B46

B46 は既定の固定部と可動部を両方残し、旅客室側を区画する。既定橋の入口板と室内床は接続しない。板の奥の境界と歩行の連続性は未確定で、walking_status は pending のまま。通常の実測開口処理、計測モデル、XPの閉扉処理とは別に生成する。

リポジトリ直下で実行する。空の作業先から画像・文字を作り、同じ実行内で対照用の ms-fitted とB46を生成する。過去の試作、NAS、既定素材は読み込まない。uv、前記のフォント、bpy 4.5.17 の実行環境を使用する。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
mkdir -p "$R/work/terminal"
OUT="$R/work/terminal/new-b46"
bash "$S/msfs_b46.sh" "$R/local-only/terminal/b46.json" "$OUT"
```

入力の b46.json はこの作業環境に保存済みの非公開の設計値。空の作業先へはコピー不要。別環境で同じ形状を再生成するにはこのファイルも手元に保全する。測定記録の measurement.json は渡さない。数値の単位は旅客棟ローカルm、角度は度。

| キー | 内容 |
|---|---|
| purpose、walking_status | 文字列 `MSFS comparison B`、`pending` |
| wall_x、yaw_deg | 外壁Y=15での仮の中心Xと、+Yから+X向きを正とする斜交角 |
| west、east、back | 自作形状を避ける範囲の西端X、東端X、室内側の仕切りのY |
| clear_bottom、clear_head | 下階の天井裏から上枠下までの空間の下限・上限Z |
| trim_half、trim_lower、trim_upper | 見切りの内側半幅と下辺・上辺Z。歩行面や通行幅の実測値には使わない |

出力には OUT/B46 の RJSM_Terminal.blend と textures、従来の旅客棟 manifest.json を使う。対照用の control/ms-fitted や中間段階の base、entry、stair を配置しない。GUIDと配置を維持し、他の旅客棟候補・計測用パックと排他で扱う。

生成後に全LODを別プロセスで再読込し、厳格QA・編集構造・標準glTFを確認する。stair.json は西階段の差分、lounge.json は2列の照明の位置と干渉、check.log は区画、見切り、既定橋用の空間、画像と材質の検査結果。LOD3は細い見切りを省略する。任意の近接試写と、別に保存した基準候補との比較は以下の通り。

```sh
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
"$B" -b --factory-startup "$OUT/B46/RJSM_Terminal.blend" --python-exit-code 1 -P "$S/msfs_b46_views.py" -- seam-day inside-day bay-day partition-day seam-night inside-night
if [ -n "${REFERENCE:-}" ]; then
  uv run --no-project --with numpy --with pillow python "$S/compare_terminal_gltf.py" "$REFERENCE" "$OUT/B46"
  cmp "$REFERENCE/structure.json" "$OUT/B46/structure.json"
fi
```

### 標準glTF出力時のサンプラー警告

bpy 4.5.17 の標準エクスポーターは複数ソケットから1枚にまとめるとき、先頭の有効な画像ノードのサンプラーを使う旨を警告する。TrimとGlassの金属度・粗さ、Glassの同一画像の色・アルファが該当する。LOD0〜2は各3件、GlassのないLOD3は1件。対照・入口・階段・B46の各出力で計10件ずつ。画像ノードは全10個とも Linear / FLAT / REPEAT。各LODの出力は単一サンプラー（拡大9729、縮小9987、繰返し）で、GlassのBLENDを維持した。

msfs_b46_check.py は対照との材質・画像・サンプラーの一致を検査し、標準glTFの金属度B、粗さG、BaseColorの全チャンネルを元のPNGと画素単位で照合する。別の警告や設定差、画素差は個別に調べる。この検査はAsobo公式変換、SDKによる圧縮や実機の遮光・動作を保証しない。

## MSFS の閉鎖区画を B46 から B47 に変更する

既定橋全体を残す比較候補。B46で作った西側の仕切りを受付背後だけ30 cm張り出し、ガラスと枠を短くする。外壁下部と見切りの間の12 cmは左右の下隅で塞ぐ。受付天板裏の42.5 cmは通路に含めない。開口、床、受付、座席、階段、照明、配置とGUIDを維持する。歩行と実機での遮光は未確認。

リポジトリ直下で実行する。上記B46と同じフォントとローカル入力を使う。過去の作業先、写真、NASは不要。B46を既に生成済みなら、最初の bash 行を省き、B46 に blend、textures、lettering.json と検査用 probe が揃ったディレクトリの絶対パスを指定する。出力先は毎回新しく作る。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
RUN=$(mktemp -d "${TMPDIR:-/tmp}/rjsm-b47.XXXXXX")
bash "$S/msfs_b46.sh" "$R/local-only/terminal/b46.json" "$RUN/base"
B46="$RUN/base/B46"
bash "$S/msfs_b47.sh" "$B46" "$RUN/result"
B47="$RUN/result/B47"
```

編集・変換対象は B47 内の RJSM_Terminal.blend と textures。シーン属性 MSFS_comparison は `B47 / walking pending`。B46と同時に配置しない。再編集は msfs_b47.py の MSBayJacket、MSBayCorner とガラス端の処理から始める。寸法や構成を変更する場合、msfs_b47_check.py の固定候補に対する期待値を確認する。

生成時に bpy 4.5.17 で再読込し全LODの厳格QAを実施する。result/check.log に差分、干渉、座席と天板の間隔、材質と形状の検査結果を記録する。三角形は112006 / 32734 / 4866 / 594。LOD3はB46のまま。result/sight.log は LOD0〜2 の室内5視点と外部2視点で、各343点への視線が不透明な部材で遮られるかを調べる。

任意の比較試写には Blender 5.3.1 を使用した。必要に応じて BLENDER に実行ファイルの絶対パスを指定する。shots 内の clean.jpg はモデル単体、witness.jpg は受付、sill.jpg は両下隅。左がB46、右がB47。橙色の発光体は試写時だけ加える自作の検査用形状で、既定橋の形状や動作を保証しない。visibility.log の色判定は反射やノイズも含むため、画像も目視する。

```sh
bash "$S/msfs_b47_render.sh" "$B46" "$B47" "$RUN/shots"
```

保管済みの候補と照合する場合のみ、REFERENCE_B47 に probe と structure.json を含む基準候補の絶対パスを指定する。再保存した blend のファイルハッシュは変わり得るため、編集構造、画像と標準glTFの属性を比較する。

```sh
uv run --no-project --with numpy --with pillow python "$S/compare_terminal_gltf.py" "$REFERENCE_B47" "$B47"
cmp "$REFERENCE_B47/structure.json" "$B47/structure.json"
```
