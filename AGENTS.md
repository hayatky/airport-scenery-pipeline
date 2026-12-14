# 開発手順（AGENTS.md）

このリポジトリで作業する人間と AI エージェントは、以下のルールを必ず守ること。

## 1. ディレクトリ責務と参照ファイル

- 空港固有のモデル・検証記録・生成処理は `airports/<ICAO>/` に置き、その階層の `AGENTS.md` も必ず読む。
- 共通ツール・品質検査は `tools/`、変換先ごとの設定と処理は `targets/`、テストは `tests/` に置く。
- 3D アセットの設計・制作・レビューを行う前に、[docs/ASSET_SPEC.md](docs/ASSET_SPEC.md)・[docs/WORKFLOW.md](docs/WORKFLOW.md)・[docs/MANIFEST_SCHEMA.md](docs/MANIFEST_SCHEMA.md) を確認する。
- 定型作業は `.agents/skills/` の該当スキル（`SKILL.md`）を読んで手順に従う。
  - 新規空港モデルの制作・改修（グリーンフィールド直結の入口）：`airport-scenery`
  - 既存リファレンスからのクリーンアセット再構築：`scenery-asset-rebuild`
  - 品質ゲート検査：`scenery-asset-qa`
  - X-Plane 12 書き出し・配置：`xplane12-export`
  - MSFS 2024 書き出し・ビルド：`msfs2024-export`
  - コミット／リリース前点検：`release-preflight`

## 2. モデル編集とシーナリー制作の原則

- **配布モデルを直接編集しない**：配布した `airports/<ICAO>/model/*.blend` は直接変更せず、作業用コピーを `work/` に作る。手編集がある場合は再生成の前に差分を確認する。
- **リファレンスをそのままシーナリーへ流用しない**：v0.1.0 の `ROMY.blend` は空間・寸法のリファレンスとして扱い、`airports/<ICAO>/src/` の設計値や素材ベイクは適宜活かしつつ、シーナリー用アセットは `docs/ASSET_SPEC.md` に準拠したクリーンなトポロジ・対称性・人間可読 UV・整理されたマテリアル・画像テクスチャベース PBR で再構築する。
- **Blender ノード依存を残さない**：ワールド座標依存やプロシージャルノードに依存した最終アセットを出力しない。`docs/ASSET_SPEC.md` が許可する標準 PBR ノード（Principled BSDF / Image Texture / Normal Map 等）と画像テクスチャへ落とし込む。
- **シミュレーター未確認の工程は明記する**：実機で未確認の項目を完了扱いしない。

## 3. 検証と品質ゲート

変更内容に応じて、リポジトリルートで以下を実行する。

```sh
# 常に実行する入力・計画チェック
uv run --no-project python tools/pipeline.py check
uv run --no-project python tools/pipeline.py plan

# Python コード・設定・テスト・ドキュメントを変更した場合
uv run ruff check .
uv run ruff format --check .
uv run pytest

# 配布物（model / movie）を更新・検証する場合
uv run --no-project python tools/pipeline.py verify --all
```

- クリーンアセット（`.blend`）を作成・変更した場合は、`tools/inspect_asset.py` による自動 QA 検査と目視確認を必ず通す。
- `airports/ROMY/src/` と `airports/ROMY/movie/` は v0.1.0 リファレンス再現用のレガシーコードであり、意図した仕様変更がない限りフォーマット変更やリファクタリングを行わない。

## 4. 公開前点検と大容量成果物

- 公開前に `git diff --cached` と対象ファイルを点検する。
- `local-only/`、外部の参考画像、公開許可のない音源・素材、SDK 本体、個人情報やローカル固有パスを含むログを公開しない。
- 大容量の成果物（`.blend`, `.mp4`, `.wav`, `.zip` 等）は Git に直接コミットせず、新しいタグの GitHub Releases に置き、`airport.json` の SHA-256 と検証結果を合わせて更新する。
