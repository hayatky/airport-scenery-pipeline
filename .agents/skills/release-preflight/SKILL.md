---
name: release-preflight
description: Run pre-commit, lint, format, unit tests, pipeline integrity checks, full staged diff audit, and release asset verification before committing, opening a PR, or tagging a release.
---

# Release & Commit Preflight

コミット、PR 作成、または GitHub Releases 公開の前に必ず実施する点検手順です。

## 手順

### 1. 自動チェックの一括実行

リポジトリルートで以下を順に実行し、すべて終了コード 0 であることを確認する（Windows で `uv` がシムに遮られる場合は PowerShell で `& "$env:USERPROFILE\.local\bin\uv.exe"` を使用する）。

```sh
uv run --no-project python tools/doctor.py
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run --no-project python tools/pipeline.py check --airport <ICAO>
uv run --no-project python tools/pipeline.py plan --airport <ICAO>
uv run --no-project python -m compileall -q tools targets airports/<ICAO>/scenery
```

`pre-commit` が導入されている環境では `uv run pre-commit run --all-files`（または対象ファイル）も実行する。`tools/pipeline.py` はレガシー参照付き空港（ROMY）と新規グリーンフィールド空港（`scenery/*/manifest.json` の必須キーと GUID 重複検証）の両方に対応する。

配布モデル・映像・楽曲・シーナリー ZIP など `airport.json` の登録成果物を手元に配置している場合は追加で実行する（`default_assets` のみ確認する場合は `--all` なし、全履歴成果物を含める場合は `--all`）：

```sh
uv run --no-project python tools/pipeline.py verify --airport <ICAO> --all
```

### 2. ステージ差分（統計＋本文）と公開禁止物の目視点検

```sh
git status -s
git diff --cached --stat
git diff --cached
```

自動テスト（`.gitignore` / `tests/test_repo_integrity.py`）が検出できるのは主にパスと拡張子パターンに限られます。必ず `git diff --cached` の本文を目視し、以下が 1 件も含まれていないことを確認してください：

- `local-only/` や外部参考写真・地図・図面（通常ファイル名の `.png`/`.jpg` 含む）
- 公開許可のない音源・テクスチャ・商用 3D アセット・再配布不可のシステムフォント本体
- X-Plane / MSFS の SDK ファイルやシミュレーター付属アセット
- 個人情報、ローカルの絶対パス（`/Users/...`, `C:\Users\...`, `D:\Games\...` 等）、認証情報・トークン・秘密鍵
- 大容量・ビルド済みバイナリ（`.blend`, `.dds`, `.ktx2`, `.bgl`, `.dsf`, `.mp4`, `.wav`, `.zip` 等）
- 未検証のシミュレーター工程（例：未実測シムや未検証空港の `airport.json` `sim_verification`）を「完了・検証済み」と誤記した記述

#### 公開画像・実機スクリーンショットをコミットする場合の追加点検

README やリリースページ用の比較画像・実機スクリーンショット（例：`airports/<ICAO>/scenery/images/*.jpg`）を追加する場合は、**全画像を必ず目視確認**し、以下を満たすこと：

- OS のタスクバー、ウィンドウ枠、DevMode／デバッグバー、FPS オーバーレイ、操縦席の不要な計器枠、個人ユーザー名、ローカルパスが写り込んでいないこと。
- EXIF メタデータを削除し、リポジトリ肥大化を防ぐため適切な解像度・品質（例：長辺最大 1920 px・高品質 JPEG）へ最適化されていること。

### 3. 大容量成果物（GitHub Releases）を配布する場合の追加確認

1. **配布 ZIP の構成と検証**：
   - 各 ZIP（X-Plane 12 用、MSFS 2024 用、編集用 Blender ソース用等）に `LICENSE`、`LICENSES/CC-BY-SA-4.0.txt`、`LICENSING.md`、および簡潔な日英の導入／利用説明（`README_INSTALL.txt` 等）を同梱する。
   - **第三者・既定抽出データの再配布境界（X-Plane Gateway GNU GPL 2.0 準拠）**：X-Plane の Global Airports（X-Plane Scenery Gateway 由来データ、GNU GPL 2.0）から抽出した `apt.dat`・継承 DSF を含むパックを公開配布する場合は、必ず①対象空港の `1302 gw_credits` 著者および X-Plane Scenery Gateway 由来である旨のクレジット、②`LICENSES/GPL-2.0.txt`（または `COPYING`）の同梱と派生空港データの GPL 2.0 明記、③自作 3D モデル（CC BY-SA 4.0）とのライセンス範囲分離、④`targets/xplane12/bundle.py` による再現手順を記載する。これを満たせない場合は抽出データを含まない純オーバーレイ構成を別途ビルド・実機検証する。配布対象ファイルの SHA-256 一致・ログ／一時ファイル／絶対パス混入ゼロも確認する。
   - **Blender ソース用 ZIP** は別の空フォルダへ展開して Blender で開き直し、`metrics.missing_images == []` かつ全外部画像が相対パスで展開先フォルダ内に解決すること（実在するローカル絶対パスは `missing_images` に出ないため独立して検査）、未使用のシステムフォント参照が除去されていること、全 LOD で `tools/inspect_asset.py` が合格することを確認する。
2. **タグ・マニフェスト・検証記録の更新**：
   - 新しいセマンティックバージョンタグ（例：`v0.2.0`）を決め、各 ZIP のバイト数と SHA-256 を算出して `airports/<ICAO>/airport.json` の `assets` および `asset_releases` を更新する（`model/*.blend`, `movie/*.mp4|wav`, `scenery/*.blend|zip` 形式に対応）。
   - 関連する検証記録（`README.md`, `airports/<ICAO>/README.md`, `airports/<ICAO>/scenery/README.md`, `qa.json`, `LICENSING.md` 等）が最新で整合していることを確認する。
3. **公開後のエンドツーエンド確認**：
   - GitHub Releases へアセットをアップロードしたら、添付ファイルのバイト数一致、リリース本文に埋め込んだ画像 URL（`raw.githubusercontent.com/<repo>/<tag>/...`）の HTTP 200 応答を確認する。
   - `tools/pipeline.py fetch --all` は手元に欠損しているファイルだけを取得し既存ファイルはハッシュ照合のみ行うため、公開 URL からの新規取得検証は**空の作業コピーまたは一時先への新規ダウンロード**で実施し、全成果物の SHA-256 一致と `tools/pipeline.py verify --all`（過去の映像・楽曲を含む全登録ファイルが必要）の合格を確認する。
   - 最後に `git status` が `working tree clean` であり、検証に使ったシミュレーターの残存プロセスが 0 件であることを確認する。

### Windows で検証記録を点検する

`tools/doctor.py --json` でツールと GUI の状態を確認する。[共通ツールの手順](../../../docs/WORKFLOW.md)に従い、`python -m tools.sim_capture OUT --deploy SOURCE DEST` の結果、SDK ビルドと撮影の `verification.json` を確認する。ログ、画像、Global Airports の抽出結果は作業領域に留め、ドライランと実撮影の結果を区別する。
