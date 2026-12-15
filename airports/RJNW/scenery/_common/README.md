# RJNW の共通制作ツール

施設ごとの `manifest.json` と同じディレクトリに `build.py` を置きます。
次の例はコールバックの使い方を示す検証用の形状です。

```python
from airports.RJNW.scenery._common import coords
from airports.RJNW.scenery._common.atlas import trims

ATLAS = trims(2048)
EDIT_CELL = ("Opaque", "band")


def draw(parts, lod):
    parts["Base"].box(0, 0, coords.SKIRT, 12, 5, 0.8, "concrete")
    parts["Wall"].box(0, 0, 0, 12, 5, 4, "wall", front="band")
    parts["Vent"].box(4, 0, 4, 1, 1, 1, "louver")
    if lod < 3:
        parts["Glass"].arch_vault(0, 0, 4, 6, 4, 1.5, 0.08)


def edit_test(objects):
    for v in objects["Wall"].data.vertices:
        v.co.x *= 1.02
    for v in objects["Vent"].data.vertices:
        v.co.x += 0.5
    return "Wall", "Vent"
```

リポジトリ直下から新しい作業名を指定します。NumPy は画像生成時だけ必要です。

```sh
uv run --with numpy python -c 'from airports.RJNW.scenery._common.workflow import run; run("airports/RJNW/scenery/terminal/build.py", "terminal-01")'
```

- スクリプトは通常の Python と Blender の双方で読み込みます。Blender 専用の import は関数内に置きます。実行環境に応じて `run(..., blender=...)` で実行ファイルを指定できます。
- `box` の Z は底面です。正面は −Y、背面は +Y です。`loft` は頂点数と順序が同じ断面をつなぎ、両端を閉じます。`arch_vault` の長手方向は X、Z はアーチ外側の起点です。
- ガラスなしの施設は Glass を使いません。複数アトラスの場合はマニフェストの `materials` に合わせ、`ROLES` に部品名から材質名への辞書、`ATLAS` に材質名から Atlas への辞書を指定します。`generate(folder, prefix, atlas)` を定義すると既定の画像生成を置き換えられます。トリムを共有する面には個別の AO を焼き込みません。`pbr.bake_relief` は専用の作業シーンで、重複しない UV を持つ受け側のメッシュに使用します。
- `edit_test` は LOD0 の頂点を直接編集し、寸法を変えた部品名と移動した部品名をこの順に返します。色を変える領域には LOD0 で使う `EDIT_CELL` を指定します。生成・検査・編集の結果は `work/<run>/`、比較画像はその下の `review/` に残ります。シミュレーター上の配置と描画は別途確認します。

## 配置の確定

モデルの +X は真方位 66.77°、+Y は 336.77° です。`coords.inverse(target, origin)` は原点からの XY を m で返し、`coords.forward(x, y, origin)` は緯度・経度を返します。原点は省略すると空港標点になります。計算対象は原点から 10 km 以内です。

写真の推定点をそのまま確定値にしないため、ビルドでは配置を書き換えません。施設中心の緯度経度を確定してから `coords.update_placement(manifest, center)` を呼びます。旅客棟は `coords.pier_ends(center)` を設計に使い、実際に制作した両廊下の接続面の中心を `ends={3: (x3, y3), 4: (x4, y4)}` として渡します。どちらかが X-Plane の支点から 10 cm 以上ずれると更新を中止します。

## 保存したファイルに個人用のパスが残っていないか確認する

搭乗橋を新しい `work/common-smoke-*/` に生成し、本体、編集後のコピー、リグ付きモデルの各ファイルを展開して個人用のパスを検査します。各モデルの全 LOD に対して `inspect_asset.py` も実行します。レビュー画像のレンダリングは省略します。

```sh
uv run --with numpy --with zstandard python -m airports.RJNW.scenery._common.smoke
```

通常のビルドでも本体と編集後のコピーを検査します。Python 3.11〜3.13 では Zstandard の展開に `--with zstandard` が必要です。Python 3.14 以降は標準ライブラリを使います。
