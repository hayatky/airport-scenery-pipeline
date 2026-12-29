---
name: msfs2024-export
description: Convert a QA-passed clean scenery asset into an MSFS 2024 Community scenery package (COMP/DirectX Normal textures, glTF + LOD0-3 XML with stable GUID, SDK Project/AssetGroups build, and in-sim verification).
---

# MSFS 2024 Export & Verification

`scenery-asset-qa` に合格したクリーンアセットから、Microsoft Flight Simulator 2024 向けの glTF + LOD XML・COMP テクスチャ・SDK プロジェクト構成を作成し、Windows PC の MSFS 2024 SDK でビルド・実機検証する手順です。

可動搭乗橋を扱う場合だけ、配置を決める前に[駐機場の参照・接続試験・蛇腹の表示確認](references/jetways.md)を読む。

## 前提と環境

- 入力：`docs/ASSET_SPEC.md` 準拠のクリーンソース（`.blend` および共通 PBR テクスチャ）
- ビルド・実機検証ホスト：Windows PC（MSFS 2024 導入済み）
- ツール：MSFS 2024 SDK（`fspackagetool.exe` / Scenery Editor）、MSFS 2024 対応 Blender Exporter（Asobo。Windows で `uv` がシムに遮られる場合は PowerShell で `& "$env:USERPROFILE\.local\bin\uv.exe"` を使用）
- **互換性の先行検証**：制作環境（Blender 5.3.1 等）と公式 Blender Exporter の対応バージョンが異なる場合は、本制作前に最小試験モデルで互換環境経由の書き出し（原点・軸・UV・法線・透過・LOD）を検証し、動作したツールバージョンを記録する。

### Blender 4.5 LTS と Asobo Exporter v5.4.7

SDK 1.5.7 付属の Exporter はそのままでは `gltf2_blender_image` の読み込みに失敗した。SDK 本体を保持し、ユーザー用コピーで `io_scene_gltf2` の画像・材質・アニメーション・Draco 関連のインポート先を変更し、旧パネル `MSFS2024_PT_importer_panel` を登録対象から外す。[疎通試験の変更箇所](../../../airports/ROMY/scenery/smoke_test/README.md) を参照する。確認済みの範囲は書き出しのみ。環境を更新したら最小モデルで再確認する。

## 手順

### 1. MSFS 2024 向けテクスチャのパッキング

共通 PBR ソーステクスチャから `tools/pack_textures.py` で MSFS 2024 形式を生成する（2 のべき乗サイズ・PNG 入力、SDK 1.5.7 の検証構成では KTX2 に変換。複数材質アセットではセットごとに独立解像度［例：屋根・壁 4K、トリム 2K、遠景 1K、ガラス 512］を保持できる）。省略マップがある場合は `--fill-missing` を使うと、フラット Normal・定数 Roughness/Metallic・白 AO・非発光黒 Emissive が自動補完される：

| MSFS テクスチャ | チャンネル構成 | 備考 |
| --- | --- | --- |
| `<asset>_ALBD.png` | RGB = BaseColor (sRGB), A = Opacity | 不透明部は A=255 |
| `<asset>_COMP.png` | **R = AO, G = Roughness, B = Metallic** | Non-Color / Linear |
| `<asset>_NORM.png` | Tangent Space Normal（**DirectX `-Y`**） | OpenGL `+Y` ソースを反転する際は、エクスポーター側の `ASOBO_normal_map_convention` 処理と **二重反転しないこと** を凹凸テスト用テクスチャで照合する |
| `<asset>_EMIS.png` | RGB = Emissive (sRGB) | 非発光時は黒画像で生成。Day/Night 制御を設定 |

施設ごとにマニフェストの `msfs_night_emissive_scale` を明示する（RJNW は 10〜14）。着色ガラス越しの管制室が暗い場合は、RJNW の `_common/msfs_night.py` のようにパック後に室内専用の EMIS 領域を設け、天井・卓・座席などの出力 UV だけを移す。外壁やガラスまで光っていないか実機で確認する。

### 2. glTF + LOD XML（LOD0〜LOD3）の書き出しと GUID 管理

