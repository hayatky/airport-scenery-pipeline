# Base05　南側の舗装を比較する任意の地表

民間区画169fd1aから独立した **SouthTone** は両シムで初期無効です。既定の舗装が見えていて色の変化も十分なら追加しません。面の拡張、空港定義、標示、除外、灯火、整地、路面属性の変更を含みません。配布物の更新はありません。

[地理院の航空写真](https://maps.gsi.go.jp/#17/40.6996/141.3710/&base=seamlessphoto)の南側前列にある舗装の明暗を参考にしました。2026年12月31日参照、個別の撮影時期は不明です。水平に横切る色の境は画像の継ぎ目の可能性があり、再現しません。薄い色むらの幅と色、位置は推定です。写真や既定素材は入力していません。

地表の座標は[空港標点](../../../layout.json)から東北上mです。南側代表棟の底面中心から+Yを真方位005°に取り、正面側の既存舗装内で56×28 mのみを使います。シム別の位置調整は共通座標に戻しません。投影面は2三角形・単一LODで、既定地形に追従させます。建物の基礎を検査する際の警告はZ=0の平面では許容します。XPは透過色画像を持つドレープポリゴン、MSFSはALBD・COMP・NORMとProjectedMeshを使います。固定GUIDは名称から生成します。

## 再生成

RJSM直下から空いている出力先を指定します。DSFToolは手元の実行ファイルの絶対パスを環境変数で渡します。通常の生成は写真、過去のworkや代表棟を参照しません。

~~~sh
g=scenery/ground/base05
r=work/base05/ground/new01
b=/Applications/Blender.app/Contents/MacOS/Blender
uv run python "$g/build.py" "$r" --dsftool "${DSFTOOL:?DSFToolを指定}" --blender "$b"
~~~

出力担当に渡す単位は `xp/SouthTone/` と `msfs/` です。後者の変換スクリプトは共通処理の透過対象にB05を加えた作業コピーです。統合時も当該地表でBLENDを検査してください。生成中のprobeは標準glTFを再読込・再出力するだけで、Windows公式変換やSDK・実機試験は含みません。検査用DSF、probe、試写、編集テストをインストールしません。

以下は選択した候補の配置と試写を確認する場合だけ実行します。配置JSONは担当別の接地輪郭で、入力形式は[引渡しメモ](../../../work/base05/ground/handoff.md)を参照してください。試写用の建物は同じローカル原点のMainArcです。合成した黄線、白破線、目地は透明度の試験専用です。

~~~sh
uv run python "$g/screen.py" "$r/layers.json" work/base05/main/placements.json work/base05/context/placements.json
"$b" -b --factory-startup work/base05/main/a/RJSM_B05MainArc/RJSM_B05MainArc.blend -t 5 --python-exit-code 1 -P "$g/proof.py" -- "$r/proof"
mkdir "$r/edit" && cp -R "$r/textures" "$r/projection.blend" "$r/edit/"
"$b" -b --factory-startup "$r/edit/projection.blend" --python-exit-code 1 -P "$g/edit.py"
~~~

[試写比較](../../../work/base05/ground/proof.jpg)と[写真との照合](../../../work/base05/ground/ref.png)はローカル限定です。元の民間部を基準に、地表なしとありを同じ位置・同じ天候で比較し、線が薄くなる、矩形の境が見える、既定の明暗を損なう場合は該当シムで外します。
