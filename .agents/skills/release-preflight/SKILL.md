---
name: release-preflight
description: Run pre-commit, lint, format, unit tests, pipeline integrity checks, full staged diff audit, and release asset verification before committing, opening a PR, or tagging a release.
---

# Release & Commit Preflight

コミット、PR 作成、または GitHub Releases 公開の前に必ず実施する点検手順です。

## 手順

### 1. 自動チェックの一括実行

リポジトリルートで以下を順に実行し、すべて終了コード 0 であることを確認する。

```sh
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run --no-project python tools/pipeline.py check
uv run --no-project python tools/pipeline.py plan
```

配布モデル・映像・楽曲などの Releases 成果物を手元に配置している場合、または更新した場合は追加で実行する：

```sh
uv run --no-project python tools/pipeline.py verify --all
```

### 2. ステージ差分（統計＋本文）と公開禁止物の目視点検

```sh
git status -s
git diff --cached --stat
git diff --cached
```

自動テスト（`.gitignore` / `tests/test_repo_integrity.py`）が検出できるのは主にパスと拡張子パターンに限られます。必ず `git diff --cached` の本文を目視し、以下が 1 件も含まれていないことを確認してください：

- `local-only/` や外部参考写真・地図・図面（通常ファイル名の `.png`/`.jpg` 含む）
- 公開許可のない音源・テクスチャ・フォント・商用 3D アセット
- X-Plane / MSFS の SDK ファイルやシミュレーター付属アセット
- 個人情報、ローカルの絶対パス（`/Users/...`, `C:\Users\...`）、認証情報・トークン・秘密鍵
- 大容量・ビルド済みバイナリ（`.blend`, `.dds`, `.mp4`, `.wav`, `.zip` 等）
- 未検証のシミュレーター工程を「完了・検証済み」と誤記した記述

### 3. 大容量成果物をリリースする場合の追加確認

1. 新しいセマンティックバージョンタグ（例：`v0.2.0`）を決め、大容量成果物は GitHub Releases へアップロードする。
2. 各ファイルの SHA-256 を算出し、`airports/<ICAO>/airport.json` の `assets` および `asset_releases`（または `release`）を更新する（`model/*.blend`, `movie/*.mp4|wav`, `scenery/*.blend|zip` 形式に対応）。
3. 関連する検証記録（`references/*.json`, `scenery/<asset>/`, `REVIEW.md` 等）とライセンス表記（`LICENSING.md`）が最新であることを確認する。
4. `uv run --no-project python tools/pipeline.py verify --all` で全成果物のハッシュ一致を確認する。
