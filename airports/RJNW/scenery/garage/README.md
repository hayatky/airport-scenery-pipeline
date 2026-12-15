# 能登空港の西側施設 / West service yard

除雪車庫の中心（北緯37.295316°、東経136.955391°）を原点とし、+Y を真方位336.77°、+X を66.77°としました。各棟の中心は[座標表](../coords.json)から WGS84 上で個別に換算しています。各基礎の下端は −0.8 m です。

| 区画 | 幅 × 奥行き | 造形と編集箇所 |
| --- | --- | --- |
| 除雪車庫 | 18.1 × 62.1 m | 西側に8区画の開口、柱と方杖、折板の庇、奥の窓、北端の事務室。Snow で始まる部品 |
| 倉庫 | 13.8 × 56.4 m | 南側で屋根が一段下がる構造。Warehouse で始まる部品 |
| GSE 車庫 | 14.3 × 67.3 m | 東側に連続扉、明かり窓、車止め。GSE で始まる部品 |
| 給油施設 | 12.4 × 18.5 m（庇） | 鋼製の上屋、機器室、北側の縦型タンクと防油堤、頭上配管、流量計、ホースリール。fuel と tank 関数で配置 |

[国土地理院の航空写真と測定方法](../../references/SOURCES.md)で屋根の範囲を、石川県の[空港脱炭素化推進計画](https://www.pref.ishikawa.lg.jp/shink/kuukou-k/documents/datsutanso_keikaku.pdf)の「空港施設の概要」で庇、車庫の開口と柱、給油所の外観を確認しました。資料には100 kLタンク1基とあります。白い縦型タンクを1基設け、円筒部分の体積が100 m³になるように半径を2.4 m、高さを約5.53 mとしました。寸法、防油堤と給油車への底部積み込み設備の細部は推定です。倉庫と車庫の用途区分、高さ、柱間隔、裏面、照明と配管は推定です。写真の画素を素材に使っていません。

## 再生成 / Rebuild

リポジトリ直下で未使用の作業名を指定します。Blender 5.3.1 で検証しました。

```sh
uv run --with numpy python -c 'from airports.RJNW.scenery._common.workflow import run; run("airports/RJNW/scenery/garage/build.py", "garage-new")'
```

出力先は `airports/RJNW/work/garage-new/` です。RJNW_Garage.blend と source を同じ階層に保ってください。2048 px 四方の不透明なアトラスを全距離で共有し、窓は発光色を持つ不透明面にしました。円筒部は側面の一か所で UV を開き、鋼板の継ぎ目と鋲の凹凸を画像で表現しています。LOD1 で細い折板やはしご、LOD2 で車庫内部とタンクの手すり、LOD3 で扉や庇の細部を省きます。

[検査結果](qa.json)には各 LOD の三角形数と glTF の実頂点数を記録しています。作業コピーで事務室の窓枠の高さ、帯の色、給油小屋の位置を変え、保存・再読込・再出力を確認しました。review は Blender の画像です。両シミュレーターでの接地、既定建物の除外、夜景、距離切り替え、性能は未検証です。

The origin is the snow garage. Run the command above from the repository root with an unused work name. Keep the blend file beside its source folder. The single vertical tank represents the 100 kL tank listed in the prefectural diagram. Building uses, heights and secondary details are estimates. Simulator verification is pending.

## 目視確認

`garage-05` の昼夜の近接画像で、除雪車庫の奥の窓枠と窓台、各区画の暖色照明、給油上屋の照明と配管を確認しました。上屋の天端と灰色の縁は全LODで同じ材質です。外壁の足元には汚れと雨だれを加えました。LOD0の各棟で最大の屋根面と壁面を測定すると、テクセル密度はそれぞれ除雪車庫で13.08と12.59、倉庫で11.41と11.81、GSE車庫で7.36と9.90 px/mでした。

既定の施設との重複を避けるため、manifest.json に X-Plane 12 のオブジェクトとファサードの除外矩形、MSFS 2024 の建物除外ポリゴンとその外接矩形を記録しました。
