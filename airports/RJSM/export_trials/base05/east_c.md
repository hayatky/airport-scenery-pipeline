# XP East C 単独比較、実機は別指示後のみ

停止時にREADYとSHA256SUMSのSHA、全行、全下位2件の順序とSHA、民間31件を確認。一覧とiniを退避。A/B・他の基地試験と排他。C.zipを空展開し次を実行。
~~~powershell
uv run --no-project python -B check_single.py C $expanded $globalDump $meshDump
if ($LASTEXITCODE) {throw 'STOP'}
~~~
逆変換でBと同じ配置1・exclude_fac 1のみ。RJSM_B05_EastTrialだけ民間5件直下、Global Airportsより上。XPルートでも同じ照合、iniと実ログを確認。異常時中止。終了時は試験分だけ撤去しini・一覧・民間31件を復元照合。

日180晴天無雪、03:00 UTC、2560×1440、水平65°。views.json はARP東北m・AGL m・真方位・下向き正の俯角。BのeastTop、SE、SE450/500/550と同条件で屋根の点列と濃淡を比較。480〜520の追加4点は補間。450→550の連続移動と静止は別記録。12:00 UTCのSEとeastTopで夜間の暗さも確認。

昼のeastRearE・eastRearWはxp-east-lamps01と同じ。中央棟より手前の各1本で脚と壁の間の舗装、軒との交差、灯具を確認。Bでの原点から軒までの余裕は西0.177 m、東0.315 m。脚半径や位置ずれは未確定。影と実体を区別し、視点の読戻しも保存。東の低い壁と草地、6張出しと舗装、道路・木2本・周囲の棟と灯火の維持を照合。
