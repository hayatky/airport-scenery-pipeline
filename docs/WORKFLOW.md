# 宮古空港で検証する制作工程

目標は、同じ入力と設定から両シミュレーターのパッケージを再生成し、人が判断した箇所と品質の変化を追跡できることです。現時点で動くのは素材取得、Blender での生成、検査と変換対象の集計までです。

## 1. 入力を固定する

[宮古空港の作業手順](../airports/ROMY/AGENTS.md)に沿って macOS と Blender 5.3.1 で作業します。再生成にはヒラギノ角ゴシック W6 が必要です。リポジトリのルートで fetch を実行した後、以下を実行します。出力名は未使用のものにします。

~~~sh
cd airports/ROMY
zsh blender.sh inventory model/ROMY.blend work/inventory.json
diff -u references/inventory.json work/inventory.json
zsh check-regeneration.sh first-pass
~~~

画像と配置の基準は [references](../airports/ROMY/references/) にあります。座標の原点と方位は概算です。滑走路両端とエプロン上の基準点を両環境で照合し、水平・垂直方向の誤差をメートルで記録します。

## 2. 管制塔を両環境に置く（計画）

最初はコレクション 50 と 54 を取り出します。plan の三角形数はモディファイア適用前の概算です。UV の欠落を抽出し、材質ごとに展開とベイクを行います。原点、単位、軸、テクスチャ、距離別の形状（LOD）を記録し、変換後の面数を再計測します。制作環境とエクスポーターが要求する Blender のバージョンが異なる場合は、書き出し用環境を分けます。

|対象|検証環境と処理|確認する成果物|
|---|---|---|
|X-Plane 12|Mac で [XPlane2Blender](https://github.com/X-Plane/XPlane2Blender) により OBJ8 を出力し、[WorldEditor](https://developer.x-plane.com/tools/worldeditor/) で配置と検証を行う|Custom Scenery 内のオブジェクト、テクスチャ、配置用 DSF|
|MSFS 2024|Windows PC に [SDK](https://docs.flightsimulator.com/msfs2024/flighting/introduction/sdk-overview/) を導入し、glTF と XML を配置して Developer Mode でビルドする|Community 用のパッケージとビルドログ|

SDK やシミュレーター本体は各環境に別途導入します。最初の手動操作は入力値と所要時間を記録し、繰り返す処理からスクリプト化します。

## 3. 空港全体へ広げる（計画）

管制塔の次は旅客棟の外観・内装、搭乗橋、貨物地区、地上施設へ広げます。滑走路、誘導路、駐機位置、灯火は各シミュレーターの空港機能に割り当て、既存施設との重複を検査します。

同じ機体、視点、天候、画質設定で導入前後を比較します。昼夜の近景と進入時の画像から、浮き、埋まり、透過、点滅、LOD 切り替え時の欠落を確認します。フレーム時間の中央値と95パーセンタイル、VRAM 使用量、容量、手動操作の回数と時間をビルドごとに残します。許容値は最初の実測を基に決めます。最後に別の作業ディレクトリから再生成し、記録にない手直しが必要だった箇所を次の自動化対象にします。
