# Gate07　第2駐車場入口の軽量化（MSFS試験用）

出力担当は [ready/msfs](../../../work/forecourt/gate07/ready/msfs/) を単独で `p2-native` に指定します。`probe/` は検査用です。[Margin06](../margin06/README.md) の第2とは排他です。第1の確定入力には触れません。第2の公道端が実機で判明するまで延長せず、MS04の排水、門、配置、GUIDを維持します。

[近接比較図](../../../work/forecourt/gate07/ready/compare.png) は左から次の3案を同じ縮尺で地表に投影した計算画像です。灰色は範囲外です。実機の背景との色差は未確認です。

| 案 | 追加PNG合計 | 入口の仕上げ |
| --- | ---: | --- |
| MS04 | 0 | 通路のUVと素材を全面共用。砂利の移行帯がなく、Margin06との帯内の色差はRGB平均絶対誤差7.39/255 |
| Margin06 | 11.58 MiB | 2048角3枚で入口全体を張り替え |
| Gate07 | 2.11 MiB | 外端から内側1.85 m、約13.38 m²だけに1024×512の3枚を使い、残りは通路へ統合 |

Gate07は128 px/mを維持し、斜めの帯を列ごとにV方向4 m周期で格納します。U方向は8 mです。帯内219,249点の画素中心でMargin06とALBD・COMP・NORMのRGBが一致しました。内側704,330点はMS04に対し法線のみ最大1/255の差です。投影範囲の対称差は0.000019 m²です。

追加PNGは約82%減、同形式・同じミップ条件なら専用画像のメモリは約1/8です。投影5件のまま446→448三角形で、描画呼び出しの増加は見込みません。標準glTFの検査は門の4段階を含む9件が通過しました。SDK変換、圧縮後容量、実機の負荷、近接・斜め遠景でのV折返しと通路境界の継ぎ目は未確認です。

## 再生成

リポジトリ直下で未使用の出力先を指定します。Blenderの場所は環境変数 `BLENDER` で指定できます。

```sh
R=airports/RJSM
bash "$R/scenery/ground/gate07/run.sh" "$R/work/forecourt/ms04/final/p2-native/msfs" "$R/work/forecourt/margin06/paired/p2-native/msfs" "$R/work/forecourt/gate07/rebuild01"
```
