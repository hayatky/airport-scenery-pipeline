# のと里山空港（RJNW / NTQ）

**日本語** | [English](README.en.md)

石川県の能登空港を、旅客棟の車寄せから館内、固定廊下、スポット3・4の可動搭乗橋まで再現しました。X-Plane 12 と Microsoft Flight Simulator 2024 に対応しています。実際の航法には使用できません。

[配置と寸法の出典](references/SOURCES.md) · [座標表](scenery/coords.json) · [搭乗橋の構造](scenery/jetway/README.md) · [利用と再配布](../../LICENSING.md)

[成果・PoC 報告書](POC_REPORT.md) · [画像ギャラリー](images/index.html)

## v0.5.0 の導入と確認範囲

[GitHub Releases v0.5.0](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.5.0) からシミュレーターに合う ZIP をダウンロードします。[登録ファイルの SHA-256](airport.json) を照合し、シミュレーターを終了して旧フォルダーを退避してください。同じ空港を置き換える他のアドオンは無効にします。

- **X-Plane 12** では `RJNW_Noto_XPlane12_v0.5.0.zip` の `RJNW_Noto` を `Custom Scenery` 直下へコピーします。旅客棟前と4番通路下の舗装も使う場合は `RJNW_ApronGap` を別フォルダーのまま隣に置きます。一度起動して終了し、`Custom Scenery/scenery_packs.ini` で上から `RJNW_ApronGap`（任意）、`RJNW_Noto`、`*GLOBAL_AIRPORTS*` の順にします。
- **MSFS 2024** では `rjnw-noto_MSFS2024_v0.5.0.zip` の `rjnw-noto` だけを使用中の Community 直下へコピーし、`Community/rjnw-noto/manifest.json` を確認して再起動します。試験済みパッケージを維持したため、内部の `package_version` は 0.3.1、`minimum_game_version` は 1.9.37 です。

待合室の座席と床、天窓、外壁、シャッター、固定通路の丸管、手すり、柱脚と夜間の反射光を改修しました。X-Plane では不透明な部材に完全に埋まる旅客棟の面を省きました。

X-Plane 12のH03本体単独で3番待合室、4番固定通路、柱脚、屋上、昼夜の外観、シャッター斜め移動の抜粋を確認。455〜545 mで建物全体の消失なし。遠距離の細部と全フレームのちらつきは未判定。任意の追加舗装はG03で確認し、H03との併用は未試験。本体66件と追加DSF 1件は各試験入力と相対パス、SHA-256が一致。

MSFS 2024のH03でSDKビルド2回のエラー・警告0件。昼夜の3番待合室、展望部、4番固定通路と支柱、シャッター斜め移動の抜粋を確認。昼の斜材の一部と夜の路面・シャッターは見えにくい。内蔵バージョン0.3.1を維持し、試験した153件と相対パス、SHA-256が一致。

両シムとも搭乗橋の接続操作と再梱包後の実機試験は行っていない。

[v0.3.0 の Blender ソース・映像・楽曲](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.3.0) と以下のモデル表・再生成手順は旧モデルの資料です。v0.5.0 の配布物の三角形数は [施設別の表](scenery/README.md) を参照してください。

## 施設と地形（v0.3.0）

AIP Japan の空港標点（WGS84、北緯37.2933333°、東経136.9622222°）、標高718 ft（約218.9 m）、滑走路07の真方位66.77°を基準にしました。地理院地図の航空写真から測った屋根の中心には数 m のずれがあり得ます。高さや一部施設の用途は推定です。

| 施設 | 主な造形 | LOD0 の三角形数 | マテリアル数 |
|---|---|---:|---:|
| 旅客棟 | 主屋根、採光部、車寄せ、館内、固定廊下 | 84,528 | 4 |
| 管制塔・庁舎 | 塔身、管制室、航空局庁舎 | 12,456 | 2 |
| 搭乗橋 | 回転部、伸縮通路、フード、台車 | 16,212 | 2 |
| 消防庁舎 | 車庫と開口部 | 1,572 | 2 |
| 貨物棟 | 東側の上屋と庇 | 5,000 | 2 |
| 電源局舎 | 西端の設備棟 | 3,616 | 1 |
| 車庫 | 西側の車庫と給油設備 | 19,084 | 1 |
| 格納庫 | 学園側の屋根と大扉 | 26,448 | 2 |

