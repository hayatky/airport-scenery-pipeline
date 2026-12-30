# B48 Noto v2 試験専用

旧統合のSDK合格済み project-integrated を $src とする。元作業先を変更しない。NAS の本資料を未使用先 $patch へコピー。$src、$patch、Blender 4.5.17 の $blender、$uv は絶対パス。シム停止中。旧Packagesは流用しない。

~~~powershell
Set-Location $patch
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash $p).Hash -ne $h) {throw $p} }
$term = "$patch/input/terminal"
$dest = "$patch/project-noto"
Set-Location "$patch/input/tools"
& $blender -b --factory-startup --python-exit-code 1 -P check_b.py '--' $term
if ($LASTEXITCODE) { throw 'preflight' }
& $blender -b --factory-startup --python-exit-code 1 "$term/RJSM_Terminal.blend" -P targets/msfs2024/export_gltf.py '--' "$term/manifest.json"
if ($LASTEXITCODE) { throw 'official' }
& $uv run --no-project python -B airports/RJSM/export_lod_counts.py "$term/official/RJSM_Terminal"
if ($LASTEXITCODE) { throw 'LOD' }
& $uv run --no-project python -B "$patch/noto04.py" stage $src $dest
if ($LASTEXITCODE) { throw 'assembly' }
& $uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 $dest
if ($LASTEXITCODE) { throw 'SDK' }
& $uv run --no-project python -B "$patch/noto04.py" audit $dest
if ($LASTEXITCODE) { throw 'audit' }
~~~

同名旧パックと排他。旧315件と配置SHA照合、主棟4 LODのみ再変換。111406、32134、4866、594三角形。38投影、232立体、9灯、Staff09なし。SDK2回一致、警告・エラー0、144件、69 KTX2中Trim ALBDとEMISのみ変更。差異時は停止しログを保存。

試験指示時のみ旧統合と同じ退避・復元、Gate 1、日363、03／12 UTC、晴天。全駐機80件、既定橋、道路側とエプロン側の立体文字、案内表示の昼夜、斜視、LODで欠け、反射、漏光を照合。確認後は追加分のみ撤去し設定・ログ・一覧を照合。verification.json、noto-sources.jsonと試験したPackages直下のrjsm-b48-native-m06-g07だけを含むZIP、相対SHAを新規先へ返す。
