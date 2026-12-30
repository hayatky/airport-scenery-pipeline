# 既知の柱列除外Bに対するHEIGHTSの補助記録

この資料は原因の切り分け専用。既存の rows・check_overlay・下位タイル検査と選択判定を維持する。出力行の書き換え、許可組の追加、合格した試行だけの選別はしない。差が出た試行は停止のまま保存する。

## 確認した事実

2026-12-30の windows-integrated-xp-lit03 の static.txt と比較用ダンプ、ローカルのcolumn-xp02/B-fac7-str1.dsfを照合。WindowsのDSFTool 2.4.0-b1のSHA-256は `42cacb1f988000b9d49b193438f1c79baa96dc35d29ed5a371d423e0650ffbf4`。過去・今回・手元のBバイナリのSHA-256は `d423c5ffc75e4145212dec6ea23ce2d170aba3423c12bf612fd3e9cdd3619f26`。

- バイナリの16 bit POOLは1個、点数2、深さ3。対応するSCALは24バイトで、float32の倍率・オフセットは経度(0.015625, 141.375)、緯度(0.015625, 40.6875)、方位(360, 0)。高度の4組目はない。別の32 bitプールは点数0。[DSFの構造](https://developer.x-plane.com/article/dsf-file-format-specification/)に従って確認。
- 両ダンプはI、各31行、結果コード0。差は5行目のパス注釈と11行目のみ。旧BはHEIGHTS 0.03125 −1.0（上限2046.96875）、今回Bは0.03125 0.0（上限2047.96875）。Aはパス注釈以外一致。BのTrimとGlassはともにOBJECT、経度141.387776808、緯度40.696501869、方位4.998856°。OBJECT_MSL・OBJECT_AGL・地形パッチなし。
- prior-B-fac7-str1.txt のSHA-256は `5f9bc8c0c9fc7b0ff48800bcd96d1a3f58956d86b97ba57b1ee6650425357fda`、B-fac7-str1.txt は `db5960c2717d9f1aa321866dc26f837e1339f0a0bafbcfb4d13e606b01a93162`。改行・BOMを含むファイル全体の値。

## 実装から分かることと未確定の原因

X-Plane公開ソースの [DSFLib.cppのOBJECT読込](https://github.com/X-Plane/xptools/blob/bdfd9bbd529795356f1b474866df909642b0dbca/src/DSF/DSFLib.cpp#L947-L962) は深さ4以外を地面追従として扱う。このBの高度が1 m移動したと判断する根拠はない。

同じ公開ソースでは[倍率とオフセットをSCALから格納](https://github.com/X-Plane/xptools/blob/bdfd9bbd529795356f1b474866df909642b0dbca/src/DSF/DSFLib.cpp#L560-L572)し、[オーバーレイの推定処理](https://github.com/X-Plane/xptools/blob/bdfd9bbd529795356f1b474866df909642b0dbca/src/DSF/DSFLib.cpp#L671-L713)はOBJECTプールの深さを確認せず添字3を使う。深さ3では範囲外となる。[GuessGoodHeights](https://github.com/X-Plane/xptools/blob/bdfd9bbd529795356f1b474866df909642b0dbca/src/DSF/DSFLib.cpp#L249-L273)は下限をfloorで丸め、[DSF2Text](https://github.com/X-Plane/xptools/blob/bdfd9bbd529795356f1b474866df909642b0dbca/src/DSFTools/DSF2Text.cpp#L300-L307)が推定値を出力する。0と微小な負値が仮に入れば0と−1になり得る。これが変動の有力な説明だが、[Windows配布物](https://developer.x-plane.com/tools/xptools/)のビルドと当該コミットの同一性、実際に処理された値は未確認。OS記号が値を決めるという根拠もない。

## 再発時の読み取り専用照合

リポジトリ直下で、既知B、過去と今回の出力を順に指定する。ツールはDSFToolを起動せず、読み取った値とテキストの行差を標準出力へ表示する。行差は改行形式・先頭BOMを除く。別SHAのDSFは対象外。終了コードは導入可否を示さない。

~~~sh
uv run --no-project python -B airports/RJSM/export_trials/xp/observe_heights.py "$B_DSF" "$PRIOR_TXT" "$CURRENT_TXT"
~~~

実行ファイル、DSF、出力全文、初回停止ログを残す。既存のI／−1、A／0の組、A・B命令の差、柱列・全下位タイル・対象外への影響を従来どおり検査する。今回のI／0は不合格。補助記録はSELECTEDを作らない。
