# ROMY_Maintenance — 整備格納庫とワークショップ

52 の格納庫（24 × 32 m）の床中心を原点とし、53 の天井クレーンや作業設備を組み込んだ。左右の引き戸と中央の通路、折板屋根、側窓、換気設備を再構築した。離れた事務棟、車両、屋外タンク、作業台の小物は省略。

設計値は v0.1.0 のモデルと生成コードに基づく。実在施設の実測値ではない。正面は +Y、接地面は Z = 0 m、基礎下端は −0.8 m。管制塔から WGS84 の局所接平面で換算した概算位置は北緯 24.78068072°、東経 125.29842730°、方位 308.385443°。除外範囲は仮設定。GUID は `A5C78E0B-25AB-416F-A340-A9FCD0749BB0`。

## 再生成と編集

リポジトリのルートから実行する。初回は `work/maintenance/` を作る。既存の作業を保持するため、再実行時は `--run maintenance-next` など未使用の名前を指定する。抽出時に配置基準が変わった場合は manifest.json の位置と除外範囲も確認する。

~~~sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup airports/ROMY/model/ROMY.blend --python-exit-code 1 -P airports/ROMY/scenery/maintenance/extract.py
uv run python airports/ROMY/scenery/maintenance/prepare.py --review
~~~

`cargo/` の計測、部材、レビュー処理と `jetway/` の生成・検査処理を共有する。2048 px 四方の画像の各領域には 16 px の余白を取る。左側は外壁・帯・枠・屋根、右側はガラス・夜間窓・灯具・設備・看板。反復部材で UV を共有し、窓の奥は発光画像で近似する。LOD0〜2 は不透明材質とガラス、LOD3 は不透明材質のみ。

## 確認結果

中央の開口と誘導線、正面灯と側窓の発光を確認。LOD2 で窓を連続した帯にし、LOD3 で通路を暗色面に置き換えた。 参照比較、LOD 比較、昼夜、チェッカー、法線の各画像で外形と反復部の向きを確認した。看板は英語で簡略化している。

`spec.json` の基準は車両などを含む指定コレクション全体のモディファイア適用前の三角形数。各メッシュの適用後の値も evaluated_triangles に記録した。削減率には省略した物も含む。`qa.json` に Blender と glTF エクスポーターのバージョン、各 LOD の実測値、別コピーでの枠幅・帯色・換気設備の変更結果を記録した。OBJ の検査はテスト用データを使う。[Phase 3 の統合検証](../README.md)で公式エクスポート、SDK ビルド、両シムでの表示を確認しました。当時残っていた MSFS 2024 の重複建物は、[Phase 4C・5D の統合検証](../README.md#phase-5d)（`v0.2.0`）で解消し、両シム実機合格済みです。
