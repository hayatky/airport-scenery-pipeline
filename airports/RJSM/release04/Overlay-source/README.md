# RJSM の自作オーバーレイ ｜ Original RJSM overlays

作者は hayatky です。利用条件と配置資料は [NOTICE.md](../NOTICE.md) を参照してください。各テキストのファイル名から拡張子を除くと、対応するパック名になります。

旅客棟と事務所棟にはそれぞれ自作の外装とガラスを配置し、F02 は車寄せの白線、BusPost と BusRoof は標柱と上屋を配置します。位置は航空写真と施設資料から推定した配置設計を使いました。重複を避けるため、X-Plane 12 の Global Airports で重なるファサードと柱列の始点を調べ、単精度でも対象が内側に残るよう独自の矩形を算出しました。旅客棟はファサード7矩形と柱列1矩形、事務所棟は2件を覆う1矩形です。他の3パックに除外はありません。既定の配置行、施設モデル、空港定義や元タイルは収録していません。

空の作業先で次のコマンドを5件それぞれに実行します。例の RJSM_Misawa を対象のパック名に置き換えてください。DSFTool 2.4.0-b1 を別途用意してください。出力は対応パックの Earth nav data/+40+140/+40+141.dsf に相当します。比較時はインストール済みのファイルを上書きしないでください。

~~~sh
DSFTool --text2dsf Overlay-source/RJSM_Misawa.txt RJSM_Misawa.dsf
~~~

Author: hayatky. See [NOTICE.md](../NOTICE.md) for terms and references. The five files place original terminal and office models, white markings, a bus stop post and a shelter. Positions were estimated from imagery and facility information. We measured overlapping facade and column string starts in Global Airports and calculated our own single-precision-safe exclusion boxes. The terminal uses seven facade boxes and one string box. The office uses one box for two facades. The remaining packs have no exclusions. No stock placement records, assets, airport definitions or source tiles are included.

Run the command with DSFTool 2.4.0-b1 in a separate workspace for each matching pack name. Compare the result with Earth nav data/+40+140/+40+141.dsf in that pack. Leave installed files untouched.
