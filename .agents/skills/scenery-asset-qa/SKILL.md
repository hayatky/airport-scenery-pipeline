---
name: scenery-asset-qa
description: Run automated Blender geometry/UV/material QA checks (tools/inspect_asset.py) and structured human-perspective visual and editability review against docs/ASSET_SPEC.md.
---

# Scenery Asset QA

制作・編集したクリーンアセットが、人間のシーナリー制作者基準（`docs/ASSET_SPEC.md`）と両シミュレーター展開の前提を満たしているかを **自動検査**・**目視レビュー**・**実編集テスト** の 3 段階で検証する手順です。

## 手順

### 1. 自動検査スクリプトの実行

Blender バックグラウンドで `tools/inspect_asset.py` を実行します。全 4 LOD（`10_LOD0`〜`40_LOD3`）を一括検査する場合は `--all-lods --profile-family <family>` を使い、Blender の起動を 1 回で済ませます（`showcase_terminal` 系では `--strict-warnings` を併用）。単一 LOD 指定（`--collection` / `--profile`）や、レガシー参照モデルの前方一致監査（`--collection-prefix` + `--report-only`）も引き続き利用できます。

```sh
/Applications/Blender.app/Contents/MacOS/Blender \
  -b --factory-startup airports/<ICAO>/work/<run>/<asset>.blend \
  --python-exit-code 1 \
  --python tools/inspect_asset.py -- \
  --all-lods --profile-family <tower|building|hero_terminal|showcase_terminal> \
  --strict-warnings \
  --output airports/<ICAO>/work/<run>/qa-all.json
```

OBJ 分割前の各 LOD 全体を一括で検査します。なお出力 JSON のメトリクスには `nested_collection_objects`（`col.all_objects` と `col.objects` の差）・`unapplied_modifier_objects`・`absolute_image_paths`・`unused_font_count`・`ngon_faces` も自動記録されるため、書き出し前の階層・モディファイアー・パス・フォント衛生をこの 1 パスで照合できます。

| 対象 | LOD0 | LOD1 | LOD2 | LOD3 | 補足 |
| --- | --- | --- | --- | --- | --- |
| 管制塔 | `tower` (15k / 3) | `tower_lod1` (5k / 3) | `tower_lod2` (1.5k / 3) | `tower_lod3` (200 / 1) | — |
| 一般・支援施設 | `building` (30k / 4) | `building_lod1` (10k / 4) | `building_lod2` (3k / 3) | `building_lod3` (300 / 1) | 搭乗橋・管理・貨物・消防・整備等 |
| 大型旅客棟（標準） | `hero_terminal` (60k / 6) | `hero_terminal_lod1` (20k / 6) | `hero_terminal_lod2` (5k / 4) | `hero_terminal_lod3` (500 / 1) | 過度な簡略化は目視で判定 |
| 大型旅客棟（Showcase） | `showcase_terminal` (150k / 6) | `showcase_terminal_lod1` (35k / 6) | `showcase_terminal_lod2` (6k / 4) | `showcase_terminal_lod3` (600 / 1) | 全 LOD で開放境界辺 0・エラー 0・編集前後とも `warnings == []` 必須 |

### 2. 自動検査結果（JSON ルール名）と書き出し整合の確認

出力 JSON の `passed` が `true` であり、以下のエラー（`errors[].rule`）が 0 件であることを確認します。

- 選択・ジオメトリ：`empty_selection`, `empty_geometry`, `triangle_budget`
- マテリアル・画像：`missing_materials`, `unassigned_material`, `material_budget`, `procedural_nodes`, `missing_image_textures`, `opaque_material_missing_image`, `non_uv_image_coordinates`, `unassigned_image_nodes`, `unsaved_images`, `missing_images`
- UV：`missing_uv`, `degenerate_uv`
- トランスフォーム：`unapplied_scale`, `unapplied_rotation`（Quaternion・親変換含む）
- 不正トポロジ：`wire_edges`, `over_manifold_edges`, `inconsistent_normals`, `zero_area_faces`（プロファイルや要件に応じて `boundary_edges`）
- メトリクス完全性：`missing_metrics`

警告（`warnings[].rule`）の有無は `asset_rules.py` の `passed`（エラー 0 件のみで判定）には含まれません。一般プロファイルでは意図的なタイリング UV 等を理由記録のうえで許容し、`showcase_terminal` 系では編集前後とも `warnings == []` を別途必須とします：

- `foundation_floating` / `foundation_skirt`：接地基準と基礎スカート深さの確認
- `uv_out_of_bounds`：タイリング／トリムシートの意図的な UV 範囲外か確認
- `unused_procedural_nodes`：未接続のプロシージャル作業ノードの整理

あわせて以下も確認・記録します：

- **glTF 実負荷と接線**：標準 glTF（または対象エクスポーター出力）について、Blender 評価頂点数だけでなく **glTF 書き出し後の実頂点数・プリミティブ数・全プリミティブの `TANGENT` 属性・サンプラー整合** を確認する。
- **立体文字・フォント衛生**：日本語等の立体切り文字を持つ場合は、対象 OS（macOS / Windows）で正面投影に欠字がないこと、全三角形の面積が正であること、不要な OS 固有フォント参照や個人フォルダの絶対パスが `.blend` に残っていないことを確認する。

