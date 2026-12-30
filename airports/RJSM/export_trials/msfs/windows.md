# MS03 P1と計測後主棟の統合B　同一起動での比較

**B46固定入力。まずconversion.mdで公式変換とSDK検査を行い、合格後のみ統合1件を試験する。** MS02、P1単独、P2、進入路、旧主棟、計測物、追加灯、Editorを併用しない。地表単独の比較は既存のMS02 P1記録を対照に使う。今回の差には主棟も含まれる。

## 起動前

- 設定・ログ・Communityを退避し、既定Aと同じ追加パック・自動起動条件を照合。計測物・旧固定通路なしを全LODで確認。主棟公式変換とP1変換は別プロセスで実行し、同じプロジェクトに集約する。P1は公式拡張を初期無効にしたBlender 4.5.17で標準GLB47件を先読みし、Asobo有効化後に1件ずつ変換する。
- 投影27面はProjectedMesh要素から抽出する。P1Marginは立体配置より後にある。RJSM_F02_P1Margin_asphalt と RJSM_F02_Loop_asphalt のALBD・COMP・NORMが同じ3画像を参照し、旧margin画像がないこと。P1の37 PNGと画像XML、DirectX法線、UV反復8 m、接線、32モデル・47 glTF、立体227件、投影185° AGL 0を照合。主棟分は別集計。参照欠損や重複時は停止。
- 新規統合プロジェクトだけをSDKで2回ビルドし、ログ、KTX2、layoutとハッシュ一致を確認。合格した1パックのみ一時使用。駐機80件全項目と既定橋、サービスを確認。

## 1　先に性能Bを取得

対照は windows-ground-ms02-p1/performance-A（既定のみ）。methods.txt と before/after.json・画像を参照。Desktop-X670、MSFS 1.9.37.0、RTX 5090、621.24、最大化2560×1369、Terrain 400、Objects 200、DLSS Balanced、Reflex ON、DLSSG 3、VSync 1、上限120。晴天、日363、交通・マルチオフ、オンライン状態維持。737 MAX BBJ、カメラ2、既定ズーム、40.69734／141.38791、MSL 425 m、真185°、俯角79.5°、バンク0。UTC 03:00:55.91を目標に前後の記録を保存。固定・非ポーズで暖機60秒＋10秒×3、測定中の撮影・移動・他の測定は禁止。

performance01展開先で既定A.jsonのコピーと新規B出力先を指定。$packには主棟とMS03を識別できる実際の構成IDを設定し、別途ハッシュも保存する。
~~~powershell
uv run --offline --no-python-downloads --no-project python -E -S -m airports.RJSM.export_performance sample msfs msfs-terminal-day-1 $pack B.json
if ($LASTEXITCODE) { throw 'B incomplete' }
uv run --offline --no-python-downloads --no-project python -E -S -m airports.RJSM.export_performance compare A.json B.json
~~~
Aは83.07 FPS（区間中央値82.93〜83.98）。通知間隔p95の代表13.37 ms。表示FPSとは区別する。時刻差60秒超、設定差、欠測、読込継続時は性能判定を保留し、外周検査は継続。再測定が必要ならA/Bを一組で行う。

## 2　同じ起動中に高度と外周を記録

windows-ground-ms02-p1 のbase、p1、repeatの各JSON・altitudes.csvと位置姿勢、UTCを合わせる。真005°、バンク0。各地点で移動後0/10/30/60秒に実日時・経過秒・Zulu・位置姿勢・MSL・AGL・GROUND ALTITUDEを保存。画像は10/30/60秒。表の対照は60秒の機体直下の取得値。

|地点|緯度・経度|MSL m・俯角|既定→MS02 P1（m）|
|---|---|---|---|
|top|40.695480, 141.387160|419・79.5°|38.5962→35.6191|
|border-w|40.695850, 141.386490|110・79°|40.4974→32.0414|
|p1|40.69604157, 141.38722520|419・79.5°|32.0653→32.0653|
|P2Gate|40.695129483, 141.388736618|419・79.5°|39.7779→40.8705|

P2Gateは外部対照のみ。新しい投影範囲と各点を公式変換後に再照合。樹冠差はunder-vertical-4、gate-canopy-4等で確認し、取得値だけから地盤高を決めない。

同名の補助視点は元のJSONに従い移動4秒後に撮る。南のborder-s-4・margin-4で斜めに切れた車と台形の色差、西のwest-4・far-west-4で隣棟脇の車・路肩・色の帯、border-e-4で既定道路への張り出しと段差を確認。cross-4・arrival-4・walk-4で両横断帯と主棟歩道の連続性・点字の重複、tree-4・trunk-low-4で到着側の幹・影・柵を確認。車体切断・道路侵入・段差が残れば外周採用は保留。主棟の近接・夜景は昼の取得後に行う。終了後に撤去・設定復元・一覧照合。差の原因を分離できない場合は単独再試験を別途判断する。
