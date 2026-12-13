from pathlib import Path
from PIL import Image
import io,base64,json,re,zipfile
def jpg(path,w=1440):
    im=Image.open(path).convert('RGB')
    im.thumbnail((w,w),Image.Resampling.LANCZOS)
    b=io.BytesIO()
    im.save(b,'JPEG',quality=90,optimize=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
def read(n):
    d=json.loads(Path('work/film/'+n+'.json').read_text())
    for k in ['geometry','placement']:d[k]=len(d[k])
    return d
d=read('original')
assert d==read('rebuilt') and not d['external_files']
src=Path('references/SOURCES.md').read_text()
urls=re.findall(r'\((https://[^)]+)\)',src)
def url(s):return next(x for x in urls if s in x)
Path('movie/ROMY-Making-Of.html').write_text("""<!doctype html><html lang="ja"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>宮古空港を一から作る ｜ ROMY</title>
<style>
body{background:#f6f5ee;color:#103139;font:16px/1.9 "Hiragino Sans",sans-serif;margin:auto;width:min(90%,1100px);padding-bottom:65px}
header,footer{display:flex;justify-content:space-between;padding:22px 0;border-bottom:1px solid #aac3be}
header,footer,b{font:700 12px/1.7 Arial,sans-serif;letter-spacing:.12em;color:#13665d}
h1{font-size:clamp(26px,4.6vw,54px);margin:.5em 0;line-height:1.35}
h2{font-size:clamp(20px,3vw,32px);margin:.2em 0;line-height:1.5}
p{max-width:46em}a{color:#00665e;text-underline-offset:4px}section{padding:34px 0;border-bottom:1px solid #aac3be}
img{width:100%;display:block}figure{margin:0}figcaption,small{display:block;font-size:14px;line-height:1.8;margin:10px 0;color:#365b5f}
#pair{position:relative;--x:48%;overflow:hidden}
#before{position:absolute;inset:0;height:100%;clip-path:inset(0 calc(100% - var(--x)) 0 0)}
#pair:after{content:"";position:absolute;left:var(--x);top:0;bottom:0;width:3px;background:white;pointer-events:none}
input{width:100%;margin:10px 0;accent-color:#00766d;cursor:ew-resize}
.row{display:flex;justify-content:space-between;gap:2%;font-size:14px}.row figure{width:49%}
blockquote{background:#0e3037;color:white;margin:18px 0;padding:1.3em;font-size:clamp(16px,2vw,22px)}
code{display:block;overflow-wrap:anywhere;font-size:13px}summary{cursor:pointer;color:#10635a}
@media(max-width:660px){.shots{display:block}.shots figure{width:auto;margin-top:16px}header,footer{font-size:10px}body{font-size:15px}}
</style><header><span>ROMY　 /　 MMY</span><span>MIYAKO AIRPORT　 ·　 MAKING OF</span></header>
<h1>宮古空港を一から作る</h1>
<p>人が空港の制作を指示したのは、最初の1回。そこからは Codex（GPT-6.3 Astra）が自分で参考画像を探し、Blender で立体を作り、試写を見てコードを書き直しました。</p>
<div id="pair"><img src="@after" alt="完成した旅客ターミナル"><img id="before" src="@before" alt="初期の旅客ターミナル"></div>
<input type="range" min="0" max="100" value="48" aria-label="初期の画像が占める割合" oninput="document.getElementById('pair').style.setProperty('--x',this.value+'%')">
<div class="row"><strong>初期の試写</strong><span>← 左右に動かして比較 →</span><strong>完成</strong></div>
<small>制作中に保存した2枚の画像です。カメラの位置と画角にはわずかな違いがあります。</small>
<section><b>01　 /　 BRIEF</b><h2>空港の制作依頼から抜粋</h2>
<blockquote>宮古空港（ROMY）を制作してください。<br>品質には妥協せず、空港全体を丁寧に作り込んでください。</blockquote>
<p>空港制作の手順をまとめたスキル「airport-scenery」を使用。モデルの制作にかかったのは実作業が約1時間58分、レンダリングの待ち時間が約49分で、合計約2時間47分です。動画の制作と再構築の検証はその後に行いました。</p></section>
<section><b>02　 /　 REFERENCES</b><h2>2,000 mの滑走路から、窓の幅まで</h2>
<p>AIは<a href="@gsi">国土地理院の航空写真</a>と<a href="@aip">飛行場図</a>を照合し、滑走路を物差しに建物や道路の位置を決めました。館内は<a href="@floor">空港公式のフロアガイド</a>、屋根や中庭は<a href="@arch">設計者の竣工写真</a>を参照しました。</p>
<div class="row shots"><figure><img src="@roof" alt="屋根と天窓"><figcaption>最初の試写では、屋根が浮いて見えました。高窓を囲む白い枠と斜材を足し、壁と屋根をつなぎました。</figcaption></figure>
<figure><img src="@court" alt="中庭の花壇"><figcaption>写真を見直して花壇を二列に分け、屋根を突き抜けていた斜材も短くしました。</figcaption></figure></div></section>
<section><b>03　 /　 GEOMETRY</b><h2>貝殻も、一つずつ立体に</h2>
<p>既製の3Dモデルや画像テクスチャは使っていません。空のシーンから Python で建物や備品、植栽を生成しました。案内表示の文字には macOS のシステムフォントを使いました。</p>
<img src="@lion" alt="ロビーに立つ貝殻のシーサー"></section>
<section><b>04　 /　 REBUILD</b><h2>同じコードで、もう一度作れるか</h2>
<p>制作後に別のフォルダへ生成コードだけを移し、Blender 5.3.1 で空港を再構築しました。完成モデルと比べると、全1,015メッシュの形状と全10,184オブジェクトの配置が一致しました。</p>
<details><summary>照合した項目と両モデルに共通の SHA-256 値</summary>
<p>頂点座標、面の構成、面ごとの材質番号、材質スロットの名称など</p><code>@mesh</code>
<p>オブジェクト名、種類、データ名、所属コレクション、ワールド変換行列</p><code>@layout</code>
<small>この検証が示すのは形状と配置の再現性です。人からの指示回数は制作時のやり取りに基づきます。</small></details>
</section><small>空港を公開資料から再構成した非公式のCG作品です。寸法の一部、非公開の施設内や車両の配置には推定を含みます。掲載画像はすべてこのモデルの制作過程で出力しました。</small>
<footer><span>MIYAKO　 /　 JAPAN</span><span>CODEX　 ×　 BLENDER</span></footer></html>""".replace('@after',jpg('images/01_Terminal.jpg')).replace('@before',jpg('movie/initial.jpg')).replace('@roof',jpg('images/57_Roofs.jpg',890)).replace('@court',jpg('images/37_Court.jpg',890)).replace('@lion',jpg('images/54_Shisa.jpg')).replace('@gsi',url('maps.gsi')).replace('@aip',url('ROMY_chart')).replace('@floor',url('floor-guide')).replace('@arch',url('kuniken')).replace('@mesh',d['mesh_hash']).replace('@layout',d['layout_hash']))

with zipfile.ZipFile('movie/ROMY-Rebuild.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(Path('src').glob('*.py')):
        if p.stem in 'verify preserve render walk paths surfaces clay contact'.split():continue
        assert p.read_bytes()==(Path('work/film/rebuild')/p).read_bytes()
        z.write(p,'ROMY-Rebuild/'+str(p))
    z.write('movie/compare.py','ROMY-Rebuild/compare.py')
    z.writestr('ROMY-Rebuild/reference.json',json.dumps(d,indent=2))
    z.writestr('ROMY-Rebuild/README.txt','''宮古空港 ROMY  /  形状と配置の再現手順

検証した環境は macOS、Blender 5.3.1 です。案内表示に macOS の /System/Library/Fonts/* W6.ttc を使用します。フォントや Blender のバージョン、計算環境の差で結果が変わる場合があります。
展開した README.txt があるフォルダで、以下を実行します。既に同名の出力がある場合は停止します。

B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup -t 6 --python-exit-code 1 -P src/build.py -- recreated.blend
"$B" -b --factory-startup recreated.blend --python-exit-code 1 -P compare.py -- recreated.json

最後に出力される 3D SHA256 の2つの値と件数を reference.json の mesh_hash、layout_hash、geometry、placement と順に比較します。元の完成モデルと別フォルダで再構築したモデルから同一の値が得られました。メッシュと配置の比較です。全ファイルのバイト列、質感や照明、制作した人やツールの履歴は対象外です。
公開資料から作った鑑賞用の推定モデルです。実地の運航には使用できません。''')
