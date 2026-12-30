# 三沢の試験候補を新しい作業先で再生成する

リポジトリ直下で実行する。以下の環境変数は呼び出し側で設定する。出力先は全て新規とし、各コマンドはローカル生成で終了する。アーカイブのハッシュは展開後の相対パスごとに確認する。試験を通過していない候補を導入しない。

## XP再開時の搭乗橋の判断（21:15 JST）

既定AのCold & Darkを2回確認。両起動とも初回45秒で未接続、延長観察した1例は初回120秒でも未接続。その起動で2回目に下降、3回目の18秒後に閉じた左前扉へ物理到達、4回目に退避した。扉開度は0のまま。初回も3回目もGPU電圧28 Vで、電圧やボタン表示は到達判定に使えない。操作回数を一般化しない。時系列と画像は local-only/field-review/xp-cold-final の2057・120、[試験記録](scenery/TEST_MATRIX.md)の末尾を参照。XP統合の比較基準はwest03-guard、lit03は再検査保留のまま。

## 再生成の入力

|変数|入力|
|---|---|
|OUT|空の出力先の絶対パス|
|BLENDER、DSFTOOL|BlenderとDSFToolの実行ファイルの絶対パス。確認時は5.3.1と2.4.0-b1|
|U、SHIFT|それぞれMSFS用uとXP用xp-u-entry（旧比較はxp-u-shift）の制作フォルダ。RJSM_Terminal.blend、textures、SHA256SUMSが必要|
|FACADES|現行の既定空港から手元で調査したCSV。fac、start_lon、start_lat、west、east、south、north列。XP除外ありのみ|
|TILE|同じ既定空港のタイルをDSFToolでテキストに逆変換したもの。全頂点の導入前検査用。CSVとともに外部で管理し配布物に含めない|
|F、E、B、BUS|地表F、進入路E、エプロンB、東バス停Dの各制作フォルダ。生成済みのシム向けパックは不要。各制作担当の検査完了後に使う|

## XPの採用候補　west03＋guard（柱B専用）

**柱Bの統合実機で歩道と両入口のマットを採用**。昼夜各55枚、計110枚で単独時と視点の読み戻しが一致。遠景のマット縁は未判定。単独の旧パックと併用しない。

初回はDSFToolが同一BのHEIGHTSを `0.03125 0.0` と出力し停止。A・B各3回の再変換はすべて `0.03125 -1.0`。DSF・検査コードを変えず新規先で再検査に合格した。初回差の原因は未確定。11:24:43 JSTに設定等32件のSHAとCustom Scenery一覧の復元一致を確認。[試験記録](scenery/TEST_MATRIX.md)を参照。

[生成手順と依存入力](export_trials/xp/west_guard_resume.md)に従う。専用NASの integrated-xp-west03-guard/resume または非公開の local-only/resume-west03-guard に差分を保全。guardの画像10件、west03の検査用6件を参照し、blendと検査用bin 2件を追加する。[統合検査](export_trials/xp/west_guard.py)は両単独Bの実出力と照合する。候補ZIPのSHA-256は `91947b172ff0cb04d30d6774d06f2af5d1956681690ea11a9c906502a9045c02`。同梱windows.mdの手順で全下位タイルを確認し、照合失敗時は展開を停止する。

## 第2回の4候補を再開する

[第2回の生成・検査手順](export_trials/ROUND2.md)に対応する非公開の差分は `local-only/resume-round2` に保存した。同階層の resume-01 と resume-b47 も必要。SHA256SUMS 自体の SHA-256 は `300375650f7cc9f73640934c3537bd3e9ea361803a1b743d9d8fca468db15533`。README.md、入力対応表 inputs.json、各候補の照合表 expected を参照する。

~~~sh
C="$PWD/airports/RJSM/local-only/resume-round2"
shasum -a 256 "$C/SHA256SUMS"
uv run --no-project python "$C/restore.py"
# 4候補を再生成するときだけ、BLENDER と DSFTOOL を設定して未使用先を指定
bash "$C/generate.sh" "$PWD/airports/RJSM/work/export/round2-new"
~~~

XP02の確認後にguardを生成する。MS04はB47＋P1＋進入路＋P2無延長を先行、B47＋P1のみを切り分けに使う。両シムとも同時導入不可。入力復元と配置の静的照合は完了。今回の保全時に全モデルの再変換は行っていない。第2回の実機判定は[試験一覧](scenery/TEST_MATRIX.md)で別に管理する。

- XP西側の比較基準は `windows-integrated-xp02` の有効B。東端3断面の下抜けは改善し、西のX−27〜−24で歩道が隠れる。比較には既存の `readback.csv` と同名JSON、補正済みのraised画像を使う。入口マットは `B/side/front-*` と `mat-*` の昼夜画像を参照する。
- MSFSの比較基準は `windows-b47-round2` のB47＋MS03 P1。受付背後と外壁下隅の改善、駐機80件、撤去後の復元を確認。MS04-fullの実機で西の細帯は消失。南の車画像の一部と緑の切れ込みは残る。両シムとも今回の性能測定はない。

## 第1回の統合試験を再開する最短手順

**第1回のMSFS固定入力はB47＋MS03 P1**。非公開の `local-only/resume-b47/README.md` に従い、resume-01 のB46入力を新規先にコピーして差分8件を適用する。差分側の SHA256SUMS は SHA-256 `777b52c37a74c895f7c7d802afd5bee9382d25ce070dfdcfc4f9e3d647346897`、復元後の候補ZIPは `c979fdb6ec24ef4aa7b404d753b41f7b38139aa31abdc2ead5e09653c2e1b05a`。下記のMSFS手順はB46用。第2回にこのSDK出力96件を照合して実機確認した。

前回の work がない場合は、非公開の `local-only/resume-01/README.md` に従う。下の例では `E="$R/local-only/resume-01"` に変更する。退避した178件と既存の設定2件を `SHA256SUMS` で照合できる。一覧自体の SHA-256 は `60fb7ae819722571752f6f7e925bfe8a16bf3995c4f4efdf58a5e9e03f143c3a`。この退避は両統合候補の再梱包用で、下記のモデル再制作には別途制作入力が必要。

保存済みの入力を使う。以下のパスは前回の保存先で、別の保管先から指定してもよい。work の Python やシェルスクリプトは実行しない。外部入力と実測資料は非公開で別途保管する。Git だけでは固定候補を復元できない。出力先に READY ができるまで使用しない。READY はローカルで候補 ZIP の照合が済んだことだけを示す。

