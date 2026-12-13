"""Run from ROMY-Scenery, using Python with numpy and Pillow."""
from PIL import Image, ImageFont, ImageDraw, ImageEnhance, ImageFilter
import numpy as np,glob,os
from pathlib import Path
from functools import lru_cache
root=Path("work/film")
gfx=root/"gfx"
gfx.mkdir(exist_ok=True)
W,H=1920,1080
base="/System/Library/Fonts/"
@lru_cache(None)
def font(size,face='jp'):
    if face=='code': return ImageFont.truetype(base+'SFNSMono.ttf',size)
    if face in ['en','bold','medium']:return ImageFont.truetype(base+'Avenir Next.ttc',size,index={'bold':0,'en':2,'medium':5}[face])
    return ImageFont.truetype(glob.glob(base+'* W'+("6" if face=='jp' else "3")+'.ttc')[0],size)
white=(253,251,243)
mint=(117,243,225)
gold=(255,188,124)
ink=(10,30,39)
def label(d,x,y,words,size,col=white,face='jp',space=0,anchor='lm'):
    ft=font(size,face)
    if not space:
        d.text((x,y),words,font=ft,fill=col,anchor=anchor)
    else:
        for ch in words:
            d.text((x,y),ch,font=ft,fill=col,anchor='lm')
            x+=ft.getlength(ch)+space
def photo(path):
    return Image.open(path).convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
def save(im,i,k):
    im.save(gfx/f"{i:02}_{k:03}.jpg",quality=99,subsampling=0)
def band(im,top,density=.9,reverse=False):
    v=np.clip((np.arange(H)-top)/(H-top),0,1)
    alpha=np.uint8(255*(v*v*(3-2*v))**.69*density)
    if reverse:alpha=alpha[::-1]
    grad=Image.new('RGBA',(W,H),(4,19,29))
    grad.putalpha(Image.fromarray(alpha[:,None]).resize((W,H)))
    im.alpha_composite(grad)
def tag(d,x,y,s):
    d.line((x,y,x+63,y),mint,5)
    label(d,x+85,y,s,27,mint,'en',3)
def badge(d,x,y,s):
    d.rounded_rectangle((x,y,x+font(29).getlength(s)+56,y+65),radius=4,fill=ink)
    label(d,x+28,y+33,s,29)
# Exact excerpts from the brief. The only background is a render of our own airport.
im=photo('images/02_Airside.jpg').filter(ImageFilter.GaussianBlur(9))
im=Image.blend(im,Image.new("RGB",im.size,(4,24,32)),.76)
d=ImageDraw.Draw(im)
tag(d,125,166,"THE BRIEF     /     01")
label(d,122,294,"人からの制作指示は、最初の1回だけ。",65)
d.line((128,421,128,719),mint,5)
label(d,181,461,"宮古空港（ROMY）を制作してください。",55)
label(d,181,580,"品質には妥協せず、空港全体を丁寧に",52,white,"light")
label(d,181,675,"作り込んでください。",52,white,"light")
label(d,179,793,"実際の指示から抜粋",30,(196,219,222),"light")
label(d,125,944,"以降は Codex（GPT-6.3 Astra）が自律的に制作。",39,mint)
for k in range(2):save(im,24,k)
# Rendered plan, with dimensions taken from the runway mesh.
im=photo('images/45_Masterplan.jpg')
d=ImageDraw.Draw(im)
d.line((214,315,1762,315),white,4)
for x in [214,1762]:
    d.line((x,287,x,372),white,4)
    d.ellipse((x-8,307,x+8,323),fill=mint)
d.rectangle((864,271,1114,355),fill=ink)
label(d,989,313,"2,000 m",42,mint,"en",anchor='mm')
badge(d,108,103,"参照資料　国土地理院・AIP Japan・宮古空港公式サイト ほか")
for k in range(2):save(im,1,k)
# Build a line rendering from the projected 3D mesh. Numerical values are from terminal.py.
geo=np.load(root/'geometry.npz')
for k in range(2):
    im=Image.new('RGB',(W,H),ink);d=ImageDraw.Draw(im)
    for x in range(0,W,56): d.line((x,0,x,H),(18,45,54))
    for y in range(0,H,56): d.line((0,y,W,y),(18,45,54))
    label(d,115,116,'BLENDER    /    PYTHON',28,mint,'en',4)
    src=Path('src/terminal.py').read_text().splitlines()
    label(d,114,203,"terminal.py",39,white,"code")
    for row,lineno in enumerate([279,280,281,282,283,284,285,286,287,291,292]):
        t=src[lineno-1][4:]
        label(d,115,267+row*39,str(lineno),22,(109,152,160),'code')
        label(d,198,267+row*39,t,25,gold if lineno in [291,292] else white,'code')
    canvas=Image.new("RGB",(2400,1520),ink);e=ImageDraw.Draw(canvas)
    for section in (['10','13','14'] if k==0 else ['10','13','14','11','12']):
        lines=geo[section];seg=(lines-[960,550])*1.24+[1200,760]
        length=np.linalg.norm(seg[:,0]-seg[:,1],axis=1)
        for a,b in seg[length>(8 if section in ['11','12'] else 3)]:
            e.line([tuple(a),tuple(b)],(255,157,105) if section in ['11','12'] else (130,213,213),width=2)
    im.paste(canvas.resize((1110,703),Image.Resampling.LANCZOS),(753,91))
    d.line((752,91,752,794),(49,99,109),2)
    label(d,804,152,"ROMY    /    TERMINAL",24,mint,'en',3)
    save(im,2,k)
