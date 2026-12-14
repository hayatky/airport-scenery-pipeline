---
name: msfs2024-export
description: Convert a QA-passed clean scenery asset into an MSFS 2024 Community scenery package (COMP/DirectX Normal textures, glTF + LOD0-3 XML with stable GUID, SDK Project/AssetGroups build, and in-sim verification).
---

# MSFS 2024 Export & Verification

`scenery-asset-qa` に合格したクリーンアセットから、Microsoft Flight Simulator 2024 向けの glTF + LOD XML・COMP テクスチャ・SDK プロジェクト構成を作成し、Windows PC の MSFS 2024 SDK でビルド・実機検証する手順です。

## 前提と環境

- 入力：`docs/ASSET_SPEC.md` 準拠のクリーンソース（`.blend` および共通 PBR テクスチャ）
- ビルド・実機検証ホスト：LAN 内 Windows PC（MSFS 2024 導入済み）
- ツール：MSFS 2024 SDK（`fspackagetool.exe` / Scenery Editor）、MSFS 2024 対応 Blender Exporter
- **互換性の先行検証**：制作環境（Blender 5.3.1）と公式 Blender Exporter の対応バージョンが異なる場合は、本制作前に最小試験モデルで互換環境経由の書き出し（原点・軸・UV・法線・透過・LOD）を検証し、動作したツールバージョンを記録する。

### Blender 4.5 LTS と Asobo Exporter v5.4.7

SDK 1.5.7 付属の Exporter はそのままでは `gltf2_blender_image` の読み込みに失敗した。SDK 本体を保持し、ユーザー用コピーで `io_scene_gltf2` の画像・材質・アニメーション・Draco 関連のインポート先を変更し、旧パネル `MSFS2024_PT_importer_panel` を登録対象から外す。[疎通試験の変更箇所](../../../airports/ROMY/scenery/smoke_test/README.md) を参照する。確認済みの範囲は書き出しのみ。環境を更新したら最小モデルで再確認する。

## 手順

### 1. MSFS 2024 向けテクスチャのパッキング

共通 PBR ソーステクスチャから MSFS 2024 形式を生成する（2 のべき乗サイズ・PNG 入力、SDK 1.5.7 の検証構成では KTX2 に変換）：

| MSFS テクスチャ | チャンネル構成 | 備考 |
| --- | --- | --- |
| `<asset>_ALBD.png` | RGB = BaseColor (sRGB), A = Opacity | 不透明部は A=255 |
| `<asset>_COMP.png` | **R = AO, G = Roughness, B = Metallic** | Non-Color / Linear |
| `<asset>_NORM.png` | Tangent Space Normal（**DirectX `-Y`**） | OpenGL `+Y` ソースを反転する際は、エクスポーター側の `ASOBO_normal_map_convention` 処理と **二重反転しないこと** を必ず凹凸テスト用テクスチャで照合する |
| `<asset>_EMIS.png` | RGB = Emissive (sRGB) | 夜間発光がある場合。Day/Night 制御を設定 |

### 2. glTF + LOD XML（LOD0〜LOD3）の書き出しと GUID 管理

1. MSFS マテリアルタイプを割り当てる：
   - 不透明部：`MSFS Standard`（ALBD / COMP / NORM / EMIS）
   - ガラス部：`MSFS Glass`（近景でキャブ内部が正しく見える透過・反射パラメータを設定。超遠景 LOD3 では不透明 1 マテリアルへ統合可）
   - 夜間発光は `msfs_emissive_scale` を 10〜12、`msfs_day_night_cycle=True` を初期値とする。5.4.7 では強度が `emissiveFactor` に乗算される。昼間の発光漏れと夜間の白飛びを確認する。
   - 透過ガラスは `metallicFactor=0`、`roughnessFactor` は 0.06〜0.10、`baseColorFactor` のアルファは 0.18〜0.25 から調整する。テクスチャとの乗算後に、すりガラス状の曇りや鏡面反射で内部が隠れないか正面と斜めから確認する。
2. MSFS 2024 公式推奨（原則 4 段階以上、最終 LOD 目安 〜150 三角・1 材質、最終 `minSize=0` 扱い）を踏まえ、`PackageSources/modelLib/<asset>/` に LOD ごとの glTF とモデル XML を出力する：
   - `<asset>_LOD0.gltf` / `.bin`、`LOD1`、`LOD2`、`LOD3`
   - `<asset>.xml`（`<LODS>` の `minSize` を設定）
   - テクスチャは `PackageSources/modelLib/texture/` に配置する。
3. **GUID の固定と維持**：
   - モデル XML の GUID は **初回作成時に 1 度だけ生成** し、設計記録（`airports/<ICAO>/scenery/<asset>/`）へ保存する。
   - モデルの再書き出し・更新時は **必ず同一の GUID を維持** する（再生成すると既存の配置 XML との紐付けが切れる）。
4. 書き出し後の glTF について、三角形数だけでなく **UV シーム・法線分割後の実頂点数** を確認する（MSFS 2024 の LOD 選択は `minSize` に加え頂点数制約も影響する）。

### 3. Windows PC での SDK プロジェクト構成・ビルド・配置

`fspackagetool.exe` は `PackageSources` 単体ではなく **プロジェクト XML** を入力に取ります。

