# 制作・変換ワークフロー（Workflow）

このプロジェクトの目的は、宮古空港（ROMY / MMY）を題材に **「AI の支援を活用しつつ、人間のシーナリー制作者が見ても違和感なく編集・保守できる品質で、X-Plane 12 と MSFS 2024 の両環境へ展開できる制作工程」** を確立することです。

すべての工程を Python で全自動化することには固執せず、**Agent Skills（`.agents/skills/`）による標準作業手順** と、**Python / Blender による自動品質検査（QA ゲート）** を組み合わせて再現性を担保します。

---

## 全体アーキテクチャ（3 段階構成）

```text
[1. Reference Model]              [2. Clean Scenery Source]           [3. Simulator Packages]
airports/ROMY/model/ROMY.blend    work/ またはクリーンソース            targets/xplane12/ & msfs2024/
──────────────────────────────    ──────────────────────────────      ──────────────────────────────
・空港全域の空間・寸法基準         ・ASSET_SPEC.md 準拠                ・X-Plane 12: OBJ8 + NML/LIT + WED
・v0.1.0 固定（直接編集禁止）      ・対称トポロジ / 人間可読UV          ・MSFS 2024: glTF + COMP + SDK
・150マテリアル / UV欠落あり       ・1〜3マテリアル / PBR画像テクスチャ ・実機検証（昼夜/接地/FPS/VRAM）
  → そのまま変換しない              ・LOD0/1/2 + ローカル原点 + 基礎
                                  ・自動QA (inspect_asset.py) 合格
```

### 役割分担（ハードウェア環境）

| 環境 | 役割 |
| --- | --- |
| **macOS（開発・制作ホスト）** | リポジトリ管理、Blender 5.3.1 でのリファレンス確認・クリーンアセット制作、UV/テクスチャ整理、自動 QA 検査（`tools/inspect_asset.py`）、`ruff` / `pytest` / `pipeline.py` 検証、Agent Skills 運用 |
| **Windows PC（LAN 内・実機検証ホスト）** | MSFS 2024（導入済み）および X-Plane 12（導入可能）の SDK ビルド、WED / Scenery Editor での配置、昼夜実機検証とパフォーマンス計測 |

※ X-Plane 12 の書き出し（XPlane2Blender）と WED 配置は Windows PC・macOS のどちらでも実行可能です。Blender 5.3.1 と各エクスポーターの対応バージョンが異なる場合は、クリーンソースから標準中間形式（glTF / FBX 等）または互換 Blender（例：4.2 LTS）経由で書き出し環境を分離します。

---

## フェーズ別ロードマップ

### Phase 0：リポジトリ基盤と基準の固定（現在地）

- `docs/ASSET_SPEC.md` に人間のシーナリー制作者基準のアセット規約を固定する。
- `.agents/skills/` に再現可能な標準作業手順（リビルド、QA、X-Plane 12 書き出し、MSFS 2024 書き出し、リリース前点検）を整備する。
- `pyproject.toml` / `ruff` / `pytest` / `pre-commit` / GitHub Actions CI と、`tools/inspect_asset.py` による自動品質検査を稼働させる。
- 既存の v0.1.0 入力固定（`tools/pipeline.py check` / `plan` / `verify`）を維持する。

### Phase 1：パイロット制作 — 管制塔本体＋キャブ（クリーン再構築）

最初の垂直スライス対象は、コレクション `50`（管制塔本体部分）と `54`（管制室キャブ内装）です。付属事務所棟・舗装板・離れた灯台マスト・Cycles ライトは含めず、**管制塔本体＋キャブの 1 棟** に絞って完遂します。

1. **リファレンス寸法の抽出**（`scenery-asset-rebuild` スキル）
   - `airports/ROMY/model/ROMY.blend` の作業用コピーから、管制塔本体の高さ・平面寸法・キャブ形状・窓割り・屋上構造を計測する。
