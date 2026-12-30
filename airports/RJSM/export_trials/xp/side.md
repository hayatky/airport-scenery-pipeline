# XP 歩道の再試験

対照は windows-integrated-xp01 の有効な B（join01、柱列除外あり）。B-invalid と既定Aは使わない。旧5パックと同時導入しない。停止中の select_pack.py と column-xp02 の全下位照合、5行の優先順位指定、実ログ確認、終了時の撤去・復元は windows.md に従う。柱Aに戻った場合は別条件として記録。全体の性能試験は別途指示があるときだけ実施する。

日180、03 UTC、晴天40 sm、水平65°、2560×1440、機体灯なし。夜は12 UTC。主棟の接地基準は前回28.234 m。east/views.json と side-views.json はカメラ用。前回と同じ機体・補正手順で実カメラ座標、姿勢、UTC、視程を読み戻す。機体の位置に目の座標を代入しない。地形読み込み後に同名PNG・JSONを保存し、ずれや遮蔽を記録する。

1. B/gap/check-level-1〜3 と check-under-1〜3 の target_eye / target を再現。東から西へY −19.93、−19.18、−18.43 mの順、目はX34.3 m、相対Z＋0.05と−0.15 m。脚の左右も確認。eastの15視点はB/mainと合わせ、edgeの両方向は前後15 cmでも比較。透け、下端露出、ちらつき、遮蔽を別々に記録。機体高度の推定差を隙間寸法に読み替えない。
2. side-views.json の side-corner、side-low、side-along で東南角を両方向から確認。低位置が路面下なら目と注視点を同量ずつ路面上まで上げ、補正量を記録する。side-road と side-west は長辺の中央寄り・西寄り。長辺全幅を移動し、露出・重なり・ちらつき・夜の発光を確認。low- の3点とfront- の3点で低い位置と人目線から両入口、勾配、点字を確認。新規視点は前回同一画角の実測なし。追加起動は指示時のみ。上面のめくれ、下面からの車道の見通し、光の筋があれば保留。歩行の判定は別途行う。
3. eastのup中央と左右、door、arrival、walk、feet、forecourt-views.json の air-bus-road、air-bus-walk、air-roof-end、air-lane-east / west と夜の対応視点を前回と照合。上屋と庇、脚金具、車寄せ破線、標柱、車両、正面入口を確認。replay.json の curb-day / night、front、wall-day / night で既定白柱、閉扉と漏光を確認。
