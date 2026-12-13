# 開発・コントリビューションガイド（Contributing）

このリポジトリは、人間と AI エージェントが同じ品質基準・手順を共有しながら空港シーナリーを制作・保守するための基盤です。

## 1. 開発環境のセットアップ

Python 3.11 以上と `uv` を推奨します。`tools/pipeline.py` の実行自体は Python 標準ライブラリのみで動作します。

```sh
# 開発用ツール（ruff, pytest, pre-commit）を同期
uv sync --dev

# pre-commit フックを有効化
uv run pre-commit install
```

## 2. 日常のチェックコマンド

コミットや PR の前に、以下がすべて通ることを確認してください。

```sh
# コードの lint / format チェック
uv run ruff check .
uv run ruff format --check .

# ユニットテスト・リポジトリ整合性テスト
uv run pytest

# パイプライン入力検証・計画出力
uv run --no-project python tools/pipeline.py check
uv run --no-project python tools/pipeline.py plan
```

配布モデル・映像などの Releases 成果物を手元に置いている場合、または更新した場合は以下も実行します。

```sh
uv run --no-project python tools/pipeline.py verify --all
```

## 3. Blender アセットの品質検査

クリーンアセット（`.blend`）を作成・編集した場合は、ターゲット書き出し前に自動 QA 検査を実行します。

```sh
/Applications/Blender.app/Contents/MacOS/Blender \
  -b --factory-startup path/to/work/asset.blend \
  --python-exit-code 1 \
  --python tools/inspect_asset.py -- \
  --profile tower \
  --collection 10_LOD0 \
  --output work/qa-tower-lod0.json
```

検査基準の詳細は [docs/ASSET_SPEC.md](ASSET_SPEC.md) を参照してください。

## 4. ディレクトリとファイルの運用ルール

- **空港固有**：`airports/<ICAO>/` 配下に置き、そのディレクトリの `AGENTS.md` にも従う。
- **共通ツール・検査**：`tools/` に置く。新しい Python コードは `ruff` と `pytest` の対象とする。
- **変換先設定・手順**：`targets/<simulator>/` に置く。
- **Agent Skills**：`.agents/skills/<skill-name>/SKILL.md` に置く。手順を更新したら `pytest` でフロントマターとリンク整合性を確認する。
- **作業ファイル**：配布済み `.blend` を直接上書きせず、必ず `work/` に複製して作業する。
- **レガシー生成コード**：`airports/ROMY/src/` と `airports/ROMY/movie/` は v0.1.0 リファレンス再現用に固定されているため、必要がない限り書式変更やリファクタリングを行わない。

## 5. 公開してはいけないファイル

以下のファイルは絶対にコミット・公開しないでください（`.gitignore` とテストでも保護しています）。

- `local-only/` 配下のファイル、外部の参考写真・地図・図面
- 公開許可のない音源・テクスチャ・商用アセット・フォント
- X-Plane / MSFS の SDK 本体やシミュレーター付属アセット
- 個人情報・ローカル絶対パス・認証情報を含むログや設定ファイル
- 大容量バイナリ（`.blend`, `.mp4`, `.wav`, `.zip` 等）：Git 履歴に直接入れず、新しいタグの GitHub Releases にアップロードし、`airport.json` の SHA-256 と検証結果を同時に更新する。

## 6. ライセンス

- 自作コード：`GPL-3.0-or-later`（ファイル先頭に `# SPDX-License-Identifier: GPL-3.0-or-later` を記載）
- 自作モデル・テクスチャ・画像・映像・文書：`CC BY-SA 4.0`

詳細は [LICENSING.md](../LICENSING.md) を参照してください。
