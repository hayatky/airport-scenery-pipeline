# integrated-xp-lit03　赤い歩道のLITだけを比較する

柱Bのみ。旧候補を同時に入れない。停止中に新規先へコピーし、SHA256SUMS全行とREADY（candidate.zipのSHA-256）を照合。初回HEIGHTS差など下位タイル検査が止まれば起動せずログを残す。検査・DSFを緩めない。起動は試験指示時のみ。

## 撮影と判定

1. 基準はwindows-integrated-xp-west03-guard/B/side。Gate 2 B738、機体灯消灯、日180、晴天40 sm、水平65°、2560×1440、03／12 UTC。基準28.234 m。同名JSONから目位置・姿勢を再現し、時刻、視程、画角、位置・姿勢を読み戻す。昼夜別の原寸PNGとJSONを保存。露出が安定後に左を基準、右をlit03として同じ倍率で比較する。
2. 真上のgrade-paving、grade-top、grade-old（X−23／−18／−13、Y約−18.90、Z約2.80／2.89／2.80 m）を昼夜で撮影。topは統合Bの記録を使う。pavingとoldは統合Bの記録がないのでwindows-integrated-xp-west03/B/side の同名-day／-nightを使い、歩道だけの補助比較と明記する。マット等は比較に含めない。
3. grade-across-night は画面の左右を分け、点字延長上の暗い筋とその両隣の赤舗装を同じ範囲で比較する。grade-fromW-night、grade-fromE-nightも両方向から確認。筋と周囲の輝度差、周囲全体の暗化、細い舗装目地を区別。昼は同じ4視点で目地・色・点字の見え方を確認する。
4. 統合Bのfront-west／front-east、depart／arrivalの近接・左右斜視で敷居、マット、点字、柱・看板への色移りや反射を比較。westwide、westline、westjoin、westback、run-33・30・27・24・21・18の昼夜で西端の白縁、柱脚、扉下と斜めの消失を確認。判別できない遠景は未判定。停止後に撤去・復元照合する。
