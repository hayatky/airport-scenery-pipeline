# 基地地区単独の確認専用。実機は別途承認後

停止時に未使用先に一式をコピーし、ZIP外のREADYとSHA256SUMS、全行を照合。次にZIPを別の空フォルダーに展開し、そこを $expanded として実行する。
~~~powershell
$ErrorActionPreference='Stop'
if ((Get-FileHash SHA256SUMS).Hash -ne (Get-Content READY -Raw).Trim()) {throw 'READY'}
Get-Content SHA256SUMS | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash -LiteralPath $p).Hash -ne $h) {throw $p} }
$rows=Get-Content files.sha256
if (@(Get-ChildItem -LiteralPath $expanded -File -Recurse -Force).Count -ne $rows.Count) {throw 'inventory'}
$rows | ForEach-Object { $h,$p = $_ -split '  ',2; if ((Get-FileHash -LiteralPath (Join-Path $expanded $p)).Hash -ne $h) {throw $p} }
~~~
既存設定と一覧を保存。民間パックが読み込まれる構成の場合はそのまま単独試験を始めない。民間の削除・上書きや同名先への結合は禁止。旧試験パック、目印、除外単独も併用しない。ZIP内の単独導入説明に従い、実行用の1フォルダーだけを追加。実行分はruntime.sha256で導入前後と撤去前に全件を照合する。ハッシュの基準はXPルートまたはCommunity。XPは既存のxp-integrated02/check_base.pyと同じ全下位照合、Global Airports直前と実ログの確認も必須。MSは既定駐機80件の維持も確認する。

昼夜の重複・欠落と周囲の維持を民間併用時と比較。XPはArc扉・Gable両側・East背面、MSはBow張出し5秒/25秒・West背後と地表・Arc夜間を記録。異常なら停止。停止後は今回の追加分だけ撤去し設定と一覧を復元照合。ZIP外の検査記録はシムに入れない。
