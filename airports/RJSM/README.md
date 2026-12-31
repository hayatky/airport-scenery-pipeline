# RJSM 三沢飛行場

初回（2026年12月30日01:46〜07:40 JST集計）に、XP12 12.4.4-r2の[XP01有効B](local-only/field-review/integrated-xp01/README.md)とMSFS 2024 1.9.37.0の[B46＋MS03](local-only/field-review/b46-ms03/README.md)を実機で比較しました。民航地区の一部に限り、配布物は未登録です。

[全域計画・初回の比較画像](PLAN.md) ｜ [試験候補・排他条件](scenery/TEST_MATRIX.md) ｜ [主棟の再生成](scenery/terminal/REPRODUCE.md)

## 再開するとき

### 第5回　周辺景観の追加候補

2026年12月31日07:07〜14:24 JST、実機確認と復元まで7時間17分。並行作業は重複計上せず、以後は集計です。民間区画169fd1aを維持し、XP12はArc D・Gable D・East C、MSFSはArc B・West Bで統合試験を行いました。[代表画像](work/base05/ground/local-only/board01/index.md)は静止画です。[10・28から駐機位置までの連続試験](work/base05/ground/integrated.md)は操作支援で両シムとも実施しました。地表は[両シムとも既定を維持](scenery/ground/base05/README.md)します。

[昼飛行の抜粋・基地地区ZIP単独の確認範囲](work/base05/ground/day13.md)を記録しました。単独のXP03・MS02は薄暮の移動撮影までで、飛行は民間との統合構成です。XP広角FPSの初回低下は4起動で再現せず、MSの主塔は水色棟が残り不採用です。MSのBowは統合時に表示され、起動差は原因未確定です。[採否表](work/base05/ground/coverage.md)で未確認事項を確認してください。追加候補は既存の民間ZIPに含みません。

**夜間28・初回**　[初回の記録](work/base05/ground/night01.md) ｜ [夜間比較画像](work/base05/ground/local-only/night01/RJSM-night28-first.jpg)。XPはGate 2で既存機と重なり、正常駐機は不成立です。橋は操作していません。MSFSは支援復旧で2回中断し、再配置せずGate 1に到達しました。既定橋の自動接続と操作後の退避を確認しました。

**夜間28・再試験**　[比較画像](work/base05/ground/local-only/night02/RJSM-night28-retry.jpg) ｜ [記録と判定範囲](work/base05/ground/night02.md)。XPはGate 2の約82 m手前で中断し、再開後は重複なく駐機しました。橋は3回目で伸長、4回目で退避しました。MSFSは進入からGate 1停止まで無中断で、既定橋の自動接続と退避を確認しました。両シムとも再配置はありません。

**次回の再開地点**　[公開候補3件のSHA-256](work/base05/final/SHA256SUMS)と[全域採否](work/base05/ground/coverage.md)から再開します。[XP03](work/base05/final/RJSM-base-xp.zip)はArc D・Gable D・East C、[MS02](work/base05/final/RJSM-base-msfs.zip)はArc B・West B、[編集用Blender](work/base05/final/RJSM-base-Blender.zip)はこの5例のみです。民間ZIPとは別で、未公開です。次の実機確認はGate 2の空きと記録処理を事前に確認し、XP夜間28の無中断到着を優先します。

### 第4回の公開準備

2026年12月30日21:40 JSTに開始し、31日00:28時点で実績は約2時間48分です。最終差分監査を含めると約2時間50分の見込みです。並行作業の重複計上、レンダー待ちの控除はありません。00:23:55に両シムの停止と復元を確認しました。正式公開・配布登録はしていません。

**再開地点**　XP最終候補のSHA-256は `81b404d71df54b53aa52f2aaa7b3ebf843be170fb6aa14aabf6076519ca75bb2` です。実機試験時のxp-zip02から日英READMEだけを変更し、残り42件は一致しました。

[ローカル候補3件のSHA-256](work/release04/final/SHA256SUMS)と[実行内容の比較](work/release04/audit/REPORT.md)から再開します。候補は [MSFS](work/release04/final/RJSM-msfs.zip)、[XP12](work/release04/final/RJSM-xp.zip)、[Blender](work/release04/final/RJSM-Blender.zip) です。[実機評価と電源の訂正](local-only/field-review/ground-r4/runtime/README.md)・[地表の入力一覧](local-only/field-review/ground-r4/README.md)を参照してください。

