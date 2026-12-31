# XP12 MainArc 単独置換試験専用

停止中にSHA256SUMSのSHA256をREADYと照合し、全行のSHA256も確認。既存ini・追加前一覧・民間5パック31件・下位タイルのSHAと順序をwindows-xp-baseと照合し、iniを退避。全下位+40+141を再確認（Global Airports、標準地形の順。追加分、欠落、差分あれば停止）。各ZIPを別の空フォルダに展開。Aは除外だけ、Bは同一除外＋ready02。両方とも同名で必ず排他。以下のAはB時にBへ変更。

~~~powershell
uv run --no-project python -B check_arc.py A $expanded $globalDump $meshDump
if ($LASTEXITCODE) {throw 'STOP'}
~~~

DSFToolで展開したDSFを逆変換しsim/exclude_fac 1件だけ、Aは配置0、BはMainArc 1件、他除外なしを確認。展開先Custom Scenery直下のRJSM_B05_ArcTrialだけを新規コピーし、上の検査で$expandedをXPルートに置換して再照合。民間5件の直下かつGlobal Airportsの上に追加し、起動前iniと実ログ確認。既存パック変更・上書き禁止。

Aを先に起動。windows-xp-base/views05.pyと同設定、日180・晴天無雪・2560×1440・水平65°・03:00 UTC、taxi、S、SE。taxiで既定暗い開口約840〜1395pxの棟だけが消え、向かって右の低い張出し・青枠の隣棟、左の抜け、背後、舗装・標示・灯火・付属物が保たれるか。残留部品も確認。異常・判断不能ならBに進まない。試作全幅約540px、試作扉約315px、既定全幅は未確定。

A終了後に追加分の一致を再確認して撤去し、ini復元。A合格後のみBを別起動し、同じ昼と10:30 UTC薄暮で曲面・奥行き・窓帯・接地・ちらつき・隣棟との隙間を比較。終了後も同様に試験パックだけ撤去しini・民間31件・一覧の復元を記録。配置は未採用。
