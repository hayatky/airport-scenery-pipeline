# 制作・変換ワークフロー（Workflow）

このプロジェクトの目的は、宮古空港（ROMY / MMY）を題材に **「AI の支援を活用しつつ、人間のシーナリー制作者が見ても違和感なく編集・保守できる品質で、X-Plane 12 と MSFS 2024 の両環境へ展開できる制作工程」** を確立することです。

すべての工程を Python で全自動化することには固執せず、**Agent Skills（`.agents/skills/`）による標準作業手順** と、**Python / 構造化データによる決定論的な変換・検査** を組み合わせて運用します。

### AI（Agent Skills）と決定論的コードの役割分担

Agent Skills が担保するのは「作業手順と品質観点の標準化」であり、同一入力から毎回同じメッシュが出る決定性ではありません。オープンソースとして特定の AI に依存せず誰でも保守・再書き出しできるよう、以下のように責務を分けます。

| 担当 | 受け持つ工程 |
| --- | --- |
| **AI + 人間（Agent Skills）** | 資料解釈、部位別の再利用方針（新規／コード再利用／ベイク／標準機能置換）、モデリング意匠、シーム配置、UV 可読性、実機外観・編集性の最終判断 |
| **決定論的コード・構造化データ（Python / JSON / XML）** | 承認済みの寸法・座標・方位・**GUID の固定**、反復形状の生成、テクスチャのチャンネル変換（NML F0 / COMP / DirectX Normal）、自動 QA（`inspect_asset.py`）、パッケージ整合検証 |

- **再生成と手編集の衝突防止**：コード生成部分はパラメーターと生成スクリプトを正とし、手編集部分は承認済みの `.blend` を正として管理します。再生成時は必ず別ファイルへ出力し、手編集差分を保護します。
- **AI 非依存の再現性**：承認済みの `.blend`・テクスチャ・設定を取得すれば、通常の Blender 編集 → Python 自動 QA → SDK 再書き出しまで AI なしでも完結できる状態を維持します。

---

## 全体アーキテクチャ（2 つの制作ルート）

```text
【ルート A：新規空港グリーンフィールド直結（推奨・2 空港目以降の標準）】
tools/doctor.py + tools/init_airport.py <ICAO>
  → airport-scenery（調査・測量・最初からクリーンな LOD0〜3 & 標準 PBR 制作）
  → scenery-asset-qa（tools/inspect_asset.py --all-lods + 目視 + 実編集テスト）
  → xplane12-export / msfs2024-export（共通変換・統合ビルド・両シム実機検証）
  → release-preflight（公開境界確認・ZIP 検証・Releases 公開）

【ルート B：既存リファレンスモデルからの再構築（ROMY v0.1.0 → v0.2.0 等）】
airports/<ICAO>/model/<ICAO>.blend（固定・直接編集禁止）
  → scenery-asset-rebuild（寸法・素材ベイク活用でクリーン再構築）
  → scenery-asset-qa → xplane12-export / msfs2024-export → release-preflight
```

マニフェスト仕様と新規空港の初期化コマンドは [docs/MANIFEST_SCHEMA.md](MANIFEST_SCHEMA.md) に集約しています。

```text
[1. Reference Model (ルート B のみ)]  [2. Clean Scenery Source]           [3. Simulator Packages]
airports/ROMY/model/ROMY.blend       work/ (作業) + scenery/ (設計記録)   targets/xplane12/ & msfs2024/
airports/ROMY/src/ (設計値参照)       ──────────────────────────────      ──────────────────────────────
──────────────────────────────       ・ASSET_SPEC.md 準拠                ・X-Plane 12: OBJ8 + NML/LIT + DSFTool/WED
・空港全域の空間・寸法基準            ・対称/回転対称・人間可読UV          ・MSFS 2024: glTF + COMP + SDK
・v0.1.0 固定（直接編集禁止）         ・クリーン造形 + PBR画像             ・実機検証（昼夜/接地/透過/FPS）
・そのまま自動変換しない              ・LOD0〜3 + ローカル原点 + 基礎
                                     ・自動QA (--all-lods) + 実編集テスト合格
```

