# MS02　MSFS地表の個別試験入力

[出力手順](../../../EXPORT.md)の ground-ms01 と ms01-split を生成した後、リポジトリ直下で実行する。OUT は両作業先の親。既存入力に書き込まず、新規の ms02 を作る。Blender は 5.3.1。BLENDER を指定する場合は実行ファイルのパスを環境変数として渡す。

~~~sh
bash airports/RJSM/scenery/ground/ms02/run.sh "$OUT/ground-ms01/msfs" "$OUT/ms02" "$OUT/ms01-split/packs"
~~~

1. p1/msfs を先に試す。P1Margin は南の車画像の切れ目と西の舗装境界に沿う2区画。自作のアスファルトと砂利の色・法線・材質画像を補間し、西端は外側へ暖色を強めた。既存の舗装・標示・植生帯は編集しない。
2. p2/msfs は別試験。P2Link は門の外側に接する幅約8.37 mの辺から公道方向へ8.2 m延ばす。末端は幅7.3 m、中心を門の西側へ2.95 mずらした。公道直前の推定形状。公道への接続判定は実機で行う。
3. access/msfs は進入路単独でMS01分割時のまま。3構成はそれぞれMS01分割時のパッケージ名と既存GUIDを引き継ぐ。MS01と同時に置かず、各構成も別起動とする。

prepare.py は自作の投影面の外周を読み、各試作を別フォルダーに生成する。build.py は追加面のみGLB化する。共通の export_projected.py で標準glTFを確認し、check.py で既存GLB、変換後のバイナリ、配置XML、画像、追加面の面積を照合する。変換入力は各 msfs の probe を除く部分。公式変換・SDKビルドは別工程。比較写真・計測値を素材にしない。