~~~sh
R="$PWD/airports/RJSM"
E="$R/work/export"
REF="$E/integrated-xp01/transfer"
uv run python -m airports.RJSM.export_trials.xp.prepare \
  --terminal "$E/terminal-xp-join01/xp/on.zip" \
  --office "$E/office-xp01/transfer/candidate.zip" \
  --forecourt "$E/forecourt-xp04/out/candidate.zip" \
  --references "$REF" --dsftool "$DSFTOOL" --out "$OUT/integrated-xp01"
uv run python -m airports.RJSM.export_trials.msfs.prepare package \
  "$E/ms-b46-p1/input" "$OUT/terminal-b46-ms03"
~~~

- **integrated-xp01** は join01、Office、F02 の Lanes、BusPost、XP04 BusRoof の5パック。庇灯・東貨物・A01は含めない。3 ZIP の SHA-256 は [INPUTS](export_trials/xp/prepare.py)、REF から読む9件の JSON とハッシュは [references.json](export_trials/xp/references.json) に固定した。除外照合と撮影条件の復元にはこの9件を相対パスごと保存する。candidate.zip は `2ed230f078fe53111bf87c9f542017016c27c3d08ceee056848c7750fa3dac99`。
- [XP手順](export_trials/xp/windows.md)に従い、生成先の select_pack.py で停止中に一方だけ展開する。Global Airports の +40+141 と共通8矩形（主棟7件・Office 2件）の照合失敗時は停止。全下位タイルをベースメッシュまで確認して column-xp02 に合格した場合だけ B（柱列1件を追加除外）、未確認または列検査失敗時は A。既定タイルは現地で参照し、同梱しない。性能比較の A は既定、B は選んだ統合構成。東端15視点も同梱する。
- XP統合は停止中に scenery_packs.ini を退避し、既存順序と有効状態を保って上記5件だけを有効なGlobal Airports行の直前に明示する。起動前に5行だけの差分を確認し、起動後は今回のLog.txtで5件全てが上位にあると確認してから測定する。誤順・未確認時は比較無効。停止後に追加分だけ撤去し、ini・設定・ログと一覧を復元照合する。再生成時は同梱の windows.md と SHA256SUMS の該当行を更新する。既存の共有先は旧手順のままなので、優先順位の確認には上記のXP手順を使う。候補ZIP・READY・柱A/Bの31件は不変。
- **terminal-b46-ms03** は検査済み input（terminal/inspect.json と terminal/probe を含む）を使う。ZIP は検査ファイルを除いた156件で、files.json の SHA-256 は `daf33a22a1a5260d6a36ec962e62f4f46bd6abe01457a7f5b3fbd037c621decd`、candidate.zip は `98aaea029f585ffa39488cfabc95a92c13c098a871c6707b6f8fd42d984d3612`。同梱の [conversion.md](export_trials/msfs/conversion.md) に従い Windows で公式変換し、stage_b.py で rjsm-trial-terminal-p1 にまとめる。建物のみ40×20 mで除外。既定橋を維持し、待合室から橋への接続は設けず歩行は未判定。MS03 P1 の投影27面、立体227件と主棟1件のみ。MS02・P2・進入路・旧固定通路・計測物・検討用モデルを混ぜない。SDK 検査後の条件は [MSFS手順](export_trials/msfs/windows.md) を参照。

### 中間出力がない場合

[旅客棟の制作手順](scenery/terminal/REPRODUCE.md)から作り直す場合だけ local-only/terminal の xp-u.json（SHA-256 `7184e385756cb0b9300ab5b614c6d183435aba934a371336d04264e007ca0303`）、b46.json（`b2a48ab22649a65cd450d0dac11d96228304599f456628978364b7ce50f374ae`）を使う。再保存で blend のハッシュが変わるので、元の blend・textures・SHA256SUMS も保管する。異なるハッシュを自動承認しない。再制作したものは別候補として形状・材質・LOD と出力を再確認する。

XP の join01 は blend が `81882adce09d1c34766698a7f9245a334ab973f6123e3f964af31cd7382bc84c`。FACADES は今回の survey01/xp-fac.csv（`6e47fa69158a1613c82fcc4ef9104ea13a622f1091882bdca6835380fec7b42c`）。Office は未加工の出力から遠景窓の色と西矩形を再現する。RUN は work/export に存在しない名前にする。車寄せは下の「XP04 車寄せと東側バス停」に従う。上記3 ZIP の引数を順に join/on.zip、office/candidate.zip、xp04/candidate.zip に差し替える。

~~~sh
uv run python -m airports.RJSM.export_terminal "$OUT/join" --sim xp \
  --input "$R/work/terminal/xp-seam/join01" --manifest "$R/scenery/terminal/manifest.json" \
  --blender "$BLENDER" --dsftool "$DSFTOOL" --with-exclusions --facades "$FACADES" --closed-join
uv run python -m airports.RJSM.export_candidate "$RUN" --input "$R/work/annexes/c/Office" \
  --manifest "$R/scenery/annexes/Office/manifest.json" --blender "$BLENDER" --dsftool "$DSFTOOL" --notes "Local Office intermediate only"
uv run python -m airports.RJSM.export_trials.xp.office "$E/$RUN/xp" "$REF/combined.json" "$DSFTOOL" "$OUT/office"
~~~

MSFS は [B46 の許可リスト](export_trials/msfs/check_b.py)にある blend（`e6513f40b0db4aab5be3cb0c4d0f0a8eaedeccfeb2748ffaf8e6186ad69913ee`）と10 PNG、[MS03 P1](scenery/ground/ms03/README.md) の probe を除く124件を使う。P1 の相対パス別ハッシュの集計値と主棟 manifest のハッシュは [export_ms_integration.py](export_ms_integration.py) で検査する。

~~~sh
uv run python -m airports.RJSM.export_trials.msfs.prepare prepare \
  "$R/work/terminal/ms-b46/b/B46" "$R/work/forecourt/ms03/final/p1/msfs" "$OUT/input"
uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' \
  python "$R/export_trials/msfs/check_b.py" "$OUT/input/terminal"
uv run python -m airports.RJSM.export_trials.msfs.prepare package "$OUT/input" "$OUT/terminal-b46-ms03"
~~~

## 旅客棟

