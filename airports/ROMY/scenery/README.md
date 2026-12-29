# 宮古空港のシーナリー / Miyako Airport scenery

## [v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0)

エプロン側のアーチと赤瓦、中庭、待合室、売店、夜間照明を更新しました。夜は正面窓の奥に暗さが残ります。

- **X-Plane 12** — 終了後に旧パックと設定を退避し、`ROMY_Miyako` を Custom Scenery 直下に置きます。scenery_packs.ini で Global Airports より上にします。搭乗橋は静止式です。
- **MSFS 2024** — 終了後に旧パックを退避し、`romy-miyako` だけを Community 直下に置きます。試験済みファイルを保持したため内部表示は 0.4.0 です。可動搭乗橋の接続・格納・再接続は v0.4.0 で確認し、今回は再試験していません。着陸後の接続と AI 誘導も未確認です。
- XP12 12.4.4-r2 の Z06 と MSFS 2024 1.9.37.0 の AA07（いずれもタグなし）でゲート2周辺の昼夜、窓越しの室内、中庭と距離別の表示を確認しました。再梱包後の v0.5.0 は実行用ファイルがそれぞれ46件、143件で相対パスと SHA-256 が全件一致しました。再梱包後の再起動、連続飛行の全フレームは未検証です。
- XP12 の空港定義・DSF と対応ソースは GNU GPL 2.0（Gateway 著者 `Nihal  Perera`）。自作モデルとテクスチャは CC BY-SA 4.0。MSFS は既定の経路網を調整した無償アドオンで、第三者のデータは自作部分の許諾対象外です。

|施設 / Facility|LOD0|LOD1|LOD2|LOD3|MSFS GUID|
|---|---:|---:|---:|---:|---|
|旅客棟 / Terminal · XP12|149,714|34,700|5,960|564|—|
|旅客棟 / Terminal · MSFS|148,522|34,348|5,960|564|`9981AB89-81F9-4401-B71F-54441EEA7250`|
|管制塔 / Tower|7,444|2,680|764|140|`95C94AE4-48A2-4C56-B788-5DB063069B6C`|
|付属庁舎 / Annex|4,332|1,260|360|132|`F7F3DE52-797A-4EC5-BBFC-8DFC0A311391`|
|貨物 / Cargo|3,464|1,384|484|136|`3C39AB1C-C763-412F-8B7B-BBB0FCE1B75E`|
|消防 / Rescue|2,636|860|420|120|`E1EE5543-EF5B-4993-9091-B64E1D1C94D5`|
|整備 / Maintenance|2,860|1,044|344|140|`A5C78E0B-25AB-416F-A340-A9FCD0749BB0`|
|静止搭乗橋 / XP12 × 3（1基あたり）|2,796|1,184|300|120|—|
|可動搭乗橋 / MSFS Gate 1 · Jetway6|7,356|5,500|2,408|228|`08B4724B-D1D0-46D9-87BF-8CC7CEC077B4`|
|可動搭乗橋 / MSFS Gate 2 · Jetway5|7,356|5,500|2,408|228|`3AEA889A-06A3-441E-9B96-654157DBCB02`|
|可動搭乗橋 / MSFS Gate 3 · Jetway3|7,548|5,620|2,408|228|`31012C4B-1756-426A-BE7E-026401287FB4`|

三角形数は XP12 の OBJ8（各距離の TRIS インデックス数÷3、旅客棟は5ファイルの合計）と MSFS の modelLib.BGL 内のモデルおよび SimObject glTF（ASOBO_primitive の PrimitiveCount）から集計しました。旅客棟と搭乗橋以外は両シム共通の数値です。


### 導入と復元 / Installation and removal

同じ空港のシーナリーを重ねず、旧フォルダーを読み込み先の外に退避してください。元に戻すにはシムを終了し、新しいフォルダーを外して旧フォルダーと設定を戻します。各 ZIP の README_INSTALL.txt も参照してください。

The updated terminal features tiled roofs, arches, a courtyard, lounge seating and revised lighting. Quit the simulator and back up the old folder and settings. Do not merge packages.

- **X-Plane 12** — Put `ROMY_Miyako` in Custom Scenery above Global Airports in scenery_packs.ini. Jetways are static.
- **MSFS 2024** — Put only `romy-miyako` in Community. The internal package version remains 0.4.0 to preserve the tested files. This free add-on includes a modified default taxi network. Third-party data is excluded from the license for original assets. See [LICENSING.md](../../../LICENSING.md).
- To restore, quit, remove the new folder and restore the previous folder and settings. For simulation only.

