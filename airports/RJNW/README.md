# のと里山空港（RJNW）Milestone 1

[8施設のモデルと配置](scenery/README.md)を、リポジトリのコードとインストール済みの日本語フォントから生成します。参考写真や既存の Blender ファイルは不要です。基準点は北緯37.2933333°、東経136.9622222°、標高218.9 m です。

## Windows での再生成

リポジトリ直下で PowerShell を開きます。パスが長くなるため、短いパスにチェックアウトしてください。Blender 4.5.17 LTS、uv、日本語フォントを用意します。Noto Sans JP、メイリオ、游ゴシックを検索し、macOS ではヒラギノも使えます。フォントを固定する場合は `RJNW_SIGN_FONT` にフォントファイルの絶対パスを設定します。フォントによって看板の字形と三角形数が変わります。

```powershell
$env:BLENDER_BIN = "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe"
$env:PYTHONUTF8 = "1"
$run = "m1"
$facilities = "jetway","terminal","tower","cargo","garage","hangar","power","rescue"
foreach ($f in $facilities) {
    uv run --with numpy --with zstandard python -c "import sys; from airports.RJNW.scenery._common.workflow import run; run(sys.argv[1], sys.argv[2], review=False)" "airports/RJNW/scenery/$f/build.py" "$run-$f"
    if ($LASTEXITCODE) { throw "Build failed for $f" }
}
```

各回で未使用の `$run` を指定します。`airports/RJNW/work/<run>-<facility>` にモデル、画像、全 LOD の検査結果、編集試験用コピー、標準 glTF、両シミュレーター用の画像を生成します。`review=False` を外すと確認画像も作成します。Python から指定した `run(..., blender=...)` は旅客棟のベイクを含めて環境変数より優先されます。

## シミュレーター向けの書き出し

Blender 4.5 のユーザー環境に XPlane2Blender 4.4.0 と Asobo 5.4.7 を用意し、XPlane2Blender を有効にします。SDK 1.5.7 付属の Asobo には [Blender 4.5 用の互換修正](../ROMY/scenery/smoke_test/README.md#windows-での再現手順) が必要です。書き出し時はユーザー設定を読み込みます。

```powershell
foreach ($f in $facilities) {
    $d = "airports/RJNW/work/$run-$f"
    $s = "airports/RJNW/scenery/$f"
    if ($f -eq "jetway") {
        uv run python "$s/export_xp12_movable.py" $d
        if ($LASTEXITCODE) { throw "OBJ8 failed for $f" }
        & $env:BLENDER_BIN -b --python-exit-code 1 -P "$s/export_msfs_movable.py" -- $d --official
    } else {
        $asset = (Get-Content -Raw -Encoding UTF8 "$s/manifest.json" | ConvertFrom-Json).asset
        uv run python targets/xplane12/scaffold.py $d "$s/manifest.json"
        if ($LASTEXITCODE) { throw "Scaffold failed for $f" }
        & $env:BLENDER_BIN -b "$d/$asset.blend" --python-exit-code 1 -P targets/xplane12/export_obj.py
        if ($LASTEXITCODE) { throw "OBJ8 failed for $f" }
        & $env:BLENDER_BIN -b "$d/$asset.blend" --python-exit-code 1 -P targets/msfs2024/export_gltf.py -- "$s/manifest.json"
    }
    if ($LASTEXITCODE) { throw "MSFS export failed for $f" }
}
```

単一アトラスの静止モデルは XPlane2Blender、複数材質の静止モデルと[可動搭乗橋](scenery/jetway/README.md)は専用の OBJ8 出力を使います。MSFS 向けの法線は生成時に `pack_textures.py --flip-normal-y` で一度変換します。搭乗橋の公式出力では DirectX 宣言、ボーンとスキン、8アクション、ノード ID、画像のバイト一致、TextureLib の XML を確認します。

## 検証範囲

macOS の Blender 4.5.17 LTS で8施設の生成、全4段階の LOD 検査、編集試験、標準 glTF、OBJ8 を確認しました。単一アトラスには XPlane2Blender 4.4.0-rc.1 を使用しました。Windows 上の動作、RJNW の Asobo 公式出力、SDK ビルド、シミュレーター上での表示と搭乗橋の接続は未検証です。
