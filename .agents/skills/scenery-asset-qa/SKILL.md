---
name: scenery-asset-qa
description: Run automated Blender geometry/UV/material QA checks (tools/inspect_asset.py) and structured human-perspective visual review against docs/ASSET_SPEC.md.
---

# Scenery Asset QA

制作・編集したクリーンアセットが、人間のシーナリー制作者基準（`docs/ASSET_SPEC.md`）を満たしているかを **自動検査** と **目視レビュー** の両面で検証する手順です。

## 手順

### 1. 自動検査スクリプトの実行

Blender バックグラウンドで `tools/inspect_asset.py` を各 LOD コレクションに対して実行します。

```sh
/Applications/Blender.app/Contents/MacOS/Blender \
  -b --factory-startup airports/ROMY/work/<asset>.blend \
  --python-exit-code 1 \
  --python tools/inspect_asset.py -- \
  --profile tower \
  --collection 10_LOD0 \
  --output airports/ROMY/work/qa-lod0.json
```

LOD1 / LOD2 がある場合は `--profile tower_lod1` / `--profile tower_lod2` と対応コレクションを指定して同様に実行します。

### 2. 自動検査結果の確認ポイント

出力 JSON の `passed` が `true` であり、以下のエラー（`errors`）が 0 件であることを確認します。

- `unapplied_scale`：Scale が `(1,1,1)` でないオブジェクトが 0 件
- `unapplied_rotation`：Rotation が `(0,0,0)` でないオブジェクトが 0 件
- `missing_uv`：UV マップ未設定のメッシュが 0 件
- `material_budget`：マテリアル数がプロファイル上限（既定 3）以内
- `procedural_nodes`：`ShaderNodeNewGeometry` / `ShaderNodeTexNoise` 等のプロシージャルノード残存が 0 件
- `missing_images`：リンク切れ・未保存テクスチャが 0 件
- `triangle_budget`：モディファイア適用後の実三角形数が予算以内
- `topology`：ノンマニフォールド辺・ゼロ面積面が許容値以内
- `foundation`：接地基準（Z=0 付近・基礎スカートの有無）に異常がないか

### 3. 目視レビュー（自動検査では見抜けない人間品質の確認）

Blender または書き出したプレビュー画像で以下を必ず確認し、レビュー記録に残します。

1. **トポロジ・対称性**：ワイヤーフレーム表示で不要な分割・歪な三角分割・左右非対称の崩れがないか。
2. **法線向き**：Viewport Overlays の `Face Orientation` で外側から見える赤い面（裏面反転）がないか。
3. **UV 可読性**：
   - UV エディターで UV レイアウトを書き出し、人間が見て部位を判別できるか。
   - チェッカーマップを貼ったときに文字・マス目が上下反転したり斜めに歪んだりしていないか。
4. **マテリアル・見た目**：
   - 昼間・薄暮・夜間の簡易ライティングで、金属・ガラス・コンクリートの粗さと反射が破綻していないか。
   - 透過ガラス越しにキャブ内部が正しく見え、ソート破綻や不自然な黒ずみがないか。
   - 夜間発光（Emissive）が意図しない箇所に漏れていないか。
5. **引継ぎ容易性**：アウトライナーのコレクション名・オブジェクト名・マテリアル名・テクスチャ名だけを見て、他人が迷わず編集できるか。

## 不合格時の対応

- エラーの原因を自動スクリプトによる力技（無差別デシメートやスマート UV のやり直し）で誤魔化さず、根本のトポロジ・シーム・マテリアル構造を修正する。
- 修正後に再度 Step 1〜3 を実行し、全項目合格を確認する。
