# Airport Scenery Pipeline

**日本語** | [English](README.en.md)

**X-Plane 12** と **Microsoft Flight Simulator 2024** 向けに、Blender で編集できる空港シーナリーを制作する手順と成果を公開しています。3空港とも両シミュレーターで昼夜の表示を確認しました。実際の航法には使用できません。

| 空港 | 制作・検証した内容 | ダウンロード |
| --- | --- | --- |
| [三沢飛行場（RJSM / MSJ）](airports/RJSM/README.md) | 民航地区の旅客棟と車寄せ、任意で追加できる基地側の建物外観 | [現行6点のダウンロード](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.7.0) |
| [のと里山空港（RJNW / NTQ）](airports/RJNW/README.md) | 4番搭乗口の連絡通路と待合室を改修し、夜間照明を調整 | [シミュレーター用 ZIP v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0) · [Blender ソース・映像・楽曲 v0.3.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.3.0) |
| [宮古空港（ROMY / MMY）](#宮古空港の導入方法) | 旅客棟のアーチとガラス面、窓越しに見える待合室を改修 | [両シム用 ZIP v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0) · [Blender ソース v0.2.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.2.0) |

## 三沢飛行場（RJSM）

**Base v0.7.0** で北側に曲面屋根が並び、南側には格納庫が増えます。X-Plane 12 は新規17棟と従来3棟の計20棟（10種）。MSFS 2024 は主塔を含む新規30棟と従来2棟の計32棟（9種）です。対象外の建物や滑走路は既定のままです。

シミュレーターを終了し、旧基地フォルダーを Custom Scenery（`RJSM_B05_Base`）または Community（`rjsm-b05-pair`）の外へ移してから置き換えます。MSFS の基地パッケージは内部バージョン（`package_version`）を `0.1.0` のまま維持しています。更新時は ZIP 名の `v0.7.0` を確認してください。旅客棟用の Civil は継続して使えます。[導入方法と確認範囲](airports/RJSM/README.md)をご覧ください。

| 用途 | 民航地区（Civil） | 基地地区（Base、任意） |
| --- | --- | --- |
| X-Plane 12 | [Civil v0.6.0 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.6.0/RJSM_Misawa_Civil_XPlane12_v0.6.0.zip) | [Base v0.7.0 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.7.0/RJSM_Misawa_Base_XPlane12_v0.7.0.zip) |
| MSFS 2024 (PC) | [Civil v0.6.1 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.6.1/RJSM_Misawa_Civil_MSFS2024_v0.6.1.zip) | [Base v0.7.0 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.7.0/RJSM_Misawa_Base_MSFS2024_v0.7.0.zip) |
| Blender | [Civil v0.6.1 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.6.1/RJSM_Misawa_Civil_Blender_v0.6.1.zip) | [Base v0.7.0 · ZIP](https://github.com/hayatky/airport-scenery-pipeline/releases/download/v0.7.0/RJSM_Misawa_Base_Blender_v0.7.0.zip) |

[旧5点を含む全11点の SHA-256](airports/RJSM/airport.json)

| X-Plane 12 · Base v0.6.0 | X-Plane 12 · Base v0.7.0 |
| --- | --- |
| ![X-Plane 12 · 北側の格納庫 · 更新前](https://raw.githubusercontent.com/hayatky/airport-scenery-pipeline/v0.7.0/docs/images/v0.7.0/RJSM-XP12-north-before.jpg) | ![X-Plane 12 · 北側の格納庫 · 更新後](https://raw.githubusercontent.com/hayatky/airport-scenery-pipeline/v0.7.0/docs/images/v0.7.0/RJSM-XP12-north-after.jpg) |

| MSFS 2024 · Base v0.6.0 | MSFS 2024 · Base v0.7.0 |
| --- | --- |
| ![MSFS 2024 · 南側の格納庫 · 更新前](https://raw.githubusercontent.com/hayatky/airport-scenery-pipeline/v0.7.0/docs/images/v0.7.0/RJSM-MSFS2024-south-before.jpg) | ![MSFS 2024 · 南側の格納庫 · 更新後](https://raw.githubusercontent.com/hayatky/airport-scenery-pipeline/v0.7.0/docs/images/v0.7.0/RJSM-MSFS2024-south-after.jpg) |

以下は民航地区の公開時に撮影した旅客棟です。

| X-Plane 12 | Microsoft Flight Simulator 2024 |
| --- | --- |
| ![エプロンから見た三沢空港の旅客棟 — X-Plane 12](docs/images/v0.6.0/RJSM-XP12-terminal-apron-day.jpg) | ![エプロンから見た三沢空港の旅客棟 — MSFS 2024](docs/images/v0.6.1/RJSM-MSFS2024-terminal-west-day.jpg) |

X-Plane の夜間到着試験では、Gate 2 の既定搭乗橋が3回目の操作で伸びました。MSFS の写真は西側の舗装を更新した West02 です。

## 宮古と能登の更新内容

**[v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0)** では宮古と能登のシミュレーター用 ZIP 4点を配布します。両シムで旅客棟の昼夜の表示を確認しました。以下の搭乗橋の操作試験と編集用 Blender ファイルは過去のリリースのものです。

| X-Plane 12 | 更新前 | v0.5.0 |
| --- | --- | --- |
| 宮古・昼（v0.2.0） | ![ROMY v0.2.0](docs/images/v0.5.0/ROMY-0.jpg) | ![ROMY v0.5.0](docs/images/v0.5.0/ROMY-1.jpg) |
| 能登・夜（v0.3.1） | ![RJNW v0.3.1](docs/images/v0.5.0/RJNW-0.jpg) | ![RJNW v0.5.0](docs/images/v0.5.0/RJNW-1.jpg) |

## のと里山空港（RJNW）

[導入方法と注意点](airports/RJNW/README.md)にゲート番号と接続条件を記載しています。X-Plane では起動直後の Gate 3 で機体を移動して元に戻すと、搭乗橋が接続しました。MSFS では傾斜したエプロンで搭乗橋の車輪と影の間に隙間が見えました。

[実機試験](airports/RJNW/POC_REPORT.md)は v0.3.0 で行いました。v0.3.1 は同梱文書のみを更新し、シミュレーターが読み込む全ファイルの SHA-256 が一致することを確認しました。再梱包後の実機再試験は行っていません。

![のと里山空港の旅客棟とエプロンを Blender、X-Plane 12、MSFS 2024 で比較](airports/RJNW/scenery/images/compare_01_overview.jpg)

## 宮古空港（ROMY）

[MSFS 2024 v0.4.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.4.0) — Gate 1〜3 の可動搭乗橋を A320neo V2 と 737 MAX 8 Passengers で確認しました。MSFS 2024 専用の無償アドオンです。搭乗橋に合わせて既定の駐機位置と進入経路を調整しました。[出所と権利](LICENSING.md)をご確認ください。

AI を活用して制作した高精細なリファレンスモデル（v0.1.0、約2,085万面）を基に、両シミュレーター向けに Blender で編集・保守できるアセットを制作しました。

![宮古空港の旅客ターミナル：オリジナル v0.1.0 とクリーン再構築 v3 の比較](airports/ROMY/scenery/images/compare_01_terminal.jpg)

[宮古空港 v0.2.0（両シム用シーナリー＆Blender ソース）](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.2.0) · [両シム統合検証記録](airports/ROMY/scenery/README.md) · [リファレンス空港全体と内装（v0.1.0）](airports/ROMY/README.md) · [音楽付き映像と楽曲（v0.1.1）](airports/ROMY/movie/README.md)

---

## 到達点（v0.2.0：両シミュレーター実機検証完了）

- **全 7 施設・28 LOD のクリーン再構築**：旅客ターミナル（v3 Showcase-Practical：4K 琉球瓦／風化壁 PBR・3D 軒丸瓦・鬼瓦・明るいコンコース内装）、管制塔、搭乗橋（×3 基）、管理庁舎、貨物棟、消防庁舎、整備棟。全 LOD で自動 QA（非多様体・退化 UV・開放境界辺・未適用 Transform・プロシージャルノード依存・エラー／警告すべて 0 件）と Blender 実編集テストに合格。
- **X-Plane 12（12.4.4-r2）実機合格**：`ROMY_Miyako`（46 ファイル・101.97 MiB）。既定建物・既定搭乗橋・車寄せ前フェンスを限定除外しつつ滑走路・誘導路・夜間エプロン投光器 12 基を維持。`Log.txt` 由来エラー／`W/OBJ` 警告 **0 件**、**昼 343.5 FPS / 夜 373.5 FPS**（RTX 5090）。
- **MSFS 2024（1.9.36.0）実機合格**：`romy-miyako`（94 ファイル・220.12 MiB）。MSFS 2024 SDK 1.5.7 2 回連続ビルドでエラー・警告 **0 件**。Scenery Editor 互換の建物除外ポリゴン（`Polygon version="0.5.0"` 反時計回り）で `fs-base-genericairports` 既定建物の重複を完全除去しつつ滑走路・誘導路・夜間灯火を維持。**昼 100.6 FPS / 夜 103.8 FPS**（RTX 5090）。

---

## ビジュアル比較：オリジナルモデル vs 改変後モデル

左が **オリジナルのリファレンスモデル（`ROMY v0.1.0`・150 マテリアル・約 2,085 万面）**、右が **フライトシム用にクリーン再構築したモデル（`v0.2.0`・標準画像 PBR・4 段階 LOD・人間可読 UV）** です。

### 旅客ターミナル（1,474,944 tris → LOD0 133,344 / LOD3 492 tris、5 材質）

![正面車寄せの比較：オリジナル v0.1.0（左） vs クリーン再構築 v3（右）](airports/ROMY/scenery/images/compare_03_portecochere.jpg)

![入口近接の比較：3D 軒丸瓦・白漆喰・鬼瓦・風化壁・木目軒天・ガラス越し内装](airports/ROMY/scenery/images/compare_10_entrance.jpg)

![エプロン側の比較：MIYAKO 立体文字・2F アーチギャラリー・屋上空調設備](airports/ROMY/scenery/images/compare_02_airside.jpg)

![夜間車寄せ・夜間エプロン・LOD0〜3 段階削減・UV チェッカー・法線方向](airports/ROMY/scenery/images/compare_night_and_lods.jpg)

### 管制塔・その他 5 施設（オリジナル vs クリーン再構築）

![管制塔の比較：オリジナル 78,828 tris（左） vs クリーン ROMY_Tower 7,444 tris（右、90.6% 削減）](airports/ROMY/scenery/images/compare_tower.jpg)

![その他 5 施設の比較：搭乗橋・管理庁舎・貨物棟・消防庁舎・整備棟](airports/ROMY/scenery/images/compare_other_5_facilities.jpg)

---

## X-Plane 12 実機表示（`ROMY_Miyako`）

RTX 5090（2560×1440）環境で昼 **343.51 FPS**（2.911 ms / VRAM 7,726 MiB）・夜 **373.48 FPS**（2.678 ms / VRAM 7,982 MiB）、`Log.txt` の `ROMY_Miyako` 由来エラー・`W/OBJ` 警告ともに **0 件** を確認済みです。

![X-Plane 12 全 7 施設俯瞰（昼）](airports/ROMY/scenery/images/xp12_overview_day.jpg)

| 車寄せ正面（昼） | 中央口・宮古空港立体文字・ガラス越し内装（昼） |
| --- | --- |
| ![X-Plane 12 車寄せ正面](airports/ROMY/scenery/images/xp12_portecochere_day.jpg) | ![X-Plane 12 中央口近接](airports/ROMY/scenery/images/xp12_entrance_close_day.jpg) |

| 軒丸瓦・鬼瓦・ガラスキャノピー鉄骨トラス（昼） | エプロン側・MIYAKO 文字・搭乗橋 3 基（昼） |
| --- | --- |
| ![X-Plane 12 軒瓦とトラス](airports/ROMY/scenery/images/xp12_truss_day.jpg) | ![X-Plane 12 エプロン側](airports/ROMY/scenery/images/xp12_airside_day.jpg) |

| 車寄せ・中央口（夜） | エプロン・投光器照射・搭乗橋（夜） |
| --- | --- |
| ![X-Plane 12 車寄せ夜間](airports/ROMY/scenery/images/xp12_portecochere_night.jpg) | ![X-Plane 12 エプロン夜間](airports/ROMY/scenery/images/xp12_airside_night.jpg) |

---

## Microsoft Flight Simulator 2024 実機表示（`romy-miyako`）

RTX 5090 環境で昼 **100.56 FPS**（9.953 ms / VRAM 11,199 MiB）・夜 **103.78 FPS**（9.638 ms / VRAM 10,934 MiB）、既定建物の重複 **0 件**、MSFS SDK 2 回連続ビルドのエラー・警告 **0 件** を確認済みです。

![MSFS 2024 全 7 施設俯瞰・既定重複ゼロ（昼）](airports/ROMY/scenery/images/msfs2024_overview_day.jpg)

![MSFS 2024 車寄せ正面・宮古空港立体文字・赤瓦と天窓（昼）](airports/ROMY/scenery/images/msfs2024_portecochere_day.jpg)

![MSFS 2024 エプロン側・MIYAKO 立体文字・搭乗橋 3 基（昼）](airports/ROMY/scenery/images/msfs2024_airside_day.jpg)

| 中央口近接・軒瓦・ガラス透過内装（昼） | 中央口・暖色室内照明（夜・白飛び 0 画素） |
| --- | --- |
| ![MSFS 2024 中央口昼](airports/ROMY/scenery/images/msfs2024_entrance_close_day.jpg) | ![MSFS 2024 中央口夜](airports/ROMY/scenery/images/msfs2024_portecochere_night.jpg) |

| 管制塔背面・管理庁舎・整備棟（昼・重複ゼロ） | 管制塔キャブ 50 m・暖色内部照明と機器輪郭（夜） |
| --- | --- |
| ![MSFS 2024 管制塔背面](airports/ROMY/scenery/images/msfs2024_tower_rear_day.jpg) | ![MSFS 2024 管制塔キャブ夜間](airports/ROMY/scenery/images/msfs2024_tower_cab_night.jpg) |

![MSFS 2024 エプロン側・MIYAKO 発光・周辺灯火（夜）](airports/ROMY/scenery/images/msfs2024_airside_night.jpg)

---

## 全 7 施設の最適化と実機ベンチマーク

| 施設 | アセット名 | LOD0 三角形数 | LOD1 / LOD2 / LOD3 | 材質数 | 固定 GUID（MSFS） |
| --- | --- | ---: | --- | ---: | --- |
| 旅客ターミナル（v3） | `ROMY_Terminal` | 133,344 *(Win: 132,152)* | 25,700 / 5,092 / 492 | 5（4+Lod3） | `9981AB89-81F9-4401-B71F-54441EEA7250` |
| 管制塔 | `ROMY_Tower` | 7,444 | 2,904 / 920 / 140 | 2（LOD3: 1） | `95C94AE4-48A2-4C56-B788-5DB063069B6C` |
| 搭乗橋（×3 基） | `ROMY_Jetway` | 2,796 ×3 | 1,100 / 436 / 120 | 2（LOD3: 1） | `31012C4B-1756-426A-BE7E-026401287FB4` |
| 管理庁舎 | `ROMY_Annex` | 4,332 | 1,568 / 508 / 132 | 2（LOD3: 1） | `F7F3DE52-797A-4EC5-BBFC-8DFC0A311391` |
| 貨物棟 | `ROMY_Cargo` | 3,464 | 1,384 / 484 / 136 | 2（LOD3: 1） | `3C39AB1C-C763-412F-8B7B-BBB0FCE1B75E` |
| 消防庁舎 | `ROMY_Rescue` | 2,636 | 860 / 420 / 120 | 2（LOD3: 1） | `E1EE5543-EF5B-4993-9091-B64E1D1C94D5` |
| 整備棟 | `ROMY_Maintenance` | 2,860 | 1,044 / 344 / 140 | 2（LOD3: 1） | `A5C78E0B-25AB-416F-A340-A9FCD0749BB0` |

| シミュレーター | パッケージ名 | 展開後サイズ | 昼 FPS（ms / VRAM） | 夜 FPS（ms / VRAM） | 検証状態 |
| --- | --- | ---: | --- | --- | --- |
| **X-Plane 12** | `ROMY_Miyako` | 101.97 MiB（46 件） | **343.51 FPS**（2.911 ms / 7,726 MiB） | **373.48 FPS**（2.678 ms / 7,982 MiB） | `verified`（エラー・警告 0） |
| **MSFS 2024** | `romy-miyako` | 220.12 MiB（94 件） | **100.56 FPS**（9.953 ms / 11,199 MiB） | **103.78 FPS**（9.638 ms / 10,934 MiB） | `verified`（SDK 警告 0・重複 0） |

*注記：LOD 距離境界をまたぐ連続移動チェック（X-Plane 12 160 枚・MSFS 2024 256 枚）で建物の急な消失・重複がないことを確認済み（条件付き合格）です。実在設備には公開資料に基づく推定を含みます。航法には使用できません。*

### 今後の展開（次の検証テーマ）

- **宮古空港の可動搭乗橋** — MSFS 2024 で着陸後の接続と AI 機の誘導を検証する。
- **夜景・周辺充実（任意拡張）**：動的ライト（エプロン投光器・点滅航空障害灯）、カスタム路面マーキング、GSE・植生のライブラリインスタンシング配置（[rollout.json](airports/ROMY/scenery/rollout.json) の Layer 2〜3）。

---

## 宮古空港の導入方法

[X-Plane 12 / MSFS 2024 v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0) · [Blender v0.2.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.2.0)

- **X-Plane 12**：`ROMY_Miyako_XPlane12_v0.5.0.zip` を展開し、`ROMY_Miyako` フォルダを `X-Plane 12/Custom Scenery/` へ配置します。`scenery_packs.ini` で `SCENERY_PACK Custom Scenery/ROMY_Miyako/` が `*GLOBAL_AIRPORTS*` より上にあることを確認してください。
- **Microsoft Flight Simulator 2024** — MSFS を終了し、既存の `romy-miyako` を Community の外へ退避します。`romy-miyako_MSFS2024_v0.5.0.zip` を展開し、`romy-miyako` だけを Community 直下に置きます。復元時は終了後に新しいフォルダーを外し、退避分を戻します。
- **Blender 編集用ソース**：`ROMY_Scenery_Blender_Sources_v0.2.0.zip` を展開すると、全 7 施設のクリーンな `.blend` ファイルと PBR テクスチャ（相対パス参照・欠損 0 件確認済み）をそのまま Blender で開いて編集できます。

---

## 設計方針

本プロジェクトは、AI 生成 3D モデルをゲーム／シミュレーターへ持ち込む際によく起きる失敗（UV 未展開、過剰なマテリアル数、ノード依存表現、引き継げないトポロジ）を踏まえ、次の 3 原則で運用します。

1. **リファレンスモデルとシーナリーアセットを分離する**：v0.1.0 の `ROMY.blend`（150 マテリアル・約 2,085 万面・UV 欠落多数）は寸法・外観の基準として固定します。生成コード（`airports/ROMY/src/`）に残る寸法・回転対称構造・素材ベイクは活かしつつ、メッシュ・UV・マテリアルは [アセット制作規約](docs/ASSET_SPEC.md) に沿ってクリーンに再構築します。
2. **人間の制作者基準と実機仕様を満たす**：対称／回転対称で読みやすいトポロジ、論理的なシームと人間可読な UV（トリムシート／アトラス併用）、標準 PBR 画像テクスチャ、両シミュレーター仕様（X-Plane 12 の NML F0・通常アルファ透過・5-OBJ 構成、MSFS 2024 の COMP・DirectX Normal・最終 LOD3・建物除外ポリゴン）に整合した構造を標準にします。
3. **Agent Skills と自動品質ゲートで再現性を保つ**：[`.agents/skills/`](.agents/skills/) の標準手順書（6 スキル）と、Blender / Python による自動検査（[tools/inspect_asset.py](tools/inspect_asset.py)・[tools/asset_rules.py](tools/asset_rules.py)・[tools/doctor.py](tools/doctor.py)）および自動テストで再現可能な工程を維持します。

詳細は [制作・変換ワークフロー](docs/WORKFLOW.md) と [両シム統合検証記録](airports/ROMY/scenery/README.md) を参照してください。

## リポジトリ構成

```text
.
├── .agents/skills/       # 作業手順を標準化した Agent Skills（空港初期制作 / リビルド / QA / 各シム出力 / リリース点検）
├── airports/RJNW/        # 施設の生成処理・搭乗橋のリグ・実機検証記録・ギャラリー
├── airports/ROMY/        # 空港固有のリファレンスモデル・クリーン再構築コード・検証記録・ギャラリー・実機比較画像
├── docs/                 # 制作規約（ASSET_SPEC）、工程（WORKFLOW）、マニフェスト仕様（MANIFEST_SCHEMA）、開発ガイド（CONTRIBUTING）
├── targets/              # シミュレーター別の出力・バンドル処理と設定（xplane12 / msfs2024）
├── tools/                # 入力検証（pipeline.py）、環境診断（doctor.py）、空港初期化（init_airport.py）、品質ゲート（asset_rules.py / inspect_asset.py）、PBR パッカー、実機撮影（sim_capture/）
├── tests/                # ユニットテスト・Blender QA 統合テスト・バンドル／撮影回帰テスト・リポジトリ整合性テスト（pytest）
├── AGENTS.md             # ルート開発ルール（人間・AI エージェント共通）
└── pyproject.toml        # Python / ruff / pytest 設定
```

## 手元で確認・再現する

リポジトリのルートから実行します。`tools/pipeline.py` は Python 3.11 以上の標準ライブラリだけで動作します（`uv` がない場合は `python3` に置き換え可能）。

```sh
# 入力と検証記録の整合性チェック・計画確認
uv run --no-project python tools/pipeline.py check
uv run --no-project python tools/pipeline.py plan

# 配布モデル（ROMY.blend）の取得と照合（--all で映像・楽曲・過去と最新のシーナリー ZIP も含む）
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

- `check` は v0.1.0 画像 80 枚の SHA-256、ギャラリーのリンク、記録済みの検査結果を照合します。
- `plan` は対象セクションのメッシュ集計と[変換ツールの実績](targets/)、[指定空港の実機検証結果](airports/ROMY/airport.json) を表示します。空港別の記録がない変換先は未検証として表示します。
- クリーンアセットの自動品質検査は [tools/inspect_asset.py](tools/inspect_asset.py) を使います（手順は [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) を参照）。
- ローカルで v0.1.0 の [80 枚ギャラリー](airports/ROMY/images/index.html) と [4K 比較](airports/ROMY/images/social/Compare.html) もブラウザーで開けます。

## ドキュメント一覧

- [airports/RJNW/README.md](airports/RJNW/README.md) — 導入方法、搭乗橋の接続試験、既知の制約、再生成手順
- [airports/ROMY/scenery/README.md](airports/ROMY/scenery/README.md) — 全 7 施設の両シム統合ビルド・座標キャリブレーション・実機検証・P0 監査記録
- [airports/ROMY/scenery/terminal/README.md](airports/ROMY/scenery/terminal/README.md) — 旅客ターミナル v3（Showcase-Practical）の設計・ベイク・QA・実機検証詳細
- [docs/ASSET_SPEC.md](docs/ASSET_SPEC.md) — シーナリー向け 3D アセット制作規約（トポロジ・対称性・UV・PBR・LOD・命名規則・実編集テスト）
- [docs/WORKFLOW.md](docs/WORKFLOW.md) — 新規空港グリーンフィールド直結ルートおよび既存リファレンス再構築ルートの工程
- [docs/MANIFEST_SCHEMA.md](docs/MANIFEST_SCHEMA.md) — `airport.json` / `manifest.json` の仕様と新規空港クイックスタート（`init_airport.py` / `doctor.py`）
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) — 開発環境構築、チェック手順、公開禁止ファイルルール
- [AGENTS.md](AGENTS.md) — AI エージェントおよび開発者向けの必須手順
- [LICENSING.md](LICENSING.md) — ライセンスと再配布条件

## ライセンス

自作コードは [GPL-3.0-or-later](LICENSE)、自作モデル・画像・映像・文書は [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt)、X-Plane 12 配布パック内の Global Airports / X-Plane Scenery Gateway 派生データ（`apt.dat`・継承 DSF）は [GNU GPL 2.0](LICENSES/GPL-2.0.txt) です。いずれも商用利用できます。[再配布の条件とクレジット例](LICENSING.md) をご確認ください。
