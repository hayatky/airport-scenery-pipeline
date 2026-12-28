# マニフェスト仕様と新規空港クイックスタート（Manifest Schema）

新しい空港（例：`RORS`、`ROIG`）を追加する際、`airport.json` と施設別 `manifest.json` をこの仕様に沿って配置すれば、`tools/` と `targets/` の共通処理をそのまま利用できます。

## 1. 新規空港の最短立ち上げコマンド

```sh
# 1. 環境確認（Blender / uv / 日本語フォント / gh / Windows SDK・シム有無）
uv run --no-project python tools/doctor.py

# 2. 新規空港の初期化（airport.json / AGENTS.md / README.md / scenery/README.md）
uv run --no-project python tools/init_airport.py RORS \
  --name "Shimojishima" --lat 24.8267 --lon 125.1447 --elevation 17.0 --heading 350.0

# 3. 施設マニフェスト追加（固定 UUID v4 GUID を自動採番）
uv run --no-project python tools/init_airport.py RORS --add-asset terminal --profile hero_terminal
uv run --no-project python tools/init_airport.py RORS --add-asset warehouse --profile building --no-glass

# 4. 整合性チェックと計画表示
uv run --no-project python tools/pipeline.py check --airport RORS
uv run --no-project python tools/pipeline.py plan --airport RORS
```

## 2. `airports/<ICAO>/airport.json`

| キー | 必須 | 型 | 説明 |
| --- | --- | --- | --- |
| `icao` | 必須 | `str` | 英大文字 4 桁の ICAO コード（例：`"RORS"`） |
| `release` | 必須 | `str` | 既定の配布タグ（`vX.Y.Z` 形式） |
| `assets` | 必須 | `dict[str, str]` | 配布成果物パス（`model/*.blend`, `movie/*.mp4\|wav`, `scenery/*.blend\|zip`）→ SHA-256（64 桁 hex） |
| `asset_releases` | 任意 | `dict[str, str]` | アセット別の個別配布タグ（`vX.Y.Z`） |
| `sim_verification` | 任意 | `dict` | シミュレーターごとの当該空港の実機検証結果（下記参照） |
| `default_assets` | 任意 | `list[str]` | `--all` なしの `pipeline.py verify` / `fetch` で検証対象にする `assets` キー一覧 |
| `name`, `lat`, `lon`, `elevation`, `heading` | 推奨 | `str` / `float` | 空港名と基準点座標（WGS84・標高 m・真方位度） |

※ `airports/<ICAO>/references/images.json` が存在するレガシー参照付き空港（ROMY）は従来の参照画像 80 枚検査も自動実行され、存在しないグリーンフィールド空港では `scenery/*/manifest.json` の必須キーと GUID 重複が検査されます。

### 変換ツールの実績と空港ごとの実機検証

`targets/<id>/target.json` は変換ツールの共通設定です。変換系の成熟度を `toolchain_status`、検証実績の有無を `toolchain_verified` に記録します。従来の `status` と `verified_in_sim` は共通設定から削除しました。共通設定を直接読む場合は、用途に応じて参照先を変更してください。

`airport.json` の `sim_verification` には、確認した空港の結果を `xplane12`、`msfs2024` ごとに記録します。たとえば、以下は X-Plane 12 だけで検証を終えた場合の記入例です。

```json
{
  "sim_verification": {
    "xplane12": {
      "status": "verified",
      "verified_in_sim": true,
      "verified_release": "v0.2.0",
      "scope": "全施設を統合したパッケージの昼夜表示を確認"
    }
  }
}
```

- 各記録には `status` と真偽値 `verified_in_sim` が必須です。`planned`（未着手）と `in_progress`（進行中）は `false`、`verified`（検証済み）は `true` のみ許可します。共通設定の `toolchain_status` と `toolchain_verified` にも同じ組み合わせを適用します。
- 任意の `verified_release` は検証済みの場合のみ指定できる配布タグ（`vX.Y.Z`）です。任意の `scope` には検証範囲を空でない文字列で記録します。施設単位の結果は別途、各施設の記録で管理します。
- 同梱文書だけを更新し、実機で確認した全ファイルの相対パスと SHA-256 が一致した場合は、再梱包後のタグを `verified_release` に記載できます。`scope` に実際に試験したタグ、照合件数と結果、再試験の有無、既知の制約を残します。実機用ファイルに差分がある場合や一致を確認できない場合は、再検証まで `in_progress` と `false` に戻し、`verified_release` を外します。
- `plan` の `targets` 配列には共通設定と指定空港の記録を併記します。`sim_verification` 全体または個別の ID を省略すると、未記載の変換先は `status: "planned"`、`verified_in_sim: false` になります。上の例では MSFS 2024 が該当します。
- `check` と `plan` はどちらも状態の矛盾、未知の ID、各記録の未定義キーや型の誤りを拒否します。

## 3. `airports/<ICAO>/scenery/<facility>/manifest.json`

