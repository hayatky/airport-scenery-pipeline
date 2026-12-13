# Airport Scenery Pipeline

宮古空港（ROMY / MMY）を題材に、Codex で制作した Blender モデルから X-Plane 12 と Microsoft Flight Simulator 2024 のシーナリーを生成する工程を検証します。手作業で直した箇所を次回のビルドでも再現できるよう、変換と検査をコードに残します。

![宮古空港の旅客ターミナル](airports/ROMY/images/01_Terminal.jpg)

[空港全体と内装](airports/ROMY/README.md) · [駐機場からの眺め（4K）](airports/ROMY/images/social/02_Airside_Cycles_4K.jpg) · [音楽付き映像と楽曲](airports/ROMY/movie/README.md) · [Blender モデルと無声映像](https://github.com/hayatky/airport-scenery-pipeline/releases/tag/v0.1.0)

## 現在の到達点

v0.1.0 では、空港全体のモデル、生成コード、80 枚の比較用画像、施設ごとのメッシュ集計と検証結果を公開しています。両シミュレーターへの書き出しと実機検証はこれからです。最初に管制塔で変換を試し、同じ工程を旅客棟や空港全体に広げます。[工程と評価方法](docs/WORKFLOW.md)を参照してください。

## 手元で確認する

リポジトリのルートから実行します。Python 3.11 以上の標準ライブラリだけを使います。uv がない場合は `uv run --no-project python` を `python3` に置き換えられます。

~~~sh
uv run --no-project python tools/pipeline.py check
uv run --no-project python tools/pipeline.py plan
uv run --no-project python tools/pipeline.py fetch
uv run --no-project python tools/pipeline.py verify
~~~

- `check` は画像の SHA-256、ギャラリーのリンク、記録済みの検査結果を照合します。Blender での再検査は[空港別の手順](airports/ROMY/AGENTS.md)に従います。
- `plan` は対象施設のメッシュ数と変換先を表示します。設定は [airport.json](airports/ROMY/airport.json) と [targets](targets/) にあります。
- `fetch` は編集用のモデルを `airports/ROMY/model/ROMY.blend` に保存します。既存の変更は上書きしません。`verify` は取得済みのファイルを照合します。両コマンドにそれぞれ `--all` を付けると Cycles 用の別シーン、音楽付き映像、無声映像、楽曲の WAV ファイルも対象になります。

ローカルで [ギャラリー](airports/ROMY/images/index.html) と [4K 比較](airports/ROMY/images/social/Compare.html) をブラウザーで開けます。モデルの制作環境は macOS と Blender 5.3.1 です。実在の設備には推定を含みます。航法には使用できません。

## ライセンス

自作コードは [GPL-3.0-or-later](LICENSE)、自作モデル・画像・映像・文書は [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) です。いずれも商用利用できます。[再配布の条件とクレジット例](LICENSING.md)をご確認ください。
