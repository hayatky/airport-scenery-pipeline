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

大型旅客ターミナルでは、標準品質は `hero_terminal`〜`hero_terminal_lod3`、近接意匠・可視内装を強化した Showcase 版は `showcase_terminal`〜`showcase_terminal_lod3` を LOD0 から順に指定する。OBJ 分割前の各 LOD 全体を一括で検査し、出力 JSON を分ける。三角形数と材質数は上限だけを検査するため、過度な簡略化やアトラスへの詰め込みは次の目視レビューで判定する。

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

#### 大型建築の同画角比較

遠景 1 枚では薄い板に置き換えた看板や壁の解像度不足を見落とす。元の詳細モデルと LOD0 のカメラ位置・向き・画角・照明・解像度を合わせ、次の 4 視点と入口の拡大確認用の近接撮影を左右に並べて記録する。

| 視点 | 比較する箇所 |
| --- | --- |
| 地上目線の近景 | 斜めから見た立体切り文字の厚み・影、2 階アーチ窓 |
| 車寄せ | 軒裏の梁・方杖・トラス、木目の方向 |
| エプロン | 展望テラス、ガラス階段室の奥行き、窓越しの内装 |
| 俯瞰 | 瓦の起伏、破風・鬼瓦、ガラス天窓のトラス |
| エントランス近接 | 塗装むら、石の粒子と目地、文字の輪郭 |

BaseColor を等倍で開き、モデル上でも斜光の向きを変える。単色のベタ塗り、線だけの擬似タイル、凹凸と目地のずれ、継ぎ目、引き伸ばしを確認する。外観の細部が欠けたり質感が劣ったりした場合は不合格とし、該当画像と修正箇所を記録する。

### 4. 実編集テスト（パイロット受け入れ時）

作業コピー上で「窓枠幅の変更」「外壁の一部の塗り替え」「屋上設備 1 個の移動」を行い、保存・再読込・再検査・再書き出しが破綻なく完了することを確認します。

## 不合格時の対応

- 無差別デシメートやスマート UV のやり直しでエラーを誤魔化さず、根本のトポロジ・シーム・シェーダー構造を修正する。
- 修正後に Step 1〜3 を再実行して全項目合格を確認する。
