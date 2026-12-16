---
name: xplane12-export
description: Convert a QA-passed clean scenery asset into an X-Plane 12 Custom Scenery package (OBJ8, NML with F0/metalness, LIT, alpha glass sorting, WED placement, and in-sim verification checklist).
---

# X-Plane 12 Export & Verification

`scenery-asset-qa` に合格したクリーンアセットから、X-Plane 12 向けの OBJ8 オブジェクト・テクスチャ・WorldEditor（WED）／DSF 配置パッケージを作成し、実機検証まで行う手順です。

## 前提と環境

- 入力：`docs/ASSET_SPEC.md` 準拠のクリーンソース（`.blend` および共通 PBR テクスチャ）
- ツール：XPlane2Blender（単一アトラス経路）または `targets/xplane12/export_obj.py`（複数材質の静的メッシュ直接 OBJ8 経路）、WorldEditor（WED）／`DSFTool`、X-Plane 12 本体（Windows PC または macOS。Windows で `uv` がシムに遮られる場合は PowerShell で `& "$env:USERPROFILE\.local\bin\uv.exe"` を使用）
- **互換性の先行検証**：制作環境（Blender 5.3.1 等）と XPlane2Blender の対応バージョンが異なる場合は、本制作前に最小試験モデルで互換環境経由の書き出し（原点・軸・UV・法線・透過・LOD）を検証し、動作したツールバージョンを記録する。

## 手順

### 1. X-Plane 12 向けテクスチャのパッキング

共通 PBR ソーステクスチャから `tools/pack_textures.py` で X-Plane 12 形式を生成する（2 のべき乗サイズを維持。複数材質アセットではセットごとに独立解像度［例：屋根・壁 4K、トリム 2K、遠景 1K、ガラス 512］を保持できる）。省略マップがある場合は `--fill-missing` を使うと、フラット Normal・定数 Roughness/Metallic・白 AO・非発光黒 Emissive が自動補完される：

| X-Plane テクスチャ | チャンネル構成 | 備考 |
| --- | --- | --- |
| `<asset>.png` / `.dds` | RGB = BaseColor (sRGB), A = Opacity | 透過部以外は不透明。AO は必要に応じ弱く合成 |
| `<asset>_NML.png` | R = Normal X, G = Normal Y (OpenGL `+Y`), **B = F0 / Metalness**, A = Glossiness (`1 - Roughness`) | `NORMAL_METALNESS` と併用。**非金属でも B=0 にせず、コンクリート 0.02〜0.04・ガラス 0.06 等の正面反射率 F0 を材質別に設定する** |
| `<asset>_LIT.png` / `.dds` | RGB = Emissive (sRGB) | 非発光時は黒画像で生成し、発光輝度は実機で調整する |

### 2. ガラス透過と OBJ8 エクスポート

> **重要（`BLEND_GLASS` 禁止）**：`BLEND_GLASS` は航空機用であり、シーナリー（`EXPORT_TYPE_SCENERY` / `INSTANCED_SCENERY`）では使用できません（XPlane2Blender でもエラーになります）。シーナリー用ガラスに `BLEND_GLASS` を指定しないでください。

1. **単一アトラスの施設**（ガラスなし施設 `has_glass: false` を含む）は XPlane2Blender でコレクション単位に Root Collection を設定して書き出し、**複数材質の大型建築**は `xplane12/placement.json` を事前生成したうえで `targets/xplane12/export_obj.py` によりセット別 OBJ8 に書き出す。書き出し前に `inspect_asset.py --all-lods` の `nested_collection_objects` と `unapplied_modifier_objects` が空であることを確認する。
2. マテリアル／OBJ 設定を確認する：
   - `NORMAL_METALNESS` 有効、`GLOBAL_specular 1.0`
   - **ガラス表現**：通常のアルファ透過と描画順（不透明な内装・外殻を先に描き、透過ガラスを後に描く）を基本とし、複数材質建築では透過部を専用 OBJ に分離して遠景 LOD では不透明窓表現へ切り替える。ガラスを持たない不透明施設は `manifest.json` に `"has_glass": false` を指定する。
   - LOD 距離を設定する（例：`LOD0` 0–500 m、`LOD1` 500–2000 m、`LOD2` 2000–8000 m、`LOD3` 8000–16000 m）。
   - `_LIT` テクスチャを割り当てる（非発光時は `--fill-missing` で黒画像を自動生成）。
3. 生成された `.obj` の自動検査を確認する（`export_obj.py` は内部から `targets/xplane12/check_obj.py` の `validate()` を呼び出す。`check_obj.py` 単体には CLI がないため単体呼び出し時は Python から `validate()` を呼ぶ）：
   - ヘッダーの `TEXTURE`, `TEXTURE_NORMAL`, `TEXTURE_LIT`, `NORMAL_METALNESS` を確認する。
   - 描画命令セクションの `ATTR_LOD` 範囲、各 LOD の `TRIS`（頂点・三角形数・描画順）を確認する。

