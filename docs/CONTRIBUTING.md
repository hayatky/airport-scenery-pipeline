# 開発・コントリビューションガイド（Contributing）

このリポジトリは、人間と AI エージェントが同じ品質基準・手順を共有しながら空港シーナリーを制作・保守するための基盤です。

## 1. 開発環境のセットアップ

Python 3.11 以上と `uv` を推奨します。`tools/pipeline.py` の実行自体は Python 標準ライブラリのみで動作します。

```sh
# 開発用ツール（ruff, pytest, pre-commit, pyyaml）をロック済みバージョンで同期
uv sync --dev --locked

# pre-commit フックを有効化（Ruff はロック済み uv 環境から実行）
uv run pre-commit install
```

## 2. 日常のチェックコマンド

コミットや PR の前に、以下がすべて通ることを確認してください。

```sh
# 環境診断（Blender / SDK / DSFTool / シム配置先の確認）
uv run --no-project python tools/doctor.py

# コードの lint / format チェック
uv run ruff check .
uv run ruff format --check .

# ユニットテスト・リポジトリ整合性テスト
# （ローカルに Blender がある場合は Blender QA 統合テストも自動実行されます）
uv run pytest

# CI と同じ手順で全空港の入力と計画を確認
uv run --no-project python tools/check_airports.py
```

`airports/*/airport.json` の親ディレクトリ名を使い、空港ごとに `tools/pipeline.py check --airport <ICAO>` と `plan --airport <ICAO>` を実行します。登録が 0 件の場合、または 1 件でも失敗した場合は終了コード 1 を返します。

配布モデル・映像などの Releases 成果物を手元に置いている場合、または更新した場合は以下も実行します。

```sh
uv run --no-project python tools/pipeline.py verify --all
```

## 3. Blender アセットの品質検査

クリーンアセット（`.blend`）を作成・編集した場合は、ターゲット書き出し前に自動 QA 検査を実行します。`--collection` は完全一致で選択されます（前方一致が必要なレガシー検査では `--collection-prefix` を使用）。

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
- **引き継ぎ設計資料**：パイロット完了後の軽量な設計メモ・生成スクリプト・QA 要約・座標・MSFS GUID は `airports/<ICAO>/scenery/<asset>/` に置いて Git 管理する。
- **共通ツール・検査**：`tools/` に置く（`pipeline.py`, `doctor.py`, `init_airport.py`, `inspect_asset.py`, `asset_rules.py`, `pack_textures.py`, `sim_capture/`）。新しい Python コードは `ruff` と `pytest` の対象とする。
- **変換先設定・手順**：`targets/<simulator>/` に置く。
- **Agent Skills**：`.agents/skills/<skill-name>/SKILL.md` に置く。手順を更新したら `pytest` でフロントマター・ルール名整合性・リンク切れを確認する。
- **作業ファイル**：配布済み `.blend` を直接上書きせず、必ず `work/` に複製して作業する。
- **レガシー生成コード**：`airports/ROMY/src/` と `airports/ROMY/movie/` は v0.1.0 リファレンス再現用に固定されているため、必要がない限り書式変更やリファクタリングを行わない。

## 5. 公開してはいけないファイルと点検責務

以下のファイルは絶対にコミット・公開しないでください。

- `local-only/` 配下のファイル、外部の参考写真・地図・図面
- 公開許可のない音源・テクスチャ・商用アセット・フォント
- X-Plane / MSFS の SDK 本体やシミュレーター付属アセット
- 個人情報・ローカル絶対パス・認証情報を含むログや設定ファイル
- 大容量・ビルド済みバイナリ（`.blend`, `.dds`, `.mp4`, `.wav`, `.zip` 等）：Git 履歴に直接入れず、新しいタグの GitHub Releases にアップロードし、`airport.json` の SHA-256 と検証結果を同時に更新する。

> **自動検査の限界について**：`.gitignore` と `tests/test_repo_integrity.py` が機械的に防げるのは、主に決まったディレクトリ名・拡張子パターンに限られます。一般的なファイル名（例：`.png`, `.txt`, `.json`）で保存された外部写真、権利未確認素材、SDK ファイル、ログ本文中の個人情報やローカルパスは自動検査では判定できないため、公開前に必ず `git diff --cached` と対象ファイルを目視確認してください。

## 6. ライセンス

- 自作コード：`GPL-3.0-or-later`（ファイル先頭に `# SPDX-License-Identifier: GPL-3.0-or-later` を記載）
- 自作モデル・テクスチャ・画像・映像・文書：`CC BY-SA 4.0`（[LICENSES/CC-BY-SA-4.0.txt](../LICENSES/CC-BY-SA-4.0.txt)）
- X-Plane 12 配布パックに含まれる Global Airports / X-Plane Scenery Gateway 派生データ（`apt.dat`・継承 DSF）：`GPL-2.0`（[LICENSES/GPL-2.0.txt](../LICENSES/GPL-2.0.txt)）

詳細は [LICENSING.md](../LICENSING.md) を参照してください。