1. MSFS マテリアルタイプを割り当てる（`targets/msfs2024/export_gltf.py` 参照。出力はまず `official/<asset>/` へ書き出され、後続の `scaffold.py --official` または `bundle.py` で `PackageSources/modelLib/` へステージされる。出力対象外の参照・深部内装マテリアルには触れず、`10_LOD0`〜`40_LOD3` で使用中の材質のみ処理する）：
   - **階層整合**：書き出し前に `inspect_asset.py --all-lods` の `nested_collection_objects` と `unapplied_modifier_objects` が空であることを確認する。
   - **材質・ガラス構成の柔軟宣言**：ガラスのない不透明施設は `manifest.json` に `"has_glass": false`、LOD ごとに材質を省略する場合は `lod_materials` を宣言する（`docs/MANIFEST_SCHEMA.md` 参照）。
   - 不透明部：`MSFS Standard`（ALBD / COMP / NORM / EMIS）
   - ガラス部：`MSFS Glass`（近景で室内・キャブ内部が自然に見える透過・反射パラメータを設定。遠景 LOD3 では不透明 1 マテリアルへ統合可）
   - **夜間発光と反射光**：`msfs_night_emissive_scale` はマニフェスト指定で不透明マテリアルへ適用され（初期目安 10〜12、`msfs_day_night_cycle=True`。ガラスには適用しない）、5.4.7 では強度が `emissiveFactor` に乗算される。sRGB の暗い発光色はリニア空間で強く減衰するため、明るい暖色 sRGB の発光面に加え、周囲の柱・階段・壁面の反射光表現も併せて設計し、昼間の発光漏れと夜間の白飛び（評価対象領域・露出・画像形式を固定して確認。例：ROMY 中央口 80,000 画素で白飛び 0 画素）を確認する。
   - **透過ガラスの二重乗算防止**：`manifest.json` の任意項目 `msfs_glass_factors` で係数を指定でき、未指定時は複数材質構成で `(1,1,1,1)` / `roughness=1` / `metallic=0`（`ALBD`/`COMP` 焼き込み済み前提）、単一アトラスの `*_Glass` で `(1,1,1,0.19)` / `roughness=0.07` / `metallic=0` が適用される。生成した `.gltf` の係数を確認し、正面と斜めの両方から鏡面反射や曇りで内部が隠れないか確認する。
2. **N-gon の接線対策**：Blender 4.5 は 5 角形以上の多角形（N-gon）で接線計算ができない。ソース `.blend` の四角形トポロジは保ったまま、書き出しセッション中だけ N-gon を三角形化し、出力後の全 `.gltf` で全プリミティブに `TANGENT` 属性があることを自動検証する。
3. MSFS 2024 公式推奨（原則 4 段階以上、最終 LOD 目安 〜150 三角・1 材質、最終 `minSize=0` 扱い）を踏まえ、`official/<asset>/` から `PackageSources/modelLib/<asset>/` へ LOD ごとの glTF とモデル XML をステージする：
   - `<asset>_LOD0.gltf` / `.bin`、`LOD1`、`LOD2`、`LOD3`
   - `<asset>.xml`（`<LODS>` の `minSize` を設定）
   - テクスチャと TextureLib `.png.xml` は `PackageSources/modelLib/texture/` に配置する。
4. **GUID の固定と維持**：
   - モデル XML の GUID は **初回作成時に 1 度だけ生成** し、設計記録（`airports/<ICAO>/scenery/<asset>/manifest.json`）へ保存する。
   - モデルの再書き出し・更新時は **必ず同一の GUID を維持** する（再生成すると既存の配置 XML との紐付けが切れる）。
5. 書き出し後の glTF について、三角形数だけでなく **UV シーム・法線分割後の実頂点数とプリミティブ数** を確認する（MSFS 2024 の LOD 選択は `minSize` に加え頂点数制約も影響する）。

可動搭乗橋の `Wheel_Orientation` は各フレームで XYZ をゼロに戻して操舵角を設定し、`b.keyframe_insert(data_path="rotation_euler", index=-1, frame=frame)` で全軸を記録する。RJNW では単軸だけの登録で X に 1 rad が混入した。`scenery/jetway/export_msfs_movable.py` の `check_rig_export()` で全 LOD の glTF accessor からバイナリの回転キー 5 点を読み、横転・前後傾がなく中央が中立か確認する。

### 3. Windows PC での SDK プロジェクト構成・ビルド・配置

