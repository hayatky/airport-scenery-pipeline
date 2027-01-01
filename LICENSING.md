# 利用と再配布

このプロジェクトでは、改良を次の制作者が利用できることを重視しています。以下は hayatky が許諾できる範囲に適用します。商用利用も可能です。

## コード

Blender の生成スクリプト、独立したツール、シェルスクリプト、C++、HTML 内の JavaScript、CI のコードを含む自作プログラムには [GNU GPL バージョン 3 以降](LICENSE)（GPL-3.0-or-later）を適用します。改変したプログラムを配布するときは GPL に従い、バイナリを配布する場合は対応するソースコードも受領者が入手できるようにしてください。内部で使うだけの変更を一般公開する義務はありません。ツールを実行しただけで出力すべてに GPL が適用されるわけでもありません。

## モデルと制作資料

GitHub Releases を含む自作の Blender モデル、画像、映像、文書、HTML の本文と創作性のあるシーンデータは [クリエイティブ・コモンズ 表示–継承 4.0 国際](https://creativecommons.org/licenses/by-sa/4.0/deed.ja)（[全文](LICENSES/CC-BY-SA-4.0.txt)）で提供します。

共有時は出典と作者、ライセンスを表示し、変更があれば明記してください。翻案物を共有する場合は、同じライセンスまたは認められた互換ライセンスなど、継承条件に従ってください。利用者の権利を制限する追加条件や技術的制限は課せません。

> 宮古空港 ROMY © hayatky — https://github.com/hayatky/airport-scenery-pipeline — CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ （変更例：管制塔の形状とテクスチャを調整）

継承条件だけでは、非公開の改変、編集用の .blend ファイル、同梱する独立作品のすべてを公開する義務は生じません。再編集できるファイルや変換手順も一緒に共有していただけると助かります。

## 第三者の権利

[参考資料](airports/ROMY/references/SOURCES.md)の写真、地図、フォント、商標、各 SDK など第三者の権利は許諾対象外です。個々の資料や製品の利用条件をご確認ください。事実や数値そのものに新たな権利を主張しません。

## 三沢飛行場（RJSM）v0.6.0・v0.6.1・v0.7.0

基地地区 v0.7.0 では、国土地理院の全国最新写真、年度別写真や提供された俯瞰資料から、屋根の並び、輪郭、色の違いを読み取りました。形状と表面画像は独自に制作し、既定の景観との位置合わせには各シミュレーターの表示を参照しました。資料の写真、既定モデル、既定テクスチャは配布しません。参照元と推定した範囲は[北側](airports/RJSM/scenery/base07_north/README.md)、[南側](airports/RJSM/scenery/base07_south/README.md)、[主塔](airports/RJSM/scenery/base07_tower/README.md)に記載しています。比較画像は X-Plane 12 と MSFS 2024 の実行画面を撮影したもので、既定の景観や航空機も写っています。第三者の権利は本プロジェクトのライセンスの対象外です。

[民航地区の出典](airports/RJSM/release04/docs/NOTICE.md)と[基地地区の出典](airports/RJSM/scenery/base05_context/packaging/NOTICE.md)に、国土地理院の航空写真などを参考にした範囲と加工内容を記載しています。写真、地図タイル、標高格子、フォント本体は同梱していません。案内表示には [Noto Sans JP](airports/RJSM/release04/docs/OFL-NotoSansJP.txt) を使用しています。

X-Plane 12 では、既定の建物などと重なる部分を調べて除外範囲を設定しました。両地区とも自作のオーバーレイを使用し、Global Airports の空港定義や配置行は収録していません。両シムとも既定の滑走路や駐機位置、搭乗橋の可動部を利用します。MSFS 民航 v0.6.1 では、シミュレーターの支点座標と画面から推定した寸法を使って固定通路の外装を自作しました。自作のモデル、テクスチャ、文書、創作性のある配置データには CC BY-SA 4.0 を適用します。各 ZIP の `NOTICE.md` に表示例があります。

## 宮古空港 ROMY — MSFS 2024（v0.4.0 以降） / Third-party data since v0.4.0

宮古空港の既定の誘導路点・接続関係・駐機場・名称情報を Microsoft Flight Simulator 2024 の SimConnect で取得し、3基の搭乗橋に合わせて駐機位置と進入経路を変更しました。既定の接続関係や灯火設定等を引き継いだ経路網が、SDK でコンパイルした `placement.bgl` に含まれます。取得時の JSON、既定の BGL、SDK 本体は同梱していません。

本パッケージは MSFS 2024 専用の非公式な無償アドオンです。自作コードやモデルのライセンスは、Microsoft などの第三者に由来する経路データ、商標その他の第三者の権利には適用されません。第三者由来の部分を利用する際は、それぞれの利用条件をご確認ください。

The author obtained Miyako Airport’s default taxiway points, connections, parking and name information through SimConnect in Microsoft Flight Simulator 2024. Parking positions and approaches were adjusted for three jetways. The SDK-compiled `placement.bgl` includes the modified network, retaining default connections and lighting settings. The raw JSON, original simulator BGL and SDK are not included.

This is a free, unofficial add-on for MSFS 2024 only. The licenses for the author’s code and models exclude network data from Microsoft and other third parties, trademarks and other third-party rights. Check the applicable terms before reusing third-party material.

## X-Plane Scenery Gateway 由来データ（X-Plane 12 配布パック）

X-Plane 12 用配布パック（例：`ROMY_Miyako_XPlane12_v0.2.0.zip`）に含まれる `Earth nav data/apt.dat` および `Earth nav data/+20+120/+24+125.dsf` のうち Global Airports から引き継いだ配置・ポリゴン（ROMY 305 件、既定搭乗橋と重複建物を除外）は、X-Plane 12 Global Airports / [X-Plane Scenery Gateway](https://gateway.x-plane.com/)（ROMY クレジット：`Nihal  Perera`）の派生データです。これらは Global Airports 同梱の `README` / `COPYING` に従い **GNU GPL バージョン 2.0**（[全文](LICENSES/GPL-2.0.txt)）の下で再配布されます（対応する生成処理は `targets/xplane12/bundle.py` で公開しています）。パック内の自作 3D モデル（`objects/ROMY_*.obj`）および自作テクスチャ（`objects/T_ROMY_*.png`）には引き続き CC BY-SA 4.0 を適用します。

ROMY v0.5.0 では、改変後の `Earth nav data/apt.dat` と `Earth nav data/+20+120/+24+125.dsf` の両ファイル全体、および対応する `Gateway-source/` 内の空港定義と配置データを GNU GPL バージョン 2.0 で提供します。独立した自作の OBJ8 モデルと PNG テクスチャには CC BY-SA 4.0 を適用します。

```text
1302 gw_credits Nihal  Perera
```

## 音楽

「Coral Air」は ACE Music v1 Flash でローカル生成しました。楽曲単体と映像の音声部分についても、hayatky が許諾できる権利がある範囲で CC BY-SA 4.0 を適用します。生成物に著作権が成立することを保証するものではありません。

[ACE Music v1 Flash の利用規約](https://huggingface.co/ACE-Music/ACE-Music-V1-Flash/blob/main/LICENSE)第6節では提供元が生成物に権利を主張しないとしています。一方、第5節には生成物を他の AI モデルの学習などに用いることへの制限と例外があります。規約の適用を受ける場合は利用目的をご確認ください。

## のと里山空港（RJNW）の X-Plane 12 用空港データ

RJNW の X-Plane 12 用 ZIP（v0.3.0、v0.3.1、v0.5.0）の `RJNW_Noto/Earth nav data/apt.dat` と `RJNW_Noto/Earth nav data/+30+130/+37+136.dsf` は、X-Plane 12 Global Airports に収録された [X-Plane Scenery Gateway](https://gateway.x-plane.com/) の空港データを基にしています。改変後の両ファイル全体と対応する空港データのソースには [GNU GPL バージョン 2](LICENSES/GPL-2.0.txt) を適用します。無保証です。

```text
1302 gw_credits konoesubaru1995, Nihal  Perera
```

hayatky は RJNW の空港定義を抽出し、2基の搭乗橋に自作モデルへの参照を追加しました。DSF では既定の搭乗橋と重複する建物などを除き、既存の空港設備と自作施設の配置を統合しました。変更日、上流の表示、空港定義、コンパイル前の配置データと再変換結果は同梱の `Gateway-source/` にあります。生成処理は `targets/xplane12/bundle.py` です。

v0.5.0 に任意で導入できる追加舗装は、既存の舗装の端を参照して作成しました。`RJNW_ApronGap/Earth nav data/+30+130/+37+136.dsf` と同梱の対応ソースにも GNU GPL バージョン 2 を適用します。

独立した自作の OBJ8 モデルとテクスチャには CC BY-SA 4.0、独立した生成ツールには GPL-3.0-or-later を適用します。X-Plane 本体、ライブラリの参照先の素材、DSFTool は同梱しません。

## のと里山空港（RJNW）の映像用音楽

hayatky が Python で波形を合成し、信号処理を施した楽曲（単体の音源と映像中の音楽）は CC BY-SA 4.0、合成に用いた自作プログラム（`theme.py`）は GPL-3.0-or-later です。楽曲はシーナリーの動作には不要です。
