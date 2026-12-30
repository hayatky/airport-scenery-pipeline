# 第3回　MS04から独立した駐車場の試作

2026年12月30日17:26〜17:33 JST。統合・配布には未採用。元のMS04と同じGUIDを使うため同時に導入しない。植生のMS06とは組み合わせない。MS04-fullの実機観察と、今回の平面試写・標準glTF検査を区別する。

|入力（work/forecourt/margin06/paired 以下）|変更と採否|
|---|---|
|p1/msfs|単独比較を優先。P1Marginの境界2頂点を内側に戻し、縁石を曲げて路肩の端の草を暗くした。追加面97.03→94.34 m²、最大後退0.52 m。白い車画像の切れと既定側にある緑の切れ込みを目立ちにくくする案。既定画像の消去はできない。変更はGLB 1件とPBR 3枚。既存進入路・周回路との重複は各0.001 m²未満。|
|p2-native/msfs|公道への延長は保留。門外側から敷地内1.85 mだけ砂利色を混ぜ、既定画像との境の色差を比較する。門、排水、舗装面の外形・配置は固定、外形差0 m²。入口だけ専用の2048角3枚を使用（PNG約11.5 MiB増）。材質名変更があるため出力の検査対象を確認する。接続の改善が実証できるまで統合しない。|

[第1の実機画像と境界案](../../../local-only/field-review/margin06/p1-review.jpg) ｜ [第2の3視点](../../../local-only/field-review/margin06/p2-review.jpg) ｜ [第2の材質比較](../../../local-only/field-review/margin06/p2-material.jpg)

第1はP1southernの歩道・既存路肩の9点から境界を近似投影した。画像上の当てはめ残差は5〜17 pxで、後退幅に対して無視できない。第2はP2span、X、Yの順に外端8.37 mを基準とし、画像上の明帯まで約4.24、4.12、4.88 m。20.9〜23.5 px/mの近似であり、明帯が公道端と確認できない。P2entryFixも参照。次は車道の縁と通過車両を同じ低い画角で照合する。4.2 mの延長を前提にしない。

## 再生成

リポジトリ直下でMS04の固定入力と未使用の出力先を指定する。BLENDERは既定でmacOSのBlender 5.3.1。配布入力にprobeと比較画像を含めない。

~~~sh
R=airports/RJSM
bash "$R/scenery/ground/margin06/run.sh" "$R/work/forecourt/ms04/final" "$R/work/forecourt/margin06/rebuild01"
~~~

GLB再読込、舗装の包含・差分、変更対象外の照合、標準glTFのP1 47件とP2 9件を確認。公式変換・SDK・実機表示は未確認。比較図は local-only/field-review/margin06 で uv run --with numpy --with shapely --with pillow python compare.py を実行する。画像と既定の比較データはローカル専用。