### 役割分担（ハードウェア環境）

| 環境 | 役割 |
| --- | --- |
| **macOS（開発・制作ホスト）** | リポジトリ管理、Blender 5.3.1 でのリファレンス参照・クリーンアセット制作、UV/テクスチャ整理、自動 QA 検査（`tools/inspect_asset.py`）、`ruff` / `pytest` / `pipeline.py` 検証、Agent Skills 運用 |
| **Windows PC（LAN 内・実機検証ホスト）** | MSFS 2024 および X-Plane 12（いずれも導入・実機検証済み）の公式エクスポーター書き出し、SDK / DSFTool ビルド、WED / Scenery Editor 配置、昼夜実機検証とパフォーマンス計測 |

※ X-Plane 12 の書き出し（XPlane2Blender）と WED 配置は Windows PC・macOS のどちらでも実行可能です。制作環境（Blender 5.3.1）と各エクスポーターの対応バージョンが異なる場合は、実際に動作確認が取れた Blender・エクスポーター・SDK のバージョン組み合わせを検証記録へ明記します（未確認のバージョンを前提にしません）。

---

## フェーズ別ロードマップ（ROMY 実証実績）

ROMY では Phase 0〜5D および P0（配布 ZIP ライセンス監査・連続距離 LOD 検証・既定駐機スポット実測・空港別 `sim_verification` 分離）まで完了し、`v0.2.0` として公開済みです（実測値は [airports/ROMY/scenery/README.md](../airports/ROMY/scenery/README.md) を参照）。2 空港目以降は上記の **ルート A（グリーンフィールド直結）** を標準とします。

### Phase 0：リポジトリ基盤と基準の固定（完了）

- `docs/ASSET_SPEC.md` に人間のシーナリー制作者基準のアセット規約を固定する。
- `.agents/skills/` に標準作業手順（新規制作、リビルド、QA、X-Plane 12 書き出し、MSFS 2024 書き出し、リリース前点検の 6 スキル）を整備する。
- `pyproject.toml` / `ruff` / `pytest`（Blender 統合テスト含む） / `pre-commit` / GitHub Actions CI と、`tools/inspect_asset.py`・`tools/doctor.py`・`tools/init_airport.py`・`tools/sim_capture/` を稼働させる。

### Phase 0.5：最小試験モデルによる両シミュレーター疎通確認（ROMY で完了）

高品質な管制塔を作り込む前に、**互換性と描画仕様の不確実性を最小コストで潰します**。

1. **最小試験モデルの用意**：
   - 簡易塔身＋キャブ窓 1 区画（不透明 PBR、透過ガラス、夜間発光、凹凸方向が明確なテスト用 Normal マップ）だけで構成した軽量モデルを作成。
2. **ツールチェーン互換性と出力仕様の検証**：
   - Blender 5.3.1 から各エクスポーター（必要なら互換 Blender 経由）へ渡した際に、原点・軸・UV・法線・透過・LOD が維持されるかを確認し、動作したツールバージョンを記録する。
   - **X-Plane 12**：通常アルファ透過・描画順・NML の F0 反射率（B チャンネル）・`_LIT` 発光を確認（`BLEND_GLASS` はシーナリー不可のため使用しない）。
   - **MSFS 2024**：SDK プロジェクト（Project XML / Package / AssetGroups）の初期化、モデル XML の GUID 維持、DirectX Normal の向き（`ASOBO_normal_map_convention` との二重反転がないか）、`MSFS Glass` の透過・反射を確認。
3. **地理基準のキャリブレーション**：
   - `airports/ROMY/airport.json` の座標（`approximate: true`）を、両シミュレーター上の滑走路 04/22 両端および管制塔中心で照合し、水平・垂直誤差（m）と確定座標を記録する。

### Phase 1：パイロット制作 — 管制塔本体＋キャブ（ROMY で完了）

最初の本格パイロット対象は **管制塔本体＋キャブ**（コレクション `50` の塔本体・キャブ主要部＋コレクション `54` のコンソール細部）です。付属事務所棟・舗装板・離れた灯台マスト・Cycles ライトは除外します。

