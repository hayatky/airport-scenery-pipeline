# Phase 0.5 の最小試験モデル

試験モデル、共通 PNG、標準 glTF、変換済み PNG、配置用の雛形を作ります。Windows で両シミュレーター用のパッケージを生成しました。この試験モデルの WED 検証は未確認です。

## Phase 0.5 の実機検証で分かったこと

- X-Plane 12 と MSFS 2024 のどちらでも、既定の管制塔は試験モデルの暫定配置位置から約 100 m 西にありました。
- `ROMY_Smoke` の下部の橙色の発光帯は、基礎スカート内の `Z = -0.38〜-0.13 m` にありました。

## 再生成

リポジトリ直下で実行します。初回は airports/ROMY/work/smoke_test に生成します。既存の作業を保護するため、再生成時には `--run smoke_next` のように新しい名前を指定してください。

```sh
uv run python airports/ROMY/scenery/smoke_test/prepare.py --blender /Applications/Blender.app/Contents/MacOS/Blender
```

[manifest.json](manifest.json) で試験モデル専用の GUID と minSize（30、15、5、0）を固定します。本制作の塔には別の GUID が必要です。試験位置は空港の概略原点と真方位から塔中心を局所平面で換算した暫定値です。緯度・経度 1 度をそれぞれ 110,770 m、101,140 m としました。+Z が上、正面は −Y で、+Y の真方位を仮の heading としました。除外範囲は中心から南北・東西に約 8 m ずつです。実機で軸と座標を照合するまで確定しません。

## テクスチャと確認方法

source 内の 1024 px 四方の PNG は、左側に正面のチェッカー、右端に上からガラス、不透明窓、濃色、淡色の共有領域を置いています。正面から見て矢印は上、左上は橙、右上は緑です。金属帯の上縁で Normal の緑が 218、DirectX 変換後は 37 になります。下の橙色の帯だけが発光します。単色部の UV は意図的に共有します。基礎は Z −0.6 m まであります。Blender では重なりを避けるため初期表示を LOD0 に限定しています。

変換だけをやり直す場合は次を実行します。雛形を再生成すると出力内の同名ファイルを更新するため、Windows 側で編集したものは別に保管してください。

```sh
W=airports/ROMY/work/smoke_test
M=airports/ROMY/scenery/smoke_test/manifest.json
uv run python tools/pack_textures.py "$W/source" "$W/packed" T_ROMY_Smoke_Opaque --f0 0.04 --ao-strength 0 --flip-normal-y
uv run python targets/msfs2024/scaffold.py "$W" "$M"
uv run python targets/xplane12/scaffold.py "$W" "$M"
```

入力名は接頭辞に _BaseColor、_Normal、_Roughness、_Metallic、_AO、任意の _Emissive を付けた 8 bit PNG です。単チャンネル値は赤から読みます。X-Plane の NML 青は F0 × (1 − Metallic) + Metallic を 8 bit に丸め、最小値を 1 とします。試験ではガラスを含めて非金属の F0 は共通で 0.04（青 10）です。AO 合成は X-Plane の RGB にだけ適用します。MSFS の COMP は AO、粗さ、金属度の順です。エクスポーター側で Y を反転する場合は `--no-flip-normal-y` を選び、packed 内の JSON と突き合わせます。

## Mac での確認結果

Blender 5.3.1 で保存後に開き直し、inspect_asset.py で全段階のエラー・警告・開放境界辺が 0 件でした。glTF 頂点は各プリミティブの POSITION アクセサーの count を合計しました。

| LOD | 三角形 | Blender 頂点 | glTF 頂点 | 材質 |
| --- | ---: | ---: | ---: | ---: |
| 0 | 120 | 80 | 240 | 2 |
| 1 | 96 | 64 | 192 | 2 |
| 2 | 84 | 56 | 168 | 2 |
| 3 | 36 | 24 | 72 | 1 |

Cycles の昼間画像で全段階の正面、LOD0 の薄暮・夜間画像で発光を確認しました。近景はガラス越しに卓が見え、LOD3 は不透明窓です。各箱の外向き法線とシームをメッシュで検査しました。別コピーで左右の枠を各 5 cm 広げ、左上を紫に変更し、屋上設備を 40 cm 移動しました。保存・再読込後の全段階 QA と LOD0 の再書き出しに成功しました。標準 glTF 出力時には複数画像のサンプラーを一つにまとめる警告が出ます。粗さと金属度のサンプラー設定は共通で、雛形では COMP に差し替えます。

