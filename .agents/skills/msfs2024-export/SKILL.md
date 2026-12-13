---
name: msfs2024-export
description: Convert a QA-passed clean scenery asset into an MSFS 2024 Community scenery package (COMP/DirectX Normal textures, glTF + LOD XML, PackageSources/modelLib, SDK build, and in-sim verification).
---

# MSFS 2024 Export & Verification

`scenery-asset-qa` に合格したクリーンアセットから、Microsoft Flight Simulator 2024 向けの glTF + LOD XML・COMP テクスチャ・`PackageSources` 構成を作成し、Windows PC の MSFS 2024 SDK でビルド・実機検証する手順です。

## 前提と環境

- 入力：`docs/ASSET_SPEC.md` 準拠のクリーンソース（`.blend` および共通 PBR テクスチャ）
- ビルド・実機検証ホスト：LAN 内 Windows PC（MSFS 2024 導入済み）
- ツール：MSFS 2024 SDK（`fspackagetool.exe` / Scenery Editor）、MSFS 2024 対応 Blender Exporter（対応 Blender バージョンを確認）
- **重要**：制作環境の Blender 5.3.1 と MSFS 2024 公式 Blender Exporter の対応バージョンが異なる場合は、クリーンソースから標準中間形式を経由して対応版 Blender（例：4.2 LTS）で MSFS 固有マテリアル・glTF を書き出す。

## 手順

### 1. MSFS 2024 向けテクスチャのパッキング

共通 PBR ソーステクスチャから MSFS 2024 形式を生成する（2 のべき乗サイズ・PNG 入力、SDK が DDS 変換）：

| MSFS テクスチャ | チャンネル構成 | 備考 |
| --- | --- | --- |
| `<asset>_ALBD.png` | RGB = BaseColor (sRGB), A = Opacity | 不透明部は A=255 |
| `<asset>_COMP.png` | **R = AO, G = Roughness, B = Metallic** | Non-Color / Linear |
| `<asset>_NORM.png` | Tangent Space Normal（**DirectX `-Y`**） | OpenGL `+Y` ソースの場合は **G チャンネルを反転（`255 - G`）** する |
| `<asset>_EMIS.png` | RGB = Emissive (sRGB) | 夜間発光がある場合。Day/Night 制御を設定 |

### 2. glTF + LOD XML の構成と書き出し

1. MSFS マテリアルタイプを割り当てる：
   - 不透明部：`MSFS Standard`（ALBD / COMP / NORM / EMIS を設定）
   - ガラス部：`MSFS Glass`（または適切な透過・反射パラメータを設定し、キャブ内部が見えることを確認）
2. プロジェクトの `PackageSources/modelLib/<asset>/` に LOD ごとの glTF とモデル XML を出力する：
   - `<asset>_LOD0.gltf` / `.bin`
   - `<asset>_LOD1.gltf` / `.bin`
   - `<asset>_LOD2.gltf` / `.bin`
   - `<asset>.xml`（新規生成した一意の GUID と `<LODS>` の `minSize` を明記）
   - テクスチャは `PackageSources/modelLib/texture/` に配置する。

### 3. Windows PC でのパッケージビルドと配置

1. macOS で生成した `PackageSources` 一式を Windows PC の作業フォルダへ転送する（SDK 本体やビルド済み大容量パッケージは Git に入れない）。
2. MSFS 2024 Developer Mode の Scenery Editor または `fspackagetool.exe` でパッケージをビルドする：
   - ビルドログに Error / 重大な Warning（Missing texture、GUID 重複、不正な LOD minSize 等）がないことを確認する。
3. 既存デフォルト建物との重複を避けるため、対象範囲へ **ExclusionRectangle**（または Polygon）を設定する。
4. 座標キャリブレーション済みの緯度・経度・方位で管制塔を配置し、Community パッケージとしてビルドする。

### 4. 実機検証と記録

Windows PC の MSFS 2024 実機で以下を確認し、記録を残す：

- [ ] 昼間・薄暮・夜間の外観（Normal の Y 向き反転ミスによる陰影破綻がないか特に注視）
- [ ] ガラスの反射・透過とキャブ内部の視認性
- [ ] 地表接地（スロープやフォトグラメトリ/DEM との浮き・埋まりがないか）
- [ ] 既存建物との重複がないか
- [ ] 距離に応じた LOD0 → LOD1 → LOD2 切替の自然さ
- [ ] フレーム時間（中央値・95 パーセンタイル）、VRAM 使用量、パッケージ容量
- [ ] ビルドログ要約、手動操作回数と所要時間

※ 実機未確認の項目は「未検証」と明記すること。SDK 本体や MSFS 付属ファイルはリポジトリへコミットしない。
