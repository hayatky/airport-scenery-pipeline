# MSFS 水色棟 Aのみ、診断専用

停止中に別先でREADYとSHA256SUMS、全行を照合。目印、Arc、West、他の追加分とは併用不可。既存の民間144件と一覧を退避・照合。
~~~powershell
uv run --no-project --with pillow python -B -m tools.sim_capture.arc_a A
if ($LASTEXITCODE) {throw 'STOP'}
~~~
SDK2回一致、警告エラーなし、KTX2 0、sceneのみ。建物3属性のPolygon 1件、1 m四方のみ。目印・配置・空港定義なし。
別途承認後のみA/Packages/rjsm-b05-blue-aを追加。windows-msAのtower-day、windows-markersのfitCenterとclearLeft、clearRight、clearRear相当を晴天日181 03:00 UTC同ズームで撮影。マーカーは置かない。水色棟の壁と屋根のみ消え、大屋根2件、草地、舗装、灯火、植生、道路、民間側と駐機80件、既定機能を維持できるか。対象残留・周囲の変化・不明なら中止。拡大やB追加なし。停止後はAだけ撤去し一覧と民間144件を復元照合。

views.json は撮影目標（ARP東北m、AGL m、真方位・俯角°、負は見上げ）。blueTopで撤去後に残る色・影と舗装境、blueLeft/RightとblueRearで左右の屋根・壁、blueLowとblueEaveで路面の段差・草地・軒下を確認。自由カメラ入力値は視点実測値ではない。遮蔽時は位置と変更量を記録。

ms-blue-a03専用。旧a02の先行ビルドを流用せず空の新規先で実行。検査モジュール名はarc_aのまま、対象名はビルド前と生成後ともrjsm-b05-blue-aだけ。旧Arc・他パックは拒否する。