書き出し環境が異なる場合は[別環境での再生成と統合](../../../docs/WORKFLOW.md#別環境で再生成して統合する)まで確認する。配布用コピーの再読込だけでは再生成の確認にならない。

### 3. 目視レビュー（自動検査では見抜けない人間品質の確認）

旅客棟の[夜景・遠景の切り分け](../airport-scenery/references/terminal.md)では、基準と候補の同画角画像を並べ、改善箇所と隣接部の両方を確認する。

Blender または書き出したプレビュー画像で以下を確認し、レビュー記録に残します。

1. **トポロジ・対称性**：ワイヤーフレーム表示で不要な分割・歪な三角分割・対称性の崩れ・閉じた外殻の意図しない穴がないか。
2. **法線向き**：Viewport Overlays の `Face Orientation` で外側から見える赤い面（裏面反転）がないか。
3. **UV 可読性**：
   - UV レイアウト画像を見たとき、人間が部位を判別して塗り直せるか。
   - チェッカーマップを貼ったときに文字・壁面が上下反転したり斜めに歪んだりしていないか。
4. **マテリアル・昼夜バランス**：
   - 昼間・薄暮・夜間のライティングで、金属・ガラス・外壁の粗さと反射が破綻していないか。
   - 昼間にガラスの鏡面反射や暗色で内装（床・座席・カウンター・キャブ機器）が黒く沈んでいないか。
   - 夜間に室内や入口が暗く沈みすぎていないか、かつ照明や看板文字に **白飛び** や意図しない発光漏れがないか。
5. **引継ぎ容易性**：アウトライナーのコレクション名・オブジェクト名・マテリアル名・テクスチャ名だけを見て他人が迷わず編集できるか。

#### 可動機構がある場合

- 書き出し後の座標系で回転軸・伸縮方向・親子関係を照合する。軸から実際の接触面までの寸法を求め、格納・中間・可動限界・接続の各姿勢で固定部の不動、接地、隙間、干渉を調べる。写真からの推定は縮尺・画角・誤差を記し、誤差で判定が変わる離隔は未確認とする。
- 修正前後を同じ姿勢・視点・画角・照明で近接比較する。搭乗橋なら機首側・機尾側・床・上端から、背景の抜けと過度な食い込みの両方を見る。
- 可動部だけが消える場合は、動作を止めて画角を固定し、距離だけを変える試験と同じ位置で視線だけを変える試験を分ける。元の視点に戻して再現性を確かめ、形状を直す前に LOD と描画範囲を調べる。
- **形状と実機動作は別々に判定する。** 平地での計算や接続後の画像では、実機地形での接地、動作中の干渉、初回作動の再現性は分からない。実機試験の条件と結果を別に記録する。

#### 大型建築の比較確認（新規制作 vs 既存再構築）

遠景 1 枚では薄い板に置き換えた看板や壁の解像度不足を見落とす。**既存リファレンスからの再構築・改修**では元の詳細モデルと LOD0 を同画角・同照明で並べて比較し、**新規空港のクリーン制作**では比較用の高密度モデルを別途作らず実物写真・航空図と各視点を照合する。あわせて夜間・LOD0〜3・UV チェッカー・法線向きの確認シートを残す。

| 視点 | 比較する箇所（括弧内は ROMY の確認例。他施設は固有の特徴部位へ置き換える） |
| --- | --- |
| 地上目線の近景 | 斜めから見た看板の厚み・影、特徴的な窓割り・マリオン（例：2 階アーチ窓） |
| 車寄せ・正面 | 軒裏の構造・梁・方杖・トラス、素材の木目・目地方向、ガラスキャノピー |
| エプロン・空気側 | ガラス越しに見える奥行き、搭乗橋・ゲート接続口（例：展望テラス、ガラス階段室） |
| 俯瞰 | 屋根面の起伏と谷の接合、破風・棟飾り、天窓や屋上設備の配置（例：瓦の起伏・鬼瓦） |
| エントランス近接 | 塗装むら、石・壁材の粒子と目地、軒先ディテール、文字の輪郭、ガラス越し内装 |

BaseColor を等倍で開き、モデル上でも斜光の向きを変える。単色のベタ塗り、線だけの擬似タイル、凹凸と目地のずれ、継ぎ目、引き伸ばしを確認する。外観の細部が欠けたり質感が劣ったりした場合は不合格とし、該当画像と修正箇所を記録する。

### 4. 実編集テスト（受け入れ時必須）

作業コピー（元ファイルと別パス）上で「窓枠幅の変更」「外壁帯の色変更」「屋上設備 1 個の移動」（窓枠や屋上設備がない施設では同等の寸法変更・色変更・部品移動）を実施し、以下をすべて確認します：

1. 保存・再読込後に変更した寸法・位置・色が保持されていること。
2. 全 4 LOD の自動 QA（`tools/inspect_asset.py`）が再度 `passed: true` になること（`showcase_terminal` 系は `warnings == []` も維持）。
3. 再書き出しした glTF（または対象シム形式）に変更色・形状が正しく反映されていること。
4. 配布用コピーを別フォルダへ展開して開いたときに `metrics.missing_images == []` であり、さらに実在するローカル絶対パスが混入していないこと（全外部画像が相対パスで展開先フォルダ内に解決されることを独立して確認）。

## 不合格時の対応

- 無差別デシメートやスマート UV のやり直しでエラーを誤魔化さず、根本のトポロジ・シーム・シェーダー構造を修正する。
- 古い検査が失敗したら、閾値の根拠となる機種・姿勢・寸法と現行設計を照合する。前提が変わった場合だけ根拠と新旧の測定値を記録して検査を更新し、合格させるために許容幅を広げない。
- 修正中は影響する検査を再実行し、最終受け入れ時には手順 1〜4 の全項目を確認する。実機シミュレーターで未確認の項目は `qa.json` に `verified_in_sim: false` として正直に記録する。