~~~sh
m=airports/RJSM/scenery/terminal/manifest.json
uv run python -m airports.RJSM.export_terminal "$OUT/ms" --sim msfs --input "$U" --manifest "$m" --blender "$BLENDER" --with-exclusions
uv run python -m airports.RJSM.export_terminal "$OUT/xp" --sim xp --input "$SHIFT" --manifest "$m" --blender "$BLENDER" --dsftool "$DSFTOOL" --with-exclusions --facades "$FACADES"
uv run python -m airports.RJSM.export_facade_check "$TILE" "$OUT/xp/precision.json"
~~~

通常は除外なしのoff.zip。--with-exclusionsを付けるとon.zipも作る。XPは調査した7件の始点から単精度対応の矩形を求める。除外を使わない場合は--facadesと全頂点検査も不要。MSFSは原点中心40×20 mの建物除外を診断用に生成する。除外の効き方と既定橋の残存は実機で判定する。同一GUIDの候補は択一。計測専用の目盛り・仮閉鎖部材とシム別の固定通路の有無をBlenderで検査する。XPの開口検査はu-shiftとu-entryの同一開口で使う。入口検査は制作時のprobeも指定フォルダに置き、`uv run --with shapely==2.2.0 python -m airports.RJSM.export_entry "$OUT/xp" --input "$SHIFT"` で実行する。MSFSのZIPは公式変換前の入力で、xml-previewは標準glTFの検査用。

## 地表と進入路

~~~sh
uv run python -m airports.RJSM.export_furniture --input "$F" --out "$OUT/trees" --blender "$BLENDER" --dsftool "$DSFTOOL"
uv run python -m airports.RJSM.export_furniture --input "$F" --out "$OUT/bare" --blender "$BLENDER" --dsftool "$DSFTOOL" --without-vegetation
uv run python -m airports.RJSM.export_surface "$OUT/fresh" --ground "$OUT/trees" --access "$E" --apron "$B" --blender "$BLENDER" --dsftool "$DSFTOOL"
a="$OUT/fresh/access/native-road"
uv run python -m airports.RJSM.export_landside "$OUT/ms-bare" --ground "$OUT/bare" --access "$a" --blender "$BLENDER" --without-vegetation --msfs-only
uv run python -m airports.RJSM.export_forecourt "$OUT/forecourt" --ground "$OUT/trees" --access "$a" --forecourt "$BUS" --manifests airports/RJSM/scenery/forecourt --dsftool "$DSFTOOL" --blender "$BLENDER"
uv run python -m airports.RJSM.export_apron "$OUT/apron" --input "$OUT/fresh/apron" --dsftool "$DSFTOOL" --blender "$BLENDER"
~~~

進入路の制作処理は植生ありのF02に含まれる共用物件を読み取る。export_surfaceは新しい作業先に必要な入力だけを複製し、子プロセスのRJSM_F02_PAYLOADに今回のF02を指定する。植生なしでは統合時に進入路の樹木・生垣も外す。両シムの旧F03比較用には上記export_landsideの--msfs-onlyを外し、--dsftoolを付けて uv run --with shapely==2.2.0 python で実行。植生ありでは--groundをtreesに替え、--without-vegetationを外す。上記の4パックは旧XP03の比較用。XP04は次の3パックを使う。AP01は別試験。いずれも既定道路の除外なし。

MSFSの地表は標準GLB全件を先に読み、Asobo有効化後に1メッシュずつリンクする。Macの--probeは公式変換とSDKを含まない。公道接続や地表高度は実機確認が必要。旧試作、付属棟、夜間追加照明、診断写真、計測専用候補、NAS転送はこの手順の対象外。

## MS01 地表単独試験

MSFSで最初に試す植生なし候補はMS01。上のms-bareは差分検査用に残す。地表担当の制作出力（trial/msfs）をMS01_INPUTに設定し、次のコマンドで未使用先へ書き出す。比較元・制作出力のprobeはローカル照合にだけ使用する。SDK変換前入力はcandidate.zip、相対パス別のSHA-256はfiles.json。NASへの自動転送は行わない。

~~~sh
uv run python -m airports.RJSM.export_ms01 "$OUT/ground-ms01" --input "$MS01_INPUT" --control "$OUT/ms-bare/msfs" --blender "$BLENDER"
~~~

## XP出発側の庇灯1基（試験専用、既定は未導入）

XP_ENTRYは上のxp-u-entry出力（offとonを収めるディレクトリ）、LIGHTSは外部のXP lights.txt、LIGHT_OUTは未使用の絶対パス。実機投入時は現行シムの定義で再確認する。リポジトリ直下で実行する。

~~~sh
uv run python -m airports.RJSM.export_canopy "$LIGHT_OUT/package" --terminal "$XP_ENTRY" --lights "$LIGHTS" --dsftool "$DSFTOOL"
"$BLENDER" -b --factory-startup -t 6 --python-exit-code 1 -P "$PWD/airports/RJSM/export_canopy_views.py" -- "$XP_ENTRY" "$LIGHT_OUT/package" "$LIGHT_OUT/views"
~~~

生成するcanopy.zipは独立したRJSM_Departure_Canopyのみ。試写用lights.json、外部資料、旅客棟を同梱しない。実機ではxp-u-entryの選択済みの一方と既定駐車場だけを固定し、追加パックだけをシム停止中にSCENERY_PACK_DISABLEDとSCENERY_PACKで切り替える。主棟が無効なら照明も無効にする。L01、独自地表、バス停、他の主棟と重ねない。昼、薄暮、夜で灯具の消灯、歩道・車道の広がり、庇上と建物内への漏れ、柱の透過、250 m前後での消失、フレーム時間とLog.txtを比較する。

## XP04 車寄せと東側バス停

[地表担当の生成手順](scenery/forecourt/README.md)に従う。BUSはDのBusPostとaudit.pyで作ったselection.jsonを含むフォルダ。ROOFは同じ手順のbuild.py --xp04で生成したBusRoofフォルダ自体。F02は上記treesを使う。--accessと--xp04-roofは択一。XP04の出力にA01は不要。

~~~sh
uv run python -m airports.RJSM.export_forecourt "$OUT/xp04" --ground "$OUT/trees" --xp04-roof "$ROOF" --forecourt "$BUS" --manifests airports/RJSM/scenery/forecourt --dsftool "$DSFTOOL" --blender "$BLENDER"
~~~

