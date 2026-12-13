# 開発手順

- 空港固有のモデルと生成処理は airports/<ICAO>/ に置き、その階層の AGENTS.md も読む。共通処理は tools/、変換先ごとの設定と処理は targets/ に置く。
- 配布したモデルを直接変更せず、作業用のコピーを work/ に作る。手編集がある場合は再生成の前に差分を確認する。
- ルートで uv run --no-project python tools/pipeline.py check と plan を実行する。配布物の更新時は verify --all も実行する。シミュレーターで未確認の工程は明記する。
- 公開前に git diff --cached と対象ファイルを点検する。local-only/、外部の参考画像、公開許可のない音源、SDK、個人情報を含むログを公開しない。大容量の成果物は新しいタグの Releases に置き、airport.json と検証結果を合わせて更新する。