第4回の管制塔・搭乗橋と第3回の残り6施設の macOS 用モデルを Blender 5.3.1 で検査しました。搭乗橋は共通モデルを1回だけ数え、リグを除きました。8施設の三角形数は LOD0 から順に 168,916、68,400、14,912、2,280 です。LOD0 のマテリアル数の合計は16です。ZIP から新しいフォルダーに展開した9ファイル（リグを含む）の全4段階で、画像の欠損と絶対パス参照は0件でした。

## 実機試験（v0.3.0、X-Plane 第2回、MSFS 第4回、2026年12月16日）

| シミュレーター | 正午の FPS / VRAM | 21時の FPS / VRAM |
|---|---:|---:|
| X-Plane 12.4.4-r2 | 248.48 / 8,580 MiB | 262.03 / 8,322 MiB |
| MSFS 2024 1.9.36.0 | 74.62 / 13,095 MiB | 80.95 / 12,840 MiB |

Windows、2560×1440、快晴、セスナ機の俯瞰視点で4秒待機後、12秒間計測しました。X-Plane は UDP で得たフレーム周期の平均の逆数、MSFS は SimConnect の通知による平均です。VRAM は計測直後の GPU 全体の使用量です。シーナリー単体の負荷は測っていません。正午と21時の 1% low は X-Plane が120.94、153.36 FPS、MSFS が66.98、73.59 FPS でした。

- **X-Plane** では標準737-800のエンジンを停止し、駐機ブレーキをかけて操作しました。起動直後の Gate 3 では2回とも45秒待っても接続せず、機体を西へ4 m 移して元に戻し、再操作すると L1 ドアに接続しました。続く Gate 4 では移動せずに接続しました。Gate 4 を起動直後に試していないため、ゲート固有の現象かは不明です。2基とも既定の apt.dat のレコード種別 1500 にある支点を使っています。初回に接続できなかった原因は特定できていません。
- **MSFS** では A320neo v2 のエンジンを止め、駐機ブレーキをかけて両スポットで L1 への接続を確認しました。Status 7 を最初に観測したのはスポット3（GATE 1）で約41.4秒後、スポット4（GATE 2）で約33.4秒後です。応答待ちを含みます。傾斜のあるエプロンを路面近くから見ると、待機中・伸長中・接続後に車輪と影の間に細く路面が見えます。約3〜8 cm は見た目の目安で、実際の隙間と影の描画の影響は画像から切り分けられません。
- **夜の管制室**では6画面を識別できましたが、照明を抑えているため、ガラス越しに操作盤や座席を見分けにくい状態です。MSFS で操作盤と背もたれの領域を8ビットのグレースケールに変換した中央値はそれぞれ7、8でした。第4回の Cycles による近似描画（768×432、8サンプル）では、外観2枚と室内1枚の全画面平均は順に65.63、45.61、124.78でした。実機とは画角も照明条件も異なります。

## 実機画像と映像

`RJNW-PV.mp4`（68秒、1080p60）は各カットに Blender またはシミュレーター名を表示します。音楽は `RJNW-Theme.wav` でも聴けます。

![X-Plane の昼の全景](scenery/images/xp12_overview_day.jpg)

![旅客棟とエプロン](scenery/images/compare_01_overview.jpg)

![MSFS のスポット3](scenery/images/msfs2024_apron_spot3.jpg)

![吹き抜けと可動搭乗橋](scenery/images/compare_02_jetways_and_interior.jpg)

![MSFS の夜の車寄せ](scenery/images/msfs2024_clock_night.jpg)

![薄暮と夜間照明](scenery/images/compare_03_night_lighting.jpg)

![周辺施設と立体文字](scenery/images/compare_04_support_and_signs.jpg)

[実機画像14枚と比較画像4枚](images/index.html) · [映像と楽曲の再生成](movie/README.md)

## 制作と検証の経緯

実証制作の開始は `2026-12-16T01:55 JST` です。映像用の Blender 画像8枚のレンダリングは合計36.6秒でした。施設ごとの造形、両シミュレーターの書き出しと実機検証を複数のエージェントが分担しました。並行作業の重複と、ビルドやレンダリングだけを待った時間を分離できる記録がないため、実作業時間は未集計です。