## Windows での再現手順

Blender 4.5.17 LTS で生成と全 LOD の QA を確認しました。以下は PowerShell の例です。事前に Blender のユーザー設定で各アドオンを有効にします。書き出し時は設定を読み込むため `--factory-startup` を付けません。元の blend は保存し直しません。

SDK 1.5.7 付属の Asobo 5.4.7 はそのままでは `gltf2_blender_image` を読み込めません。検証ではユーザー用コピーで次の変更を加えました。SDK 本体には変更を加えていません。

- `io/com/msfs_material_utils.py` のインポート先を Blender 4.5 の `blender.imp.image`、`blender.exp.material.search_node_tree`、`blender.exp.material.texture_info` に変更しました。
- `io/com/extensions/asobo_property_animation.py` では `io.com.constants`、`io.exp.binary_data`、`blender.exp.accessors` を従来のモジュール名に別名指定しました。`io/exp/msfs_multi_export_settings.py` では `io.com.draco` を同様に読み込みます。いずれも `io_scene_gltf2` 配下です。
- `__init__.py` のクラス収集時に Blender 4.2 以降では旧パネル `MSFS2024_PT_importer_panel` を除外しました。確認範囲は今回の書き出しのみです。

```powershell
$w = "airports/ROMY/work/smoke_test"
$m = "airports/ROMY/scenery/smoke_test/manifest.json"
# prepare.py の直後は標準 glTF。公式出力に切り替える前に必要な結果を退避する。
Push-Location "$w/msfs2024"
try { fspackagetool.exe Project.xml -nopause } finally { Pop-Location }
blender -b "$w/ROMY_Smoke.blend" --python-exit-code 1 -P targets/msfs2024/export_gltf.py -- $m
uv run python targets/msfs2024/scaffold.py $w $m --official
Push-Location "$w/msfs2024"
try { fspackagetool.exe Project.xml -nopause } finally { Pop-Location }
blender -b "$w/ROMY_Smoke.blend" --python-exit-code 1 -P targets/xplane12/export_obj.py
uv run python targets/xplane12/build_overlay.py "$w/xplane12" DSFTool.exe
```

MSFS はプロジェクトのあるディレクトリを作業ディレクトリにしてビルドすると、その直下の Packages に出力できます。終了コードが 0 でも失敗するため、BuilderLogError.txt の今回追記された行、_RPTErrors.xml、layout.json と実ファイルを照合します。SDK 1.5.7 では Type の Version を ModelLib は 1、BGL は 0 に設定します。ModelLib のバージョン指定がないと各 LOD で警告が出ます。バージョン指定だけではテクスチャが欠落するため、各 PNG に [テクスチャ XML](https://docs.flightsimulator.com/msfs2024/retail/content-configuration/textures/texture-xml-properties/) を併置します。公式出力では Asobo の TextureLib が生成した XML を使います。公式出力を 2 回生成し、PackageSources のハッシュ一致、両ビルドの警告・エラー 0 件、KTX2 の 4 枚を確認しました。公式出力では法線の緑チャンネルを変換時に一度だけ反転し、DirectX 宣言と変換済み PNG のバイト一致を検査します。

XPlane2Blender 4.4.0-rc.1 では 500、2000、8000、16000 m を各 LOD の暫定終端にしました。OBJ8 の検査はこの試験用アトラスのガラス領域と三角形数を前提とします。XPTools 24-5 の DSFTool でオーバーレイを生成し、逆変換で配置と除外を照合します。WED プロジェクトは生成しません。

## 実機での確認

1. 作業ディレクトリ全体をコピーし、滑走路 04/22 両端と塔中心で座標・方位・地表高・除外範囲を照合します。Blender と各エクスポーターの対応状況を記録します。
2. MSFS では msfs2024/Project.xml を Project Editor で開き、ModelLib の読み込みと Community での表示を確認します。[SDK のパッケージ XML 資料](https://docs.flightsimulator.com/msfs2024/flighting/sdk-tools/package-tool/package-tool-xml-properties/)も参照してください。
3. X-Plane では試験パッケージのコピーを WED で開き、Import DSF で生成済み DSF を読み込みます。配置と除外を確認し、X-Plane 12 向けに Validate と Export Scenery Pack を行います。
4. 昼夜の反射と発光、金属帯の凹凸、ガラス越しの背景、接地と重複、LOD 切替を比較します。使用バージョン、位置誤差、フレーム時間、VRAM とビルドログを記録します。