1. **初回プロジェクト作成**（Windows PC 側）：
   - プロジェクトルート XML（`<project>.xml`）、パッケージ定義（`PackageDefinitions/<package>.xml`）、および以下の `AssetGroups` を構成する：
     - SDK 1.5.7 ではモデルに `<Type Version="1">ModelLib</Type>`、配置に `<Type Version="0">BGL</Type>` を指定する。入力はそれぞれ `PackageSources/modelLib/` と `PackageSources/scene/` とする。
     - 各 PNG の隣に Asobo TextureLib が生成したテクスチャ XML を必ず置く。Type の指定だけでは KTX2 が欠落する。
   - SDK 本体やビルド生成物（`Packages/`, `_PackageInt/`）は Git にコミットしない。
2. **方位と既定施設の除外**
   - マニフェストの真方位は Blender の `+Y` が基準で、glTF では `-Z` になる。MSFS の配置 XML に限り `(heading + 180) % 360` の補正が必須。`targets/msfs2024/scaffold.py` で計算済みの値に再加算しない。除外範囲や撮影方位には適用しない。車寄せとエプロンの向きで照合する。
   - 空港統合時は `PackageOrderHint=CUSTOM_AIRPORT` とし、管制塔と搭乗橋をすべて置き換える場合だけ対象 Airport に `<DeleteAirport deleteAllControlTowers="TRUE" deleteAllJetways="TRUE"/>` を指定する。部分更新では残す設備を削除しない。
   - 配置と除外を同じ BGL グループの 1 個の XML にまとめる。ROMY では 2 個の XML を置くと Project Inspector の Load in Editor で Asset path selection が空になった。空港の name も指定し、Scenery Editor でエラーがないことを確認する。
   - 建物の範囲には FSData 直下の Polygon（version="0.5.0"、経度を横軸、緯度を縦軸にして反時計回り）を使う。Save Scenery が出力した頂点順と照合する。ExcludeDetectedBuildings、ExcludeOSMBuildings、ExcludeMSBuildings は UINT8 の 1 とし、GUID は targets/msfs2024/scaffold.py を参照する。地形を維持するため ExcludeTIN は指定しない。
   - ExclusionRectangle はライブラリ、汎用建物、SimPropContainer に限定し、excludeAirports と excludeAllObjects は使わない。空港全体の削除や舗装、灯火、航法データの一括削除を避ける。

3. **更新ビルド**
   - モデル・画像・テクスチャ XML と配置を同期し、プロジェクトのディレクトリで `fspackagetool.exe <project>.xml` を実行する。終了コードが 0 でも、今回の `BuilderLogError.txt` 追記分と `_RPTErrors.xml` でエラー・警告ともに 0 件を確認する。`layout.json` と実ファイルを照合し、全対象の KTX2 生成を確認する。再ビルド後も GUID と配置を維持する。
4. **重複建物が残るとき**
   - まず Marketplace → My Library でストリーム配信やサードパーティの同一空港アドオンを確認する。有効状態を記録し、候補を一つずつ一時無効化して空港を再読み込みし、同じ構図で比較する。検証後は元に戻す。
   - 残る場合は Developer Mode の Scenery Editor で提供元、パッケージ順、除外対象と範囲を調べる。作業コピーで自作モデルを一時移動し、Polygon の Excludes を一つずつ切り替える。ROMY では旅客棟と消防棟が OSM、管制塔背面の低層棟が detected の切り替えに反応した。試験移動は保存せず、プロジェクトを閉じて Community のみで再確認する。

### 4. 実機検証と記録

#### SimConnect で撮影条件を再現する

1. 機種、時刻、気象、描画設定、解像度を固定する。SimConnect 接続後に基準機体の位置と姿勢を設定し、視点ごとにカメラの基準座標系、位置、真方位、俯仰角、ロール、画角を記録する。
2. 毎回同じ基準ビューから保存した位置・姿勢を適用する。機体相対のカメラでは基準機体の向きを考慮する。構図と地表の読み込みが安定したら昼夜の同画角画像を保存する。
3. 視点移動後の待機時間と計測時間をそろえ、SimConnect のフレームイベントから FPS を取得する。各有効サンプルの `1000 / FPS` は推定フレーム時間（ms）として扱う。実測にはフレーム計測ツールを併用し、中央値・95 パーセンタイル、VRAM、測定方法を記録する。

Windows PC の MSFS 2024 実機で以下を確認し、記録を残す：

- [ ] 昼間・薄暮・夜間の外観（Normal の Y 向き二重反転／陰影逆転がないか最優先で確認）
- [ ] ガラスの反射・透過とキャブ内部の視認性
- [ ] 地表接地（スロープや DEM との浮き・埋まりがないか）
- [ ] 既存建物との重複がないか
- [ ] 距離に応じた LOD0 → LOD1 → LOD2 → LOD3 切替の自然さと遠景消失の有無
- [ ] フレーム時間（中央値・95 パーセンタイル）、VRAM 使用量、パッケージ容量
- [ ] 使用した Blender / Exporter / SDK / MSFS 2024 のバージョン、確定 GUID、ビルドログ要約、手動操作回数と所要時間

※ 実機未確認の項目は「未検証」と明記すること。SDK 本体や MSFS 付属ファイルはリポジトリへコミットしない。