- 使用中の SDK の `bglcomp.xsd` と照合する。RJNW の誘導路名は `<TaxiName>`、駐機場は `gateName="GATE"`、経路の `weightLimit` は正値とする。既定滑走路を残す接続経路は `type="PATH"` とし、名前が空の `<TaxiName index="2" name=""/>` を参照する（未使用の番号を選ぶ）。搭乗橋の AssetGroup は `<Type Version="1">SimObject</Type>` とする。
- 配布 ZIP の `LICENSING.md` は Community に入れるフォルダー（例 `rjnw-noto/`）と同じ階層に置き、ビルド済みの `layout.json` は変更しない。

`fspackagetool.exe` は `PackageSources` 単体ではなく **プロジェクト XML** を入力に取ります。複数施設の統合には `targets/msfs2024/bundle.py` に `--package <pkg> --title "<Title>" --creator <ICAO> [--version 0.1.0]` を渡して使用します。

1. **プロジェクト定義と TextureLib**：
   - プロジェクトルート XML（`Project.xml`）、パッケージ定義（`PackageDefinitions/<package>.xml`）、および以下の `AssetGroups` を構成する：
     - SDK 1.5.7 ではモデルに `<Type Version="1">ModelLib</Type>`、配置に `<Type Version="0">BGL</Type>` を指定する。入力はそれぞれ `PackageSources/modelLib/` と `PackageSources/scene/` とする。
     - 全材質セットの全 PNG の隣に Asobo TextureLib が出力した `.png.xml` を必ず置く。Type の指定だけでは KTX2 が欠落する。
   - SDK 本体やビルド生成物（`Packages/`, `_PackageInt/`）は Git にコミットしない。
2. **方位と既定施設の除外**：
   - マニフェストの真方位は Blender の `+Y` が基準で、glTF では `-Z` になる。MSFS の配置 XML に限り `(heading + 180) % 360` の補正が必須。`targets/msfs2024/scaffold.py` で計算済みの値に再加算しない。除外範囲や撮影方位には適用しない。車寄せとエプロンの向きで照合する。
   - 空港統合時は `PackageOrderHint=CUSTOM_AIRPORT` とし、管制塔と搭乗橋をすべて置き換える場合だけ対象 Airport に `<DeleteAirport deleteAllControlTowers="TRUE" deleteAllJetways="TRUE"/>` を指定する。部分更新では残す設備を削除しない。管制塔を含めず搭乗橋だけを置換する場合は、マニフェストに `replace_airport_jetways: true` と `msfs_airport` を併記する（空港情報欠如時は `bundle.py` が明示エラーで停止する）。
   - 配置と除外は同じ BGL グループの **1 個の XML（`placement.xml`）** にまとめる（複数 XML へ分けると Project Inspector の `Load in Editor` で Asset path selection が空になることがある）。空港の `name` も指定し、Scenery Editor でエラーがないことを確認する。
   - 建物の範囲には `FSData` 直下の `Polygon`（`version="0.5.0"`、経度を横軸・緯度を縦軸にして **反時計回り**）を使う。`Save Scenery` が出力した頂点順と照合する。`ExcludeDetectedBuildings`、`ExcludeOSMBuildings`、`ExcludeMSBuildings` は `UINT8` の `1` とし、GUID は `targets/msfs2024/scaffold.py` を参照する。地形を維持するため `ExcludeTIN` は指定しない。
   - `ExclusionRectangle` はライブラリ、汎用建物、SimPropContainer に限定し、`excludeAirports` と `excludeAllObjects` は使わない。空港全体の削除や舗装、灯火、航法データの一括削除を避ける。
3. **決定論的ビルドと Community 配置**：
   - プロジェクトのディレクトリで `fspackagetool.exe Project.xml` を **2 回** 実行し、終了コード 0 かつ `BuilderLogError.txt` 追記分と `_RPTErrors.xml` でエラー・警告ともに **0 件**、2 回の出力が一致することを確認する。
   - `layout.json` と実ファイルを照合して全 KTX2 生成を確認し、`Packages/Community/<package>` へコピー後、全ファイルの SHA-256 一致を確認する。再ビルド後も全施設の固定 GUID と配置を維持する。
4. **重複建物が残るとき**：
   - まず Marketplace → My Library でストリーム配信やサードパーティの同一空港アドオンを確認する。有効状態を記録し、候補を一つずつ一時無効化して空港を再読み込みし、同じ構図で比較する。検証後は元に戻す。既定パッケージ（`fs-base-genericairports` 等）は無効化・改変しない。
   - 残る場合は Developer Mode の Scenery Editor で提供元、パッケージ順、除外対象と範囲を調べる。作業コピーで自作モデルを一時移動し、`Polygon` の Excludes を一つずつ切り替える。試験移動は保存せず、最終確認は必ず開発プロジェクトを閉じた純粋な Community 読み込みで行う。

