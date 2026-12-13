# ROMY の編集と検証

> **重要（役割の位置づけ）**：このディレクトリの `model/ROMY.blend`（v0.1.0）と `src/` は、宮古空港の寸法・外観を確認するための **リファレンスモデル** です。X-Plane 12 / MSFS 2024 向けのクリーンなシーナリーアセットを制作・検査する場合は、ルートの [docs/ASSET_SPEC.md](../../docs/ASSET_SPEC.md) および `.agents/skills/`（`scenery-asset-rebuild` / `scenery-asset-qa`）に従い、必ず `work/` 以下の別ファイルとして制作してください。

作業ディレクトリはこのファイルのある airports/ROMY。macOS、Blender 5.3.1 とその付属 Python を使用。再生成時にヒラギノ角ゴシック W6 が必要。補助 Python は uv で実行する。モデルを開くだけなら追加の素材やアドオンは不要。

## 座標と構成

1単位は1 m。原点は滑走路中央の平面位置で北緯24°46′58″・東経125°17′46″付近。Z=0 は標高42.8 m相当。+X は真方位038°18′21″で22側の末端に向かい、+Y は真方位308°18′21″で旅客地区と反対側。04側の末端は X=-1000、22側は X=1000。縦断勾配は src/core.py の profile と grade を使う。旅客棟の group() は既定で (-148,-405,0) m を加える。空港全体の座標を使う箇所は group の引数や views.py の world 指定を確認する。

src/build.py が core、architecture、指定施設、finish、views の順に共通の名前空間で実行する。各メッシュの ROMY_section とコレクション名の先頭2桁は一致させる。番号の重複を避ける。

|生成時の引数|コレクション|内容|
|---|---|---|
|terminal|10–14|外壁・屋根・車寄せ・連絡通路・外階段|
|interior / shisa|20–27、29–31 / 28|3階分の内装・設備 / シーサー|
|bridges|32–39|車両、3・5・6番搭乗橋、照明塔、業務道路|
|field|40–44|滑走路、誘導路、駐機場、灯火、緑地|
|service / rescue|50–54 / 55|管制塔・貨物・整備 / 消防|
|garden / access|60–63 / 70–76|前庭 / 道路・車・駐車場・歩廊・交差点|
|landscape|80–83|島の地形・農地・集落|
|常に生成|90|カメラと照明|

access は garden の樹木定義も使う。access のみ指定した場合は生成時に補助用の庭園コレクションを外す。部分生成では隣接施設や地面が揃わない場合がある。

## 手編集を守る

1. 手を入れる前に model/ROMY.blend を別名保存する。共有メッシュやマテリアルの変更を1個に限るなら先にシングルユーザー化する。
2. 生成先は必ず新しいパスにする。既存ファイルへ生成しない。例は下記。取り込み前に部分モデルを確認する。
3. 編集中のファイルの複製で「ファイル → アペンド」から候補の Collection を選ぶ。管制塔本体は 50、卓周りは 54。90 は重複させない。新旧を別名で保持し、片方のビューポートとレンダーを無効にして比較する。
4. アペンドは手編集を新しいメッシュへ自動転記しない。新旧のどちらを残すか部位ごとに決め、必要な編集を移す。番号が重複した比較用ファイルには完成モデルの全体検査を使わない。統合後、元のファイルを保持したまま新しい名前で保存し、再度開いて検証する。

~~~zsh
mkdir -p work
zsh blender.sh build work/service-v2.blend service
zsh blender.sh verify work/service-v2.blend work/service-v2.json 50 51 52 53 54
zsh blender.sh build work/next.blend
zsh blender.sh verify work/next.blend work/next.json
zsh blender.sh surfaces work/next.blend work/next-heights.json
zsh blender.sh walk work/next.blend work/next-walk.json
zsh blender.sh contact work/next.blend work/next-contact.json
zsh blender.sh clay work/next.blend work/next-clay 720 5 2 57 58 99
zsh blender.sh render work/next.blend work/next-preview 960 6 1 2 3 4 19 37
zsh check-regeneration.sh
~~~

通路を変えたら src/paths.py の経路を確認する。walk の JSON はすべて空配列なら指定線と交差なし。surfaces は床の高さ、contact は乗用車の接地や車体の干渉を調べ、許容値を超えると失敗する。clay は地形や施設の照明を隠し、灰色の単一材質で形状を確認する。開いたファイルに変更を書き戻さない。

全体検査はカメラ01～177、一般駐車場400区画、各施設番号を検査する。意図して構成を変更する場合は src/verify.py の期待値、stills.sh の撮影番号とギャラリーの参照先を確認する。

check-regeneration.sh は model/ROMY.blend を読み、work/ 以下の新規フォルダで編集・部分生成・アペンド・再読込を試す。変更後の全体モデルを検査する場合は各コマンドのパスを合わせる。資料、判断と採用画像は references/ と images/ に分け、試作、ログ、キャッシュは work/ に置く。
