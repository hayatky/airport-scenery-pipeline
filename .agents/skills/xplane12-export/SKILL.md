---
name: xplane12-export
description: Convert a QA-passed clean scenery asset into an X-Plane 12 Custom Scenery package (OBJ8, NML with F0/metalness, LIT, alpha glass sorting, WED placement, and in-sim verification checklist).
---

# X-Plane 12 Export & Verification

`scenery-asset-qa` に合格したクリーンアセットから、X-Plane 12 向けの OBJ8 オブジェクト・テクスチャ・WorldEditor（WED）配置パッケージを作成し、実機検証まで行う手順です。

## 前提と環境

- 入力：`docs/ASSET_SPEC.md` 準拠のクリーンソース（`.blend` および共通 PBR テクスチャ）
- ツール：XPlane2Blender（実際に動作確認した Blender バージョンを記録）、WorldEditor（WED）、X-Plane 12 本体（Windows PC または macOS）
- **互換性の先行検証**：制作環境（Blender 5.3.1）と XPlane2Blender の対応バージョンが異なる場合は、本制作前に最小試験モデルで中間形式または互換 Blender 経由の書き出し（原点・軸・UV・法線・透過・LOD）を検証し、動作したツールバージョンを記録する。

## 手順

### 1. X-Plane 12 向けテクスチャのパッキング

共通 PBR ソーステクスチャから X-Plane 12 形式を生成する（2 のべき乗サイズを維持）：

| X-Plane テクスチャ | チャンネル構成 | 備考 |
| --- | --- | --- |
| `<asset>.png` / `.dds` | RGB = BaseColor (sRGB), A = Opacity | 透過部以外は不透明。AO は必要に応じ弱く合成 |
| `<asset>_NML.png` | R = Normal X, G = Normal Y (OpenGL `+Y`), **B = F0 / Metalness**, A = Glossiness (`1 - Roughness`) | `NORMAL_METALNESS` と併用。**非金属でも B=0 にせず、コンクリート 0.02〜0.04・ガラス 0.06 等の正面反射率 F0 を材質別に設定する** |
| `<asset>_LIT.png` / `.dds` | RGB = Emissive (sRGB) | 夜間発光がある場合のみ。輝度は実機で調整する |

### 2. ガラス透過と OBJ8 エクスポート設定（XPlane2Blender）

> **重要（`BLEND_GLASS` 禁止）**：`BLEND_GLASS` は航空機用であり、シーナリー（`EXPORT_TYPE_SCENERY` / `INSTANCED_SCENERY`）では使用できません（XPlane2Blender でもエラーになります）。シーナリー用ガラスに `BLEND_GLASS` を指定しないでください。

1. コレクション単位で Root Collection を設定し、ファイル名（例：`ROMY_Tower.obj`）を指定する。
2. マテリアル／OBJ 設定を確認する：
   - `NORMAL_METALNESS` 有効、`GLOBAL_specular 1.0`
   - **ガラス表現**：通常のアルファ透過と描画順（不透明な内装・外殻を先に描き、透過ガラスを後に描く）を基本とし、必要に応じて透過部の OBJ 分離や、遠景 LOD での不透明窓表現への切替を比較・検証する。
   - LOD 距離を設定する（例：`LOD0` 0–500 m、`LOD1` 500–2000 m、`LOD2` 2000–8000 m。実機で調整）。
   - 夜間発光がある場合は `_LIT` テクスチャを割り当てる。
3. OBJ8 をエクスポートし、生成された `.obj` を確認する：
   - ヘッダーの `TEXTURE`, `TEXTURE_NORMAL`, `TEXTURE_LIT`, `NORMAL_METALNESS` を確認する。
   - 描画命令セクションで `ATTR_LOD` の範囲と各 LOD に割り当てられた `TRIS` ブロック（実際の頂点・三角形数と描画順）を確認する。

#### 大型建築の分割

OBJ8 は 1 OBJ につき 1 テクスチャセットを使う。屋根、外壁、木部、ガラスなどセットごとに Root Collection と OBJ を分け、建物基準のローカル原点 `(0,0,0)` を共有する。部位ごとの中心へ原点を移さない。各 OBJ に対応するテクスチャを割り当て、WED で全 OBJ の緯度・経度・高さ・真方位を一致させる。遠景専用 OBJ（例：`Lod3`）でも先頭は必ず描画命令のない `ATTR_LOD 0 <near>` から始め、次の `ATTR_LOD <near> <far>` に `TRIS` を置く（`0` 以外から始めると X-Plane の `W/OBJ` 警告や近景での重複表示の原因になる）。LOD 境界の前後で部位の隙間や二重描画がないか確認する。

