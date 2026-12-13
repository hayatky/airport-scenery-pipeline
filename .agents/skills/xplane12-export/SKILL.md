---
name: xplane12-export
description: Convert a QA-passed clean scenery asset into an X-Plane 12 Custom Scenery package (OBJ8, packed NML/LIT textures, BLEND_GLASS, WED placement, and in-sim verification checklist).
---

# X-Plane 12 Export & Verification

`scenery-asset-qa` に合格したクリーンアセットから、X-Plane 12 向けの OBJ8 オブジェクト・テクスチャ・WorldEditor（WED）配置パッケージを作成し、実機検証まで行う手順です。

## 前提と環境

- 入力：`docs/ASSET_SPEC.md` 準拠のクリーンソース（`.blend` および共通 PBR テクスチャ）
- ツール：XPlane2Blender（対応 Blender バージョンを確認）、WorldEditor（WED）、X-Plane 12 本体（Windows PC または macOS）
- **重要**：制作環境の Blender 5.3.1 と XPlane2Blender の対応バージョンが異なる場合は、クリーンソースから標準中間形式（glTF 等）で書き出し、XPlane2Blender 対応版の Blender（例：4.2 LTS）へ読み込んでエクスポートする。

## 手順

### 1. X-Plane 12 向けテクスチャのパッキング

共通 PBR ソーステクスチャから X-Plane 12 形式を生成する（2 のべき乗サイズを維持）：

| X-Plane テクスチャ | チャンネル構成 | 備考 |
| --- | --- | --- |
| `<asset>.png` / `.dds` | RGB = BaseColor (sRGB), A = Opacity | 透過ガラスがない場合は不透明。AO は必要に応じ弱く合成 |
| `<asset>_NML.png` | R = Normal X, G = Normal Y (OpenGL `+Y`), B = Metallic, A = Glossiness (`1 - Roughness`) | `NORMAL_METALNESS` と組み合わせて使用 |
| `<asset>_LIT.png` / `.dds` | RGB = Emissive (sRGB) | 夜間発光がある場合のみ |

※ X-Plane OBJ8 は原則 **1 OBJ = 1 テクスチャセット**。不透明部と透過ガラス（`BLEND_GLASS`）を分ける場合は、必要に応じてガラスを別 OBJ に分離するか、アトラス構成と描画順（ガラスを最後）を厳密に管理する。

### 2. OBJ8 エクスポート設定（XPlane2Blender）

1. コレクション単位で Root Collection を設定し、ファイル名（例：`ROMY_Tower.obj`）を指定する。
2. マテリアル／OBJ 設定を確認する：
   - `NORMAL_METALNESS` 有効、`GLOBAL_specular 1.0`
   - ガラス部には `BLEND_GLASS` を設定し、不透明面の後に描画されるようにする
   - LOD 距離を設定する（例：`LOD0` 0–500 m、`LOD1` 500–2000 m、`LOD2` 2000–8000 m。実機で調整）
   - 夜間発光がある場合は `_LIT` テクスチャを割り当てる
3. OBJ8 をエクスポートし、生成された `.obj` のヘッダー（`TEXTURE`, `TEXTURE_NORMAL`, `TEXTURE_LIT`, `NORMAL_METALNESS`, `BLEND_GLASS`, `ATTR_LOD`）をテキストで確認する。

### 3. WorldEditor（WED）での配置とパッケージ化

1. Custom Scenery パッケージ（例：`ROMY_Miyako_PoC/`）を作成し、`objects/` に `.obj` とテクスチャを配置する。
2. 既存シーナリー（Global Airports / Gateway）との重複を避けるため、対象範囲へ **Exclusion Zone（Objects / Facades）** を配置する。
3. 座標キャリブレーション済みの緯度・経度・真方位で管制塔を配置する。
4. WED の `Validate`（Target: X-Plane 12）を実行し、エラー 0 件を確認してから `Export Scenery Pack` を実行する。

### 4. 実機検証と記録

実機（X-Plane 12）で以下を確認し、結果を `targets/xplane12/` 配下の検証ログ（または `work/` の計測記録）に残す：

- [ ] 昼間・薄暮・夜間の外観（色味・粗さ・金属感・夜間発光）
- [ ] ガラスの透過とキャブ内部の視認性（Z-fighting や透過抜けがないか）
- [ ] 地表接地（浮き・埋まりがないか、基礎スカートが機能しているか）
- [ ] 既存空港建物との重複がないか
- [ ] 距離変化時の LOD 切替に急な欠落・ポップがないか
- [ ] フレーム時間（中央値・95 パーセンタイル）、VRAM 使用量、パッケージ容量
- [ ] 手動操作した箇所と所要時間（次回改善用）

※ 実機未確認の項目は「未検証」と明記すること。SDK 本体や X-Plane 付属ファイルはリポジトリへコミットしない。
