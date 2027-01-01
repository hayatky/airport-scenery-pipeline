# 三沢飛行場の収録施設と検査結果

[ダウンロード・導入・実機試験](../README.md) · [SHA-256](../airport.json)

編集用 ZIP には民航地区（v0.6.1）13ファイル、基地地区（v0.7.0）13ファイルを収録しています。民航地区の `INDEX.json` には各モデルの場所と制作環境を記載しています。各ファイルは展開後にフォルダー単位で複製してください。MSFS の地表は編集画面で重なりを避けるため優先度ごとに 1 mm ずらしています。地形に投影するときは Z を 0 に戻してください。

## 基地地区 v0.7.0

| シミュレーター | 新規（北＋南） | 従来 | 計 | モデルの種類（新規＋従来） |
| --- | ---: | ---: | ---: | ---: |
| X-Plane 12 | 17棟（13＋4） | 3棟 | **20棟** | 10種（7＋3） |
| MSFS 2024 | 30棟（24＋6） | 2棟 | **32棟** | 9種（7＋2） |

従来の5ファイルに8種類を追加しました。両シム共通の6種類は `Common` に一度だけ収録し、青灰色の切妻屋根（Indigo）は X-Plane、主塔は MSFS 専用です。編集用 ZIP を別の場所に展開し、Blender 4.5.17 で13ファイルを再読込して全52段階を検査しました。

X-Plane は北側に Arc 6棟、Bay 5棟、Hall 2棟、南側に Bow、Shed、Row、Indigo を各1棟配置しました。民航 v0.6.0 と併用した試験用 ZIP と配布 ZIP の実行用41ファイルは、相対パスと SHA-256 が一致しました。説明書を追加した後の再試験は行っていません。深夜の照明は未確認です。

MSFS は北側に Arc と Bay が各10棟、Hall が4棟、南側に Bow と Shed が各2棟、Row と主塔が各1棟です。基地の内部バージョンは `0.1.0` のままです。SDK ビルド2回で警告・エラーはなく、試験用 ZIP と導入先の基地78ファイル、民航 v0.6.1 と導入先の144ファイルはそれぞれ相対パスと SHA-256 が一致しました。

MSFS 2024 では Civil v0.6.1 と併用し、昼に全32棟を各2方向から確認しました。北側では既定の建物と灯柱、南側では黒い平屋根と両脇の駐車帯を残しました。主塔は7画角で確認し、既定の水色棟との重なりや基礎の浮きは見られませんでした。北側・南側・主塔の移動映像3本を目視した範囲で、大きなちらつきや建物全体の欠落は見られませんでした。

薄暮（現地18時10分頃）と夜（21時頃）にも各7画角を確認しました。夜の主塔は周囲の明かりで輪郭が見えます。窓に自発光はありません。

出典と再生成手順　[北側](base07_north/README.md) · [南側](base07_south/README.md) · [主塔](base07_tower/README.md) · [両シムへの書き出し](../export_trials/base07/README.md)

## v0.6.1 当時の編集用 ZIP の検査

Blender 5.3.1 を初期設定で起動し、民航13ファイルと相対参照画像130枚を展開後に読み込みました。基地5ファイルは v0.6.0 公開時に確認しました。外部画像155枚はすべて展開先の相対パスで読み込めました。外部フォントと未使用フォントはありません。施設と小物16ファイルの全64段階を `tools/inspect_asset.py` で検査しました。両旅客棟は `showcase_terminal` で警告もエラーもなく、残る14ファイルは `building` の各段階に合格しました。波形柵の LOD0 は部材の長さに合わせて UV を繰り返しています。

X-Plane の白線と MSFS の地表は単一段階です。地表を一棟として検査すると18材質が一般建物の上限4を超えます。実際に配置する38層をそれぞれ検査し、全層が合格し、三角形数が `MSFS/Ground/layers.json` と一致しました。地表と白線の警告は投影面に基礎がないことと、テクスチャを繰り返す UV によるものです。

## 実機試験に使ったファイルとの照合

### MSFS 民航 v0.6.1 と基地 v0.6.0

実機で併用した民航144件と基地22件は配布 ZIP 内の実行用ファイルと全相対パス・SHA-256 が一致しました。再梱包後の再試験はしていません。民航の SDK ビルド2回の出力は一致し、警告・エラーは0件でした。配置 BGL と KTX2 本体69件は変更していません。民航の編集用 ZIP は日英説明書と MSFS 旅客棟だけを変更しました。[固定通路の再生成手順](../release06/FIXED_LINK.md)には、歩行機能を持たない外装の作り方と比較用メモの扱いを記載しています。

### v0.6.0 公開時の記録