- **MSFSはB48＋[Sign05A](local-only/field-review/ground-r4/runtime/sign05a.jpg)、Native08の9灯配置、Margin06、Gate07無延長を採用。** Gate 1で初回接続・格納後、牽引車の連結を確認してから制動を解除し、約4.45 m後退しました。旧統合での約15 m前進とは条件が異なり原因未確定です。[地表](local-only/field-review/ground-r4/runtime/ground.jpg)では第1南と従業員西端の色差が残り、Staff09は保留です。第2の公道接続、夜の細部と全灯点灯は未判定です。
- **XPはlit03を含むzip02の実行構成と[既定の3バース](local-only/field-review/ground-r4/runtime/stands.jpg)を維持。** [到着試験](local-only/field-review/ground-r4/runtime/xp-arrival.jpg)は初回胴体接地後、再進入からGate 2まで走行し、橋は3回目に接続しました。前回の電池0は参照先の誤りで、当時の電源は未判定です。
- **XPのGate 2からの連続出発は未成立です。** 電源ONを確認した別試験で既定のみ・追加後とも「No pushback service available」となり、牽引車は連結しませんでした。別起動でエプロンへ1回だけ約86 m位置変更し、そこからA8・A5経由で滑走路28を離陸しました。

### 第3回終了時の採用構成

2026年12月30日17:26 JST開始。21:13:16に実機環境を復元し、記録を含めて約3時間50分で終了しました。並行作業は重複計上せず、レンダー待ちの控除はありません。

- **MSFS 2024** は[最終統合B](local-only/field-review/b48-native-m06-g07/README.md)のB48＋Margin06＋Gate07無延長＋Native08を採用。進入路は既定道路を使い、従業員区画・東西ヤードと灯柱9基を維持します。[復元手順](local-only/resume-b48-native-m06-g07/README.md)を参照してください。
- **XP12** は[west03＋guard](export_trials/xp/west_guard_resume.md)を維持。lit03は第3回時点では再検査不一致で保留し、第4回に採用しました。Gate 2のB738を既定AのみでCold & Darkから試したところ、初回は120秒後も未接続、2回目は先端下降、3回目の18秒後に左前扉へ到達し、4回目に退避しました。必要回数は未確定です。

