# ROMY の横展開計画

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

MSFS 2024 SDK 1.5.7 の BGL グループで、建物と TIN の除外ポリゴンを buildings.xml から buildings.bgl に、配置と除外矩形を placement.xml から placement.bgl にコンパイルします。統合パッケージの `PackageOrderHint` は、汎用空港を上書きする [CUSTOM_AIRPORT](https://docs.flightsimulator.com/msfs2024/flighting/sdk-tools/package-tool/package-tool-xml-properties/) です。Phase 4 の統合ビルドでは置換範囲の矩形に `excludeAllObjects` を指定します。範囲内のライブラリに含まれる小物や照明も除外される可能性があります。 [SDK の XML 仕様](https://docs.flightsimulator.com/msfs2024/flighting/content-configuration/environment/scenery-objects/scenery-xml-properties/) と [開発者向け回答](https://devsupport.flightsimulator.com/t/help-editing-airport-in-2024/18377) を参考に、単体の下書きでは `excludeSimPropContainer` も指定します。管制塔と付属庁舎は共通の範囲を使います。ターミナル、貨物、消防、整備を合わせて5範囲です。重複建物の調査状況は末尾に記載します。

管制塔と搭乗橋を含む統合時には、空港の DeleteAirport で既定の管制塔と全搭乗橋を除外します。滑走路、誘導路、エプロンの削除は指定しません。搭乗橋は静止モデルで、シミュレーターの可動搭乗橋機能には接続しません。

X-Plane 12 では Global Airports の +24+125.dsf から各ファサードの始点とオブジェクトの配置点を取得しました。搭乗橋3基、mid_modern_01.fac、貨物地区の倉庫2棟、White_Warehouse.fac を対象に、本館と歩廊の5矩形に7矩形を追加しました。消防署と管制塔、柱、建物付近の照明はオブジェクト用の10矩形で除外します。隣接する Cargo_Terminal.fac は自作倉庫と重ならないため残します。Global Airports の更新時には配置点を再確認してください。

X-Plane 12 の統合時は、ローカルの Global Airports から ROMY の空港定義を抽出し、可動搭乗橋を定義する 1500 行を3件だけ除きます。同じ空港 ID の上書きで Global Airports の ROMY 用 DSF も無効になるため、ROMY の FILTER に属する配置とポリゴンから搭乗橋3本と除外対象を除き、残りを統合 DSF に引き継ぎます。名前に `AreaFlood` が含まれるエプロン投光器は矩形内でも引き継ぎます。RORS の配置は取り込みません。この出力はローカル検証用です。Global Airports の更新後は再生成してください。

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
- MSFS 2024 は 95 ファイル、172,052,432 バイトです。SDK で 2 回ビルドし、両方とも報告されたエラー・警告は 0 件で、全ファイルのハッシュが一致しました。修正後の MSFS 実機表示と両シムの FPS は再確認していません。重複建物は未解決で、次工程では Scenery Editor で `fs-base-genericairports` の配置と除外範囲を調べます。