### 3. WorldEditor（WED）での配置とパッケージ化

1. Custom Scenery パッケージ（例：`ROMY_Miyako_PoC/`）を作成し、`objects/` に `.obj` とテクスチャを配置する。
2. 既存シーナリー（Global Airports / Gateway）との重複を避けるため、対象範囲へ **Exclusion Zone（Objects / Facades）** を配置する。特にフェンスや壁などのファサード（`.fac`）は始点ノードが除外矩形内に入るよう確認し、周囲の不要な消去を避ける。
3. 座標キャリブレーション済みの緯度・経度・真方位で管制塔を配置する。
4. WED の `Validate`（Target: X-Plane 12）を実行し、エラー 0 件を確認してから `Export Scenery Pack` を実行する。

5. X-Plane 終了中に `Custom Scenery/scenery_packs.ini` の対象パックを `SCENERY_PACK *GLOBAL_AIRPORTS*` より上に置く。再起動後に `Log.txt` で読み込み順と参照切れを確認する。

#### 既定搭乗橋をすべて置き換える場合

1. DSF の搭乗橋の `.fac` と `.obj` を除外しても可動搭乗橋が残る。ローカルの Global Airports から対象空港だけを作業用に抽出し、その `apt.dat` からレコード種別 `1500` の対象行だけを除く（ROMY は 3 件）。インストール元は変更しない。
2. 同じ空港 ID で上書きすると既定 DSF の空港別配置も無効になる。`targets/xplane12/bundle.py` を参照し、対象空港の FILTER に属する配置・ポリゴンから搭乗橋と置換対象を除き、灯火・標識などを引き継ぐ。`AreaFlood_*` 投光器は除外矩形内でも保持する。別空港を混入させない。
3. 昼に自作搭乗橋だけが残り、標識も維持されること、夜に駐機域が照らされることを確認する（ROMY は投光器 12 基）。Global Airports 更新時は再生成する。抽出データを含むパックはローカル検証専用とする。

### 4. 実機検証と記録

#### UDP で撮影条件を再現する

1. 機種、気象、時刻、解像度、描画設定を固定する。UDP の `VEHX` で基準機体の緯度・経度・高度・姿勢を設定し、`CMND` でビューを選び、`DREF` で対応する書き込み可能な視点パラメーターを設定する。相対移動の累積を避け、各撮影前に基準状態へ戻す。
2. 着陸灯、タキシー灯、航法灯、ビーコン、ストロボの 5 系統を OFF にし、機体側の表示または DataRef の読値と画面で消灯を確認する。機体灯が地面を照らしたまま投光器の明るさを判定しない。
3. 視点ごとに送信値と実際の構図を保存し、読み込みが落ち着いてから昼夜を撮影する。変更前後で同じ時間幅のフレーム時間を採取し、中央値・95 パーセンタイルと VRAM を記録する。視点移動中のフレームは除く。

実機（X-Plane 12）で以下を確認し、結果を検証記録（`airports/<ICAO>/scenery/<asset>/` または `work/`）に残す：

- [ ] 昼間・薄暮・夜間の外観（非金属の F0 反射、金属感、粗さ、`_LIT` 発光輝度）
- [ ] ガラスの透過とキャブ内部・遠側の窓・背景の航空機や雲が消えないか（描画順破綻・Z-fighting・影の挙動）
- [ ] 地表接地（浮き・埋まりがないか、基礎スカートが機能しているか）
- [ ] 既存空港建物との重複がないか
- [ ] 距離変化時の LOD 切替に急な欠落・ポップがないか
- [ ] フレーム時間（中央値・95 パーセンタイル）、VRAM 使用量、パッケージ容量
- [ ] 使用した Blender / XPlane2Blender / WED / X-Plane 12 のバージョン、手動操作箇所と所要時間

※ 実機未確認の項目は「未検証」と明記すること。SDK 本体や X-Plane 付属ファイルはリポジトリへコミットしない。