#### 大型建築の多 OBJ 分割と遠景 `ATTR_LOD` 規約

- OBJ8 は 1 OBJ につき 1 テクスチャセットを使う。屋根、外壁、トリム、ガラス、遠景などセットごとに OBJ を分け、**すべて建物基準のローカル原点 `(0, 0, 0)` を共有する**（部位ごとの中心へ原点を移さない）。DSF／WED では全 OBJ に同一の緯度・経度・高さ・真方位を与える。
- **遠景専用 OBJ（例：`Lod3`）の開始距離 `0` と近距離描画命令**：先頭の `ATTR_LOD` が `0` 以外だと `W/OBJ` 警告になり、空（描画命令なし）の `ATTR_LOD 0 <near>` だと実機で遠景外壁が近景露出して室内を遮蔽することがある。`targets/xplane12/export_obj.py` は基礎底面 2 三角形が存在すればそれを移設し、存在しない一般形状（L 字・複合棟等）では地中の極小ダミー底面 2 三角形（`Z = -0.5 m`）を自動挿入して近距離区間にも実描画命令（`TRIS`）を持たせる。

### 3. パッケージ統合・除外・配置（DSFTool / WED）

1. Custom Scenery パッケージ（例：`<ICAO>_<Name>/`）を作成し、`objects/` に `.obj` とテクスチャ、`Earth nav data/` に DSF（必要に応じ `apt.dat`）を配置する。
   - **DSFTool 経路（統合ビルド）**：`targets/xplane12/bundle.py` に `--icao <ICAO> --package-name <Name> [--expected-jetways <N>]` を渡して実行する（Global Airports の入力 DSF タイルは配置座標から動的算出される。WED プロジェクトは生成しない）。
   - **WED 検証経路**：WED で GUI 検証を行う場合は、生成済みパックの作業コピーへ `Import DSF` して `Validate`（Target: X-Plane 12、エラー 0 件）と `Export Scenery Pack` を確認する。
2. 既存シーナリー（Global Airports / Gateway）との重複を避けるため、対象範囲へ **Exclusion Zone（Objects / Facades）** を配置する。
   - フェンスや壁などのファサード（`.fac`、例：`fence_Wall-2m_03.fac`）を限定除去する場合は、**そのファサードの始点ノードが除外矩形内に入る**ことを展開済み DSF で確認し、周囲の不要な消去を避ける。
3. 座標キャリブレーション済みの緯度・経度・真方位で各施設を配置する。広い建築で X-Plane 地形の傾斜が床へ食い込む場合は、共通モデルではなく X-Plane 側の接地・床高さ補正で吸収する。
4. X-Plane 終了中に `Custom Scenery/scenery_packs.ini` の対象パックを `SCENERY_PACK *GLOBAL_AIRPORTS*` より上に置く。実機配置先へコピーしたら全ファイルの SHA-256 一致を確認し、再起動後に `Log.txt` で読み込み順・参照切れ 0・対象パック由来のエラーおよび `W/OBJ` 警告が **0 件** であることを確認する。

#### 既定搭乗橋をすべて置き換える場合（再配布境界に注意）

1. DSF の搭乗橋 `.fac` と `.obj` を除外しても可動搭乗橋が残る。Global Airports から対象空港だけを作業用に抽出する。固定式に置き換える場合だけ対象の `1500` 行を除く。可動式は既定の `1500` を保持し、各行の直後に `1501 objects/<搭乗橋>.obj` を追加する。インストール元は変更しない。
   - RJNW の `scenery/jetway/export_xp12_movable.py` では OBJ8 の 11 種の DataRef、変換の入れ子と支点を検査する。`jw_bogie_bogie_tilt` は +Z 軸で入力 −10 → +10 に対し角度 +10° → −10° とする。
2. 同じ空港 ID で上書きすると既定 DSF の空港別配置も無効になる。`targets/xplane12/bundle.py` を参照し、対象空港の FILTER に属する配置・ポリゴンから搭乗橋と置換対象を除き、灯火・標識などを引き継ぐ。`AreaFlood_*` 投光器は除外矩形内でも保持する。別空港を混入させない。
   - 車庫内などの樹木は `exclude_for` を必要範囲に限定する。継承する点配置の `.for`（パラメーターの 512 ビットが立つもの）は矩形内の `POLYGON_POINT` を個別に除き、空の輪郭・ポリゴンを削除する。範囲外の樹木も確認する。
