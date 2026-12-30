# Staff09　従業員区画の西端のみを比較する独立案

**保留。採用構成はNative08のまま。** [比較図](../../../work/forecourt/staff09/ready/compare.png)はベースカラーの平面試写。上段は既存、下段は自作砂利を暗くして混ぜた案。背景は範囲外を示す。既定画像は素材に使わない。実景の施工境界や舗装材が確定したものではない。

[従業員区画の両方向](../../../local-only/field-review/b48-native-m06-g07/compare/staff.jpg)で直線状に切れる西端の内側だけを変更。明るい砂利を混ぜた初案は、道路側の暗い土と逆方向なので撤回。採用試験用の案では外端12 cmの平均RGBが79/79/78から73/69/65へ変化する。1 m以上内側では元画像と一致。白い車画像や路肩そのものは変えない。

## 引き渡しと再生成

リポジトリ直下から未使用先に `bash airports/RJSM/scenery/ground/staff09/run.sh airports/RJSM/work/forecourt/staff09/rebuild01`。入力は [MS04](../ms04/README.md) の access/msfs と p2-native/msfs。Blender 5.3.1。出力担当は [ready/msfs](../../../work/forecourt/staff09/ready/msfs/) の投影2件だけを別作業先で公式変換する。probe は標準glTF検査用。差分単独で導入しない。

- 元の StaffLot_asphalt 1件を同GUIDで差し替え、StaffEdge_staff09 を1件追加。差分の placement.xml はこの2件のみ。元配置を二重に読ませず、他の配置と既存の共通アスファルト画像を維持する。外端のUV範囲は2×8 mで128 px/m。256×1024のPNG 3枚、計1,120,200バイト増。投影38→39、三角形2増、立体232と灯柱9基は維持。
- 分割面積7.719 m²。GLB再読込で元との対称差・相互重複はいずれも0 m²。白線まで14.20 m。標準glTF 2件を確認し、独立再生成2回の msfs が diff -rq で一致。SDK変換、実機の色差、ミップ境界と描画負荷は未検証。
- 試す場合は同条件のstaffTop、staffEast2、staffW1を昼夜で比較。入口の直線だけが強くなる、境目に割れ・点滅が出る、既定の車画像が強調される場合は採用しない。位置と範囲は変更しない。
