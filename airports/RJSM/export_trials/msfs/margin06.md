# B47＋margin06　P1路肩だけの差分試験

検査済みのB47＋MS04-full（6390051d04da）の作業先を $old とする。旧inputとfiles.json、toolsを使う。B48・MS05・MS06・P1単独は使わない。進入路とP2はMS04-fullのまま。シム停止中に設定・ログ・Community一覧を退避し、SDK中のexe.xml、VFSTimings.csvの更新も区別する。旧パックは同時に導入しない。

## 変換と検査

新規先 $patch に資料をコピーし、SHA256SUMS全行とREADY（candidate.zipのSHA-256）を確認する。candidate.zip は $patch/input へ展開。files.jsonの7件を照合し、新しいフォルダで作業。旧inputは変更しない。$blender は4.5.17、$uvは既設の実行ファイル。Asobo拡張の初期状態は無効。標準GLBを1件読み込み後に公式拡張を有効にする。

~~~powershell
$inputDir = Join-Path $patch input
$dest = Join-Path $patch project-margin06
Set-Location (Join-Path $old tools)
& $blender -b --factory-startup --python-exit-code 1 -P "$inputDir/export_projected.py"
if ($LASTEXITCODE) { throw 'P1Margin official' }
& $uv run --no-project python -B -c "import sys,runpy;sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')" "$patch/stage_margin.py" "$old/input" $inputDir $dest
if ($LASTEXITCODE) { throw 'B47 MS04-full reuse' }
& $uv run --no-project --with pillow python -B -m tools.sim_capture.msfs2024 $dest
if ($LASTEXITCODE) { throw 'SDK audit' }
~~~

元209件を照合し、旧69 glTFのうち主棟を含む68件を維持。P1MarginのglTF・bin、専用画像3枚と各画像XMLだけを入れ替える。旧入力に差や欠落があれば中止。投影41、立体234＋主棟、配置XML・建物除外・空港定義はMS04-fullと同じ。SDK2回一致、警告・エラー0、BGL 2件、KTX2 66、layoutを確認。旧SDK出力と比較し、配置BGLや路肩以外の画像に差があれば記録する。

## 同条件の比較

実機指示時のみ rjsm-b47-margin06 を単独導入。windows-terminal-b47-ms04-full/bridge の同名PNG・JSONで比較。BBJ、日363、晴天03／12 UTC、2560×1369。FreeCamは操作入力を合わせ、実際の視点差は路面標示で確認する。左MS04-full、右margin06。

- P1southern、P1curve、P1southClose、P1edgeS、P1swで白い車の画像が切れる位置、緑の切れ込み、縁石の曲がりと路肩の色差を近接・斜視で確認。最大後退約0.52 mは設計値。既定画像を改変していない。
- P1western、P1edgeW、P1westCloseで西の細帯が再発していないか、白い車が残るかを確認。P1all、P1front昼夜、進入路北接合と周回路で穴・重複・点滅、両横断帯、点字、樹木と影、柵、駐機80件を確認。車線内の幹とP2無延長は従来の比較条件。判定対象を混ぜない。
- 正常終了後に今回のパックだけ撤去し、退避設定・ログとCommunity一覧を復元照合する。
