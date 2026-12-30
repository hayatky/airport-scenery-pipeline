# 三沢の民航エプロン AP01 候補B

2026-12-30 JST。既定の舗装に薄く重ねる試験用の6面。全て初期無効。
F02、付属棟C、A01、旅客棟、駐機開始位置、誘導経路、既定灯火やサービスを変更しない。
地形編集、除外指定、路面属性、運用標示を含まない。地形追従用の平面なので各面2三角形、単一LOD。
各面に固定GUIDと個別の透過画像を持たせ、端を透明にした。ほかの空港やシムの画像は生成に使わない。

## 観察と採否

- [東京航空局の資料（2024年10月）](https://www.cab.mlit.go.jp/tcab/files/20241029_misawakoubo3.pdf) と [地理院の航空写真](https://maps.gsi.go.jp/#18/40.697300/141.387777/&base=seamlessphoto) を既存の配置図と照合。西側の舗装に色差があり、北側には方形の目地が見える。撮影時期と目地間隔の確証はない。両シムの既定舗装に目地があるため格子を追加しない。
- [展望デッキからの写真（2022年12月）](https://tanukineko.net/archives/128291) では濡れた面に不規則な補修の境と、橋付近の赤い斜線が見える。排水溝の位置・断面、業務通路の線形、橋の可動範囲、機種別停止線は確定できず、これらの形状・塗装は出力しない。
- [離岸後の機窓（2025年12月31日）](https://naogoo.net/2026/01/02/20251231%E3%80%80jal158%E3%80%801/) に合わせて左右の明るさと中央の陰を薄暮で点検した。雪の轍や濡れた反射は恒久的な汚れに含めない。各補修箇所、擦れの位置・幅・濃さは外観上の推定。

| 選択名 | 範囲と内容 | 推奨 |
|---|---|---|
| West | 西64 × 64 mの淡い色差と部分補修 | XP12で単独比較。MSFSは既定の使用感が強く保留 |
| Service | 西の業務通路付近42 × 12 mの小さな擦れ | 両シムで単独比較。車両や白線との位置関係を確認 |
| Seals | 26 × 14 m内の短い補修跡 | 近接のみで有効。既定目地と不自然に交差する場合は除外 |
| Wear1 / Wear2 / Wear3 | 各30 × 39 m、東・中央・西の順。機体左右の擦れ | 駐機方向に差があり保留。番号は共通配置図の仮番号 |

XP12では黒縁付き誘導線、赤い斜線と白線、MSFSでは既定の濃い目地と斜めの搭乗橋が比較の基準。
比較画像・駐機点照合はローカルの work/apron/ref のみに置く。基準点照合は機体輪郭や標示全長の検査を兼ねない。
Bでは各面の曲率と長さを変え、中央の推定軸の左右5.5 m、共通の橋の支点から27 m内を Wear2 で透明にした。全域を反復するテクスチャは使わない。

## 再生成

リポジトリ直下で未使用の出力先を指定。--models-only なら地表、付属棟、旅客棟は不要。試写する場合だけこの引数を外す。既定の試写には work/ground/f、work/terminal/s と xp-s-shift、work/annexes/c が必要。
旅客棟の差し替えは[共通の参照設定](../ground/README.md)を参照。DSFTool はローカルの実行ファイルを指定する。

~~~sh
g=airports/RJSM/scenery/apron
r=airports/RJSM/work/apron/review01
b=/Applications/Blender.app/Contents/MacOS/Blender
d="${DSFTOOL:?DSFTool のパスを指定してください}"
uv run "$g/build.py" "$r"
"$b" -b --factory-startup -t 6 --python-exit-code 1 -P "$g/views.py" -- "$r" --models-only
"$b" -b "$r/projection.blend" --python-exit-code 1 -P "$g/inspect_apron.py"
uv run python "$g/handoff.py" "$r" Service --dsftool "$d" --enable Service
uv run python "$g/handoff.py" "$r" West --dsftool "$d" --enable West
uv run python "$g/handoff.py" "$r" first --dsftool "$d" --enable West Service
uv run python "$g/handoff.py" "$r" all --dsftool "$d" --enable West Service Seals Wear1 Wear2 Wear3
~~~

同一パッケージなので試験ごとに一つだけ使用。組み合わせる際は --enable に列挙して生成する。
各候補の payload/xp は [Draped Polygon](https://developer.x-plane.com/article/draped-polygon-polfac-file-format-specification/) のRGBAと明示UV、DSFを含む。
payload/project は [ProjectedMesh](https://docs.flightsimulator.com/msfs2024/flighting/content-configuration/environment/scenery-objects/scenery-xml-properties/) の配置を含む。payload ごと移して、AsoboアドオンのあるBlenderで同梱の export_projected.py を --probe なしで実行し、Project.xml をSDKでビルドする。probe 内の標準glTFは検査専用。

## 検査範囲

work/apron/b の cockpit、joint、west、above、bridge、dusk-detail は全6面と同名の -before を比較できる。
試写の5 m格子、黄色い仮線、薄暮照明、比較用の高さ差は出力しない。bridge は既定橋用に調整した旅客棟の固定部のみで、シムの可動橋は含まない。
各面の自動QAはエラー0、建物用の基礎警告各1件。DSF往復の最大座標誤差は全6面で6.9 mm以内。標準glTFの透過、UV、接線、面数とALBDの透明度を検査した。
Asobo出力、SDKビルドと両シム実機は未確認。導入前後で3バースから昼・薄暮の誘導線、橋下の斜線、サービス車両、路面の矩形境界・ちらつき・濃さ、遠景の消失を確認する。既定の標示が暗くなるか既定面より不自然なら該当面を外す。


MSFS は新規生成した payload のみを使う。両区画とも RJSM 直下の共通 export_projected.py をコピーする。Windows 側では Blender の --factory-startup --python-exit-code 1 -P payload/export_projected.py で通常の GLB を先に読み、続いて Asobo を有効化する。旧出力先のスクリプトを再利用しない。自動の --probe は標準 glTF の検査に限る。
