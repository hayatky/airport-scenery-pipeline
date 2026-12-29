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
uv run --no-project python tools/check_airports.py
uv run --no-project python -m compileall -q tools targets airports/<ICAO>/scenery
```

`pre-commit` が導入されている環境では `uv run pre-commit run --all-files`（または対象ファイル）も実行する。`tools/pipeline.py` はレガシー参照付き空港（ROMY）と新規グリーンフィールド空港（`scenery/*/manifest.json` の必須キーと GUID 重複検証）の両方に対応する。

配布モデル・映像・楽曲・シーナリー ZIP など `airport.json` の登録成果物を手元に配置している場合は追加で実行する（`default_assets` のみ確認する場合は `--all` なし、全履歴成果物を含める場合は `--all`）：

```sh
uv run --no-project python tools/pipeline.py verify --airport <ICAO> --all
```

旧 ZIP が手元にない場合は該当分を「未取得・未検証」とし、取得済みファイルのサイズや SHA-256 の不一致と区別する。検証対象と失敗理由を記録し、配布候補自体の欠落や不一致は公開前に解消する。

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

試作と配布候補はファイル名・SHA-256・試験記録を分け、試作を配布マニフェストに登録しない。可動搭乗橋など実機での操作を伴う主要機能は、通常の利用条件ごとに独立した起動での初回成功数と試行数を確認する。再操作や再読み込み後の結果は別に集計し、再現性が受け入れ基準を満たさなければ、単発の成功や自動検査の合格があっても公開を保留する。

1. **配布 ZIP の構成と検証**：
   - X-Plane 12、MSFS 2024、編集用 Blender ソースを含むすべての配布 ZIP に `LICENSE`、`LICENSES/CC-BY-SA-4.0.txt`、`LICENSING.md`、日英の導入説明を同梱し、完成した各 ZIP の内容一覧で確認する。
   - Gateway 由来データを含む場合は `xplane12-export` の配布手順に従い、著者名の空白、Global Airports の `README`・`COPYING`、`Gateway-source/overlay.txt` と再生成結果を検査する。自作モデルと GNU GPL 2.0 対象データの範囲を明記する。各 ZIP の SHA-256 とログ・一時ファイル・絶対パスの混入も点検する。
   - **再梱包**では実機試験に使った ZIP と新しい ZIP を別々に展開し、シミュレーターが読み込む全ファイルの相対パスと SHA-256 を比較する。シミュレーターごとに新旧タグ、比較範囲、件数、追加・削除・変更、差し替えた文書と再試験の有無を記録し、[実機検証の記録方法](../../../docs/MANIFEST_SCHEMA.md#変換ツールの実績と空港ごとの実機検証)に従う。
   - **Blender ソース用 ZIP** は空の別フォルダーに展開し、Blender を `--factory-startup` で起動する。全施設・リグを開き、画像の欠落がなく、相対参照が展開先の中に解決すること、未使用フォント参照がないこと、全施設の全 LOD が `tools/inspect_asset.py` に合格することを確認する。
2. **タグ・マニフェスト・検証記録の更新**：
   - 新しいセマンティックバージョンタグ（例：`v0.2.0`）を決め、各 ZIP のバイト数と SHA-256 を算出して `airports/<ICAO>/airport.json` の `assets` および `asset_releases` を更新する（`model/*.blend`, `movie/*.mp4|wav`, `scenery/*.blend|zip` 形式に対応）。
   - 関連する検証記録（`README.md`, `airports/<ICAO>/README.md`, `airports/<ICAO>/scenery/README.md`, `qa.json`, `LICENSING.md` 等）が最新で整合していることを確認する。
   - リリース本文にはタグを固定した比較画像を埋め込み、対応環境と仕様、施設ごとの LOD 別三角形数・GUID を表で示す。導入方法、実機確認の範囲、既知の問題も記載する。
3. **公開後のエンドツーエンド確認**：
   - GitHub Releases へアセットをアップロードしたら、添付ファイルのバイト数一致、リリース本文に埋め込んだ画像 URL（`raw.githubusercontent.com/<repo>/<tag>/...`）の HTTP 200 応答を確認する。
   - 公開タグを新規クローンし、`uv run --no-project python tools/pipeline.py fetch --airport <ICAO> --all`、続いて `uv run --no-project python tools/pipeline.py verify --airport <ICAO> --all` を実行する。既存ファイルは再取得されないため、過去の映像・楽曲を含む全登録ファイルを取得でき、SHA-256 が一致したことを確認する。
   - 最後に `git status` が `working tree clean` であり、検証に使ったシミュレーターの残存プロセスが 0 件であることを確認する。

### 試験用と配布用の ZIP の差分を調べる

リポジトリのルートで実行する。両 ZIP 内の全ファイルをメモリに順次展開し、相対パスと SHA-256 を比較する。シムが読むファイルを自動で選別しない。

```sh
uv run --no-project python tools/compare_scenery_zips.py tested.zip release.zip
```

- 終了値 0 は全ファイル一致、1 は差分あり（文書だけの場合も含む）、2 は入力エラー。通常は一致数と追加・削除・変更したパスだけを表示する。全ハッシュは `--full` を付けて作業先に保存する。
- 別に試験した任意パックを配布 ZIP にまとめた場合は `--extra-reference optional.zip` で比較元に追加できる。併用試験の代用にはならない。
- 差分を確認し、導入文書・ライセンス・対応ソースと実行用ファイルを区別する。MSFS の manifest.json や layout.json は実行用。内部バージョンを変える場合は実機試験前に決める。保持する場合は公開タグとの違いを明記する。実行用が変わったら同一とせず影響範囲を再試験する。ZIP 自体のハッシュ、展開しての導入検査、権利確認は別に行う。

### Windows で検証記録を点検する

`tools/doctor.py --json` でツールと GUI の状態を確認する。[共通ツールの手順](../../../docs/WORKFLOW.md)に従い、`python -m tools.sim_capture OUT --deploy SOURCE DEST` の結果、SDK ビルドと撮影の `verification.json` を確認する。ログ、画像、Global Airports の抽出結果は作業領域に留め、ドライランと実撮影の結果を区別する。