| キー | 必須 | 型 | 説明 |
| --- | --- | --- | --- |
| `asset` | 必須 | `str` | アセット識別子（例：`"RORS_Terminal"`）。オブジェクト名 `<asset>_<Part>_LOD<i>` の接頭辞 |
| `guid` | 必須 | `str` | MSFS 2024 用固定 UUID v4（初回採番後は絶対に変更しない） |
| `package` | 推奨 | `str` | 単体 MSFS 試験時のパッケージ名（小文字ハイフン） |
| `creator` | 任意 | `str` | MSFS 単体出力の作成者。CLI の `--creator` を優先し、両方を省略すると `asset` の ICAO 接頭辞を使用（接頭辞がなければ ROMY） |
| `profile` | 推奨 | `str` | QA プロファイル系列（`tower` / `building` / `hero_terminal` / `showcase_terminal`） |
| `prefix` または `materials` | 必須 | `str` / `dict[str, str]` | 単一アトラスは `prefix`（例：`"T_RORS_Warehouse_Opaque"`）、複数材質は `materials`（例：`{"Roof": "...", "Wall": "...", "Trim": "...", "Glass": "...", "Lod3": "..."}`） |
| `has_glass` | 任意 | `bool` | ガラスを持たない不透明施設（倉庫・格納庫等）は `false` を指定 |
| `lod_materials` | 任意 | `list[list[str]]` / `dict` | LOD0〜3 ごとに使用する材質名（またはロール名）を明示する場合に指定（例：LOD2 でガラス省略） |
| `min_size` | 必須 | `list[int]` | MSFS 2024 の LOD0〜3 `minSize` 配列（厳密な降順の整数4要素、末尾 `0`） |
| `msfs_night_emissive_scale` | 任意 | `float` | MSFS 不透明材質の夜間発光倍率（初期目安 `10〜12`、設定時は `msfs_day_night_cycle=True`） |
| `msfs_glass_factors` | 任意 | `dict` | MSFS ガラス材質の係数上書き（`base_color`, `roughness`, `metallic`）。複数材質で `ALBD`/`COMP` へ焼き込み済みなら自動で `(1,1,1,1)` / `roughness=1` / `metallic=0` |
| `replace_airport_jetways` | 任意 | `bool` | `true` の場合、MSFS 統合時に `deleteAllJetways="TRUE"` を付与。管制塔置換を含まない場合は `msfs_airport` を併記必須 |
| `msfs_airport` | 条件付 | `dict` | 管制塔なしに `deleteAllJetways` 等を出力するための空港識別情報（`ident`, `name`, `lat`, `lon`, `alt`） |
| `placement` | 必須 | `dict` | 配置座標・方位・除外設定・`instances`（複数配置）・`xplane12_placement`（`ground_offset_m`, `grade_x`, 緯度経度補正） |
| `verified_in_sim` | 推奨 | `bool` | 当該施設の実機検証済みフラグ（未確認の間は `false`） |

## 4. 代表的な施設パターン例

- **ガラスなし倉庫（単一アトラス）**：`prefix`, `has_glass: false`, `profile: "building"`
- **複数材質大型旅客棟**：`materials: {"Roof": ..., "Wall": ..., "Trim": ..., "Glass": ..., "Lod3": ...}`, `profile: "hero_terminal"` または `"showcase_terminal"`, `msfs_night_emissive_scale: 10`
- **反復配置モジュール（搭乗橋等）**：`placement.instances` に各ゲートの `lat`, `lon`, `heading` を列挙（親の `placement.xplane12_placement` 共通補正を自動継承し、個別指定で上書き可能）

## 5. 共通検査・変換・統合コマンド

```sh
# 1 パス全 4 LOD 検査（ネスト子コレクション・未適用モディファイアー・絶対パス画像・不要フォントも検出）
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup <asset>.blend \
  --python-exit-code 1 --python tools/inspect_asset.py -- \
  --all-lods --profile-family building --strict-warnings --output qa.json

# PBR パッキング（省略した定数マップ・非発光黒 Emissive を自動補完可能）
uv run --no-project python tools/pack_textures.py <source_dir> <packed_dir> <prefix> --fill-missing

# X-Plane 12 統合（空港ごとにパラメータ指定・DSF タイルは座標から自動算出）
uv run --no-project python -m targets.xplane12.bundle --icao RORS --package-name RORS_Shimojishima ...

# MSFS 2024 統合（空港ごとにパラメータ指定）
uv run --no-project python -m targets.msfs2024.bundle --package rors-shimojishima --title "RORS Shimojishima" --creator RORS ...
```

両方の統合コマンドで `--airport-config airports/<ICAO>/airport.json` を指定すると、設定の `icao` と各施設の `asset` 接頭辞、MSFS の空港指定の `ident` を照合します。`--icao` を併用する場合も同じコードを指定してください。作成者名は空港識別に使いません。

## 6. 空港ごとの撮影条件

`airports/<ICAO>/scenery/<sim>/viewpoints.json` にシミュレーターごとに保存します。下記は架空の撮影条件です。

```json
{
  "icao": "RORS",
  "sim": "xplane12",
  "views": {
    "apron_day": {"pose": [24.827, 125.145, 48, 180, -10], "utc_minutes": 180, "settle": 4, "duration": 10},
    "apron_night": {"pose": [24.827, 125.145, 48, 180, -10], "utc_minutes": 780, "settle": 4, "duration": 10, "roi": [100, 200, 800, 600]}
  }
}
```

- `sim` は `xplane12` または `msfs2024`。視点名には英数字・ハイフン・下線を使います。
- `pose` は機体基準点の緯度・経度・海抜高度（m）・真方位（度）・俯仰角（度、上向きが正）の順です。ロールは 0 度です。機種ごとの視点の高さと向きは事前に補正します。
- `utc_minutes` は UTC 0 時からの分数（整数 0～1439）、`settle` は移動後の待機秒数（0 超～120）、`duration` は計測秒数（0 超～300）です。日付はシム側でそろえます。
- 任意の `roi` はクライアント領域の左上を原点とした画素座標 [左, 上, 右, 下] です。右端・下端を含みません。省略時は画像全体を測ります。MSFS のみ任意の `weather_theme` で SDK のテーマ名を指定できます。適用結果は画面で確認してください。

反復配置は `placement.instances` に記載します。従来のトップレベルの `instances` も読み込めます。両方を同時に指定するとエラーになります。