for k,path in enumerate(['movie/initial.jpg','images/01_Terminal.jpg']):
    im=photo(path)
    d=ImageDraw.Draw(im)
    badge(d,121,97,"初期の試写" if not k else "完成モデル")
    save(im,3,k)
captions=[
("ROMY    /    MMY      OKINAWA, JAPAN","宮古空港","AIが一から作った空港。実作業は約2時間。"),
("01     RESEARCH","AIが自ら集めた航空写真と飛行場図。","滑走路の長さを基準に、建物と道路を配置。"),
("02     MODELING","空のシーンから、AIがコードで造形。","既製の3Dモデルも、外部の画像テクスチャも使っていません。"),
("03     FIRST RENDER   /   FINAL","初期の試写から、完成まで。","人の手直しなしで、AIが写真との照合と修正を繰り返しました。"),
("04     ROOF DETAIL","赤瓦の屋根を分ける、ガラスの天窓。","上空からの写真に合わせ、棟の向きと天窓の幅を修正。"),
("MIYAKO AIRPORT    /    FORECOURT","ヤシの木の間を抜けて、正面玄関へ。",""),
("CURBSIDE","車寄せ",""),
("1F    /    CENTRAL HALL","中央の吹き抜け",""),
("1F    /    SHELL SHISA","貝殻のシーサー","写真を貼らず、たてがみの貝殻も立体で作りました。"),
("1F    /    DEPARTURES","チェックインカウンター",""),
("1F    —    2F","天窓の下を、2階へ。",""),
("2F    /    SHOPPING","売店通り","棚に並ぶ箱や瓶も、一つずつ立体に。"),
("2F    /    COURTYARD","ガラス越しの中庭","設計者の写真を見直し、花壇を二列に分けました。"),
("2F    /    BOARDING LOUNGE","搭乗待合室",""),
("2F    /    AIRSIDE CORRIDOR","搭乗口から、機体へと続く通路。","AIが33経路を調べ、通路をふさぐ柱や手すりを修正。"),
("06    /    PASSENGER BRIDGE","ガラス張りの搭乗橋",""),
("APRON    /    BRIDGE DETAIL","伸縮通路の下に、車輪と配線。",""),
("APRON    /    GROUND HANDLING","搭乗橋の下を通る業務道路",""),
("AIR TRAFFIC CONTROL","管制塔",""),
("CARGO TERMINAL","貨物上屋",""),
("AIRPORT RESCUE","空港消防庁舎","庁舎の位置と車両の細部は推定です。"),
("RUNWAY 22    /    FINAL APPROACH","滑走路の両端には、7.8 mの高低差。","飛行場図の9地点の標高から、路面の勾配を再現。"),
("REBUILD TEST    /    BLENDER 5.3.1","生成コードだけで、空港を再構築。","全1,015メッシュの形状と、全10,184オブジェクトの配置が一致。"),
("MIYAKO AIRPORT     /     ROMY","宮古空港","3D制作  Codex  /  GPT-6.3 Astra       音楽  Coral Air  /  ACE Music"),
("","","")]
for i,(header,title,sub) in enumerate(captions):
    im=Image.new("RGBA",(W,H),(0,0,0,0))
    if i!=24:
        large=i in (0,23)
        band(im,425 if large else (503 if sub else 598),.91 if sub else .79)
        d=ImageDraw.Draw(im)
        if large:
            tag(d,109,691,header)
            label(d,101,811,title,126,white,'jp',10)
            label(d,112,948,sub,42 if i==0 else 34)
        else:
            y=824 if sub else 898
            tag(d,109,y-79,header)
            label(d,105,y+8,title,56 if len(title)<18 else 51)
            if sub:label(d,109,y+104,sub,37,white,"jp")
    tmp=gfx/f"{i:02}.tmp"
    tmp.write_bytes(im.tobytes())
    tmp.replace(gfx/f"{i:02}.rgba")