共通の [入力検査](../../tools/bundle_inputs.py) で搭乗橋の設定を確認し、[X-Plane](../../targets/xplane12/bundle.py) では既定の支点を残して可動 OBJ8 を参照し、[MSFS](../../targets/msfs2024/bundle.py) では SimObject を組み込みます。車庫の屋根を突き抜けていた樹木は第2反復の撮影範囲で0件でした。MSFS では滑走路上の経路を舗装を描かない PATH に変更し、空の TaxiName を参照させました。SDK の再ビルドは2回ともエラー・警告0件で、Community に置いた153ファイルの SHA-256 がビルド結果と一致しました。

## クレジットとライセンス

のと里山空港 © hayatky。自作モデル、画像、文書、Python で合成した楽曲は CC BY-SA 4.0、自作コード（音楽の生成処理を含む）は GPL-3.0-or-later です。X-Plane Scenery Gateway に由来する改変後の `apt.dat` と追加舗装を含む両 DSF は GNU GPL 2.0 で提供します。対応するソースと変更記録は各フォルダーの `Gateway-source/` にあります。

```text
1302 gw_credits konoesubaru1995, Nihal  Perera
```

## Windows での再生成

リポジトリ直下で PowerShell を開きます。パスが長くなるため、短いパスにチェックアウトしてください。Blender 4.5.17 LTS、uv、日本語フォントを用意します。Noto Sans JP、メイリオ、游ゴシックを検索し、macOS ではヒラギノも使えます。フォントを固定する場合は `RJNW_SIGN_FONT` にフォントファイルの絶対パスを設定します。フォントによって看板の字形と三角形数が変わります。

```powershell
$env:BLENDER_BIN = "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe"
$env:PYTHONUTF8 = "1"
$run = "m1"
$facilities = "jetway","terminal","tower","cargo","garage","hangar","power","rescue"
foreach ($f in $facilities) {
    uv run --with numpy --with zstandard python -c "import sys; from airports.RJNW.scenery._common.workflow import run; run(sys.argv[1], sys.argv[2], review=False)" "airports/RJNW/scenery/$f/build.py" "$run-$f"
    if ($LASTEXITCODE) { throw "Build failed for $f" }
}
```

各回で未使用の `$run` を指定します。`airports/RJNW/work/<run>-<facility>` にモデル、画像、全 LOD の検査結果、編集試験用コピー、標準 glTF、両シミュレーター用の画像を生成します。`review=False` を外すと確認画像も作成します。Python から指定した `run(..., blender=...)` は旅客棟のベイクを含めて環境変数より優先されます。

## シミュレーター向けの書き出し

Blender 4.5 のユーザー環境に XPlane2Blender 4.4.0 と Asobo 5.4.7 を用意し、XPlane2Blender を有効にします。SDK 1.5.7 付属の Asobo には [Blender 4.5 用の互換修正](../ROMY/scenery/smoke_test/README.md#windows-での再現手順) が必要です。書き出し時はユーザー設定を読み込みます。

```powershell
foreach ($f in $facilities) {
    $d = "airports/RJNW/work/$run-$f"
    $s = "airports/RJNW/scenery/$f"
    if ($f -eq "jetway") {
        uv run python "$s/export_xp12_movable.py" $d
        if ($LASTEXITCODE) { throw "OBJ8 failed for $f" }
        & $env:BLENDER_BIN -b --python-exit-code 1 -P "$s/export_msfs_movable.py" -- $d --official
    } else {
        $asset = (Get-Content -Raw -Encoding UTF8 "$s/manifest.json" | ConvertFrom-Json).asset
        uv run python targets/xplane12/scaffold.py $d "$s/manifest.json"
        if ($LASTEXITCODE) { throw "Scaffold failed for $f" }
        & $env:BLENDER_BIN -b "$d/$asset.blend" --python-exit-code 1 -P targets/xplane12/export_obj.py
        if ($LASTEXITCODE) { throw "OBJ8 failed for $f" }
        & $env:BLENDER_BIN -b "$d/$asset.blend" --python-exit-code 1 -P targets/msfs2024/export_gltf.py -- "$s/manifest.json"
    }
    if ($LASTEXITCODE) { throw "MSFS export failed for $f" }
}
```

単一アトラスの静止モデルは XPlane2Blender、複数材質の静止モデルと[可動搭乗橋](scenery/jetway/README.md)は専用の OBJ8 出力を使います。MSFS 向けの法線は生成時に `pack_textures.py --flip-normal-y` で一度変換します。搭乗橋の公式出力では DirectX 宣言、ボーンとスキン、8アクション、ノード ID、画像のバイト一致、TextureLib の XML を確認します。