3. 昼に自作搭乗橋だけが残り標識も維持されること、夜に駐機域が投光器で照らされることを確認する。Global Airports 更新時は再生成する。
4. **Gateway 由来データの配布**：本プロジェクトでは派生した空港定義・DSF を GNU GPL 2.0 とし、自作モデルとの適用範囲を ZIP 内の `LICENSING.md` に明記する。`1302 gw_credits` は連続空白を含めて元の行と照合する。Global Airports の `README` と `COPYING`、出典、変更点、再生成手順、`Gateway-source/` に編集可能な空港定義と `overlay.txt` を同梱する。DSFTool で再コンパイル・逆変換し、配布 DSF と配置・除外を照合する。満たせない場合はローカル検証に限定するか、抽出データを含まない構成を検証する。

### 4. 実機検証と記録

Windows の Steam では `steam.exe -applaunch 2014780` で起動する。起動直後と同一セッション内の再操作を分けて記録する。RJNW の Gate 3 では既定の `1500` と支点が一致していても起動直後は 45 秒待って 2 回接続できず、機体を西へ 4 m 移して戻した後に接続した。この操作は切り分け用で、原因は未特定。Gate 4 の起動直後は未検証。

#### UDP で撮影条件を再現する

1. 機種、気象、時刻、解像度、描画設定を固定する。UDP の `VEHX` で基準機体の緯度・経度・高度・姿勢を設定し、`CMND` でビューを選び、`DREF` で対応する書き込み可能な視点パラメーターを設定する。相対移動の累積を避け、各撮影前に基準状態へ戻す。
2. 着陸灯、タキシー灯、航法灯、ビーコン、ストロボの 5 系統を OFF にし、機体側の表示または DataRef の読値と画面で消灯を確認する。機体灯が地面を照らしたまま投光器の明るさを判定しない。
3. 視点ごとに送信値と実際の構図を保存し、読み込みが落ち着いてから昼夜を撮影する。変更前後で同じ時間幅のフレーム時間を採取し、中央値・95 パーセンタイル、GPU VRAM（`nvidia-smi` 等）、測定方法を記録する。視点移動中のフレームは除く。

実機（X-Plane 12）で以下を確認し、結果を検証記録（`airports/<ICAO>/scenery/`）に残す。検証完了後は X-Plane 12 プロセスを確実に終了する：

- [ ] `Log.txt` に対象パック由来のエラー・`W/OBJ` 警告が 0 件であること
- [ ] 昼間・薄暮・夜間の外観（非金属の F0 反射、金属感、粗さ、`_LIT` 発光輝度、白飛びや暗部の確認）
- [ ] ガラスの透過と室内・キャブ・背景の視認性（描画順破綻・遠景 OBJ の近景遮蔽・Z-fighting の有無）
- [ ] 地表接地（傾斜地形での浮き・床埋没・基礎スカート機能）
- [ ] 既存空港建物・フェンス・既定搭乗橋との重複ゼロ、および滑走路・誘導路・標識・夜間投光器の維持
- [ ] 距離変化時の LOD 切替に急な欠落・ポップがないか（未実施なら連続飛行未検証と明記）
- [ ] フレーム時間（平均／中央値・95 パーセンタイル）、VRAM 使用量、配置後パッケージ容量とファイル数
- [ ] 使用した Blender / XPlane2Blender / WED / DSFTool / X-Plane 12 のバージョン

※ 実機未確認の項目は「未検証」と明記すること。SDK 本体や X-Plane 付属ファイルはリポジトリへコミットしない。

#### 実機フィードバック後の最短増分修正（Fast-Loop）

| 実機で見つかった問題 | 再ベイク不要で差し替える最小対象 |
| --- | --- |
| 接地ずれ・傾斜による床埋没 | `manifest.json` の `xplane12_placement`（`ground_offset_m`, `grade_x`）→ `export_obj.py` + `bundle.py` のみ再実行 |
| 既定フェンス・壁の残存 | 展開済み Global Airports DSF で始点ノード特定 → `manifest.json` の `xplane12_exclusions` 追加 → `bundle.py` のみ再実行 |
| 夜間発光の強弱・ガラス透過 | `Emissive` / `Glass` ソース画像のみ更新 → `pack_textures.py` → 配置先テクスチャ更新 |

### 共通ツールで確認する

[Windows の検証手順](../../../docs/WORKFLOW.md)に従い、`tools/doctor.py --json` で DSFTool と Custom Scenery を確認する。`python -m tools.sim_capture OUT --deploy SOURCE DEST --pack NAME --airport ICAO LAT LON` で配置、ログ、既定施設を照合する。`python -m tools.sim_capture.capture viewpoints.json SHOTS` で条件を確認し、試験飛行でのみ `--send` を追加する。