※ `tools/pipeline.py plan` が出力する 78,828 三角形はコレクション `50` + `54` 全体（事務所・舗装板等を含む）の集計値であり、管制塔単体の削減率比較基準には使いません。対象オブジェクト一覧を先に確定させて比較します。

1. **設計値抽出とテクスチャ設計**（`scenery-asset-rebuild` スキル）
   - `airports/ROMY/src/service.py` に記録された寸法・12 分割キャブの回転対称構造を参照し、対象部位と除外部位を確定する。
   - 2K テクスチャ面積を踏まえ、反復壁面のトリムシート／タイリングとキャブ・固有意匠のアトラス配分を先に設計する。
2. **クリーンモデリング・UV・PBR・LOD 構築**（`docs/ASSET_SPEC.md` 準拠）
   - 対称／回転対称トポロジで LOD0〜LOD2（および MSFS 向け最終 LOD3：目安 〜150 三角・1 材質）を構築する。
   - 共通 PBR 素材は、部位に合わせて既存材質のベイクやスクリプトによる描画で作る。塔身の塗装に色むらを加える場合は、Codex の画像生成で作った素材も外壁の BaseColor に使える。
3. **自動 QA・目視レビュー・実編集テスト**（`scenery-asset-qa` スキル）
   - `tools/inspect_asset.py` を全 LOD に対して合格させ、目視レビューと実編集テスト（窓幅変更・外壁色変更・屋上設備移動 → 再保存・再書き出し）を実施する。

### Phase 2：両シミュレーター実機検証と比較評価（ROMY で完了）

Phase 0.5 で確立したプロジェクト構成へ管制塔本制作モデルを流し込み、両シミュレーターで同一条件の比較計測を行います。

- **書き出し**：`xplane12-export` / `msfs2024-export` スキルに従い、パッケージを更新・ビルド（MSFS は初回 GUID を維持）。
- **評価指標**：位置ズレ（m）、接地・浮き・埋まり、ガラス透過とキャブ視認性、夜間発光、LOD 切替（距離／画面占有率／glTF 実頂点数）、フレーム時間（中央値・95 パーセンタイル）、VRAM 使用量、パッケージ容量、手動操作回数・所要時間、AI のやり直し回数・人間の修正時間・**2 回目の更新所要時間**。
- **引き継ぎ記録**：設計メモ、生成・調整スクリプト、QA 要約、確定座標、GUID、検証結果を `airports/ROMY/scenery/tower/` へコミットし、大容量 `.blend`・テクスチャは Releases 経由で管理する。