F02白破線19面、標柱、上屋の3パック13件。XP03からA01を除いた状態と比べて差は上屋OBJだけ。支柱と脚金具を車道側へ12 cm寄せ、軒先と灯具は維持。除外や投光を加えない。MSFSはDを維持する。

## MS01 の配置を分けた高度比較

前節で生成した ground-ms01（files.json、msfs、msfs/probe）を指定する。MS01専用。分割後のZIPは各構成のSDK入力のみで、3構成を同時に使わない。

~~~sh
uv run python -m airports.RJSM.export_ms01_split "$OUT/ms01-split" --input "$OUT/ground-ms01/msfs" --blender "$BLENDER"
~~~

p1 はF02の車寄せ・P1周辺、p2 はP2入口・通路・路肩・排水・轍と門、access は残る進入路・業務施設周辺。P1側とaccess側は同じLampのGUIDを使う。既存のMS01・D01・F03・A01・他候補を外し、シム停止中に1構成ずつ入れ替える。各ZIPの展開先は独立させる。公式変換はMS01と同じ標準GLB先読み後のAsobo有効化、SDK検査と撤去照合を行う。

## XP西側歩道の単独比較

`local-only/resume-west03/README.md` に従い、resume-round2のside02から画像10件を再利用し、差分9件を復元する。照合済みのXP02を基準に [west.py](export_trials/xp/west.py) で組み直す。guardなし。候補ZIPは SHA-256 `b9ae81fce0c4021f3e8a45d2f48f127cffb803c04f2401ebd039aa75a4207f97`。[撮影条件](export_trials/xp/west.md)と同梱のwindows.mdに従い、下位タイルの照合で柱Bを選べた場合だけ試験する。

west03柱Bは実機で西端まで連続し、柱脚・送迎デッキ扉下と東端3断面に明らかな問題なし。guardなしの歩道描画を採用する。夜の暗い筋の原因と通行は未判定。

## MS04とMS05の試験結果

**MS05は不採用。植生設定の範囲は拡大しない。** MS04-fullとMS05はそれぞれSDK 2回で138件一致。MS05単独の実機でも車線内の幹と影が残った。MS04の進入路とP2は保留、P1単独は未実施。

[試験時の手順](export_trials/msfs/ms05.md)でMS04-fullから独立したプロジェクトを作り、3.52 m²だけ植生密度と減衰距離を0にした。入力XMLの照合、配置BGLの変化、MS05の読み込みを確認した。BGL内での両属性の保持、対象木への適用と不成立の原因は未確定。[試験一覧](scenery/TEST_MATRIX.md)にSDK出力の比較と復元結果を記録した。

検証記録の再現には非公開の `local-only/resume-ms05/restore.sh` にMS04-fullの資料先と未使用の出力先を指定する。共有先 terminal-b47-ms05 の6件を照合済み。READYはplacement.xmlのSHA-256 `118477079ff4e80204b7470d4855d4b0f8ba50736ea6be002780423ed329488c`。

## 第3回　MS06の植生診断

MS04-fullの公式変換済みプロジェクトから、検査に合格したソースだけを別先へコピーする。既存Packagesや旧試験の出力を上書きしない。Windowsでは各候補のwindows.mdを使う。診断用と対照なしの同時導入は禁止。READYは各placement.xmlのSHA-256。

|NAS試験名|設定|XML SHA-256|
|---|---|---|
|terminal-b47-ms06-diagnostic|先行診断専用。車線と到着緑地の2面。常用禁止|76ebec92f198bb4d5b090087f42342da33f3b13acf3a71c99c19c04fff95620f|
|terminal-b47-ms06-target|車線内のみ。対照を除く。別途指示まで実機保留|62cb3bbeed016fbd5c9231ec8ba5de6ac10dc7e28ae79c35d2f06e8e47daccb5|

リポジトリ直下で、MS04をMS04-fullのREADY資料、MS05を前節の再現先、OUTを未使用先として実行する。非公開のresume-ms06は対照と診断座標だけを追加保存し、対象はresume-ms05のrequest.jsonを参照する。両出力の全ファイルを照合する。

~~~sh
bash airports/RJSM/local-only/resume-ms06/restore.sh "$MS04" "$MS05" "$OUT"
~~~

[生成処理](export_trials/msfs/ms06.py) はMS04のGLBを用いて車線と緑地を別々に検査し、Scale追加前の対象XMLがMS05とバイト単位で一致することを確認する。[Windows用の複製処理](export_trials/msfs/clone_ms06.py) は旧入力69 glTFと66 PNGの件数、プロジェクト定義、配置XMLのSHAを検査し、新規先のPackageSourcesで配置XML以外の全ファイルがコピー元と一致することを確認する。

### 属性を選んだ理由

