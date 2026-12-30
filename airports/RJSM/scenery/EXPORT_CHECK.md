# 三沢の静的建物を両シムで試す手順

2026-12-30 01:47〜01:50 JST、Mac、GPT-6.3 Astra Medium、作業識別子 RJSM-20261230-0146 / smoke02。使用量は不明。長時間のレンダー待ちなし。実機は両方とも未検証。

## 疎通試験

リポジトリのルートで実行する。DSFTool は手元の実行ファイルを指定する。利用済みの実行名は再使用できない。

```sh
DSF=airports/ROMY/work/release-v050/DSFTool
uv run python -m airports.RJSM.export_candidate smoke03 --smoke --dsftool "$DSF"
```

試験には共通の build_smoke_asset.py とリポジトリ内の校正用アトラス生成処理を使用。Gateway、他作者の作品、シム付属データの抽出物は使っていない。空港標点に仮置きしたため実機への配置は禁止。NAS には照合ファイルのみ。両端末で読み戻し済み。

- Blender 5.3.1 で全4 LOD の inspect_asset を実行し、エラー・警告なし。順に 120、96、84、36 三角形。初回 smoke01 の RJSM_Probe.png で上向きの矢印と下部の発光帯を目視。暗い試写でガラス越しの室内は判定できない。
- XP12 は同じ校正画像を外装とガラス用に分け、OBJ8 を2個作成。DSFTool で +40+141.dsf を逆変換し、両方とも緯度 40.703055381、経度 141.368333238、真方位 237.495079°。指定は 40.703055556、141.368333333、237.5°。除外なし。
- MSFS は単一アトラスの標準 glTF で試験用にステージした。実頂点数 240、192、168、72、プリミティブ数 10、8、7、3。全てに接線・法線・UV あり。外装の NORM の G は全画素で 255 − 元の G。配置 XML は 57.5°。実機での凹凸や公式出力は未確認。
- 証跡は work/export/smoke02 の commands.log、qa.json、xp/decoded.txt、report.json、staging.json、transfer/。ZIP 内40ファイルの SHA-256 を読み戻して照合。実機候補の NAS 転送は未実施。
- uv run --no-project python tools/check_airports.py と uv run pytest（220件）は成功。uv run ruff check . と uv run ruff format --check . は編集中の terminal/build.py、terminal/surfaces.py で失敗。出力用の export*.py は両検査成功。

## 旅客棟の候補

建築担当の4段階の LOD、相対パスの textures/ または source/、配置担当と照合した施設の manifest.json が必要。LOD0 だけの試作は未対応。複数材質の静的建物1棟に限る。配置先、固定 GUID、各 LOD の材質、発光倍率を事前に照合する。実モデルでは XML は配置確認専用。標準 glTF と公式出力を混ぜない。

```sh
uv run python -m airports.RJSM.export_candidate terminal01 --input "$MODEL_DIR" \
  --manifest "$MANIFEST" --dsftool "$DSF" --notes "$CHANGES_AND_TESTS"
```

共有対象に選んだ候補だけ、新しい実行名で上記に --share "$SHARE" を加える。SHARE は両マーカーのある NAS 専用フォルダ。変更座標、除外、試験条件は notes に記録。転送後のハッシュ照合に成功した場合のみ READY が置かれる。実機担当に一度通知する。Windows 担当は READY と ZIP の SHA-256、展開したファイル全件と files.json を照合し、新規作業先で同じコミットの共通ツールを使う。Blender のバージョン差で読めなければ互換環境で再生成し QA と寸法を再照合する。

```powershell
# $w は展開先、$project は未使用パス。$blender は Asobo 対応の実行ファイル。
$uv = "$env:USERPROFILE\.local\bin\uv.exe"
$m = "$w\manifest.json"
$asset = (Get-Content -Raw $m | ConvertFrom-Json).asset
& $blender -b "$w\$asset.blend" --python-exit-code 1 -P targets/msfs2024/export_gltf.py -- $m
if ($LASTEXITCODE) { throw 'Exporter failed' }
& $uv run python -m targets.msfs2024.bundle $project --icao RJSM --asset $w $m --package rjsm-misawa --title "RJSM Misawa" --creator RJSM
if ($LASTEXITCODE) { throw 'Bundle failed' }
& $uv run python -m tools.sim_capture.msfs2024 $project
```

公式 glTF の接線、DirectX 法線、ガラス、発光、GUID を確認し、SDK の2回のビルドで警告・エラーなし、ファイル一致、KTX2 と layout の照合を確認。XP は xp/Custom Scenery/RJSM_Misawa を Global Airports より上へ。両シムとも停止中に既存パックと設定を退避し、配置後と復元後のハッシュを照合する。

既定状態を先に撮影する。XP は建物とファサードの始点を調べ、置換箇所に限定して除外する。MSFS は建物の反時計回りポリゴンと必要最小限の矩形だけを検討する。空港定義、地形、灯火、搭乗橋、駐機場は維持。GSX と既定サービスの走行・待機・接続を各スポットで確認するまで独自車両や専用プロファイルは追加しない。操縦席と人目線の昼夜、接地、重複、遠景、読み込みログ、性能、復元を記録する。

