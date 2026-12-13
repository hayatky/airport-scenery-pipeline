---
name: scenery-asset-qa
description: Run automated Blender geometry/UV/material QA checks (tools/inspect_asset.py) and structured human-perspective visual and editability review against docs/ASSET_SPEC.md.
---

# Scenery Asset QA

制作・編集したクリーンアセットが、人間のシーナリー制作者基準（`docs/ASSET_SPEC.md`）を満たしているかを **自動検査**・**目視レビュー**・**実編集テスト** の 3 段階で検証する手順です。

## 手順

### 1. 自動検査スクリプトの実行

Blender バックグラウンドで `tools/inspect_asset.py` を各 LOD コレクション（`--collection` は完全一致）に対して実行します。

```sh
/Applications/Blender.app/Contents/MacOS/Blender \
  -b --factory-startup airports/ROMY/work/<asset>.blend \
  --python-exit-code 1 \
  --python tools/inspect_asset.py -- \
  --profile tower \
  --collection 10_LOD0 \
  --output airports/ROMY/work/qa-lod0.json
```

他の LOD には `--profile tower_lod1`（`20_LOD1`）、`--profile tower_lod2`（`30_LOD2`）、`--profile tower_lod3`（`40_LOD3`）を指定して同様に実行します。レガシー参照モデルを前方一致で監査する場合は `--collection-prefix` と `--report-only` を使います。

### 2. 自動検査結果（JSON ルール名）の確認ポイント

出力 JSON の `passed` が `true` であり、以下のエラー（`errors[].rule`）が 0 件であることを確認します。

- 選択・ジオメトリ：`empty_selection`, `empty_geometry`, `triangle_budget`
- マテリアル・画像：`missing_materials`, `unassigned_material`, `material_budget`, `procedural_nodes`, `missing_image_textures`, `opaque_material_missing_image`, `non_uv_image_coordinates`, `unassigned_image_nodes`, `unsaved_images`, `missing_images`
- UV：`missing_uv`, `degenerate_uv`
- トランスフォーム：`unapplied_scale`, `unapplied_rotation`（Quaternion・親変換含む）
- 不正トポロジ：`wire_edges`, `over_manifold_edges`, `inconsistent_normals`, `zero_area_faces`（必要に応じて `boundary_edges`）
- メトリクス完全性：`missing_metrics`

警告（`warnings[].rule`）が出た場合は意図したものか必ず確認します：

- `foundation_floating` / `foundation_skirt`：接地基準と基礎スカート深さの確認
- `uv_out_of_bounds`：タイリング／トリムシートの意図的な UV 範囲外か確認
- `unused_procedural_nodes`：未接続のプロシージャル作業ノードの整理

※ メトリクス内の `evaluated_vertices` と `boundary_edges` も確認し、MSFS 向け頂点数および意図しない穴がないか把握します。

### 3. 目視レビュー（自動検査では見抜けない人間品質の確認）

Blender または書き出したプレビュー画像で以下を確認し、レビュー記録に残します。

1. **トポロジ・対称性**：ワイヤーフレーム表示で不要な分割・歪な三角分割・対称性の崩れ・閉じた外殻の意図しない穴がないか。
2. **法線向き**：Viewport Overlays の `Face Orientation` で外側から見える赤い面（裏面反転）がないか。
3. **UV 可読性**：
   - UV レイアウト画像を見たとき、人間が部位を判別して塗り直せるか。
   - チェッカーマップを貼ったときに文字・壁面が上下反転したり斜めに歪んだりしていないか。
4. **マテリアル・見た目**：
   - 昼間・薄暮・夜間の簡易ライティングで、金属・ガラス・コンクリートの粗さと反射が破綻していないか。
   - 透過ガラス越しにキャブ内部が正しく見え、夜間発光（Emissive）が意図しない箇所に漏れていないか。
5. **引継ぎ容易性**：アウトライナーのコレクション名・オブジェクト名・マテリアル名・テクスチャ名だけを見て他人が迷わず編集できるか。

### 4. 実編集テスト（パイロット受け入れ時）

作業コピー上で「窓枠幅の変更」「外壁の一部の塗り替え」「屋上設備 1 個の移動」を行い、保存・再読込・再検査・再書き出しが破綻なく完了することを確認します。

## 不合格時の対応

- 無差別デシメートやスマート UV のやり直しでエラーを誤魔化さず、根本のトポロジ・シーム・シェーダー構造を修正する。
- 修正後に Step 1〜3 を再実行して全項目合格を確認する。