Day and night views at Gate 2, the lounge, courtyard and selected distances were checked in X-Plane 12.4.4-r2 (Z06, identical to AA07) and MSFS 2024 1.9.37.0 (AA07). The front interior remains dim at night. The repacked runtime files match the tested files by path and SHA-256. Neither simulator was relaunched after repacking. MSFS jetway operation was last tested for v0.4.0. Post-landing docking and AI routing remain unverified.

### 再梱包の照合 / Package verification

2026年12月29日、試験用と配布用を別々に展開しました。下記の実行用ファイルは追加・削除・変更がいずれも0件です。

- XP12 は `ROMY_Miyako/objects/` と `Earth nav data/` を照合。日英導入文書とライセンスを更新し、Global Airports の README・COPYING、GPL 2.0 全文、Gateway-source を同梱しました。DSFTool 2.4.0-b1 で同梱の overlay.txt を再コンパイルし、配布 DSF とバイト単位で一致しました。逆変換でも配置と除外が一致し、apt.dat は同梱ソースと一致しました。
- MSFS は `romy-miyako/` 全体を照合。フォルダー外に日英導入文書、ライセンス、経路網の出所を記した RIGHTS.md を追加しました。SDK ビルドは2回とも警告・エラー0件でした。

- `ROMY_Miyako_XPlane12_v0.5.0.zip`（106,496,840 bytes、SHA-256 `1ac78d73300d6c2aecd26ecc5ed6d87b399fb1e6f12974755f0c36f58935ee72`）
- `romy-miyako_MSFS2024_v0.5.0.zip`（72,076,484 bytes、SHA-256 `30a33493f921e7dc6b3d946426f21436680a2291a3c7a6fc8e39e9e5a2218fa5`）

## 過去のリリースと横展開計画

[MSFS 2024 v0.4.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.4.0) — Gate 1〜3 の可動搭乗橋を A320neo V2 と 737 MAX 8 Passengers で確認しました。MSFS 2024 専用の無償アドオンです。搭乗橋に合わせて既定の駐機位置と進入経路を調整しました。[経路データの出所と権利](../../../LICENSING.md) · [検証範囲と配布物の照合](jetway/MSFS_TRIAL.md)

[rollout.json](rollout.json) は [inventory.json](../references/inventory.json) のメッシュを含む 51 件と、ROMY.blend で確認したカメラ・照明だけの 90（178 オブジェクト）を一度ずつ分類します。90 は各シムの環境に任せ、書き出しません。比率は参照モデルの三角形数に対する割合です。

|層|件数|三角形数|比率|
|---|---:|---:|---:|
|固有建築|28|4,750,997|12.435%|
|シミュレーターの空港機能・環境|8|659,967|1.727%|
|ライブラリ・インスタンス|16|32,796,292|85.838%|
|合計|52|38,207,256|100%|

1. 50 は管制塔と付属庁舎で共有し、集計は一度だけ行います。旅客棟は 10〜14 と外から見える内装を先行し、搭乗橋、庁舎、貨物、整備、消防、記念碑、歩廊は個別に制作します。
2. 38〜44 の灯火、業務道路、滑走路、誘導路、エプロン、芝は各シムで作成します。
3. GSE、前庭の植栽、駐車場、一般道、島の地形・防風林・集落は標準素材と反復配置を優先します。土台や舗装を含む複合コレクションは主用途で数え、施工時に地表との重複を除きます。

## 複数モデルの統合ビルド

各モデルの prepare.py と両公式エクスポーターを実行した後、リポジトリルートから次を実行します。出力先には未使用のディレクトリを指定します。DSFTool と fspackagetool は実行パスに追加してください。

```powershell
$w = "airports/ROMY/work"
$s = "airports/ROMY/scenery"
$out = "$w/phase3_all_v2"
$pairs = @()
foreach ($a in "tower","annex","terminal","jetway","cargo","rescue","maintenance") {
    $pairs += @("--asset", "$out/$a", "$s/$a/manifest.json")
}
# XP12_ROOT は X-Plane 12 のインストール先です。
$globalData = Join-Path $env:XP12_ROOT "Global Scenery/Global Airports/Earth nav data"
uv run python -m targets.xplane12.bundle "$out/xplane12" @pairs --dsftool DSFTool.exe --global-data $globalData
uv run python -m targets.msfs2024.bundle "$out/msfs2024" @pairs
Push-Location "$out/msfs2024"
try { fspackagetool.exe Project.xml -nopause } finally { Pop-Location }
```