第3回終了時の優先事項はXPの再検査不一致と初回接続、MSFSの第2公道端・夜間・従業員区画西端、両シムの共存・性能検証の順です。[第3回の実機記録](PLAN.md#第3回の終了記録)と[次回の優先順位](PLAN.md#次回の優先順位)を参照してください。

### 第2回までの記録

第2回は同日09:26〜11:26頃の約2時間です。並行作業は重複計上せず、レンダリング待ちの控除はありません。**XPはwest03＋guard統合Bの歩道と入口マットを採用しました。** 再開時は[統合入力の復元手順](export_trials/xp/west_guard_resume.md)を使い、単独候補を重ねません。MSFSは車線内の幹が残ったため**MS05を不採用**とし、進入路と第2は引き続き保留します。

|候補|初回の結果と今回の判定箇所|
|---|---|
|XP [west03＋guard統合B](local-only/field-review/west03-guard/report.txt)|昼夜各55枚で単独時と推定視点・姿勢が一致。[西端](local-only/field-review/west03-guard/cmp-west-day.jpg)の白縁は連続し、[東端](local-only/field-review/west03-guard/cmp-under-day.jpg)の下抜け、入口の[昼の青白い縁](local-only/field-review/west03-guard/cmp-near-day.jpg)と[夜の過度の反射](local-only/field-review/west03-guard/cmp-near-night.jpg)は再発なし。左が単独、右が統合。遠景の縁は未判定。通行・実段差・橋・性能・500 mと2 kmのLODは今回の試験外。|
|XP [integrated-xp02 有効B](local-only/field-review/integrated-xp02/README.md)|[side02](work/terminal/xp-side02/HANDOFF.md)で東端3断面の下抜けが改善。実段差・通行可否は未測定。西端X−27〜−24 m付近で歩道と白縁が路面に隠れ、接地は未判定。西端の修正結果は下記west03を参照。Gate 2は画像で3回目の接続と4回目の格納を確認。|
|XP [west03 有効B](local-only/field-review/west03/WEST03.md)|guardなしで西端X−33 m付近まで赤い舗装と白縁が昼夜連続し、東端3断面も下抜け再発なし。夜の暗い筋の原因、歩行と段差は未判定。[再開入力](local-only/resume-west03/README.md)・[実機手順](export_trials/xp/west.md)|
|XP [guard](export_trials/xp/guard.md)|XP02有効Bとの[昼夜の近接比較](local-only/field-review/guard/near.jpg)で両入口の昼の青白い縁が解消し、夜の強い反射が改善。遠景の縁は未判定。500 m・2 kmのLODは試験外。|
|MSFS [B47＋MS03](local-only/field-review/b47-round2/README.md)|受付背後の縦ひだ・外壁両下隅の隙間は昼夜解消。駐機80件一致。既定橋は他機に伸長済みで自機の接続・退避と歩行は未確認。P1南の車画像切断と西の細帯は残存。|
|MSFS [B47＋MS04-full](local-only/field-review/ms04-full/README.md)|P1西の細い三角形は消えたが、白い車画像と南端の切れ込みは残る。両横断帯と到着側は維持。進入路に幹があり、第2は公道端を確定できず双方保留。P1単独は未実施。|
|MSFS [MS05の比較](local-only/field-review/ms05/README.md)|[昼の正面と俯瞰](local-only/field-review/ms05/pair.jpg)で幹と影が残存。[照合図](local-only/field-review/ms05/overhead.jpg)では根元が3.52 m²の内側に見えます。範囲は広げず、[MS06・07](local-only/field-review/ms07/README.md)でも幹が残ったため、既定道路を優先します。|

XP02・guard・MS04の再開には当時のリポジトリとローカルの[resume-01](local-only/resume-01/README.md)、[resume-b47](local-only/resume-b47/README.md)、[resume-round2](local-only/resume-round2/README.md)がすべて必要です。[復元・照合](EXPORT.md#第2回の4候補を再開する)から[第2回の出力手順](export_trials/ROUND2.md)へ進みます。入力360件と外部参照13件の照合、既存出力99件の確認は静的検査です。実機での表示や動作は[完了報告](#比較資料の場所)で判定します。

- XPの旧[side01試写](work/terminal/xp-side01/trial.jpg)・[モデル](work/terminal/xp-side01/side01/RJSM_Terminal.blend)は長辺下に抜けが残った比較用です。第2駐車場は既定住宅を維持し、XPの統合から外します。
- [MS04の独立入力](scenery/ground/ms04/README.md)の[外周と進入路](local-only/field-review/ms04/compare.jpg)・[第2入口](local-only/field-review/ms04/gate.jpg)は試作比較です。4.2 m延長案は既定道路との境界が未確定のため保留します。
- [SR02の下屋](scenery/surroundings/round2/README.md)と[SR03の西の林](work/surroundings/sr03/REPORT.md)は、MSFSでは[SR04](work/surroundings/sr04/REPORT.md)に基づき既定の屋根と北西の樹林を維持します。XPも[SR05](work/surroundings/sr05/REPORT.md)で下屋と北西の林を既定のまま維持します。
- XPバス停の追加照明[night01](work/surroundings/night01/REPORT.md)はBlenderでの試写にとどめ、統合を見送りました。[SN02の残雪](scenery/seasonal/round2/README.md)は季節連動が未確認のため保留し、両シムで無効です。

## 比較資料の場所

第2回の[XP02東西端と橋](local-only/field-review/integrated-xp02/index.jpg)、[B46とB47の比較](local-only/field-review/b47-round2/index.jpg)と[MS04用の地表視点](local-only/field-review/b47-round2/ground.jpg)はローカル限定です。表はNASの試験ルートからの相対名です。公開ファイルには撮影画像・計測JSON・既定データを含めません。

|完了報告・基準|確認できること|
|---|---|
| [`windows-integrated-xp-west03-guard/report.txt`](local-only/field-review/west03-guard/report.txt) |11:15:51〜11:24:43 JST。DSFToolのHEIGHTS出力差は原因未確定。同じ入力で再検査合格。5パック撤去後、設定等32件のSHA-256とCustom Scenery一覧が一致。|
| [`windows-terminal-b47-ms05/report.txt`](local-only/field-review/ms05/report.txt) |10:59:59〜11:13:38 JST。駐機80件一致。撤去後に138件を再照合し、退避18件とCommunity一覧99件の復元を確認|
| [`windows-integrated-xp-guard/report.txt`](local-only/field-review/guard/report.txt) |10:50:42〜10:56:07 JST。XP02と昼夜20組の撮影条件が一致。5件撤去後、退避32件のSHA-256とCustom Scenery一覧が一致|
| `windows-integrated-xp-west03/report.txt` |10:39:35〜10:48:56 JST。XP02と66視点一致。試験5件撤去、退避32件と一覧の復元を確認|
| `windows-terminal-b47-ms04-full/report.txt` |10:11:12〜10:38:02 JST。SDK2回138件と駐機80件が一致。撤去後に退避18件とCommunity一覧99件の復元を確認|
| `windows-integrated-xp02/report.txt` |第2回09:47〜10:06 JST。下位2タイル照合後にBを使用。白柱列の再出現なし。10:06:37に5件撤去、退避32件のSHA-256とCustom Scenery一覧が一致。性能再測定なし|
| `windows-b47-round2/report.txt` |第2回09:27:12〜09:44:51 JST。B47＋MS03を確認し撤去。Community一覧99件と設定等18件の復元を確認。以下は初回の記録|
| `baseline/baseline.txt` |既定の俯瞰と操縦席。ゲート番号・基準点はシムごとに異なる|
| `windows-f01/report.txt` |XPとMSFSの旧主棟の重複。MSFSの公式変換・SDK・Community試験|
| `windows-f01-xp-excl/report.txt` |XPの上階だけが消え低層・屋上設備・平行な橋が残った比較|
| `windows-f01-xp-f32/report.txt` |既定の柱・橋、A8と28端の静止画。柱位置は画像からの推定|
| `windows-annex-c01-xp/report.txt` |東西同時のA/B。西庁舎単独は下記office-xp01を参照|
| `windows-forecourt-xp03/report.txt` |既定・4件有効・屋根なしを比較。XP04の実機結果は含まない|
| `windows-ground-d01/report.txt` |両シムの地表単独。XPのP1の二重線、MSFSのEditorとCommunityの違い、両シムの復元|
| `windows-j01/report.txt` |XPの昼夜・西側・道路側、既定橋の残存と撤去復元。MSFSは4.5での読込診断により変換保留|
| `windows-n01-ms-building/report.txt` |controlとbuildingの公式変換・SDKビルド・Community単独比較。両方で駐機80件一致、試験パック撤去・設定等18件の復元確認。搭乗橋動作は未試験|
| `windows-ground-ms01/report.txt` |既定03:41:09、単独03:53:40、既定再測定04:08:30、復元04:14:22 JST。第2入口と公道の舗装に切れ目あり|
| `windows-terminal-gauge45/report.txt` |既定04:25〜04:32、計測用主棟04:37〜04:46、撤去・復元04:47:45 JST。駐機80件一致。既定の固定部を確認。主棟採用は保留|
| `windows-stair01-canopy/report.txt` |04:54:51〜05:08:34 JST。主棟単独と庇灯追加を比較。出発口の夜の歩道平均輝度は28.50→28.61で追加灯を外す|
| `windows-office-xp01/report.txt` |05:09:51〜05:11:49 JST。西の上階の重複が解消し、東貨物の3台と照明が復帰|
| `windows-forecourt-xp04/report.txt` |05:13:35〜05:16:25 JST。東脚と笠木の隙間、中央破線1列、既定P1を確認。車両通過は未確認|
| `windows-ground-ms02-p1/report.txt` |05:20:42〜05:56:03 JST。既定→P1単独→撤去後既定。駐機80件一致。外周を再検討|
| `windows-terminal-gauge46/report.txt` |06:04:18〜06:11:01 JST撮影、06:12:13復元確認。公式変換・SDKビルド2回、駐機80件一致。自由カメラで内部を確認|
| `windows-terminal-xp-join01/report.txt` |主棟単独、柱列除外なし。閉扉と見切りを比較。統合時とは始動条件が異なる|
| `windows-integrated-xp01/report-valid-B.txt` |既定07:04:22〜07:18:09、有効B 07:20:29〜07:34:09 JST。優先順を誤ったB-invalidは除外。124視点の記録差ゼロ、設定等32件復元|
| `windows-terminal-b47-ms03/report.txt` |07:34〜07:36 JST。SDKビルド2回でハッシュ一致、警告・エラー0。実機結果は第2回を参照|
| `windows-performance01/report.txt` |Windowsでコマンドのヘルプ表示を確認。MSFS実測は下記の統合試験を参照|
| `windows-terminal-b46-ms03/report.txt` |06:35:57〜07:00:26 JST。公式変換・SDKビルド2回、駐機80件一致。統合パック撤去と設定等18件の復元確認|

XPの昼の中央値は既定280.924→統合282.938 FPSでした。統合では左右の駐機機2機が見えず、車両配置も異なるため、性能改善とは判定しません。[MSFS B46の統合試験](local-only/field-review/b46-ms03/README.md)は昼の固定操縦席でSimConnect報告FPSが83.07→82.37でした。いずれも比較1組で個別モデルの負荷は未測定です。

ローカル限定の[gauge45比較](local-only/field-review/gauge45/README.md)では、昼は待合室の座席と案内板が見え、夜は座席が暗くなります。道路側は庇の上面までで、西庁舎正面やバス停の標柱・上屋を判定できません。既定を維持します。

ほかの比較記録は [XPの主棟と付属棟](local-only/field-review/xp32/README.md)、[XP03とXP04の断面](local-only/field-review/xp04/README.md)、[MSFSのn01](local-only/field-review/n01/README.md) です。n01では、上階・隣棟と橋を同画角で確認しました。夜は近接で座席が見え、遠景では暗いままです。北東の大屋根はbuildingのみの観察で、除外前後の差は判定できません。XPとMSFSとも既定景観を優先し、SR01は無効のままです。

[統合試写の記録](work/integration/i02/REPORT.md)と[基本構成](work/integration/i02/01.jpg)・[3バース](work/integration/i02/02.jpg)・[追加案](work/integration/i02/03.jpg)はローカルのみです。地面と背景は仮表現です。既定施設が映らないことから空白や追加の必要性を判断しません。公開写真の参照元は[旅客棟](scenery/terminal/README.md)、[駐車場](scenery/access/README.md)、[バス乗り場](scenery/forecourt/README.md)、[遠景](scenery/surroundings/README.md)、[冬季](scenery/seasonal/README.md)にまとめています。

## 外部依存と現行図

配置図はuvとプロジェクトのPillowで生成できます。制作にはBlender 5.3.1、MSFS互換入力には4.5.17、XP出力にはDSFTool、MSFS公式変換・ビルドには対応するAsoboアドオンとSDKが別途必要です。地表の文字は[フォント取得・照合手順](scenery/ground/README.md)を参照してください。XPの除外検査には手元の現行既定タイルと調査CSVが必要です。外部素材、SDK、比較資料は同梱しません。

[現行図](scenery/ground/scope.png)は[初期配置](layout.json)を基に、[進入路と第2駐車場](scenery/access/access.py)、[付属棟の寸法](scenery/annexes/dimensions.json)、[バス停](scenery/forecourt/dimensions.json)、[エプロン差分](scenery/apron/build.py)を反映した概略です。第2の区画外形・通路とAP01の範囲は図示用に転記しており、設計変更時は生成スクリプトも照合します。旧図のP2や橋を現行の出力位置に使いません。リポジトリ直下で未使用のファイル名を指定します。

~~~sh
uv run python airports/RJSM/scenery/ground/plot_scope.py airports/RJSM/work/scope-review.png
~~~

---

## 初期配置の根拠

01:46〜01:51 JSTに[配置データ](layout.json)から作成した旧図は、ローカルの[全域](work/layout/v2/airfield.png)と[民航地区](work/layout/v2/civil.png)です。以下の仮寸法は初期検討用です。現行候補の再生成には[再開入力](#再開するとき)を使います。

### 配置図を再生成する

リポジトリ直下で次を実行します。出力先は毎回未使用の名前に変更します。外部画像やシムのファイルは不要です。

```sh
uv run python airports/RJSM/scenery/ground/plot_layout.py airports/RJSM/work/layout/review01
```

全域図 airfield.png と民航図 civil.png は真北が上です。緑青が旅客棟、濃紺の細い通路と黄点が搭乗橋の固定部と支点、黄線が誘導線の概略です。地表は建物と別管理です。誘導路は主要な接続関係だけを描き、図中の幅は最大23 mに抑えています。舗装境界、停止線、運航用の経路には使えません。

### 座標と精度

- WGS84 の空港標点は北緯40°42′11″、東経141°22′06″。空港標高119 ft（36.2712 m）は空港の公示値です。水平位置は標点での楕円体曲率から経緯度差を東・北の m に換算します。Z は上向き、試作時の地表を0とします。
- 旅客棟中心は北緯40.696502°、東経141.387777°の推定です。換算値は東1,643.2 m、北−727.8 m。共有用の整数位置（1,644, −728）との差は約0.8 mです。地理院写真 z18/234027/98576 の主屋根約110×66 px、約0.453 m/pxから、庇を除く50×30 mを仮定しました。高さ12 mは未測定です。底面中心を原点に、+Y は真方位005°、+X は095°。東方向の変位は x cos 5° + y sin 5°、北方向は −x sin 5° + y cos 5°です。
- 写真上で主棟東端寄りから北へ延びる通路は約66 px。開口（22, 15, 4.5）から支点（22, 45, 4.5）まで30 mを仮置きしました。高さ、2番との対応、可動部の到達範囲、停止位置は未検証です。3バースに対し写真で判別した通路は1本です。
- 地理院の5 mレーザー標高は中心28.5 m、四隅28.4〜28.6 m、車寄せ側中央28.7 m、開口・支点付近28.5 m、南側のローカル y=−100 mで27.1 mです。格子から得た地盤の目安です。基礎下端は建物ローカル−0.8 mを初期値とし、両シムで四隅・入口・支点を測り直します。
- 滑走路10・28の公示端点から平面距離3,051.9 m、真方位約95.10°を算出しました。AIP記載の3,047 mとの差は4.9 m、東京航空局の3,050 mとの差は1.9 mです。端点をそのまま使い、既定滑走路を置換しません。地理院写真 z14（14625/6160 の左上基準）で読み取った端点（3,146）、（422,184）との平面差は約2.5 m、2.9 m、主棟（439,268）と推定中心との差は約1.8 mです。1 px 約7.25 mの目視照合であり、測量精度を示しません。

### 確認資料

2026年12月30日（日本時間）参照。写真の撮影日は未特定です。

- [八戸港湾・空港整備事務所](https://www.pa.thr.mlit.go.jp/hachinohe/030/020/050/20200101220000.html)（2024年5月16日更新）で三者共同使用と民航地区の写真を確認。[施設の説明](https://www.pa.thr.mlit.go.jp/hachinohe/030/030/100/20200101200000.html)で2階から搭乗橋へ向かう構成を確認しました。
- [東京航空局の別冊1](https://www.cab.mlit.go.jp/tcab/files/20241029_misawakoubo3.pdf)（2024年10月、2〜4頁）。指定の旧 pdf/ URL は404のため files/ の同名資料を使用。滑走路3,050×45 m、民航エプロン23,400㎡・中型機3バース。第1駐車場の普通車区画は2.50×5.0 m、大型車3.25×13 m、車椅子用3.50×6 mです。
- [AIP Japan 公開複製](https://nagodede.github.io/aip/japan/documents/RJSM_full.pdf)の AD 2.2（2023年3月23日）、2.8（2025年1月23日）、2.12（同年7月10日）、ADC（2023年5月18日）、APDC（2018年12月6日）。民航エプロンはコンクリート180×130 m、北を上に西から3・2・1番。A8は幅23 mのアスファルトコンクリートです。図面ごとに発効日が異なり、最新の運航情報は未確認です。
- [国土地理院の全国最新写真（シームレス）](https://maps.gsi.go.jp/#18/40.696502/141.387777/&base=seamlessphoto)を参考に建物、道路、駐車場、遠景の輪郭を概略化しました。[標高API](https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php?lon=141.387777&lat=40.696502&outtype=JSON)の取得点は配置データに記録しています。
- [空港公式の駐車場案内](https://misawa-airport.co.jp/access/parking/)で第1は普通車283台、バス5台、障がい者用5台、第2は普通車約200台。2026年7月6日〜2027年3月下旬ごろの工事中は一部利用制限があります。図は恒常配置の概略で、臨時区画は含めていません。[三沢市の施設概要](https://www.city.misawa.lg.jp/index.cfm/22%2C1672%2Cc%2Chtml/1672/sisetugaiyou.pdf)の構内道路幅7・11・14 mを参考に各線へ仮配分しました。

### 初期配置図の確認

RJSM-layout-01（Mac、GPT-6.3 Astra Medium）は01:46:50〜01:51:40 JSTの約4分50秒で2図を生成し、目視確認しました。初回の並行区間に含み、長時間のレンダリング待ちはありません。生成ログは work/layout/ にあります。
