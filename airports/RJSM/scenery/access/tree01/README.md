# MS05　進入路の車線内1か所だけで植生密度を試す

試験用の[主棟ローカルmの入力](../../../work/access/tree01/final/request.json)と[配置図](../../../work/access/tree01/final/lane.png)。[実機写真への投影](../../../local-only/field-review/ms04-full/fit.jpg)と[推定の根拠](../../../local-only/field-review/ms04-full/README.md)はローカル限定。主棟と進入路の座標を固定し、P1の舗装とP2の入口には触れない。

- [進入路](../access.py)の中心線を北端（−21, −91）から南へたどり、64.3〜66.5 m、中心から西側へ直角に0.9〜2.5 mの長方形1個だけを使用。中心（−15.7174, −156.2098）mは画像からの推定。3.52 m²で、MS04の車道端まで2.00 m、白線まで0.887 m、最寄りの進入路街灯まで11.55 m。外側線に沿う南の木は対象外。
- [MSFS 2024 SDKの仕様](https://docs.flightsimulator.com/msfs2024/flighting/content-configuration/environment/scenery-objects/scenery-xml-properties/)に沿い、出力は[MS05専用手順](../../../export_trials/msfs/ms05.md)で植生密度と境界のぼかしを0にする。入力の範囲内で個体だけを選べる保証はない。地形・建物・道路・照明を変更しない。既定木が残る場合や別の木・影に影響した場合は保留し、範囲を拡張しない。

RJSMディレクトリから未使用先へ再生成する。MS04のGLBと配置XMLが必要。試験に渡すのは final の request.json だけ。初期のXML試作を含む a と project は使用しない。

~~~sh
uv run scenery/access/tree01/build.py work/forecourt/ms04/final/access/msfs work/access/tree01/check01
diff -r work/access/tree01/final work/access/tree01/check01
~~~

出力前に舗装と白線のGLBを読み、矩形の包含、破線の位置、中央線・外側線との離隔、街灯、原点・方位を検査する。SDKビルドと実機での除去効果は別判定。
