---
name: scenery-asset-rebuild
description: Rebuild a clean, human-editable flight-simulator 3D asset (topology, symmetry, readable UVs, PBR textures, LODs) from a reference airport model following docs/ASSET_SPEC.md.
---

# Scenery Asset Rebuild

リファレンスモデル（例：`airports/ROMY/model/ROMY.blend`）から寸法・外観・空間構成を参照しつつ、人間のシーナリー制作者が開いても違和感なく編集・保守できるクリーンな 3D アセットを新規構築する手順です。

**禁止事項**：リファレンスモデルをそのままデシメートしたり、プロシージャルノード材質や UV 未展開メッシュを残したまま最終アセットとして出力してはいけません。

## 前提と入力

- 基準規約：`docs/ASSET_SPEC.md`
- 対象リファレンス：`airports/<ICAO>/model/<ICAO>.blend`（必ず読み取り専用または `work/` コピーを参照）
- パイロット初期スコープ（ROMY 管制塔）：コレクション `50` の管制塔本体部分＋コレクション `54`（キャブ内装）。地面の舗装板（`East compound`）、付属事務所棟、離れた灯台マスト、Cycles 用エリアライトは除外する。

## 手順

### 1. リファレンス計測と設計メモの作成

1. リファレンス `.blend` の作業コピーを `airports/<ICAO>/work/` に用意する。
2. 対象施設の主要寸法（全高、各階高さ、平面サイズ、軒の出、窓高さ・枚数、手すり高さ、キャブ傾斜角、屋上設備の配置）を計測し、`work/<asset>-measurements.md` に記録する。
3. 対象施設に必要なマテリアル数（原則 1〜3：`Opaque`, `Glass`, 必要時のみ `Emissive`）と、2048×2048 テクスチャシート（またはトリムシート）の領域割り当て（レイアウト図）を先に設計する。

### 2. クリーンなファイル構成の初期化

新規 `.blend` ファイル（`airports/<ICAO>/work/<ICAO>_<Asset>_clean.blend`）を作成し、以下のコレクション構造を作る：

- `00_Reference`（寸法確認用にリファレンスから必要最小限だけリンクまたは一時配置。エクスポート対象外）
- `10_LOD0`（近景用）
- `20_LOD1`（中景用）
- `30_LOD2`（遠景用）
- `90_QA_Helpers`（検証カメラ・照明。エクスポート対象外）

### 3. 対称トポロジでのモデリング（LOD0）

1. **単位と原点**：1 unit = 1 m、建物底面の水平中心・接地高を `(0, 0, 0)` とする。
2. **基礎スカート**：傾斜地形での浮きを防ぐため、最下部の基礎壁を `Z = -0.5 m 〜 -1.0 m` まで延長する。
3. **対称構造の徹底**：左右対称・前後対称な部位は `Mirror` モディファイアまたは対称編集で構築し、不揃いな頂点や無駄な分割を作らない。
4. **四角形主体・クリーンなエッジフロー**：
   - 平坦面の不要な細分化を避ける。
   - 窓開口・柱・庇・キャブ枠の境界に沿った整理されたループを作る。
   - 内側の見えない面・重複頂点・ノンマニフォールド辺・裏面反転をゼロにする。
5. **部位分離と命名**：`docs/ASSET_SPEC.md` の命名規則（例：`ROMY_Tower_Main_LOD0`, `ROMY_Tower_Glass_LOD0`, `ROMY_Tower_Interior_LOD0`）でパーツを整理する。
6. 確定時に全オブジェクトの `Rotation` と `Scale` を Apply（`(0,0,0)` / `(1,1,1)`）する。

### 4. 人間可読な UV 展開

1. 全メッシュに `UVMap` を作成する。
2. 建物の角・建具の境界・陰になるエッジへ論理的にシーム（Mark Seam）を入れる。
3. 展開したアイランドを以下の基準で整列させる：
   - 壁面・窓・看板などはすべて **上方向（+V）を揃える**（斜め配置禁止）。
   - 左右対称パーツは UV 空間でも対称または意図的な反転オーバーラップにする。
   - 外壁のテクセル密度を均一化し、2048 px テクスチャでアイランド間に 8〜16 px のパディングを確保する。
   - 2D ペイントツールで UV レイアウト画像を開いたとき、人間が一目で「正面壁」「キャブ枠」「屋上」を識別できる整理された配置にする。
4. Blender の UV Grid / Color Grid（チェッカーマップ）を当て、歪み・反転・極端な密度差がないことを目視確認する。

### 5. マテリアルと PBR テクスチャ整備

1. `M_<ICAO>_<Asset>_Opaque` と `M_<ICAO>_<Asset>_Glass`（原則 1〜3 マテリアル）のみを作成する。
2. シェーダー構成は **Principled BSDF ＋ Image Texture ノードのみ** とし、ワールド座標依存（`NewGeometry`）やプロシージャルノイズノードを残さない。
3. 共通 PBR テクスチャセット（2048×2048 PNG）を出力・リンクする：
   - `BaseColor`（sRGB）
   - `Normal`（Non-Color, OpenGL `+Y` 基準を明記）
   - `Roughness`（Non-Color）
   - `Metallic`（Non-Color）
   - `AO`（Non-Color）
   - `Emissive`（sRGB、夜間発光が必要な場合）
   ※ リファレンスから色味や模様をベイク補助に使う場合も、最終ソースでは画像テクスチャのみ参照する状態にする。

### 6. LOD1 / LOD2 の作成

1. `10_LOD0` を複製して `20_LOD1`・`30_LOD2` を作成し、同じ原点・同じマテリアル・同じ UV テクスチャを共有する。
2. `LOD1`（目標 `<= 5,000` 三角形）：細かい手すり・屋上小物・キャブ細部内装を簡略化。
3. `LOD2`（目標 `<= 1,500` 三角形）：遠望シルエットのみ残す。

### 7. QA ゲートの実行

`scenery-asset-qa` スキルに従い、`tools/inspect_asset.py` の自動検査と目視チェックを全 LOD について完了させてから次工程へ進む。

## 完了条件

- `airports/<ICAO>/work/` にクリーンソース `.blend`、テクスチャ一式、計測メモ、QA レポート JSON が揃っていること。
- `tools/inspect_asset.py` が `passed: true` を返すこと。
- 配布済みの `airports/<ICAO>/model/<ICAO>.blend` が一切変更されていないこと。