2. **クリーンモデリングと UV / テクスチャ設計**（`docs/ASSET_SPEC.md` 準拠）
   - 左右対称・クリーンなトポロジで管制塔本体とキャブ（LOD0 / LOD1 / LOD2）を構築する。
   - シームを明示し、上下の向きとテクセル密度を揃えた人間可読 UV を展開する。
   - 不透明 PBR（`M_ROMY_Tower_Opaque`）＋透過ガラス（`M_ROMY_Tower_Glass`）の 2 マテリアル構成で、2048×2048 の PBR テクスチャセット（BaseColor / Normal / Roughness / Metallic / AO / Emissive）を作成する。
3. **自動 QA と目視レビュー**（`scenery-asset-qa` スキル）
   - `tools/inspect_asset.py` を実行して全チェックをパスさせ、ワイヤーフレーム・Face Orientation・UV チェッカー・昼夜プレビューを目視確認する。

### Phase 2：地理基準のキャリブレーションと両シミュレーター実機検証

`airports/ROMY/airport.json` の座標（`approximate: true`）を、両シミュレーターの実環境で照合して確定します。

1. **基準点の照合**
   - 滑走路 04/22 両端および管制塔中心の位置・方位・標高を、MSFS 2024（Windows PC）および X-Plane 12 で確認し、水平・垂直方向の誤差（m）を記録する。
2. **MSFS 2024 垂直スライス**（`msfs2024-export` スキル）
   - 共通 PBR テクスチャから COMP（R=AO, G=Roughness, B=Metallic）および DirectX Normal を生成し、glTF + LOD XML として `PackageSources/modelLib` へ配置。
   - Windows PC の MSFS 2024 SDK / Scenery Editor（または `fspackagetool.exe`）で Community パッケージをビルドし、実機で確認する。
3. **X-Plane 12 垂直スライス**（`xplane12-export` スキル）
   - 共通 PBR テクスチャから NML（R=Nx, G=Ny, B=Metalness, A=Glossiness）および LIT を生成し、`BLEND_GLASS`・LOD を設定して OBJ8 を書き出す。
   - WorldEditor（WED）で既存シーナリーの除外ゾーンとともに配置し、実機で確認する。

### Phase 3：比較評価と空港全体への展開

管制塔で「クリーンアセット → 両シミュレーター実機検証」の 1 ループが完走したら、以下の基準で記録を残し、次の施設へ展開します。

- **評価指標**：位置ズレ（m）、接地・浮き・埋まり、ガラス透過とキャブ視認性、夜間発光、LOD 切替の自然さ、フレーム時間（中央値・95 パーセンタイル）、VRAM 使用量、パッケージ容量、手動操作回数と所要時間。
- **空港全体のレイヤー分離**：全 52 コレクションをそのまま 3D 化せず、以下の 3 層へ整理して展開する。
  1. **固有建築アセット（クリーン再構築＋LOD）**：管制塔、付属庁舎、旅客ターミナル、搭乗橋、貨物・整備・消防庁舎
  2. **シミュレーター標準空港機能**：滑走路、誘導路、エプロン、マーキング、灯火、駐機スポット
  3. **標準ライブラリ／インスタンシング置換**：駐車場車両、樹木・防風林、周辺集落・遠景

---

## v0.1.0 リファレンスモデルの再検証コマンド

配布済みリファレンスモデル（`airports/ROMY/model/ROMY.blend`）の整合性確認は、引き続き以下の手順で行います（macOS + Blender 5.3.1、再生成時はヒラギノ角ゴシック W6 が必要）。

```sh
# リポジトリルートで実行
uv run --no-project python tools/pipeline.py check
uv run --no-project python tools/pipeline.py plan
uv run --no-project python tools/pipeline.py fetch

# airports/ROMY でリファレンス検査を実行（出力は work/ の未使用パスへ）
cd airports/ROMY
zsh blender.sh inventory model/ROMY.blend work/inventory.json
diff -u references/inventory.json work/inventory.json
zsh check-regeneration.sh first-pass
```

※ シミュレーター未確認の工程は、成果物および記録ファイルに必ず「未検証」と明記します。