## 2026-12-30 01:54:42〜01:56:10 JST　terminal-f01

Mac、GPT-6.3 Astra Medium。長時間レンダー待ちなし、使用量不明。実モデル f の既定建物重複診断用。NAS の RJSM-20261230-0146/terminal-f01 に転送し、全10ファイルと candidate.zip 内38件の SHA-256 を再読込照合後に READY を作成。ZIP は 16d56a9e4af6209ed32191f9d6f5f979e38028b858d7b648c0c6502996017e34。Windows 操作なし。西側・道路側・可動部は未制作。除外なし。

上記の export_candidate に --input airports/RJSM/work/terminal/f、--manifest airports/RJSM/scenery/terminal/manifest.json を指定。全4 LOD strict QA 合格。標準 glTF を stage_model で確認し、work/export/terminal-f01/verify.py で OBJ8 の描画インデックスと glTF バッファを照合。通路床は LOD0〜2 で (22,15,4.5) から (22,45,4.5) m、LOD3 は仕上げを省略しスラブ上面 4.47 m。主棟中心は DSF 逆変換で 40.696501869, 141.387776808、4.998856°、MSFS 配置 XML は 40.696502, 141.387777、185°、AGL 0。既定 XP 支点との概算差は東4.29 m、南0.72 m（NAS の baseline/baseline.txt と比較）。実機接地・干渉・公式変換・SDK は未検証。

## 2026-12-30 01:56〜01:58 JST　f01 の除外試験（Mac 内のみ）

GPT-6.3 Astra Medium、使用量不明、長時間待ちなし。既存の terminal-f01 に変更なし。標準では両方とも除外なし。次の例では両方を有効化し、不要な方のオプションを省く。入力 CSV は XP12 12.4.4-r2 の比較用抜粋。生成した設定もローカル試験専用。

```sh
uv run python -m airports.RJSM.export_exclusions f01-next --dsftool "$DSF" \
  --xp-facades airports/RJSM/work/export/survey01/xp-fac.csv --msfs-building
```

- work/export/f01-xp、f01-ms、f01-both の3通りを生成。DSFTool で逆変換し、除外以外の DSF 配置・プロパティ、OBJ と画像8件の SHA-256、MSFS の配置属性が f01 と一致。apt.dat なし。MSFS は候補の manifest.json を bundle に渡す。placement.xml は scene_xml の確認用で SDK 未検証。
- XP は主棟の屋上設備1、スラブ2、階層1、地上階1、高層部2の始点を中心に東西約1.01 m、南北約1.11 m の exclude_fac のみ。既定の固定通路、倉庫、貨物、フェンス等の残り12始点は対象外。抜粋外の全始点は未照合。ファサード単位で消えるため試作のない西側や道路側の欠落、既定固定通路と自作通路の二重表示を真上と地表で確認する。投光器・標識・灯火は昼夜で比較。
- MSFS は f01 の基礎内の X=-9〜24、Y=6〜14 m の反時計回りポリゴンのみ。Detected / OSM / MS Buildings に限定。既定の提供元・建物種別・基準点を Editor で特定するまでライブラリ除外や空港変更は保留。建物全体が消える可能性や除外が効かない可能性がある。
- XP の既定支点を主棟座標に換算すると概算 (17.65,45.33) m。最後の5 m だけで合わせると約39.2°折れる。開口を固定し末端側15 mを約15.8°振る案を優先比較する。全長を振る場合は約8.2°。既定固定通路の扱い、支点高、接続向き、格納・伸長中の翼端、支柱、GSX 等の動線を確認するまで変更しない。MSFS は独自に支点を測る。
- 全空港 check/plan、pytest 220件、出力担当3ファイルの Ruff 検査・整形確認は成功。全体 Ruff は ground と terminal の編集中4ファイルに指摘。ログは work/export/survey01。

## 2026-12-30 01:58 JST　terminal-f01-xp-excl（XP12 診断のみ）

Mac、GPT-6.3 Astra Medium、長時間待ちなし。NAS の RJSM-20261230-0146/terminal-f01-xp-excl へ新規転送。ZIP の SHA-256 は 011f8427154cbffdde012c14fe7f5a8ef08e80455370fc56bf28f45ca2fa6452。読み戻しで38件中37件は f01 と同一、変更は +40+141.dsf のみ。DSFTool の出力元パスコメントを除き差は exclude_fac 7行。元候補の12ファイルは転送前後でハッシュ一致。再生成用 xp-manifest.json は ZIP 横。MSFS は除外なし、実機検証待ち。

既定 Jetway_1_solid.fac 始点は緯度40.696603914、経度141.388000687。baseline/xp-fac.csv の他18始点で最寄りは柵の約11.51 m 先。小矩形で始点のみ選別できる見込み。ただし CSV は全ノードや壁種別を含まず、apt.dat 1500 の存在のみでは可動部の独立表示は判定できない。次回は該当 DSF の完全なポリゴン、ライブラリ参照と壁属性を確認し、この始点だけを除いた別試験で支柱・キャブ・可動部の表示と初回接続を判定する。今回の候補にはこの除外を含めない。
