# のと里山空港の映像と音楽を再生成する

リポジトリのルートで実行します。制作環境は macOS、Blender 5.3.1（Cycles / Metal）、uv、FFmpeg（h264_videotoolbox 対応）、ffprobe です。字幕には macOS のヒラギノ角ゴシック W6 と Helvetica Neue を使います。Python の依存パッケージは各スクリプトの冒頭で指定しています。

1. RJNW の Blender Sources ZIP を空のフォルダーに展開します。下の例では展開先を `airports/RJNW/work/pv_models` としています。各施設の `packed` は移動せず、旅客棟・搭乗橋・格納庫・車庫・管制塔の各モデルが展開先にそれぞれ一つある状態にします。
2. 次のコマンドで音楽、静止画、映像の順に生成します。Blender の実行ファイルは必要に応じて読み替えてください。

```sh
uv run airports/RJNW/movie/generate_audio.py
RJNW_MODELS=airports/RJNW/work/pv_models \
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 8 \
  --python-exit-code 1 -P airports/RJNW/movie/render_stills.py
uv run airports/RJNW/movie/build_pv.py
```

出力先は `airports/RJNW/work/pv/` の `RJNW-Theme.wav` と `RJNW-PV.mp4` です。再実行すると作業用の出力を更新します。配布ファイルを置く `movie/` は上書きしません。

- **音楽**　乱数シード 723、108 BPM で鍵盤、ベル、ベース、パッド、打楽器と残響を合成します。外部音源は使いません。FFmpeg でラウドネスを測定・調整し、48 kHz、16 bit、ステレオ PCM で保存します。
- **静止画**　モデルはメモリー上で開き、搭乗橋は伸長した姿勢にします。8 枚の PNG を `work/pv_renders/` に書き出します。一部だけ撮り直す場合は Blender のコマンド末尾に `-- atrium bridge` のようにカット名を追加します。
- **映像**　[実機画像](../scenery/images/) 8 枚と静止画 8 枚を使用します。`build_pv.py` の各行には素材名、出典、日英字幕、正味フレーム数、開始・終了時の倍率と切り抜き位置を記録しています。位置は余白に対する横・縦の比率（0〜1）です。0.8 秒のクロスフェードでつなぎ、1920 × 1080、60 fps、H.264 / AAC で出力します。最後に ffprobe で映像と音声が 68 秒、映像が 4,080 フレームであることを検査します。

中間動画は `work/pv/cache/` で再利用します。フォントやエンコーダーの変更後はキャッシュを別の場所に移して再生成してください。レンダリングや圧縮の結果は実行環境により変わるため、配布物の SHA-256 は配布ファイル自体で検証してください。
