# 日本航空学園の格納庫と実習棟 / Japan Aviation Academy

[座標表](../coords.json)の RJNW_JAA_Hangar_2（北緯37.296070°、東経136.961213°）を原点とします。+Y は真方位336.77°、エプロン側は −Y です。各区画を WGS84 上で個別に換算し、基礎を地表下0.8 mまで延ばしました。

| 部品名の先頭 | 航空写真上の幅 × 奥行き | 主な形状 |
| --- | --- | --- |
| West | 52.3 × 22.7 m | エプロンから奥まった西側の格納庫 |
| Main | 45.6 × 31.8 m | 尾翼を通す切り欠き、8枚の引き戸、青い立体文字、両脇の通用口 |
| Shop | 27.6 × 31.8 m | 低い実習棟の連窓と小窓付きシャッター。Main とは接続部で連結 |
| East | 85.1 × 41.2 m | 中央に塔屋を持つ大型棟、両端の換気口と窓 |
| School | 82.2 × 23.2 m | 北側の校舎、窓付きの連絡通路、西側の玄関庇 |

[国土地理院の航空写真と測定方法](../../references/SOURCES.md)で屋根の段差、棟の向き、塔屋、北側への通路を確認しました。[学園側の写真](https://pbs.twimg.com/profile_images/572248832889470976/Imt5p3bL.jpeg)で校名、尾翼の位置に合わせた扉、隣の低い棟の窓割りを確認しました。写真のどの部分が航空写真のどの区画に対応するかは推定です。区画数は実際の建物数を表しません。高さ、裏面、設備、夜間の点灯は推定で、窓の奥は明暗の異なる面で表現しました。写真やフォントファイルは同梱していません。

## 再生成 / Rebuild

Blender 5.3.1 とヒラギノ角ゴシックを使用しました。環境に応じて日本語フォントを用意し、リポジトリ直下で未使用の作業名を指定します。校名は build.py の SIGN から再生成できます。LOD1・2の文字に別のフォントを使うときは、環境変数 RJNW_SIGN_FONT に日本語フォントのパスを指定します。

```sh
uv run --with numpy python -c 'from airports.RJNW.scenery._common.workflow import run; run("airports/RJNW/scenery/hangar/build.py", "hangar-new")'
```

出力先は `airports/RJNW/work/hangar-new/` です。RJNW_Hangar.blend と source を同じ階層に保ってください。2048 px 四方のアトラスを Opaque と Glass が共有します。LOD1・2 では立体文字を同じ校名の画像に置き換え、LOD2 以降は窓を不透明面に集約します。LOD3 には主要5区画の屋根と外壁、扉、窓帯を残します。

[検査結果](qa.json)に各 LOD の三角形数、glTF の実頂点数、編集後の検査結果を記録しています。作業コピーで実習棟の窓枠の高さ、帯の色、塔屋の換気口の位置を変更し、保存・再読込・再出力を確認しました。review は Blender の画像です。両シミュレーターでの接地、既定建物の除外、透過、夜景、距離切り替え、性能は未検証です。

Run the command above from the repository root using an unused work name and an installed Japanese font. Keep the blend file beside its source folder. Roof sections are based on GSI imagery. The facade assignment, heights, lighting and rear details are estimates. Simulator verification is pending.

## 目視確認

`hangar-04` のエプロン側の近接画像で、縦方向の波板、継ぎ目の陰影、幅を広げた引き戸、尾翼用の切り欠きの奥行き、LOD0〜2の青い校名を確認しました。外壁の足元に雨だれと汚れを加え、夜間は外壁の投光器と実習棟・校舎の窓が暖色で発光します。

5棟の屋根のUVはすべてローカルの +X を +U、+Y を +V としました。LOD0で各棟の最大の屋根面と壁面を測定したところ、テクセル密度は7.82〜11.11 px/mで、同じ棟の屋根と壁の差は最大0.01 px/mでした。glTF出力時にはガラスと外壁が同じ画像と補間設定を使うため、最初のサンプラー設定を使うという通知が出ます。

既定の施設との重複を避けるため、manifest.json に X-Plane 12 のオブジェクトとファサードの除外矩形、MSFS 2024 の建物除外ポリゴンとその外接矩形を記録しました。
