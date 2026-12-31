# RJSM 基地地区の試験用文書と Blender 編集用 ZIP

リポジトリのルートから実行します。出力先は毎回新しいディレクトリを指定してください。モデル、実行用 ZIP、採用リストは別途用意します。ここには梱包に必要な日英文書と処理だけを置きます。

## 実行用の文書

```sh
P=airports/RJSM/scenery/base05_context/packaging
uv run --no-project python "$P/stage.py" xp xp-docs
uv run --no-project python "$P/stage.py" msfs msfs-docs --ms-zip input/base.zip
```

MSFS は基地地区の ZIP 内で manifest.json と layout.json が揃う唯一のパッケージ名を日英の説明に挿入します。両シムとも日英の説明、NOTICE.md、LICENSING.md、ルートの LICENSE と LICENSES/CC-BY-SA-4.0.txt の計6件を出力します。実行用 ZIP は変更しません。既存の export_trials/base05/trial_zip.py に渡す docs 引数には上の `"$P"` を指定できます。

## 編集用の入力と実行

採用した各建物のディレクトリに、同名の .blend、textures 内の PNG 5枚、SHA256SUMS を用意します。画像名は `T_<建物名>_Opaque_<種類>.png` で、種類は BaseColor、Normal、Metallic、Roughness、Emissive です。SHA256SUMS には各ファイルの SHA-256 と建物ディレクトリからの相対パスを空白で区切って1行ずつ記録します。既存の検査済みの一覧があればそのまま使います。

input/models.json に各建物を `[対象, このJSONからの相対ディレクトリ, SHA256SUMS自体のSHA-256]` で並べます。両シム共用は Common、シム別に異なる同名のモデルは別の行と別のディレクトリを使います。

以下は XP の Arc D・Gable D・East C と MSFS の Arc B・West B を選ぶ例です。各入力を input 内のシム名の下に置き、採用する入力の SHA256SUMS を別途照合してから実行します。この例は手元の入力を固定するためのもので、出所の確認は行いません。

```sh
uv run --no-project python - <<'PY'
import hashlib
import json
from pathlib import Path

root = Path("input")
rows = []
for sim, names in [
    ("XPlane", ["MainArc", "MainGable", "MainEast"]),
    ("MSFS", ["MainArc", "ContextWest"]),
]:
    for name in names:
        folder = f"{sim}/RJSM_B05{name}"
        pin = hashlib.sha256((root / folder / "SHA256SUMS").read_bytes()).hexdigest()
        rows.append([sim, folder, pin])
with (root / "models.json").open("x", encoding="utf-8") as f:
    json.dump(rows, f, indent=2)
PY
```

```sh
P=airports/RJSM/scenery/base05_context/packaging
uv run --no-project -p 3.11 "$P/prepare.py" input/models.json checked
```

uv がスクリプト内の依存指定から bpy 4.5.17 などを用意します。検査にはリポジトリの tools/inspect_asset.py と tools/asset_rules.py を使います。最適化で assert を無効にしないでください。

成功すると checked/RJSM-B05-Blender-TEST.zip と SHA256SUMS ができます。ZIP には選択したモデル、参照する画像、収録一覧付きの説明を含む文書6件だけが入ります。展開後に形状・UV・材質の接続・画像を照合し、端末情報の残留を検査します。各モデルの4段階の LOD を検査し、別コピーで頂点・UV・位置の変更と再読込を試します。検査記録と編集テスト用コピーは配布対象外です。

## 隔離して確認した範囲

過去の作業ディレクトリを含まない別の場所に上記の処理、ライセンス、検査モジュール、外部入力だけを置いて実行しました。XP 3件と MSFS 2件の形状等の検査値と PNG 25枚の SHA-256 は以前の試験結果と一致しました。MSFS の文書生成には模擬 ZIP を使いました。元の建物の生成、ZIP のバイト単位の一致、シミュレーターの動作はこの検査の対象外です。
