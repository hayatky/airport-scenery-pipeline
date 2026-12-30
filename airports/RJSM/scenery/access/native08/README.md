# Native08　MS07が効かない場合の独立選択

2026年12月30日18:24 JST。[比較図](../../../local-only/field-review/native08/ready.jpg)上段はB47＋MS03で進入路と第2を既定にした実機画像、下段はMS04の地表形状。上下は同一投影ではない。赤は除去、黄×は専用灯のうち北の1基、水色は残す舗装、茶は路肩、濃色は既定に委ねる範囲。新構成の実機・SDKは未確認。

## 出力担当への引き渡し

[選択先](../../../work/access/native08/ready/)から1つだけ選ぶ。前提は work/export/ms04-round2/full/input の B47＋MS04-full。MS05以後の植生診断、P2Link、Margin06、Gate07を混ぜない。主棟の配置と建物除外を含むため配置XMLを追記しない。別の主棟へ移す際は地表の差分だけを使う。

|構成と除去一覧|地表投影|立体（主棟を除く）|灯柱|地表GLB / PNG|
|---|---:|---:|---:|---:|
|[yards-p1](../../../work/access/native08/ready/yards-p1/selection.json) 第2なし、ヤード維持|33|230|9|53 / 46|
|[yards-p1-p2](../../../work/access/native08/ready/yards-p1-p2/selection.json) 進入路だけ除去|38|231|9|62 / 58|
|[only-p1](../../../work/access/native08/ready/only-p1/selection.json) 第1単独|27|227|6|47 / 40|
|[only-p1-p2](../../../work/access/native08/ready/only-p1-p2/selection.json) 第1＋第2のみ|32|228|6|56 / 55|

各先には地表のGLB、画像、モデル定義、3種のJSONと project/PackageSources/scene/placement.xml を収録。selection.json は照合専用。主棟モデル・変換スクリプト・プロジェクト定義は出力担当が元入力から引き継ぐ。旧パックを同時に読ませない。[既存の組合せ処理](../../../export_trials/msfs/parking.py)で only 系は work/forecourt/ms04/final の p1/msfs を --p1 に指定し、必要なら p2-native/msfs を --p2-native に追加。--access は省く。yards 系は access の一部を残すため以下の選択を使用する。既存のパック処理には構成数の制約があり、未変更。

- 進入路だけを外す最小差分は TerminalDrive_asphalt（03a46933-fac2-539f-9888-76c969dd4745）、DrivePaint_white（1426a99d-3e38-5976-af66-a4a8f0853e23）、DriveDrain_gutter（83471f48-489e-5b12-8db5-64dd53a4b1f7）の投影3件と、主棟ローカルmで (−26,−111)、(−22,−145)、(−16,−177) の灯柱配置3件。P1内の Access_asphalt は維持。
- 共有GUID 2FD15761-AEA0-53A7-BC49-FF03CC503D5C と4LODを残す。P1の6基、東西ヤードの (74,−30)、(129,−30)、(−184,−31) を各1回。後者3基は舗装端から0.75、1、2 m。only 系はヤードとその灯柱も外す。第2に追加街灯はない。第2なしでは門・横断排水・通路・路肩・補修・入口を一括で外す。

## 採否を決める観察点

- [P1全景](../../../local-only/field-review/b47-round2/bridge/P1all.png)では既定道路の曲線が周回路へ向かう。[自作時の分岐](../../../local-only/field-review/ms04-full/compare/accessTop.jpg)で見える北端の横断帯も進入路の標示と一緒に外れる。P1の出発・到着横断帯は維持。残す白線10面はすべて舗装内で、除去舗装との重なりも各0.001 m²未満。P1Marginは周回路に接する。従業員区画の取付部と周回路の最短距離11.32 mは既定道路に依存する範囲で、路面の欠損長ではない。北端と従業員区画西端を低い両向きで確認し、不連続なら only-p1 を優先。
- [第2の既定と試作](../../../local-only/field-review/ms04-full/compare/p2fixed.jpg)では既定画像に車列と路肩がある。門の排水の舗装外面積は0.000005 m²未満。既定公道の端、南の色差、既定灯との重なりは画像だけでは未判定。門前の明帯まで舗装を延ばさない。第2の採否は別にする。

## 再生成

リポジトリ直下から `uv run airports/RJSM/scenery/access/native08/select_ground.py airports/RJSM/work/access/native08/rebuild01`。新しい出力先を使う。比較画像は local-only/field-review/native08 に出力先名で生成。元の配置SHA、地表の並び、GUID、参照先、灯柱座標、投影と立体の件数、白線・排水の包含を検査。2回の出力を diff -rq で照合し一致。Ruff check・formatを担当分で確認。
