# Airport Scenery Pipeline

宮古空港（ROMY / MMY）を題材に、AI 支援で制作したリファレンスモデルを出発点として、**人間のシーナリー制作者がそのまま編集・保守できる品質の 3D アセット** を構築し、**X-Plane 12** と **Microsoft Flight Simulator 2024** の両シミュレーターへ展開する制作ワークフローを検証するプロジェクトです。

![宮古空港の旅客ターミナル](airports/ROMY/images/01_Terminal.jpg)

[空港全体と内装](airports/ROMY/README.md) · [駐機場からの眺め（4K）](airports/ROMY/images/social/02_Airside_Cycles_4K.jpg) · [音楽付き映像と楽曲](airports/ROMY/movie/README.md) · [Blender モデルと無声映像](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.1.0)

## 設計方針

本プロジェクトは、AI 生成 3D モデルをゲーム／シミュレーターへ持ち込む際によく起きる失敗（UV 未展開、過剰なマテリアル数、ノード依存表現、引き継げないトポロジ）を踏まえ、次の 3 原則で運用します。

1. **リファレンスモデルとシーナリーアセットを分離する**：v0.1.0 の `ROMY.blend`（150 マテリアル・約 2,085 万面・UV 欠落多数）は寸法・外観の基準として固定します。生成コード（`airports/ROMY/src/`）に残る寸法・回転対称構造・素材ベイクは活かしつつ、メッシュ・UV・マテリアルは [アセット制作規約](docs/ASSET_SPEC.md) に沿ってクリーンに再構築します。
2. **人間の制作者基準と実機仕様を満たす**：対称／回転対称で読みやすいトポロジ、論理的なシームと人間可読な UV（トリムシート／アトラス併用）、標準 PBR 画像テクスチャ、両シミュレーター仕様（X-Plane 12 の NML F0・通常アルファ透過、MSFS 2024 の COMP・DirectX Normal・最終 LOD3）に整合した構造を標準にします。
3. **Agent Skills と自動品質ゲートで再現性を保つ**：すべての工程を無理に Python スクリプトへ押し込まず、[`.agents/skills/`](.agents/skills/) の標準手順書と、Blender / Python による自動検査（[tools/inspect_asset.py](tools/inspect_asset.py)）を組み合わせて再現可能な工程を作ります。

## 現在の到達点と次のステップ

- **公開済みリリース（v0.1.0 / v0.1.1）**：空港全域のリファレンスモデル、生成コード、80 枚の比較用画像、映像・楽曲、施設ごとのメッシュ集計・検証記録。
- **`main` ブランチで整備済み**：シーナリー制作規約、Agent Skills（5 スキル）、Blender/Python 自動品質検査（`tools/inspect_asset.py` + `tools/asset_rules.py`）、Blender 統合テストを含む pytest スイート、pre-commit、GitHub Actions CI。
- **次のステップ（パイロット着手順）**：
  1. **最小試験モデルでの両シミュレーター疎通（Phase 0.5）**：簡易塔身＋窓 1 区画＋透過＋発光＋方向テスト用 Normal で、Blender 5.3.1 → 両エクスポーター → 実機配置の互換性と座標基準を先に確定する。
  2. **管制塔本体＋キャブのクリーン再構築と実機検証（Phase 1〜2）**：本制作・QA・実編集テストを経て、X-Plane 12 と MSFS 2024 の両環境で計測・比較する。
- **検証環境構成**：
  - **macOS**：リポジトリ管理、Blender 5.3.1 でのモデリング・UV/テクスチャ整理・自動 QA 検査
  - **Windows PC（LAN 内）**：MSFS 2024（導入済み）および X-Plane 12（導入可能）での SDK ビルド・配置・実機計測

詳細は [制作・変換ワークフロー](docs/WORKFLOW.md) を参照してください。

## リポジトリ構成

```text
.
├── .agents/skills/       # 作業手順を標準化した Agent Skills（リビルド / QA / 各シム出力 / リリース点検）
├── airports/ROMY/        # 空港固有のリファレンスモデル・検証記録・ギャラリー・空港別 AGENTS.md
├── docs/                 # 制作規約（ASSET_SPEC）、工程（WORKFLOW）、開発ガイド（CONTRIBUTING）
├── targets/              # シミュレーター別の設定（xplane12 / msfs2024）
├── tools/                # 入力検証（pipeline.py）、アセット品質ゲート（asset_rules.py / inspect_asset.py）
├── tests/                # ユニットテスト・Blender QA 統合テスト・リポジトリ整合性テスト（pytest）
├── AGENTS.md             # ルート開発ルール（人間・AI エージェント共通）
└── pyproject.toml        # Python / ruff / pytest 設定
```

## 手元で確認する

リポジトリのルートから実行します。`tools/pipeline.py` は Python 3.11 以上の標準ライブラリだけで動作します（`uv` がない場合は `python3` に置き換え可能）。

```sh
# 入力と検証記録の整合性チェック・計画確認
uv run --no-project python tools/pipeline.py check
uv run --no-project python tools/pipeline.py plan

# 配布モデル（ROMY.blend）の取得と照合（--all で映像・楽曲等も含む）
uv run --no-project python tools/pipeline.py fetch
uv run --no-project python tools/pipeline.py verify
```

開発用ツール（lint / format / テスト / pre-commit）をまとめて実行する場合：

```sh
uv sync --dev --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run pre-commit install
```

- `check` は画像の SHA-256、ギャラリーのリンク、記録済みの検査結果を照合します。Blender での再検査は [空港別の手順](airports/ROMY/AGENTS.md) に従います。
- `plan` は対象セクションのメッシュ集計と変換先を表示します。設定は [airport.json](airports/ROMY/airport.json) と [targets/](targets/) にあります。
- `fetch` は編集用のリファレンスモデルを `airports/ROMY/model/ROMY.blend` に保存します（既存の変更は上書きしません）。
- クリーンアセットの自動品質検査は [tools/inspect_asset.py](tools/inspect_asset.py) を使います（手順は [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) を参照）。

ローカルで [ギャラリー](airports/ROMY/images/index.html) と [4K 比較](airports/ROMY/images/social/Compare.html) をブラウザーで開けます。リファレンスモデルの制作環境は macOS と Blender 5.3.1 です。実在の設備には推定を含みます。航法には使用できません。

## ドキュメント一覧

- [docs/ASSET_SPEC.md](docs/ASSET_SPEC.md) — シーナリー向け 3D アセット制作規約（トポロジ・対称性・UV・PBR・LOD・命名規則・実編集テスト）
- [docs/WORKFLOW.md](docs/WORKFLOW.md) — 最小疎通試験から管制塔パイロット・両シミュレーター検証までの工程
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) — 開発環境構築、チェック手順、公開禁止ファイルルール
- [AGENTS.md](AGENTS.md) — AI エージェントおよび開発者向けの必須手順
- [LICENSING.md](LICENSING.md) — ライセンスと再配布条件

## ライセンス

自作コードは [GPL-3.0-or-later](LICENSE)、自作モデル・画像・映像・文書は [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) です。いずれも商用利用できます。[再配布の条件とクレジット例](LICENSING.md) をご確認ください。