空港全体のパッケージを実機で確認したら、確認したシミュレーターごとに [空港別の検証結果](MANIFEST_SCHEMA.md#変換ツールの実績と空港ごとの実機検証) を `airport.json` の `sim_verification` に記録します。パッケージを更新して再検証が必要な場合は、該当する記録を `in_progress` と `false` に戻し、以前の `verified_release` を外します。

### Phase 3〜5：空港全体への横展開と旅客棟 v3 仕上げ（ROMY Layer 1 完了・v0.2.0 公開済）

管制塔で実測結果が得られたら、その知見を規約・QA ツールへ反映したうえで、全 52 コレクションを以下の 3 層に振り分けて展開します。

1. **固有建築アセット（クリーン再構築＋LOD）**：管制塔、付属庁舎、旅客ターミナル、搭乗橋、貨物・整備・消防庁舎
2. **シミュレーター標準空港機能**：滑走路、誘導路、エプロン、マーキング、灯火、駐機スポット
3. **標準ライブラリ／インスタンシング置換**：駐車場車両、樹木・防風林、周辺集落・遠景

### 大型旅客ターミナルの制作と受け入れ

1. **先に比較画像を用意する。** 元の詳細モデルを地上目線、車寄せ、エプロン、エントランス近接で撮り、屋根用の俯瞰も保存します。建物原点からのカメラ位置と向き、画角、照明、解像度を記録します。
2. **LOD0 の外観を先に確認する。** [制作規約](ASSET_SPEC.md) に従い、立体切り文字、展望テラス、天窓トラス、軒裏の梁と方杖、破風・鬼瓦、2 階アーチ窓、ガラス階段室を残します。不可視の内装小物を省き、反復する実瓦と既存材質から Blender で 2K（ROMY v3 の屋根・壁は 4K）の BaseColor・Normal・Roughness・AO をベイクします。外壁・石張り・木目には画像生成を含む高精細素材も使えます。単色や図形で描いた擬似タイルは使いません。
3. **部位別に質感を確かめる。** 屋根、外壁・石張り、木目・トリム・看板、ガラスなど 4〜6 材質に分けます。タイリングの実寸と密度を記録し、元画像と同画角で並べます。細部や質感が劣る場合は形状や素材を直してから遠景 LOD を作ります。削減率や遠景 1 枚では判定しません。
4. **両シミュレーターで確認する。** 各 LOD の全パーツをまとめて `hero_terminal` 系（ROMY v3 は `showcase_terminal` 系）で検査します。X-Plane 12 は共通原点 `(0,0,0)` の部位別 OBJ、MSFS 2024 は複数材質の glTF に書き出します。同じ視点で昼夜の外観、既定施設との重複、LOD 切替、性能を確認し、画像と判定をシミュレーター別に残します。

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

## Windows でビルドと撮影を検証する

PowerShell でリポジトリルートから実行します。以下の変数には対象空港の作業先を指定します。出力先は毎回新しく用意します。

```powershell
$uv = "$env:USERPROFILE\.local\bin\uv.exe"
& $uv run --no-project python tools/doctor.py --json
& $uv run python -m tools.sim_capture.msfs2024 $projectDir
& $uv run python -m tools.sim_capture $auditDir --deploy $source $installed --pack $packName --airport $icao $lat $lon
& $uv run python -m tools.sim_capture.capture $viewpoints $shotDir
```

1. `doctor` はパスやアカウント名を表示しません。アドオンの数値はインストールされたモジュールの宣言です。有効化と動作は書き出しで確認します。`uv_shim_warning` が真なら上記の実行ファイルを使います。自動検出できない場合は `MSFS_SDK`、`SIMCONNECT_DLL`、`FSPACKAGETOOL`、`MSFS_COMMUNITY`、`XPLANE_ROOT`、`DSFTOOL` を指定します。
2. MSFS の実行には統合済みの専用作業フォルダー（`Project.xml` の親）を渡します。シムを終了してから実行し、2 回のリビルドで標準出力・標準エラー、BuilderLogError.txt の差分（必要なら `--log` で指定）、更新されたレポート、layout のサイズとファイル一覧、KTX2 の名前・ヘッダー、パッケージ全体の SHA-256 を検査します。
3. 読み取り専用検査では `--deploy`（両シム共通）、`--pack`（Log.txt 内の対象名を含む行と DSF 読み込み）、`--airport`（Global Airports の対象タイルと apt.dat）を個別に使えます。ログの対象名がない行は自動判定の対象外です。既存ログの日時も確認してください。
4. [撮影条件](MANIFEST_SCHEMA.md)を指定した撮影コマンドは既定で送信しません。実撮影は保存不要のローカル試験飛行でのみ `--send` を追加し、5 秒以内に対象シムを前面にします。画面ロック中や GUI を確認できない場合は中止します。機種・画角・日付・天候・解像度を固定し、MSFS は機体の固定を解除した状態から始めます。撮影後は位置・時刻・天候・視点が変わるため、フライトを再読み込みします。
5. 各検査の `verification.json` は作業用です。X-Plane はフレーム時間、MSFS は Frame イベントの受信間隔と通知 FPS を記録します。時間は ms、p95 は昇順の 95% 位置を切り上げた値です。VRAM は計測直後の GPU ごとの使用量（MiB、取得不可は null）です。黒画面は失敗とし、輝度中央値と輝度 250 以上の画素数を記録します。外周のうち 3 辺以上がほぼ単色なら枠の疑いがあります。構図・夜間露出・オーバーレイは目視でも確認してください。撮影やビルドだけで `verified_in_sim` を変更しません。