2027年1月1日に試験した民航地区（X-Plane は Visual02、MSFS は West02）と基地地区（両シムとも base01）の実行用 ZIP をそれぞれ展開し、v0.6.0 と比較しました。X-Plane 12 は民航31件・基地13件、MSFS 2024 は民航144件・基地22件について、すべての相対パスと SHA-256 が一致しました。実行用ファイルの追加・削除・変更はありません。説明書・ライセンス文書と X-Plane 民航地区の配置ソースを同梱した後の実機再試験は行っていません。

X-Plane は配布対象で夜間の滑走路28から Gate 2 までを確認し、既定橋は3回目に伸長、4回目に退避しました。MSFS では西側舗装を昼夜に比較し、変更前の Visual02 とv0.6.0 の West02 の両方で、昼の滑走路28への着陸から Gate 1 への駐機、既定橋の自動接続と退避まで確認しました。[西側舗装の再生成手順](../release06/WEST02.md)を参照してください。

MSFS は両地区とも SDK ビルドを2回行い、出力が一致し、警告・エラーは0件でした。変更前と比べて配置用 BGL とテクスチャ（民航69件、基地8件）は変わっていません。[旅客棟と格納庫の再生成手順](../release06/README.md)も参照してください。

## 編集用モデルの仕様

三角形数は Blender で各 LOD を評価した値です。小物は1個あたりの値で、画面内の総数とは異なります。GUID は制作時の識別子です。X-Plane ではファイル名でモデルを参照します。MSFS の地表は38層を個別に投影します。

<details>
<summary>施設別の三角形数と GUID</summary>

| 地区 | シム | 施設 | LOD0 | LOD1 | LOD2 | LOD3 | GUID |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 民航 | XPlane | Terminal | 109114 | 32158 | 4264 | 600 | 0ea66e32-c756-4777-b586-12af9d9945f6 |
| 民航 | XPlane | BusPost | 180 | 108 | 60 | 36 | a56414a9-bfc9-4125-b1df-e47135888363 |
| 民航 | XPlane | BusRoof | 2724 | 948 | 576 | 120 | 49147f70-7859-491a-aeeb-e13b721fbc28 |
| 民航 | XPlane | Lanes | 38 | — | — | — | 該当なし（POL） |
| 民航 | XPlane | Office | 5376 | 3288 | 780 | 156 | deedb0c5-889a-4472-8c2d-8d1455fa3607 |
| 民航 | MSFS | Terminal | 114374 | 34490 | 5254 | 586 | 0ea66e32-c756-4777-b586-12af9d9945f6 |
| 民航 | MSFS | A01_P2Portal | 356 | 220 | 116 | 60 | 46186adf-b84b-5be6-b00f-63d6dcce4116 |
| 民航 | MSFS | F02_KerbBlock | 44 | 12 | 12 | 12 | 8250b2f8-6ea9-5714-9b3b-8384a64871d5 |
| 民航 | MSFS | F02_Lamp | 328 | 188 | 100 | 60 | 2fd15761-aea0-53a7-bc49-ff03cc503d5c |
| 民航 | MSFS | F02_ParkingSign | 64 | 56 | 52 | 48 | 0fe6e1fb-f1bf-5f2d-8cc5-54f676252164 |
| 民航 | MSFS | F02_Ramp | 12 | 12 | 12 | 12 | e70b1cb3-3fff-5159-8210-b43e57f3a235 |
| 民航 | MSFS | F02_WaveRail | 1232 | 560 | 256 | 48 | 19a9fa11-ee2d-5f71-977c-18f9a4e5b80a |
| 民航 | MSFS | Ground | 4012 | — | — | — | 下表参照 |
| 基地 | XPlane | B05MainArc | 6088 | 3040 | 1180 | 228 | 9de4f0a3-85e3-4b75-9427-2889f9950f0f |
| 基地 | XPlane | B05MainEast | 1740 | 1092 | 456 | 264 | 7dc695d8-bb2b-4da7-8270-735f9c1b79fe |
| 基地 | XPlane | B05MainGable | 1992 | 1248 | 564 | 156 | 2c84de5a-4a71-4596-98b6-e68f443998e1 |
| 基地 | MSFS | B05ContextWest | 1008 | 624 | 324 | 252 | eb3f81f0-5844-472c-a405-a4f118a403ae |
| 基地 | MSFS | B05MainArc | 6096 | 3048 | 1188 | 228 | 9de4f0a3-85e3-4b75-9427-2889f9950f0f |
| 基地 | 両シム | B07NorthArc | 4352 | 2592 | 816 | 220 | 2316ec41-909d-57c9-9ae0-34376eb2a892 |
| 基地 | 両シム | B07NorthBay | 3708 | 2132 | 840 | 220 | 60ca4c2c-dd7a-58bf-8657-f551dd1aae31 |
| 基地 | 両シム | B07NorthHall | 960 | 708 | 204 | 96 | e92a78ce-744a-5642-98e0-b82623d42a72 |
| 基地 | 両シム | B07SBow | 7248 | 2388 | 900 | 152 | d43c1bbf-5fca-4687-9b91-e152cd93d75b |
| 基地 | 両シム | B07SRow | 10848 | 5664 | 2168 | 272 | 4142d639-2f12-4719-844d-4b11ae66b2c9 |
| 基地 | XPlane | B07SIndigo | 4080 | 2332 | 748 | 112 | a130a50c-7f8b-440d-8d92-454553bf501a |
| 基地 | 両シム | B07SShed | 4560 | 2596 | 796 | 112 | 7cdf20ae-87c5-448e-8daf-e2c306479971 |
| 基地 | MSFS | B07SMainTower | 904 | 348 | 204 | 148 | 121e869c-d9ba-5e07-bf90-708b0b9d1362 |

