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

## 手順

### 1. MSFS 2024 向けテクスチャのパッキング

共通 PBR ソーステクスチャから MSFS 2024 形式を生成する（2 のべき乗サイズ・PNG 入力、SDK が DDS 変換）：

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
     - `ModelLib` アセットグループ（入力：`PackageSources/modelLib/`）
     - 配置用シーナリー（BGL）アセットグループ（入力：`PackageSources/scene/` の配置 XML）
   - SDK 本体やビルド生成物（`Packages/`, `_PackageInt/`）は Git にコミットしない。
2. **更新ビルド**：
   - macOS 等で更新した `PackageSources/modelLib/` のアセットとテクスチャを Windows PC のプロジェクトへ同期する（GUID と配置 XML は維持）。
   - Developer Mode の Scenery Editor または `fspackagetool.exe <project>.xml` でビルドし、ビルドログに Error / 重大な Warning（Missing texture、GUID 重複、不正な LOD minSize 等）がないことを確認する。
3. **既存建物除外と配置**：
   - 既存デフォルト建物との重複を避けるため、対象範囲へ **ExclusionRectangle**（または Polygon）を設定する。
   - 座標キャリブレーション済みの緯度・経度・方位で配置 XML に管制塔を配置し、Community パッケージとしてビルド後、再ビルドしても配置が維持されることを確認する。

### 4. 実機検証と記録

Windows PC の MSFS 2024 実機で以下を確認し、記録を残す：

- [ ] 昼間・薄暮・夜間の外観（Normal の Y 向き二重反転／陰影逆転がないか最優先で確認）
- [ ] ガラスの反射・透過とキャブ内部の視認性
- [ ] 地表接地（スロープや DEM との浮き・埋まりがないか）
- [ ] 既存建物との重複がないか
- [ ] 距離に応じた LOD0 → LOD1 → LOD2 → LOD3 切替の自然さと遠景消失の有無
- [ ] フレーム時間（中央値・95 パーセンタイル）、VRAM 使用量、パッケージ容量
- [ ] 使用した Blender / Exporter / SDK / MSFS 2024 のバージョン、確定 GUID、ビルドログ要約、手動操作回数と所要時間

※ 実機未確認の項目は「未検証」と明記すること。SDK 本体や MSFS 付属ファイルはリポジトリへコミットしない。
