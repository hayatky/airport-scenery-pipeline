# 三沢基地の追加建物を両シミュレーターで試す

既存の基地 v0.6.0 に建物を追加するための作業用ツールです。民航用シーナリーと空港定義は変更しません。以前の基地と同じフォルダー名を使うので、試験時は旧フォルダーを退避し、二重に読み込ませないでください。

## 入力を準備する

- 基地 v0.6.0 の Blender と X-Plane 用 ZIP を airport.json の登録先に置きます。モデルは作業先に展開し、既存の配置は [base05/rebuild](../base05/rebuild/) から読みます。
- 追加モデルは各入力ディレクトリ直下のモデル ID ごとに、同名の .blend、manifest.json、textures/ を置きます。同じ ID の入力は一つだけにします。
- 各シミュレーターの採用案を別々の JSON 配列にします。各行には固有の key、モデルの id、空港標点を基準とする origin_enu_m（東・北・上の順、上は 0）、heading_deg（モデルの +Y の真方位）、footprint_local_xy_m（モデル原点から見た矩形の四隅）、enabled（XPlane または MSFS を含む配列）を指定します。MSFS で建物だけを除外するときは ms_box に矩形の幅と奥行きをメートル単位で指定します。既定棟の中心が新棟の中心からずれるときは、新棟の外周内に収まる除外の中心を ms_center に東・北の順で指定します。単独試験と同じ除外 GUID を再現する場合は、試験時に add_exclusions に渡した UUID を ms_exclusion_seed に設定します。
- X-Plane の下位シーナリーの照合結果と除外位置はローカルだけで管理します。除外用 JSON は各 key に対し、DSF の exclude_fac 用矩形を西端の経度・南端の緯度・東端の経度・北端の緯度の順でスラッシュで区切った文字列の配列にします。除外なしは空配列です。隣棟の頂点を巻き込まず、道路や誘導路を塞がないことを現地の表示と照合してください。このツールは下位データを配布せず、入力だけから置換対象を自動判定することもありません。
- Windows には v0.6.0 と同じ SDK プロジェクトを用意します。照合用 JSON の project は Project.xml の SHA-256、sources、project_xml、runtime_files はそれぞれ PackageSources、PackageDefinitions、Packages/rjsm-b05-pair 以下の相対パスから SHA-256 への対応表です。区切りは / を使います。

## 再生成する

リポジトリ直下で、新しい出力先と各入力のパスを変数に設定して実行します。追加で Windows 用に変換だけ行うモデルがあれば、末尾に `--extra モデルID` を指定します。

```sh
uv run python -m airports.RJSM.export_trials.base07.build "$out" \
  --models "$north" "$south" "$variant" "$tower" \
  --blender "$blender" --dsftool "$dsftool" \
  --xp-rows "$xp_rows" --xp-exclusions "$xp_exclusions" \
  --ms-rows "$ms_rows" --donor "$donor_json"
```

全モデルの4段階の LOD を検査し、評価後と glTF の三角形数を照合します。X-Plane は OBJ8 の三角形数と旧ファイルを照合し、DSF を逆変換します。試験用の handoff/xp.zip と xp-files.json を使い、民航の下、Global Airports の上に RJSM_B05_Base を置きます。

MSFS は handoff/ms を Windows に渡し、[公式変換と SDK ビルドの手順](windows.md) に従います。両方とも変更前と同じ視点で重複、隣棟と林の欠落、接地、移動中の表示を別途確認してください。
