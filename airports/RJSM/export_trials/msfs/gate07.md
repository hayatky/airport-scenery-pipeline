# B47＋gate07　P2入口と通路だけの差分試験

検査済みのB47＋MS04-full（6390051d04da）の作業先を $old とする。旧inputとfiles.json、toolsを使う。B48・MS05・MS06・P1単独は使わない。進入路とP1はMS04-fullのまま。シム停止中に設定・ログ・Community一覧を退避し、SDK中のexe.xml、VFSTimings.csvの更新も区別する。旧パックは同時に導入しない。

## 変換と検査

新規先 $patch に資料をコピーし、SHA256SUMS全行とREADY（candidate.zipのSHA-256）を確認する。candidate.zip は $patch/input へ展開。files.jsonの11件を照合し、新しいフォルダで作業。旧inputは変更しない。$blender は4.5.17、$uvは既設の実行ファイル。Asobo拡張の初期状態は無効。標準GLBを2件読み込み後に公式拡張を有効にする。

~~~powershell
$inputDir = Join-Path $patch input
$dest = Join-Path $patch project-gate07
Set-Location (Join-Path $old tools)
& $blender -b --factory-startup --python-exit-code 1 -P "$inputDir/export_projected.py"
if ($LASTEXITCODE) { throw 'Gate and aisles official' }
& $uv run --no-project python -B -c "import sys,runpy;sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')" "$patch/stage_gate.py" "$old/input" $inputDir $dest
if ($LASTEXITCODE) { throw 'B47 MS04-full reuse' }
& $uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 $dest
if ($LASTEXITCODE) { throw 'SDK audit' }
~~~

元209件と差分11件を照合。stage_margin.pyは参照検査用に同じ場所に置く。旧glTF 67件を維持し入口と通路のglTF・binのみ差替。既存asphalt画像とXMLは同一性を確認して再使用。edge07画像3件と各XMLを追加。投影41、立体234＋主棟、配置XML・建物除外は元のまま。SDK2回一致、警告・エラー0、BGL 2件、KTX2 69、layout確認。旧パッケージの出力先が異なる場合は実際の場所を使う。

~~~powershell
& $uv run --no-project python -B "$patch/gate_size.py" "$old/input/project/Packages/rjsm-b47-ms04-full" "$dest/Packages/rjsm-b47-gate07" | Tee-Object "$patch/size.json"
if ($LASTEXITCODE) { throw 'SDK package comparison' }
~~~

パッケージ全体の実バイト差・追加KTX2各容量と合計・modelLib.BGLの差を記録。旧66画像と配置BGLの差異は要調査。旧出力がなければ新出力の容量だけ記録し差は未測定。PNG容量をSDK容量やGPU使用量に換算しない。

## 実機指示時のみ

rjsm-b47-gate07だけを導入。windows-terminal-b47-ms04-full/bridge 同名PNG・JSONと左右比較。BBJ、日363、晴天03／12 UTC、2560×1369。FreeCam入力を合わせ、白線と排水でずれを記録。
- P2entryFix、P2junctionFix、P2zoom、P2drainで入口外端から内側1.85 mの砂利帯と通路の境界、V折返しの筋、透け・点滅、法線、色差を近接で確認。
- P2oblique、P2wide、P2top、P2publicTop、P2roadで斜め遠景、昼夜の色変化、既定公道との空きと門・排水を比較。公道へ延長なし。P1と進入路の車線内の幹はMS04のまま。駐機80件を確認し、終了後に今回のパックだけ撤去、設定・ログとCommunity一覧を復元照合。

共有COMPの末尾番号が異なる場合はPNGとXMLのSHA一致を条件に、新しい通路glTFの画像URIだけを既存名に合わせる。差異があれば停止。
