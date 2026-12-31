# MainGable 切妻の単独比較専用

民間144件を保持。Arc・West・地表・XPを含めない。A/Bは排他。新規ローカル先でSHAを照合し、Blender 4.5.17の公式変換とSDK検査を行う。元ファイルを保存しない。実機への追加は別途試験決定後。

~~~powershell
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash -LiteralPath $p -ErrorAction Stop).Hash -ne $h) {throw $p} }
$d=(Resolve-Path RJSM_B05MainGable).Path
& $blender -b --factory-startup --python-exit-code 1 "$d/RJSM_B05MainGable.blend" -P targets/msfs2024/export_gltf.py '--' "$d/manifest.json"
if ($LASTEXITCODE) {throw 'official'}
uv run --no-project --with pillow python -B -m tools.sim_capture.gable_a A
if ($LASTEXITCODE) {throw 'A'}
uv run --no-project python -B stage_gable.py
if ($LASTEXITCODE) {throw 'stage B'}
uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 project
if ($LASTEXITCODE) {throw 'SDK B'}
~~~

Aは中央40×20 mの建物属性だけ、KTX2 0。Bは同じPolygonと1棟、KTX2 4、4LOD 4368/1248/564/156。SDK各2回一致、警告エラー0、PASS trial B、各verification.jsonとcounts.jsonを記録。

1. 試験決定後、停止中にCommunity一覧・民間144件を照合。A/Packages/rjsm-b05-gable-aだけを追加。windows-ms-baseのSW-high、SWとSW-oblique、晴天日181、03:00 UTCで撮影。画面左側の赤い大屋根1棟だけが消え、通路を挟んだ右の低いWestとさらに右の大屋根、背後、車列、前面の柱、舗装、標示、駐機80件が保たれるか比較。不明、残存、周囲の欠落なら中止。
2. 停止してAだけを撤去、一覧と民間144件を復元照合。A合格後だけproject/Packages/rjsm-b05-gable01を追加。同条件と10:30 UTCに赤褐色切妻の勾配、入口側の向き、接地、隣棟間隔と車両の干渉を確認。撮影位置は近似。停止後は追加分だけ撤去し一覧と民間144件を再照合。