マニフェストの `heading` は Blender の +Y の真方位です。glTF ではこの軸が −Z になるため、MSFS の配置 XML では180°を加えて360°未満に正規化します。緯度・経度、除外範囲、撮影時の真方位には加算しません。

モデル名の順に処理し、名前・テクスチャ接頭辞・GUID の重複は拒否します。複数配置ではマニフェスト直下の `instances` に `lat`、`lon`、`heading` を持つ辞書を並べます。各辞書は `placement` の値を継承し、単独配置を置き換えます。各配置の `xplane12_placement` または `msfs2024_placement` でシム別に補正できます。除外範囲はモデルごとに `placement` に指定します。X-Plane は全配置と除外矩形を同一タイルに収め、`xplane12_exclusions` の各矩形で `exclude_obj` と `exclude_fac` を選べます。MSFS は `msfs_building_exclusion` の頂点列と、`msfs_exclusions` の矩形一覧または単一の `exclusion` を使います。

MSFS 2024 SDK 1.5.7 では [PackageOrderHint](https://docs.flightsimulator.com/msfs2024/flighting/sdk-tools/package-tool/package-tool-xml-properties/) を `CUSTOM_AIRPORT` とし、配置と建物除外を `placement.xml` から `placement.bgl` にまとめます。管制塔と付属庁舎は共通の範囲を使い、旅客棟、貨物、消防、整備を合わせて 5 範囲です。

管制塔と搭乗橋を含む統合時には、空港の DeleteAirport で既定の管制塔と全搭乗橋を除外します。滑走路、誘導路、エプロンの削除は指定しません。搭乗橋は静止モデルで、シミュレーターの可動搭乗橋機能には接続しません。

X-Plane 12 では Global Airports の +24+125.dsf から各ファサードの始点とオブジェクトの配置点を取得しました。搭乗橋3基、mid_modern_01.fac、貨物地区の倉庫2棟、White_Warehouse.fac を対象に、本館と歩廊の5矩形に7矩形を追加しました。消防署と管制塔、柱、建物付近の照明はオブジェクト用の10矩形で除外します。隣接する Cargo_Terminal.fac は自作倉庫と重ならないため残します。Global Airports の更新時には配置点を再確認してください。

X-Plane 12 の統合時は、ローカルの Global Airports から ROMY の空港定義を抽出し、可動搭乗橋を定義する 1500 行を3件だけ除きます。同じ空港 ID の上書きで Global Airports の ROMY 用 DSF も無効になるため、ROMY の FILTER に属する配置とポリゴンから搭乗橋3本と除外対象を除き、残りを統合 DSF に引き継ぎます。名前に `AreaFlood` が含まれるエプロン投光器は矩形内でも引き継ぎます。RORS の配置は取り込みません。Global Airports 由来データを含むため、配布時は [LICENSING.md](../../../LICENSING.md) に従い X-Plane Scenery Gateway のクレジットと GNU GPL 2.0 条件を明記し、Global Airports 更新後は再生成してください。

## Phase 3 の統合検証結果

7 施設に各 4 段階の LOD があり、計 28 件のモデル検査に合格しました。配置は搭乗橋 3 基を含む計 9 か所です。各施設の `qa.json` の三角形数を統合ビルド時の検査結果と照合し、固定 GUID は各 `manifest.json` から転記しました。搭乗橋は同じモデルを 3 回配置するため、表では各 LOD を 3 基分に換算しています。削減率は 1 − LOD0 / 参照モデルで、省略した設備なども含みます。

|施設|参照モデル|LOD0|LOD1|LOD2|LOD3|LOD0 削減率|固定 GUID|
|---|---:|---:|---:|---:|---:|---:|---|
|Tower|25,224|7,444|2,680|764|140|70.49%|`95C94AE4-48A2-4C56-B788-5DB063069B6C`|
|Terminal|1,474,944|14,624|5,452|1,752|256|99.01%|`9981AB89-81F9-4401-B71F-54441EEA7250`|
|Jetway × 3|85,684|8,388|3,552|900|360|90.21%|`31012C4B-1756-426A-BE7E-026401287FB4`|
|Annex|47,652|4,332|1,260|360|132|90.91%|`F7F3DE52-797A-4EC5-BBFC-8DFC0A311391`|
|Cargo|161,588|3,464|1,384|484|136|97.86%|`3C39AB1C-C763-412F-8B7B-BBB0FCE1B75E`|
|Rescue|53,068|2,636|860|420|120|95.03%|`E1EE5543-EF5B-4993-9091-B64E1D1C94D5`|
|Maintenance|48,084|2,860|1,044|344|140|94.05%|`A5C78E0B-25AB-416F-A340-A9FCD0749BB0`|
|合計|1,896,244|43,748|16,232|5,024|1,284|97.69%|—|

### 統合パッケージ

- X-Plane 12 の `ROMY_Miyako` は 13.06 MB、30 ファイルです。WED Validate はエラー 0 件、警告 3 件でした。警告は 10 m 未満の地上走行経路、GUI Label とシーナリー内容の不一致、ファサードの高さに関するものです。
- MSFS 2024 の `romy-miyako` は 118.24 MB、63 ファイルです。SDK で連続 2 回ビルドし、いずれもエラー 0 件でした。

### X-Plane 12.4.4-r2（RTX 5090、2560×1440）合格

全 7 施設の表示、既定搭乗橋の完全な除外と自作搭乗橋 3 基の配置、日本語の「宮古空港」看板、滑走路・誘導路・標識を確認しました。v3 でエプロン投光器 12 基（Large 7 基、Medium 5 基）を復元し、夜間の駐機域が明瞭に見えるようになりました。ポールの干渉はありません。消防庁舎の車庫前に草地が残る点は軽微な課題です。

`Log.txt` のエラー・警告はともに 0 件でした。昼は 347.4 FPS（2.790 ms）、夜は 356.0 FPS（2.747 ms）で、VRAM 使用量は約 7.0 GiB でした。

### MSFS 2024 1.9.36.0（RTX 5090）継続検証中

180° の方位補正後に建物の向きが正しいこと、滑走路・誘導路・エプロンが維持されていること、屋上赤灯と上層階の窓が夜間に発光することを確認しました。昼は 85.1 FPS（11.51 ms）、夜は 91.9 FPS（10.82 ms）でした。両シムの性能値は統合シーン全体の測定結果です。

1. **重複建物の除外は不合格です。** 既定の建物、My Library の追加コンテンツ、ストリーム配信のいずれに由来するかは未特定です。次工程でユーザーの My Library を確認するか、Developer Mode の Scenery Editor で提供元を特定します。
2. **距離 50 m での管制塔キャブの夜間照度は判定保留です。** MSFS Glass 越しの描画特性を含め、実機で明るさを調整して再評価します。

## Phase 4 の実機結果と再ビルド（2026-12-14）

修正前の 7 施設の統合シーンでは、旅客棟 v2 を 5 個の OBJ に分けた X-Plane 12 が 333〜337 FPS、MSFS 2024 が 94.5〜94.8 FPS でした。MSFS では管制塔のガラスと発光画像を調整し、夜間のキャブの明るさが従来の 3.84 倍になりました。暗い緑から暖かい黄褐色に変わりました。

[旅客棟の屋根と車寄せ](terminal/README.md)を修正後、7 施設の全 28 LOD が QA に合格し、エラー・警告はともに 0 件でした。旅客棟の三角形数は LOD0 から順に 53,996、17,088、3,856、420 です。両パッケージの配置先で全ファイルの SHA-256 がビルド出力と一致しました。

- X-Plane 12.4.4-r2 は 46 ファイル、42,622,108 バイトです。DSF を再読込して旅客棟の 5 個の OBJ が同じ位置と方位にあること、投光器 12 基が残ることを確認しました。実機で昼間の屋根と軒裏を再撮影し、終了までのログで `W/OBJ` は 0 件でした。他空港とプラグインのログはこの判定に含めません。
- MSFS 2024 は 95 ファイル、172,052,432 バイトです。SDK で 2 回ビルドし、両方とも報告されたエラー・警告は 0 件で、全ファイルのハッシュが一致しました。修正後の MSFS 実機表示と両シムの FPS は再確認していません。この時点では既定建物が重複していました。

## Phase 4C の MSFS 2024 実機検証（2026-12-14）

MSFS 2024 1.9.36.0 の Scenery Editor で自作旅客棟を一時移動し、矩形の除外を有効にしたまま建物の除外を切り替えました。既定旅客棟は Exclude OSM buildings 単独で消えました。消防棟では detected だけでは重複が残り、OSM を加えると消えました。管制塔背面の低層棟は OSM だけでは残り、detected を加えると消えました。これはシミュレーター上の除外区分です。以前のデバッグ表示で確認した `fs-base-genericairports` というパッケージ名だけでは各建物の種類は分かりません。

同じ BGL グループに 2 個の XML があると Load in Editor の選択一覧が空になりました。1 個に統合し、Airport の name を Miyako として Save Scenery を実行しました。出力は FSData 直下の Polygon で、version は 0.5.0、頂点は経度・緯度の平面で反時計回りです。5 範囲とも従来の頂点順と逆でした。属性 GUID、Project.xml、パッケージ定義は変わりませんでした。統合、バージョン、頂点順の寄与は個別には測定していません。

- SDK 1.5.7 で 2 回再ビルドし、いずれもエラー・警告 0 件。94 ファイル（172,052,046 バイト、KTX2 は 44 個）の SHA-256 は 2 回の出力と Community で一致しました。7 種類の GUID と 9 か所の位置・方位は Phase 4B と一致します。
- プロジェクトを閉じて再起動し、昼夜の俯瞰と各棟の近接画像で旅客棟、管制塔、搭乗橋 3 基、付属庁舎、貨物棟、消防棟、整備棟に重複は見られませんでした。滑走路、誘導路、エプロンと夜間の滑走路灯、青・緑の誘導路灯を確認しました。管制塔キャブの暖色の室内、天井灯、機器の輪郭は 50 m と 19 m で確認しました。
- Cessna 172 G1000 の操縦席から旅客棟まで水平 505 m、高さ 255 m の同一視点で、現地 12 時と 21 時に約 10 秒ずつ計測しました。SimConnect Frame の平均は昼 101.52 FPS（1,015 件）、夜 103.69 FPS（1,036 件）。イベント受信間隔の平均／中央値／95 パーセンタイルは昼 9.85／9.47／10.94 ms、夜 9.65／9.32／10.87 ms です。受信間隔には通知遅延が含まれ、GPU の描画時間やフレーム生成後の表示間隔は未計測です。
- ローカルの記録は `work/phase4c_evidence/SaveScenery.xml`、比較画像は同じフォルダー、再起動後の 33 枚と計測値は `work/phase4c_all/msfs2024_shots/` にあります。距離境界の連続飛行と航法データの実飛行確認は今回の対象外です。

## Phase 5B の統合ビルド（2026-12-14）

Windows で旅客棟 v3 とほかの 6 施設を再生成し、両パッケージを配置しました。容量は配置先の全ファイルのバイト数を合計し、1,048,576 で割った値です。X-Plane の比較元は Phase 4C でも使用した Phase 4B のパッケージです。

| 配置先 | v2b ファイル数 | v2b MiB | v3 ファイル数 | v3 MiB | v3 バイト |
| --- | ---: | ---: | ---: | ---: | ---: |
| X-Plane 12 Custom Scenery | 46 | 40.65 | 46 | 101.97 | 106,924,839 |
| MSFS 2024 Community | 94 | 164.08 | 94 | 220.12 | 230,809,047 |

- X-Plane の DSF を再読込し、旅客棟の 5 個の OBJ が同じ位置・方位にあること、自作搭乗橋が 3 基、投光器が 12 基あることを確認しました。既定の搭乗橋は DSF と空港定義から除いています。
- MSFS の配置 XML は Phase 4C とバイト単位で一致しました。反時計回りの Polygon 5 個（version 0.5.0）と 7 施設の固定 GUID を維持し、BGL でも 9 か所の配置を確認しました。SDK の 2 回のビルドはともにエラー・警告 0 件で、全 94 ファイルの SHA-256 が一致しました。
- 両シムともビルド出力と配置先の全ファイルで SHA-256 が一致しました。[旅客棟の検査結果](terminal/README.md)と作業用の `work/phase5b_all/` に記録を残しています。

### 昼夜の実機計測（2026-12-14）

以下は Phase 5C までの記録です。最新の計測値は[Phase 5D](#phase-5d)に記載しています。

| シム・対象 | 現地時刻 | 平均 FPS | 平均間隔 ms | GPU 全体の VRAM MiB |
| --- | --- | ---: | ---: | ---: |
| X-Plane 12 Phase 4（v2） | 12 時 | 333.0 | 3.003 | 7,375 |
| X-Plane 12 Phase 4（v2） | 21 時 | 336.8 | 2.969 | 7,345 |
| X-Plane 12 v3 | 12 時 | 362.6 | 2.758 | 7,415 |
| X-Plane 12 v3 | 21 時 | 350.8 | 2.850 | 7,415 |
| MSFS 2024 Phase 4C（v2b） | 12 時 | 101.52 | 9.85 | 10,826.2 |
| MSFS 2024 Phase 4C（v2b） | 21 時 | 103.69 | 9.65 | 10,647.0 |
| MSFS 2024 v3 | 12 時 | 100.90 | 9.916 | 11,179.8 |
| MSFS 2024 v3 | 21 時 | 106.27 | 9.412 | 10,560.0 |

X-Plane の記録は `work/phase4_all/xplane12_shots/` の修正前の旅客棟（LOD0 は 53,628 三角形）です。v2b の昼夜の再計測値はありません。約 3 秒間のフレーム時間の平均から FPS を算出し、直後に VRAM を取得しました。MSFS は `work/phase4c_all/msfs2024_shots/` の約 10 秒間の SimConnect Frame の FPS、イベント受信間隔、GPU 使用メモリの各平均です。

両シムとも旅客棟から水平 505 m、高さ 255 m の視点を指定しました。VRAM は RTX 5090 全体の使用量を nvidia-smi で取得した値です。各条件 1 回の測定で、差をモデル変更だけに帰属できません。

- X-Plane 12.4.4 は Cessna 172、快晴、2560×1440。機体灯 5 系統の消灯を確認し、UDP で昼 542 件、夜 530 件を取得しました。フレーム時間の中央値／95 パーセンタイルは昼 2.649／3.200 ms、夜 2.819／3.042 ms です。Log.txt で対象 DSF の読み込みと正常終了を確認し、ROMY_Miyako に起因するエラーと W/OBJ は各 0 件でした。他空港の周波数と SAM のエラーは対象外です。入口を壁が遮るため目視判定は不合格です。
- MSFS 2024 1.9.36.0 は Community から読み込み、Scenery Editor を開かずに Cessna 172 G1000 のフリーフライトで測定しました。SimConnect Frame を約 10 秒ずつ昼 1,009 件、夜 1,062 件取得し、FPS は通知値の平均、間隔は受信時刻の差、VRAM は各 20 件の平均としました。受信間隔の中央値／95 パーセンタイルは昼 9.803／10.973 ms、夜 9.264／10.704 ms です。夜の室内が暗いため目視判定は不合格です。

[旅客棟の目視結果](terminal/README.md#phase-5c-の実機判定修正前)に詳細を記載しました。両シムとも LOD 境界の連続飛行は未実施です。

## Phase 5D

2026-12-14 に全 7 施設を統合し、[旅客棟 v3 の実機検証](terminal/README.md#phase-5d-の実機判定2026-12-14)に両シムで合格しました。車寄せの壁を除外し、床の接地と遠景モデルの表示を修正しました。MSFS 夜間の中央口は画像の明度中央値が 6 から 68/255 に上がりました。

| シム | 現地時刻 | 平均 FPS | 平均間隔 ms | 中央値 ms | 95 パーセンタイル ms | GPU 全体の VRAM MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| X-Plane 12.4.4-r2 | 12 時 | 343.51 | 2.911 | 2.750 | 3.561 | 7,726 |
| X-Plane 12.4.4-r2 | 21 時 | 373.48 | 2.678 | 2.596 | 3.153 | 7,982 |
| MSFS 2024 1.9.36.0 | 12 時 | 100.56 | 9.953 | 9.962 | 10.986 | 11,199.2 |
| MSFS 2024 1.9.36.0 | 21 時 | 103.78 | 9.638 | 9.359 | 10.838 | 10,933.6 |

Phase 5C と同じ俯瞰位置で各 1 回測定しました。X-Plane は約 3 秒の UDP フレーム時間（昼 519 件、夜 548 件）の平均から FPS を計算し、直後の VRAM を記録しました。MSFS は約 10 秒の SimConnect Frame（昼 1,005 件、夜 1,037 件）の通知 FPS と受信間隔を別々に集計し、VRAM は各 20 件の平均を取りました。VRAM は RTX 5090 全体の値です。

- X-Plane は 46 ファイル（106,988,386 バイト）です。Log.txt で対象 DSF の読み込みと正常終了を確認し、ROMY_Miyako 由来のエラーと W/OBJ は各 0 件でした。
- MSFS は 94 ファイル（230,810,087 バイト）です。SDK で 2 回再ビルドし、両方ともエラー・警告 0 件で全ファイルの SHA-256 が一致しました。Scenery Editor は開いていません。
- 両シムの配置先と出力の全ファイルで SHA-256 が一致しました。画像と計測記録は `work/phase5d_all/` の `xplane12_shots/` と `msfs2024_shots/` にあります。LOD 境界をまたぐ連続飛行は今回も未実施です。

## Phase P0 の追補検証と監査（2026-12-15）

次空港展開および可動搭乗橋 PoC に先立ち、公開済み `v0.2.0` の配布物監査、両シムの連続距離 LOD 確認、および既定駐機スポットの読み取り専用実測を実施しました（証拠一式は `work/p0_lod_gate5/`）。

### 1. 配布 ZIP のライセンス・収録内容監査

- **MSFS 2024（`romy-miyako_MSFS2024_v0.2.0.zip`）**：自作の BGL・KTX2・JSON・文書のみ（98 件）。Microsoft / Asobo 既定アセットや SDK ファイルの混入は 0 件です。
- **X-Plane 12（`ROMY_Miyako_XPlane12_v0.2.0.zip`）**：Global Airports の同梱 `README` / `COPYING` により X-Plane Scenery Gateway データは **GNU GPL 2.0** であることを確認しました。`apt.dat` のクレジットは `1302 gw_credits Nihal  Perera`、`+24+125.dsf` 内の継承配置は 305 件（`OBJECT_DEF` 26 定義・287 配置、`POLYGON_DEF` 29 定義・18 配置、うち投光器 12 件・芝生走行跡 195 件を含む）でした。[LICENSING.md](../../../LICENSING.md) とリリース本文へ GPL 2.0・Gateway クレジットを明記しました（次回の X-Plane パック更新時に ZIP 内へ `COPYING` と明記済み `README_INSTALL.txt` を同梱する方針です）。

### 2. 連続移動による LOD 切替確認（条件付き合格）

| シム | 距離範囲 | 昼夜・往復枚数 | 建物の急な消失・重複 | 判定 |
| --- | --- | ---: | --- | --- |
| X-Plane 12.4.4-r2 | 12,000〜120 m | 160 枚 | 観測なし（`W/OBJ`・エラー各 0 件） | 条件付き合格 |
| MSFS 2024 1.9.36.0 | 10,000〜60 m | 256 枚 | 観測なし（遠景で一時的なぼやけのみ） | 条件付き合格 |

両シムとも機体姿勢を固定した補間移動で全 416 枚を目視確認しました。遠景小施設の識別限界や描画中 LOD 番号・全フレーム無欠落までは保証できないため条件付き合格としています。

### 3. 5 番搭乗橋と両シム既定駐機位置の実測

**両シムとも既定の「Gate 5」は存在しませんでした。** 既定駐機スポットは X-Plane 12 が `Gate 1〜3`・`Parking 1〜2`、MSFS 2024 が `Gate 1〜3`・`Parking 4〜5` です。参考計測として X-Plane は自作 5 番搭乗橋に最も近い `Gate 2`（B737-800）、MSFS は `Parking 5`（737 MAX 8 BBJ）で測定しました。

| 項目 | X-Plane 12（Gate 2） | MSFS 2024（Parking 5） |
| --- | ---: | ---: |
| 既定駐機座標（緯度 / 経度 / 方位） | 24.77973700 / 125.29672400 / 128.800° | 24.78106889 / 125.29764937 / 127.954° |
| 地表標高 MSL | 44.902 m | 42.237 m |
| L1 推定高度 MSL / 搭乗橋床先端 MSL | 47.668 m / 48.789 m | 45.243 m / 45.709 m |
| **L1 → 自作 5 番搭乗橋先端（水平差 / 高さ差）** | **26.60 m / +1.12 m** | **157.93 m / +0.47 m** |

可動搭乗橋を接続する前に、実空港の 3・5・6 番ゲートと両シム既定の `Gate 1〜3` の対応関係および駐機位置方針を確定する必要があります。