</details>

<details>
<summary>MSFS 地表の38層と GUID</summary>

| レイヤー | 三角形数 | GUID |
| --- | ---: | --- |
| Loop_asphalt | 100 | 0ed5d722-3ddd-5f42-b633-535300bdd055 |
| P1_asphalt | 19 | 141fece0-cbc7-5d11-b06b-e38ea69c70b1 |
| Walk_walk | 12 | 31b9cd42-4e4d-51c4-ba05-2c3ae1aefbbb |
| Verge_grass | 10 | fe6aff03-b846-55d9-b230-c2268498c338 |
| Access_asphalt | 8 | 29b67145-338b-5e7b-b952-d1024185f2af |
| Edge_white | 12 | d6189908-7db0-5a4e-ad66-1d728cbbf530 |
| CrossDeparture_walk | 2 | 1e4c3846-25b5-5a87-9fcf-d17f97e2f43f |
| CrossDeparture_white | 26 | a7034398-90e9-5a4b-9a69-e28245538896 |
| CrossDeparture_tactile | 2 | bdc1b04c-6403-58a6-9a99-5dac3d73ef44 |
| CrossDeparture_guide | 4 | 446f62d7-4af3-5411-92ae-114030c94538 |
| CrossArrival_walk | 2 | cf079864-27ff-5908-88a8-279e7ca4aaf6 |
| CrossArrival_white | 26 | 93fab8ec-353d-51c4-88e3-32795a3434f5 |
| CrossArrival_tactile | 2 | 81dd7d7c-1c76-5c0e-94dd-badc459630f1 |
| CrossArrival_guide | 4 | 87722f3b-96ea-56bd-8b65-795e3ec7e6a4 |
| Gutter_gutter | 32 | 6da8fb3c-7775-5fe1-b666-49d59f134689 |
| Patch_patch | 12 | 6d5de6c7-9fae-5667-a6c4-66c4203b8847 |
| Cover_black | 152 | cb04af55-17f7-5574-a409-763fd8a8b2df |
| Cover_curb | 152 | 8755ea26-6cda-5e3d-8186-8cdc589c3638 |
| Lanes_white | 42 | c13f7c58-6f56-51ca-a538-4cf4e2990601 |
| Bays_white | 2296 | 64cd153c-dae4-5166-986c-5b56fc309f97 |
| Accessible_blue | 6 | bf6234a4-3807-501a-803f-8b3031c27599 |
| Accessible_white | 20 | f95509db-813a-5d78-9b02-757a5a29a0eb |
| Bus_white | 44 | b57cd328-85c6-5039-8cf1-3169a860ecb9 |
| Path_walk | 16 | 1dc55e04-82cf-5270-a101-9f53022fb24b |
| Drains_black | 28 | 519dfee5-3eb1-5d47-bdca-4856354a4fd9 |
| Drains_curb | 244 | 4ea334b2-b69f-566e-a411-20cd9786f891 |
| P1Margin | 14 | 7927aa89-5f96-5bcc-8ee2-89bebd3f27cf |
| StaffLot_asphalt | 6 | 2f4dac2a-0cef-598c-bfa5-8bbef674fa0c |
| StaffPaint_white | 36 | 8898c0c0-f191-57ec-8224-689458236ec9 |
| CargoYard_asphalt | 47 | a72b4310-06fa-5d4e-95f9-e03135228f59 |
| WestYard_asphalt | 108 | e3f7baed-fc62-5957-9780-74405b14d0df |
| EastPaint_white | 40 | b230eb70-3f25-58c3-a122-7a5cff1fc678 |
| WestPaint_white | 40 | 3a3c19a6-2dfe-5dc4-aa9a-00d79973ddb1 |
| P2Gate_asphalt | 3 | 8141bf88-b06c-57f9-b82d-bbe536049977 |
| P2Aisles_asphalt | 219 | 35e049d7-21ef-55f0-ae72-67defed71b21 |
| P2Shoulders_gravel | 196 | 4723586e-afc9-5a3a-81ed-b83ece2e1255 |
| GateChannel_gutter | 2 | 505ea65f-e5aa-52a9-bbdb-e20342692ad6 |
| P2Wear_patch | 28 | 7fe899f3-274d-5c03-9453-599b15dd9b3f |

</details>
