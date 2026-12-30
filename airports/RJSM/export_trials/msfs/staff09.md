# Staff09 単独比較専用

本命と同時導入不可。試験指示後のみ。新規のローカル作業先 $patch、公式変換済み統合プロジェクト $base、同じ試験の $reference（Noto は noto-sources.json、旧統合は sources.json）、対応する展開済み tools を $tools とする。絶対パスで指定。元のプロジェクトとPackagesは保存する。

~~~powershell
Set-Location $patch
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash $p).Hash -ne $h) {throw $p} }
& $blender -b --factory-startup --python-exit-code 1 -P "$patch/delta/export_projected.py"
if ($LASTEXITCODE) {throw 'official'}
Set-Location $tools
$dest = "$patch/project-staff09"
& $uv run --no-project python -B -c "import sys,runpy;sys.argv=sys.argv[1:];sys.path.insert(0,sys.argv.pop(1));runpy.run_path(sys.argv[0],run_name='__main__')" "$patch/staff09.py" $patch stage $base $reference $dest
if ($LASTEXITCODE) {throw 'stage'}
& $uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 $dest
if ($LASTEXITCODE) {throw 'SDK'}
~~~

投影39、立体232、灯柱9。アスファルトを共有、StaffLotは同じGUIDで1件、StaffEdgeは追加1件。SDK2回一致、警告エラー0、KTX2は72枚を確認し、元の69枚と照合。staffTop、staffEast2、staffW1を昼夜同位置で撮影。西端の直線、白い車画像との境界、ミップ切替の点滅や割れを比較。終了後に撤去・設定復元。実機判定までは採用しない。