[SDKのXML属性表](https://docs.flightsimulator.com/msfs2024/flighting/content-configuration/environment/scenery-objects/scenery-xml-properties/)ではVegetationDensityの0は密度0%、VegetationFalloffは境界の減衰距離、VegetationScaleは大きさの指定。[公式XML例](https://docs.flightsimulator.com/msfs2024/flighting/content-configuration/environment/scenery-objects/scenery-editor-xml-examples/)にはScale 0とDensity 31の併記がある。[エディタの説明](https://docs.flightsimulator.com/msfs2024/flighting/devmode/editors/scenery-editor/objects/polygon-objects/)は生成植生のExclude、DEMとTINの生成方式、重なったポリゴンの優先順位を区別している。公開資料からはScale 0とExcludeの同一性までは確認できない。

MS06はScaleだけの影響を調べるためDensityとFalloffをMS05の0に固定する。優先順位Layerは変更しない。別試験が必要な場合は外周・属性・パッケージ順を固定しLayerだけを変える。投影舗装の優先度やライブラリ配置物への効力は推定しない。道路・建物・地形・TINの除外は追加しない。

## B48の受付だけをMS04-fullで比較する

[生成処理](export_trials/msfs/b48.py)はB47＋MS04-fullの入力ZIPとツールZIPをSHAで固定し、新規先だけに展開する。主棟と計画内のSHAを差し替える処理は `substitute` に分離した。MS04 P1のみの一時展開でもこの2件だけが変わることを確認。今回の梱包と[公式変換手順](export_trials/msfs/b48.md)はfull専用。後続地表は別の構成で配置・件数を検査し、別のプロジェクト名を使う。異なる地表にMS04-fullの公式変換結果を流用しない。

リポジトリ直下から、BASEにB47＋MS04-fullのREADY資料、OUTに未使用の絶対パスを指定する。非公開のresume-b48には差分blend、4 LODの検査用glTF・bin、試写と平面図を保存。共通画像10件はBASEから復元する。

~~~sh
bash airports/RJSM/local-only/resume-b48/restore.sh "$BASE" "$OUT"
~~~

`terminal-b48-ms04-full` の候補ZIP SHA-256 は `a5b1a7f50458be6825f859e1addf0da26ce3885bd1709d83b48906302bfd04cf`。Windowsでは同梱windows.mdを使用。旧主棟の公式ファイルは再利用しない。地表の公式変換済みファイルは[専用コピー処理](export_trials/msfs/reuse_ground.py)でソース一致と参照を確認し、新規先だけにコピーする。MS05・MS06の植生指定は含めない。既定橋への通行は未判定。

## 第3回　XPの歩道の発光だけを比較する

`integrated-xp-lit03` はwest03-guardの柱Bを基準に、trial/flatの入力から再変換した[単独試験](export_trials/xp/lit03.md)。[生成処理](export_trials/xp/lit03.py)は柱BのDSFを維持し、最終ZIPの差がTrim_LITの1件だけであることを展開照合する。候補ZIPのSHA-256は `14f96e84fa0b57c3aae8c0db54d0c63531d941b73e67fd9c61ed02dc8e26580e`。旧候補と併用しない。

[再開手順](export_trials/xp/lit03_resume.md)のLにはNASの試験先を指定する。非公開のlocal-only/resume-lit03にもEmissive画像1件と照合表を保存した。NASなしの場合、同手順のunzip行を保存済みEmissive画像の新規作業先へのコピーに替え、最後はexpected.sha256と比較する。昼夜の採否は実機結果待ち。

## 第3回　P1南側の路肩だけを比較する

`terminal-b47-margin06` はB47＋MS04-full専用の差分。候補ZIPのSHA-256は `065f4287119a53e70ad82db772889fc8d6606173f35c28f45259d7cb0a39a2cd`。地表の[固定入力](scenery/ground/margin06/README.md)のうちpaired/p1/msfsのみを使う。進入路、P2無延長、主棟、配置はMS04-fullのまま。B48、植生診断、新しいP2は含めない。

[生成処理](export_trials/msfs/margin06.py)はP1の変更4件だけに既存の変換ツールと1面分の設定を付ける。非公開のresume-margin06にGLB 1件・PBR画像3件を保存。リポジトリ直下でBASEにresume-round2復元先のterminal-b47-ms04-full、PRIORに同じ復元先のms04/p1/msfs、OUTに未使用先を指定する。

~~~sh
bash airports/RJSM/local-only/resume-margin06/restore.sh "$BASE" "$PRIOR" "$OUT"
~~~

[Windows手順](export_trials/msfs/margin06.md)には公式変換とSDKに合格したB47＋MS04-fullの作業先が必要。元入力209件を照合し、P1Marginだけを公式変換する。[複製処理](export_trials/msfs/stage_margin.py)は参照の共有がないことを確認後、新規先で該当glTF・bin・専用画像3件とそのXMLだけを入れ替える。旧入力や既存パッケージに差分を上書きしない。

### Gate07（B47＋MS04-fullのP2入口と通路）

[出力処理](export_trials/msfs/gate07.py)の再開はリポジトリ直下で `bash airports/RJSM/local-only/resume-gate07/restore.sh "$BASE" "$PRIOR" "$OUT"`。BASEは第2回のterminal-b47-ms04-full資料、PRIORは復元したms04/p2-native/msfs、OUTは未使用先。投影一覧、GLB 2件、専用画像3枚の差分からZIPと手順を再生成し、共有時のSHA一覧と一致した。P1・進入路・主棟はMS04-fullのまま。Margin06、MS06、B48を混ぜない。

[Windows手順](export_trials/msfs/gate07.md)で変換済み67件を再利用し、入口と通路を公式変換する。共有画像とXMLを照合し、COMPの番号差だけなら通路の参照を合わせる。標準glTFのbinは地表担当の2件と一致。公式変換を模した合成入力で組立と容量集計を確認した。公道側の延長なし。実容量、砂利帯の境目と色差はSDKと実機で判定する。

### 第3回のXP比較基準

`windows-xp-round3` の既定Aとwest03-guard統合B（91947b172ff0、柱列除外あり）を参照する。双方とも初回接続不成立、2回目下降、3回目18秒で左前扉に到達、4回目退避。旧XP01既定も2回目に先端が動いた。判定には compare の prior-A、init、second、third、return と時刻を使う。移動中の jw_is_moving は0だった。各構成1起動で駐機の同一起動内反復は157.16→159.65、158.68→162.00 FPS、上空は280.63→286.34 FPS。改善の証明には使わない。[実機記録](scenery/TEST_MATRIX.md)に再現条件と限界を記載した。

### MSFSの旧俯瞰測定（MSL 425 m）

以下はB46の旧俯瞰条件を再現する場合に限る。最終統合ではGate 1直接駐機を採用した。旧俯瞰の値と比較しない。

- 同じPCでRJSM追加なしの既定Aと最終統合のみのBを別起動する。Bの構成名、SHA、実際の読込を記録。NASの performance01/windows.md に従って未使用先に展開し、[計測手順](EXPORT_PERFORMANCE.md)の sample に `msfs msfs-terminal-day-1` を指定。Aは default、Bは実構成ID。別々のA.jsonとB.jsonを compare に渡す。
- 再利用できる既定資料は windows-ground-ms02-p1/performance-A の methods.txt、before/afterのJSON・PNG、A.json。A.jsonのSHA-256は `b26bd35498e8c6105813b575ea95ec02ab965a7b658ab28f6ccf5cc061f30451`。windows-terminal-b46-ms03/performance-B のAと同一測定。05:30 JSTの83.07 FPSは過去の参考値。条件一致時だけ過去Aとの比較と明記して再利用できる。旧BはB46＋MS03 P1専用。
- Desktop-X670、MSFS 1.9.37.0、737 MAX BBJ、baseline/msfs-terminal、40.69734／141.38791、MSL 425 m、真185°、俯角79.5°、バンク0、カメラ2、既定ズーム。日363、晴天、視程138600 m、風約2.11 kt、UTC 03:00:55.91開始。交通・マルチオフ。オンライン状態、Community他パック、起動条件を照合。旧試験はexe.xmlの自動起動を一時抑制、Editor不使用。設定は変更せず一致しなければ新しいA/Bを取る。
- RTX 5090、621.24、2560×1369、Terrain 400、Objects 200、DLSS Balanced、Reflex ON、DLSSG 3、VSync 1、上限120。前景で機体固定、非ポーズ、暖機60秒＋10秒×3。測定中の撮影・操作なし。UTC開始差60秒超、欠測、読み込み継続、フォーカス移動時は組ごと再測定。SimConnect報告FPSの区間中央値3個の中央値を比較。通知間隔は描画時間とは別で、生成後の表示FPSは分からない。各1起動では差の再現性は未判定。

### MS07　MS06と同一範囲でLayerだけを変える

MS06はSDKビルド2回が一致したが、車線と緑地の木が両方残ったため不採用。[SDKのPolygon属性表](https://docs.flightsimulator.com/msfs2024/flighting/content-configuration/environment/scenery-objects/scenery-xml-properties/)はLayerをUINT32、既定0とし、重なるPolygonで1が0より優先される例を示す。MS07では両面に最小の正整数1を指定。植生生成や別パッケージへの効力は未確認。範囲拡大なし。

`terminal-b47-ms07-diagnostic` の配置XML SHA-256は `73e62f0d108f48d59e7d834b2a854d7f2fd4927d6f42e508b181420f33e797e7`。再開はリポジトリ直下で `bash airports/RJSM/local-only/resume-ms07/restore.sh "$MS06/diagnostic" "$OUT"`。MS06はresume-ms06で復元した親フォルダ、OUTは未使用先。[生成処理](export_trials/msfs/ms07.py)がMS06のSHAと2行を除いたバイト一致を検査する。

[Windows手順](export_trials/msfs/ms07.md)ではMS06の合格済みプロジェクトから新規先へコピー。パッケージ名 rjsm-b47-ms06-diagnostic を維持するので同時導入・上書き禁止。配置BGLのSHAで識別し、MS06と同一なら実機前に保留。異なっても植生への作用は昼の両地点で別々に判定する。対照は診断専用。

### Native08　yards-p1-p2だけを独立試験

B47で実機確認し、既定道路を使う構成として条件付き採用した。[選択仕様](scenery/access/native08/README.md)のうち進入路だけを外す構成。NASの terminal-b47-native08-yards-p1-p2 は配置XMLのSHA-256 `60593dc9accf2031c056d0ffe603ab5b4e1f1692c137ebcada15003ac670b171` がREADY。第2回のB47＋MS04-fullの候補ZIP展開先をINPUTとし、リポジトリ直下で `bash airports/RJSM/local-only/resume-native08/restore.sh "$INPUT" "$OUT"` を実行。OUTは未使用先。差分入力はselection.jsonだけ。[Windows手順](export_trials/msfs/native08.md)では同構成の公式変換済みinputを使い、新規プロジェクトに必要なファイルだけをコピーする。

[出力処理](export_trials/msfs/native08.py)の subtract は渡した配置ツリーから、名称とGUIDが一致する進入路3面、灯柱の共有GUIDと緯度経度が一致する3基だけを取り除く。後の主棟・P1・P2交換では交換後の配置にこの関数を適用し、対応する3モデル定義とglTF・binだけを外す。共有画像と灯柱4 LODは残し、required で残ったGUID・LOD・画像・バッファの参照を再照合する。今回のbuildとstageはMS04-full専用で、別構成に固定XMLを上書きしない。変更後の統合試験は別途必要。

### 第3回の統合対象はB48

`windows-terminal-b48-ms04-full` で公式変換・SDK・実機の受付を確認した。B47比で受付背後に床が見え、客席側から表示を読めた。B48を主棟に選び、MS04-fullの地表は個別に判断する。設計上の柱側0.905 mは歩行可能幅の実測値ではない。橋動作と通行は未確認。

[組立処理](export_trials/msfs/combine48.py)と[Windows手順](export_trials/msfs/combine48.md)はB48を起点にする。主棟4 LODと交換する投影面のPOSITION・索引を標準出力由来の値と比較し、Margin06・Gate07を独立選択する。自作進入路の有無と対象木のみの比較を分け、対照面は持ち込まない。手元の標準glTFと合成参照でB48＋Native08の配置SHAは60593dc9accf、主棟4 LODは入力と一致。準備時の検査後、下記9灯構成でWindows公式ファイルの組立・SDK・実機を確認した。

### XP lit03の初回停止と再検査保留

既知BのSHAは前回と一致し、DSFTool出力にI／0の組が再発した。[HEIGHTSの根拠と読み取り専用照合](export_trials/xp/HEIGHTS.md)に、深さ3・SCAL実測と公開実装からの推定を分けて記録した。初回Bで停止後、独立変換3回はA・BともI／−1だったが、windows-integrated-xp-lit03-recheckの再検査ではAがI／0で停止。実機導入・撮影なし。運用検査を変更せず、west03-guardを維持する。

### 次の統合に使うP1とGate 1の比較基準

主棟はB48、P1はMargin06を暫定採用する。[組立手順](export_trials/msfs/combine48.md)の `--margin` に公式変換済みの project-margin06 を指定し、P1Marginだけを取り込む。進入路とP2は次節の最終試験構成を使う。

`windows-terminal-b47-margin06` の実機は**B47＋Margin06**。南端の尖りと白い車の見え方は改善したが、車の輪郭の切れ、緑の切れ込みと色差は残る。統合時は compare/margin と同じ南端・近接・曲線、西端の細帯、両横断帯を確認する。

Gate 1直接駐機のBBJで移動前に左前扉への接続と再操作後の格納を確認。格納初回の受理は不明。再試験は同じ橋と接続先を区別し、機体移動前にEFB・側面・上方画像とStatus／Door／AttachedObjectIdを時刻付きで照合する。今回の接続先は540672、格納後は0。撮影移動後の71024641は対象不明の別IDで、自機再接続の証拠から除外する。B48での橋動作と歩行は別判定。[試験記録](scenery/TEST_MATRIX.md)を参照。

### 最終統合で維持する構成 terminal-b48-native-m06-g07（20:52:39 JST復元）

B48に暫定Margin06、Gate07無延長、Native08 yards-p1-p2を選択。B47＋Gate07で昼の暗い筋が緩和し、条件付き採用。MS04-full比のSDK実容量増は1,400,993 B（追加KTX2は1,399,936 B）。統合後の実容量は未測定。MS07は両木残存で不採用。対象・対照とも植生指定なし。

**再開時は共有済みの9灯構成をそのまま使う。** B47＋Native08で自作進入路3面と専用灯3基を外し、既定道路に戻すことで幹と自作車線の重なりが解消した。木は残り、MS07による除去効果は確認できない。P1の6灯とヤード3灯を維持し、ヤードなし案には切り替えない。最終試験では北端と従業員区画西端を低い両方向から確認した。従業員区画西端の舗装と既定地表の境界は要改善。前回の機体直下の高度差は最大6.475 m（light11）で、対象地点の実段差・通行は未確定。[実機記録](scenery/TEST_MATRIX.md)を参照。

[専用処理](export_trials/msfs/trial48.py)と[Windows手順](export_trials/msfs/trial48.md)を使用。READYはSHA256SUMSのSHA-256 `79538278f11547831907e855bb520ec3c1f5b1ab04d845272d65b396d8fe5b8e`。配置XMLはNative08と同じ `60593dc9accf2031c056d0ffe603ab5b4e1f1692c137ebcada15003ac670b171`。公式変換済み3プロジェクトから必要な315ファイルを新規先に複製。SDK後はB48の66画像のうち路肩3枚をMargin06に交換し、Gate07の3枚を追加した69枚のSHAと比較する。

Windows実測は windows-terminal-b48-native-m06-g07。315ファイルから組立、SDK 2回一致、警告・エラー0、144ファイルと69画像のSHA照合済み。Gate 1で初回接続、再操作後に格納。移動後の別IDは再接続に含めない。駐機80件一致。撤去前後144件、設定等18件とCommunity一覧99件を復元照合した。

再測定は[専用手順](export_trials/msfs/trial48.md)の gate1-park-day-1 を使用する。BBJ直接駐機・未接続・操縦席2・ズーム50、非ポーズで暖機60秒＋10秒×3。既定67.424 → 統合67.894 FPS（＋0.696%）、SimConnect通知間隔p95の代表16.436 → 16.094 ms。各1起動で改善判定は保留。旧俯瞰のA.jsonは使わない。[条件・実機結果](scenery/TEST_MATRIX.md)を参照。

再開はリポジトリ直下で `bash airports/RJSM/local-only/resume-b48-native-m06-g07/restore.sh "$INPUT" "$OUT"`。INPUTはB47＋MS04-full候補ZIPの展開先、OUTは未使用の絶対パス。resume-native08の選択入力と3試験から保存した画像SHA一覧を使う。Windows側で使う公式プロジェクトの再構築元はresume-b48、resume-margin06、resume-gate07。試験資料には変換済みモデル・SDK・実機画像を含めない。

### XPの初回接続とMSFSの進入路（19:37 JST）

windows-xp-jet210 はwest03-guard統合Bのみ。Gate 2で両N1ゼロから210秒待ち、UDP送信と標準UIクリックを各1回、独立起動で比較した。操作後45秒時点で両方未接続（0/2）。再操作なし。既定のみの同条件試験はなく、既定との差や原因を断定しない。前回の約100秒待機後の複数操作試験とは分ける。[実機記録](scenery/TEST_MATRIX.md)を参照。

19:37時点ではMSFSの進入路はMS07・Native08の実機結果待ち。当時は最終構成未決定。20:13に上記の9灯構成を最終試験対象に決定した。

### MS07実機後の進入路（19:53 JST）

MS07は配置BGLが32 B増えたが車線と緑地の木が残り不採用。Layerの植生への効力は未確定。共有済みのB48＋Margin06＋Gate07無延長＋Native08（ヤードあり・9灯）を維持し、従業員区画と既定道路の接続をNative08実機で確認することとした。

孤立時は only-p1-p2（ヤードなし・6灯）の構成が静的に成立する。[試験記録](scenery/TEST_MATRIX.md)に確認範囲を記載した。現行の専用処理はヤードありの配置と画像69枚を固定しているため、ヤードなしを試す際は別の配置・画像66枚の照合条件と新規先が必要。既存の検査条件は変更していない。

## 第4回の実行用候補と再生成

リポジトリ直下で実行。OUTは未使用先、Vは制作担当のNoto v2入力、Wは既存の試験資料。前回の実機結果で合格した構成と、新しい文字を使う候補を分ける。XPは[5件のオーバーレイの変換元](release04/Overlay-source/README.md)からDSFTool 2.4.0-b1で再生成し全DSFがバイト一致した。主棟と事務所の除外矩形はGlobal Airportsの対象始点を調べて算出。既定タイルや空港定義の再配布は行わない。

~~~sh
set -e
R="$PWD/airports/RJSM"
V="$R/work/release04/source/noto/v2"
W="$R/work/export"
mkdir "$OUT"
for mode in XP MS; do (cd "$V/$mode" && shasum -a 256 -c SHA256SUMS); done
uv run python -m airports.RJSM.export_terminal "$OUT/terminal" --sim xp --input "$V/XP" --manifest "$R/scenery/terminal/manifest.json" --blender "$BLENDER" --dsftool "$DSFTOOL" --with-exclusions --facades "$R/local-only/resume-01/survey01/xp-fac.csv" --closed-join
uv run --with numpy --with shapely python -m airports.RJSM.export_trials.xp.noto04 "$W/west03-guard/ready" "$W/lit03/ready" "$OUT/terminal" "$OUT/trial"
uv run python -m airports.RJSM.release04.runtime xp "$OUT/trial/input/candidate.zip" "$OUT/trial/input/files-B.json" "$OUT/xp"
uv run python -m airports.RJSM.export_trials.msfs.noto04 build "$W/b48-ms04/pack" "$V/MS" "$REFS" "$OUT/ms-trial"
~~~

REFS 内の sources.json は前回 windows-terminal-b48-native-m06-g07 直下のもの、verification.json は同じ試験の project-integrated から用意。Windowsで[公式変換・SDKの手順](export_trials/msfs/noto04.md)を実行する。生成した実行ZIPと同じビルドの検査記録を指定し、次を実行する。

~~~sh
uv run python -m airports.RJSM.release04.runtime msfs "$WINDOWS_ZIP" "$VERIFICATION" "$OUT/msfs"
~~~

両ZIPには日英README、NOTICE、OFL-NotoSansJP、LICENSE、LICENSING、LICENSES/CC-BY-SA-4.0.txtを同梱。XPのみOverlay-sourceを追加する。実行ファイルの全件照合、文字列とPNGメタデータの点検、空の一時先への展開照合を行い、comparison.jsonとfiles.sha256はZIP外に置く。MSFSの旧実行ZIP（74e8842ed48e）は比較専用。Notoの公式変換済み実行ZIPと混同しない。

XPの旧 xp-height04 は使用禁止。B専用ZIPに旧Aを期待していた。修正した [xp-height04b](export_trials/xp/verify04.md) は2候補を個別に固定し、差し替え前のZIP自体もBの31件と照合。Notoは専用のverify04.pyを使う。Windowsで合格したselectedと、実行用ZIPを別々に展開して照合し、後者のCustom Scenery配下5件のみを使う。実機の採否は[試験表](scenery/TEST_MATRIX.md)を参照。

Staff09は本命に含めない。別試験を行う場合のみ、BASEに従来の統合プロジェクトを指定して差分を組む。標準glTFのprobeは転送対象外。[比較手順](export_trials/msfs/staff09.md)の参照一覧は主棟に合わせる。

~~~sh
uv run python -m airports.RJSM.export_trials.msfs.staff09 build "$R/work/forecourt/staff09/ready/msfs" "$BASE" "$OUT/staff"
~~~

### 12月30日 23:17 JST の再開点

実機結果は[試験表](scenery/TEST_MATRIX.md)末尾を優先。XPはlit03採用後にNoto v2を試験。MSFSはNoto04の直接駐機とその前の旧統合の着陸試験を区別する。以下の2件は再梱包時に日英READMEだけを変更し、旧ZIPを保持した。出力先は work/release04/runtime 配下。両方とも文書更新後のZIPでは実機再試験なし。

|候補|実機との照合|SHA-256|
|---|---|---|
|xp-zip03/RJSM-xp.zip|xp-zip02から42件不変、実行31件一致、展開44件|be7efa8b21f6331d0ac81ab63c4ab9b6143cd1c9cb856129d7ed8efd2e993898|
|ms-zip02/RJSM-msfs.zip|ms-zip01から149件不変、windows-terminal-b48-noto04の実行144件一致、展開151件|430b6b2f4009bd657328c57b8c59a2d18e181575d5351cf139a022d6c880f617|

Sign05 Aの試験にはNoto04の作業先を維持する。MS_BASE は terminal-b48-noto04 の送付一式、MS_RETURN は windows-terminal-b48-noto04 の noto-sources.json と verification.json がある場所。Windowsでは生成先の windows.md に従い project-noto を参照し、新規先で主棟を公式再変換する。SIGN_RETURN は次のWindows返却先。入力とビルド後の照合は別々に行う。

~~~sh
uv run python -m airports.RJSM.export_trials.msfs.sign05 "$MS_BASE" "$MS_RETURN" "$R/work/release04/source/noto/sign05/a" "$OUT/sign05a"
uv run python -m airports.RJSM.release04.sign_delta msfs "$MS_RETURN" "$SIGN_RETURN"
~~~

Noto04との比較で許容するのは主棟LOD0/1とTrimのALBD、EMIS、COMP、NORMのみ。建物除外、地表と9灯は維持し、実機評価前は差し替えない。比較対象はkanjiClose/Angleの夜、arrivalFront/Angleの昼、吊り看板とエプロン側MISAWA。

## 12月31日 00:28 JST の配布候補

MSFSはSign05 A、XPはlit03を含むNoto04、編集用はrc05を選択した。前の出力は残し、work/release04/final に3つのZIPと SHA256SUMS を集約。実行ZIPはインストール前のWindows入力全件と相対パス・SHA-256を比較し、別の空ディレクトリに展開して文書を含め照合した。公開・登録は行っていない。

|ZIP|試験した入力と同じ内容|集約時のSHA-256|
|---|---|---|
|RJSM-msfs.zip|windows-terminal-b48-sign05a の27863ddc2cafから144件、文書7件|c70d952214450106f7cf1574620e69b092e19fe13b7a5ba9ab403068a375620c|
|RJSM-xp.zip|xp-zip02 の31件、付属13件中日英READMEだけ更新|81b404d71df54b53aa52f2aaa7b3ebf843be170fb6aa14aabf6076519ca75bb2|
|RJSM-Blender.zip|source/rc05 のZIPをそのままコピー|7f9dcc6b7cf6b2a10e129e04e50e8a21ecce6b2d1153358bbb955d6a26db2ee4|

**XPの説明書更新**　旧ZIP（SHA-256 `9005242878d7691a0ba41b6fd6a6bcb60dc9f6a147e30ab04c117059e7918064`）と旧SHA256SUMSは work/release04/runtime/pre-depart に保存した。現行ZIPとの差は日英READMEのみで、実行31件を含む42件が一致。旧到着試験の電源は参照先の誤りにより未判定。windows-xp-zip02-depart では電源投入を確認したB738で既定のみ・追加後ともGate 2の牽引サービスを利用できなかった。エプロンへ1回位置変更後にA8・A5経由で滑走路28から離陸。Gate 2からの連続出発は未成立。[試験記録](scenery/TEST_MATRIX.md)に条件を記載した。

**Windows報告の訂正**　windows-ms-sign05a-runtime/report.txt の「144件中差はTrimの4画像のみ」はKTX2本体69枚の比較に限る。元報告は保持した。Noto04からSign05 Aで、公式変換済み入力315件中6件（主棟LOD0・1のbin、TrimのALBD・COMP・EMIS・NORM）、実行144件中77件（上記4画像のKTX2、KTX2付属JSON 69件、modelLib.BGL、bglIndex.bout、layout.json、manifest.json）が変わった。配置BGLは同一。[変更ファイルと新旧SHA-256](release04/sign05-changes.tsv)のinputはSDK投入前、runtimeは実行ZIP内の相対パス。KTX2はruntimeの内数。実機での確認と限界は[試験表](scenery/TEST_MATRIX.md)を参照。

再梱包は前述の release04.runtime を使う。MSFSは SIGN_RETURN 内の rjsm-b48-native-m06-g07.zip と verification.json を指定し、XPは integrated-xp-noto04/input の candidate.zip と files-B.json を指定する。編集用はrc05の SHA256SUMS と照合。各ZIPを新規先に集め、その中で次を実行する。

~~~sh
shasum -a 256 RJSM-Blender.zip RJSM-msfs.zip RJSM-xp.zip > SHA256SUMS
shasum -a 256 -c SHA256SUMS
~~~