### 4. 実機検証と記録

夜に窓が沈む、遠景で発光面が急に現れる場合は[ガラス・遮蔽・UV の切り分け](../airport-scenery/references/terminal.md#夜の室内が黒いまたは均一に光る)を参照。書き出し処理と対応画像は同じ候補から取り出す。

[ゲートごとの接続と昼夜の比較](../../../docs/WORKFLOW.md#ゲートごとの接続と昼夜の比較)に従い、撮影用に機体を移動する前に各ゲートの初回接続を確認する。

#### 純粋な Community 起動と SimConnect 計測

1. 最終受け入れ検証は Scenery Editor を開いた状態で行わず、**MSFS 2024 を完全再起動した純粋な Community 読み込み**で実施する。
2. 機種、時刻、気象、描画設定、解像度を固定する。SimConnect 接続後に基準機体の位置と姿勢を設定し、視点ごとにカメラの基準座標系、位置、真方位、俯仰角、ロール、画角を記録する。毎回同じ基準ビューから保存した位置・姿勢を適用し、構図と地表の読み込みが安定したら昼夜の同画角画像を保存する。
3. 視点移動後の待機時間と計測時間をそろえ、SimConnect のフレームイベントから FPS とイベント受信間隔（ms）を取得する。フレーム計測ツール（PresentMon 等）の取得有無、中央値・95 パーセンタイル、GPU VRAM（`nvidia-smi` 等）、測定方法を区別して記録する。

Windows PC の MSFS 2024 実機で以下を確認し、結果を `airports/<ICAO>/scenery/` に残す。検証完了後は MSFS 2024 プロセスを確実に終了する：

- [ ] 昼間・薄暮・夜間の外観（Normal の Y 向き二重反転／陰影逆転がないか最優先で確認）
- [ ] ガラスの反射・透過と昼夜の室内・キャブ視認性（固定した評価領域・露出・画像形式で夜間入口の輝度階調や看板の白飛び有無を確認）
- [ ] 地表接地（スロープや DEM との浮き・埋まりがないか）
- [ ] 既存建物・既定搭乗橋との重複が 0 件であること、滑走路・誘導路・エプロン・夜間灯火が維持されていること
- [ ] 距離に応じた LOD0 → LOD1 → LOD2 → LOD3 切替の自然さと遠景消失の有無（未実施なら連続飛行未検証と明記）
- [ ] フレーム時間（平均／中央値・95 パーセンタイル）、VRAM 使用量、配置後パッケージ容量とファイル数
- [ ] 使用した Blender / Exporter / SDK / MSFS 2024 のバージョン、確定 GUID、ビルドログ要約

※ 実機未確認の項目は「未検証」と明記すること。SDK 本体や MSFS 付属ファイルはリポジトリへコミットしない。

#### 実機フィードバック後の最短増分修正（Fast-Loop）

| 実機で見つかった問題 | 再ベイク不要で差し替える最小対象 |
| --- | --- |
| 既定建物の重複残存 | Scenery Editor で有効な除外種別と反時計回り頂点を確認 → `manifest.json` の `msfs_building_exclusion` 更新 → `bundle.py` + `fspackagetool.exe` のみ再実行 |
| 夜間の暗さ・白飛び・ガラス反射 | `manifest.json` の `msfs_night_emissive_scale` / `msfs_glass_factors` または `Emissive` / `Glass` 画像のみ更新 → `pack_textures.py` → `export_gltf.py` → `bundle.py` + SDK 再ビルド |
| 配置ずれ・方位ずれ | `manifest.json` の `placement` のみ更新 → `bundle.py` + `fspackagetool.exe`（glTF 再出力不要） |

### 共通ツールで確認する

[Windows の検証手順](../../../docs/WORKFLOW.md)に従い、`tools/doctor.py --json` で Asobo Exporter、SDK、SimConnect と Community を確認する。`python -m tools.sim_capture.msfs2024 PROJECT_DIR` で統合プロジェクトを 2 回ビルドし、`python -m tools.sim_capture OUT --deploy SOURCE DEST` で配置を照合する。撮影は `python -m tools.sim_capture.capture viewpoints.json SHOTS` で予行し、試験飛行でのみ `--send` を追加する。
