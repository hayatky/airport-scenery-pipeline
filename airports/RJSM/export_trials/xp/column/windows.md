# 停止中の全下位タイル照合専用。実機への導入禁止

READY は資料の転送完了だけを示す。XPは起動しない。どちらのDSFもCustom Sceneryへ置かない。既存DSF、設定、並び順を変更しない。接合部修正前のstair01を比較用に使用。OBJ・庇灯は同梱していない。

- A-fac7.dsf はstair01と同一。主棟の既存7矩形だけ。照合失敗・漏れ・不明時は後続の統合でAの除外条件を維持。
- B-fac7-str1.dsf はAにsim/exclude_strを1件追加。既定白柱9本の列の始点だけを囲む。全照合合格時のみ後続の統合候補。ここでは導入しない。

## Windows PowerShell

1. 資料一式をXPの外の新規ローカルフォルダへコピーし、そこを作業ディレクトリにする。$xpはXPルート、$toolはDSFToolの絶対パス。scenery_packs.ini、Global Scenery、直近のLog.txtを突き合わせ、主棟の予定位置より下の有効な +40+141.dsf をベースメッシュまで列挙する。別名・リンク先も確認し、無効なパックは区別する。
2. Global Airportsを先頭にし、残りの全パスを $others に入れる。自動列挙は行わない。出力先は未使用のローカルフォルダ名。READYはSHA256SUMS自体のSHA-256。スクリプトが全ファイルと両DSFの差を確認し、各DSFを全体逆変換して検査する。

~~~powershell
$tile = 'Earth nav data/+40+140/+40+141.dsf'
$globalTile = Join-Path "$xp/Global Scenery/Global Airports" $tile
$others = @(
    (Join-Path "$xp/Global Scenery/X-Plane 12 Global Scenery" $tile)
    # ほかに有効な下位タイルがあればその絶対パスも追加
)
uv run --no-project python -B audit.py "$tool" .\audit-result02 "$globalTile" @others
if ($LASTEXITCODE) { throw 'B withheld' }
~~~

3. Global AirportsのSHA-256はC79A2647E93BF27119E9843C2914EB5E359565ADE0E22C7A4F1AB2D96E583937。2015ファサード中7件、全.str中で定義6のcolumn_row_4m_80a.str 1列だけが対象。他タイルは対象列0件。元精度と単精度で境界接触を含め他列の頂点がないこと。既存7矩形のファサード検査はGlobal Airportsのみ。全タイルの列挙数とChecked supplied tilesを照合。各パス、件数、判定、エラーを報告し、既定データや逆変換ファイルは共有しない。異常時は範囲を広げずAを維持。描画結果は未判定。


## column-xp02 での再照合

join01とcolumn-xp01のDSFは変更しない。Windowsの同じDSFToolでA/Bを新規に逆変換し、既知の組（Aと0.0、Iと−1.0）だけを基準と照合。HEIGHTSは高度の量子化幅と最小値。0.03125×65535＋最小値で上限を確認する。今回は高度指定のない地面追従OBJECTが2件だけで、地形パッチ・OBJECT_MSL・OBJECT_AGLはない。最小値の差を機体や主棟の1 m移動とは扱わない。両者のヘッダ・HEIGHTSを含む全命令を比較し、指定列除外の追加1件だけを許可する。

Windows既報のGlobal Airportsと標準ベースメッシュの両ハッシュを必須とする。結果は6列中1列と0列中0列が目安。A changed等のエラー時はBを保留し、手順の省略やDSFの再コンパイルはしない。
参照 [DSFToolのテキスト形式](https://github.com/X-Plane/xptools/blob/master/src/DSFTools/README.dsf2text) と [変換処理](https://github.com/X-Plane/xptools/blob/master/src/DSFTools/DSF2Text.cpp)。
