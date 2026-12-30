# MSFSの既定固定通路が残るときだけ使う計測手順

ローカル保留。通常用の native45、XP用の派生モデルとは排他。計測用は旧 msfs-u-gauge の形状を再現する。入口やポールを直した通常候補には重ねない。既定の固定部が消えたとき、または可動部しか残らないときはこの方式を使わない。

## 4.5.17での再生成

リポジトリ直下から未使用の絶対パスに出力する。旧計測候補は比較対象の .blend、textures、lettering.json、inspect.json、probe を含む。通常候補の生成処理とは別に実行する。

```sh
R="$PWD/airports/RJSM"
S="$R/scenery/terminal"
W="$R/work/terminal"
bash "$S/msfs_gauge45.sh" "$W/msfs-u-gauge" "$W/new-survey-only"
```

出力は new-survey-only/gauge45。Python 3.11、bpy 4.5.17、NumPy 1系の隔離環境で保存と再読込を分ける。4.5のエンジンはCYCLES。旧モデルは5.3で構造だけを読み、4.5の生成物と比較する。コレクション名、目盛り数、通路・橋脚の除去、全段階の厳格QA、標準glTFの属性と画像を照合する。

## 既定固定通路と主棟の接合

別のスクリプト msfs_portal45.sh に、順にモード、入力JSON、共通 u-entry-b のディレクトリ、作成先を絶対パスで渡す。利用者の測定値を空港直下の local-only/terminal に保存し、出力先は work/terminal 内の新規ディレクトリにする。既定モデルや画像は読み込まない。仮値は test のみ。次の例は保存せずに形状を検査する。

```sh
bash "$S/msfs_portal45.sh" test "$R/local-only/terminal/msfs-u/fixtures/a.json" "$W/u-entry-b" "$W/test-portal"
```

入力は単一のJSONオブジェクト。座標は主棟ローカル、距離はm。経緯度や機体原点を直接入力しない。

|キー|内容|
|---|---|
|sim|MSFS|
|status|仮入力は test。実測時は measured|
|fixed_bridge_present|既定の直線通路が残る場合のみ true|
|evidence|実測時は撮影条件と根拠を記録した資料の識別子を必ず指定|
|center_x_m|壁との交点での開口中心X|
|floor_z_m|主棟原点から測った通路の歩行面高|
|width_m、height_m|壁に必要な開口幅と床からの高さ。光漏れ防止等の調整分も含める|
|intrusion_m|壁外面Y15.21から既定通路の床が室内へ入る奥行き。内端Yは15.21からこの値を引く|

実測後にだけ第1引数とJSONのstatusを measured にし、実測資料と対応づける。試験用ファイルの値は転用しない。指定値から壁の左右と上部を作り、梁端を調整し、既定床が占める範囲だけ仕上げ床を切り欠く。LOD0〜2は開口寸法と三角形の外接箱による干渉を検査し、LOD3は閉鎖壁を維持する。計測目盛り、自作通路、支柱は含めない。実測時にだけ共通入口の修正を適用し、再読込、全LODの厳格QAと標準glTF出力を行う。

対象は壁に直交する矩形の通路。壁区画X18.65〜25、既存床Z4.50、上部外装下端Z7.33の範囲内で使う。床高が異なる場合や間仕切り等に干渉する場合は保存前に停止する。斜めの通路、段差の処理、床躯体や屋根の厚さの取り合いは別途断面を確認する。試験が通っても実機で床と壁の交差、夜間の漏光、支点の位置、サービス動作を確認するまで接続確定としない。

遠景改善を併用する場合、msfs_portal45.sh の第5引数に ms-fitted を追加する。第3引数には msfs_lod45.sh が作る assets ディレクトリも使える。入力省略時の第5引数の既定値は native45。開口生成後に遠景改善を適用してから干渉判定する。例では実測用モデルを保存しない。

```sh
bash "$S/msfs_portal45.sh" test "$R/local-only/terminal/msfs-u/fixtures/a.json" "$W/normal-new/assets" "$W/portal-check-new" ms-fitted
```
