# XP Gable D 単独。実機は別指示後のみ

停止中にREADYとSHA256SUMSのSHAと全行、全下位2タイルの順序・SHAを照合。iniと一覧・民間31件を退避。旧A/B/C、Arc、East、統合とは排他。D.zipを空展開し次を実行。
~~~powershell
uv run --no-project python -B check_single.py D $expanded $globalDump $meshDump
if ($LASTEXITCODE) {throw 'STOP'}
~~~
逆変換でCと同一のexclude_fac 1、配置1のみ。RJSM_B05_GableTrialのみ民間5件直下、Global Airportsより上。XPルートでも再照合、iniと実ログを確認。不一致なら中止。終了後は追加分のみ撤去しini・一覧・民間31件を復元照合。

日180晴天無雪、水平65°、2560×1440。03:00 UTCにCのgableLeftAlong・sideE・sideEhigh・gableTopを優先。tipFrontAbove/Belowは左手前、tipRearAbove/Belowは左奥。灯具高12.2 m仮定、俯角負は見上げ。両方の脚・腕・先端と壁、破風、軒との空隙を確認。原点から破風まで水平0.696/1.131 m、屋根端Xまで0.731/1.166 m。灯具の寸法と実接触は未確認。遮蔽時は視点移動量を記録。右側と車列・舗装・低棟・標示維持も確認。
Cと同じSW・SW-high・gableFront・gableRearとangle450〜550で点列の再発、棟上6件、接地、左端の変形を比較。静止と連続移動は区別。10:30 UTC薄暮と12:00 UTC夜のSW、poleE/W、gableFrontで照射と欠落も確認。
