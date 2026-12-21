#!/usr/bin/env python3
"""IFYS « Le Rendez-vous musical » – builds the 12:00 Reel (silent, 27 s) and the 5 Story cards
from a JSON spec. Usage: python3 music.py spec.json OUTDIR
Needs: ffmpeg, Pillow, numpy, opencv-python, playwright + a Chrome (google-chrome) for the cards.
Fonts: DM Serif Display (npm @fontsource/dm-serif-display, converted to TTF) + Inter (system)."""
import json, sys, os, math, subprocess, glob, html
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
spec=json.load(open(sys.argv[1])); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
HERE=os.path.dirname(os.path.abspath(__file__))
def font_path():
    d=os.path.join(HERE,"fonts"); os.makedirs(d,exist_ok=True)
    if not os.path.exists(f"{d}/DMSerif-normal.ttf"):
        subprocess.run(f"cd {d} && npm pack @fontsource/dm-serif-display >/dev/null 2>&1 && tar xzf fontsource-dm-serif-display-*.tgz",shell=True)
        from fontTools.ttLib import TTFont
        for s in ("normal","italic"):
            f=TTFont(f"{d}/package/files/dm-serif-display-latin-400-{s}.woff2"); f.flavor=None; f.save(f"{d}/DMSerif-{s}.ttf")
    return d
FD=font_path()
INTER=(glob.glob("/usr/share/fonts/opentype/inter/")+[""])[0]
def inter(s,w="Regular"):
    try: return ImageFont.truetype(INTER+f"Inter-{w}.otf",s)
    except Exception: return ImageFont.truetype("DejaVuSans-Bold.ttf" if w!="Regular" else "DejaVuSans.ttf",s)
serif=lambda s: ImageFont.truetype(f"{FD}/DMSerif-normal.ttf",s)
serifi=lambda s: ImageFont.truetype(f"{FD}/DMSerif-italic.ttf",s)
W,H,FPS=1080,1920,30
BG=(18,16,20); GOLD=(224,180,90); TXT=(244,239,230); MUT=(201,193,180)
# ---------------- REEL ----------------
def layer(items):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for (y,text,font,col) in items:
        for line in text.split("\n"):
            size=font.size
            while d.textlength(line,font=font)>W-140 and size>30:
                size-=4; font=font.font_variant(size=size)
            w=d.textlength(line,font=font); d.text(((W-w)/2,y),line,font=font,fill=col); y+=int(size*1.12)
    return np.array(im)
r=spec["reel"]; S=[]
def scr(a,b,items): S.append((a,b,layer(items)))
scr(0,4,[(560,r["hook_fr"],inter(52,"Medium"),TXT),(980,r["hook_unit_fr"],serif(120),TXT),(1220,"EN · "+r["hook_en"],inter(36),MUT),(1280,"ΕΛ · "+r["hook_gr"],inter(36),MUT)])
scr(4,7.5,[(640,"Tu la\nconnais ?",serif(190),TXT),(1130,"Do you know it?  ·  Την ξέρεις;",inter(44),MUT)])
scr(7.5,11.5,[(520,spec["artist"].upper(),inter(56,"SemiBold"),GOLD),(640,"« "+spec["song"]+" »",serifi(120),TXT),(840,r["meta_line"],inter(40),MUT),(960,r["award_line"],inter(44,"Medium"),GOLD),(1040,r["award_sub"],inter(40),MUT)])
for i,(fr,en,gr) in enumerate(r["words"]):
    a=11.5+i*3.5; scr(a,a+3.5,[(470,f"MOT {i+1}/3",inter(40,"SemiBold"),GOLD),(640,fr,serif(160),TXT),(900,"EN · "+en,inter(52),MUT),(980,"ΕΛ · "+gr,inter(52),MUT)])
scr(22,27,[(560,"Note-la",serif(170),TXT),(770,"de 1 à 10",serif(170),GOLD),(1010,"en commentaire",inter(52,"Medium"),TXT),(1090,"Rate it 1–10  ·  Βαθμολόγησέ το 1–10",inter(40),MUT)])
dec=layer([(250,"LE RENDEZ-VOUS MUSICAL",inter(30,"SemiBold"),GOLD),(1635,"IFYS · Nicosia",inter(30,"Medium"),MUT)])
base=np.zeros((H,W,3),np.uint8); base[:]=BG[::-1]
def over(dst,rgba,alpha,dy=0):
    a=(rgba[:,:,3:4].astype(np.uint16)*int(alpha*255)//255); src=rgba[:,:,:3][:,:,::-1]
    if dy:
        sc=1+dy/600.0; M=np.float32([[sc,0,(1-sc)*W/2],[0,sc,(1-sc)*H/2+dy]])
        src=cv2.warpAffine(src,M,(W,H)); a=cv2.warpAffine(a,M,(W,H))[:,:,None]
    dst[:]=((dst.astype(np.uint16)*(255-a)+src.astype(np.uint16)*a)//255).astype(np.uint8)
cnt_font=serif(176); target=int(r["counter_value"]); unit=r["counter_unit"]
reel=os.path.join(OUT,"reel-1200.mp4")
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",reel],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for f in range(27*FPS):
    t=f/FPS; fr=base.copy(); cx,cy,ang=W//2,1480,t*40
    cv2.circle(fr,(cx,cy),130,(40,36,34),-1,cv2.LINE_AA)
    for rr in (115,92,70): cv2.circle(fr,(cx,cy),rr,(58,52,48),2,cv2.LINE_AA)
    cv2.ellipse(fr,(cx,cy),(122,122),ang*2,0,60,GOLD[::-1],6,cv2.LINE_AA); cv2.circle(fr,(cx,cy),32,GOLD[::-1],-1,cv2.LINE_AA)
    over(fr,dec,1.0)
    for (a,b,L) in S:
        if a<=t<b:
            e=1-(1-min(1,(t-a)/0.45))**3; out=min(1,(b-t)/0.35); over(fr,L,min(e,out),dy=int((1-e)*60))
            if a==0:
                v=int(target*min(1,max(0,(t-0.3)/2.0))**0.6)
                im=Image.new("RGBA",(W,300),(0,0,0,0)); d=ImageDraw.Draw(im); s=f"{v} {unit}"
                w=d.textlength(s,font=cnt_font); d.text(((W-w)/2,10),s,font=cnt_font,fill=GOLD)
                L2=np.zeros((H,W,4),np.uint8); L2[700:1000]=np.array(im); over(fr,L2,min(e,out))
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()
# ---------------- CARDS ----------------
e=html.escape
FONTS=f'''<style>@font-face{{font-family:'DMS';src:url(file://{FD}/DMSerif-normal.ttf);font-style:normal}}@font-face{{font-family:'DMS';src:url(file://{FD}/DMSerif-italic.ttf);font-style:italic}}
@font-face{{font-family:Inter;src:url(file://{INTER}Inter-Regular.otf);font-weight:400}}@font-face{{font-family:Inter;src:url(file://{INTER}Inter-SemiBold.otf);font-weight:600}}
body{{margin:0}} .root{{width:1080px;height:1920px;box-sizing:border-box;position:relative;overflow:hidden;background:#121014;color:#F4EFE6;font-family:Inter,sans-serif}}
.top{{position:absolute;left:80px;right:80px;top:260px;display:flex;justify-content:space-between;font-size:26px;letter-spacing:6px;font-weight:600;color:#E0B45A}}
.col{{position:absolute;left:80px;right:80px;top:370px;bottom:270px;display:flex;flex-direction:column;justify-content:space-between;gap:36px}}
.b{{display:flex;flex-direction:column;gap:34px}} .k{{margin:0;font-size:30px;letter-spacing:5px;color:#C9C1B4;font-weight:600}}
h1{{margin:0;font-family:DMS,serif;font-weight:400;line-height:1.02}} .g{{color:#E0B45A}} p{{margin:0}}
.pill{{border:2px solid #E0B45A;border-radius:999px;padding:24px 30px;text-align:center;font-size:36px;font-weight:600;color:#E0B45A}}
.opt{{border:2px solid #4A433C;border-radius:24px;padding:28px 40px;font-size:50px;font-weight:600}}
.ft{{display:flex;flex-direction:column;gap:12px;font-size:30px;line-height:1.4;color:#C9C1B4}} .ln{{height:2px;width:120px;background:#E0B45A}}
.txt{{font-size:40px;line-height:1.45}}</style>'''
c=spec["cards"]
def card(n,body,en,gr):
    return f'<div class="root"><div class="top"><span>LE RENDEZ-VOUS MUSICAL</span><span style="color:#C9C1B4;letter-spacing:3px">{n}/5</span></div><div class="col"><div class="b">{body}</div><div class="ft"><div class="ln"></div><p>EN · {e(en)}</p><p>ΕΛ · {e(gr)}</p></div></div></div>'
cards=[]
cards.append(f'''<div class="root"><div style="position:absolute;inset:0;background:#1A1714"><div style="position:absolute;left:140px;top:300px;width:800px;height:800px;border-radius:50%;background:repeating-radial-gradient(circle,#26221E 0 6px,#2E2924 6px 9px)"></div><div style="position:absolute;left:390px;top:550px;width:300px;height:300px;border-radius:50%;background:#E0B45A;display:flex;align-items:center;justify-content:center;font-family:DMS,serif;font-size:44px;color:#121014;text-align:center;line-height:1.05">IFYS<br>musique</div></div>
<div style="position:absolute;left:0;right:0;bottom:0;height:1250px;background:linear-gradient(180deg,rgba(18,16,20,0) 0%,rgba(18,16,20,0.92) 50%,#121014 100%)"></div>
<div class="top"><span style="background:#121014;padding:14px 22px;border-radius:999px">LE RENDEZ-VOUS MUSICAL</span><span style="background:#121014;padding:14px 22px;border-radius:999px;color:#F4EFE6;letter-spacing:3px">1/5</span></div>
<div style="position:absolute;left:80px;right:80px;bottom:290px;display:flex;flex-direction:column;gap:24px"><h1 style="font-size:120px">Tu connais<br>cette chanson ?</h1><p style="font-size:34px;color:#C9C1B4">Do you know this song? · Ξέρεις αυτό το τραγούδι;</p>
<p style="font-family:DMS,serif;font-style:italic;font-size:72px;color:#E0B45A">{e(spec["artist"])} · « {e(spec["song"])} »</p><div class="pill">Réponds en message : oui ou pas encore ?</div></div></div>''')
x=c["clip"]; cards.append(card(2,f'<p class="k">{e(x.get("label","LE CLIP"))}</p><p style="font-family:DMS,serif;font-size:200px;line-height:.95;color:#E0B45A">{e(x["big"])}</p><h1 style="font-size:104px">{x["title_html"]}</h1><p class="txt">{x["text_html"]}</p><div class="pill">{e(x.get("pill","Le clip officiel sur YouTube"))}</div>',x["en"],x["gr"]))
q=c["quiz"]; cards.append(card(3,f'<p class="k">LE QUIZ</p><h1 style="font-size:112px">{q["title_html"]}</h1>'+"".join(f'<div class="opt">{L} · {e(o)}</div>' for L,o in zip("ABC",q["options"]))+'<div class="pill">Réponds en message : A, B ou C ?</div>',q["en"],q["gr"]))
w=c["word"]; cards.append(card(4,f'<p class="k">TON AVIS</p><h1 style="font-size:140px">Note-la<br>de 1 à 10.</h1><div class="pill">Ta note ? Réponds en message : 1… 10 !</div><div style="border:2px solid #E0B45A;border-radius:32px;padding:36px 44px;display:flex;flex-direction:column;gap:10px"><p style="font-size:28px;letter-spacing:4px;color:#E0B45A;font-weight:600">LE MOT DU JOUR</p><p style="font-family:DMS,serif;font-size:110px;line-height:1">{e(w["fr"])}</p><p style="font-size:40px">EN · {e(w["en"])}</p><p style="font-size:40px">ΕΛ · {e(w["gr"])}</p></div>',w["foot_en"],w["foot_gr"]))
n=c["next"]; cards.append(card(5,f'<p class="k">ET MAINTENANT…</p><h1 style="font-size:120px">{n["title_html"]}</h1><p style="font-family:DMS,serif;font-style:italic;font-size:88px;line-height:1.05;color:#E0B45A">« {e(n["song"])} »</p><p class="txt">{n["text_html"]}</p><div class="pill">À écouter sur YouTube et Spotify</div><p style="font-size:36px;color:#C9C1B4">{e(n["extra"])}</p>',n["en"],n["gr"]))
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    chrome=next((x for x in ["/usr/bin/google-chrome","/usr/bin/chromium","/usr/bin/chromium-browser"] if os.path.exists(x)),None)
    b=pw.chromium.launch(executable_path=chrome,args=["--allow-file-access-from-files"]) if chrome else pw.chromium.launch()
    pg=b.new_page(viewport={"width":W,"height":H})
    for i,body in enumerate(cards,1):
        hp=os.path.join(OUT,f"c{i}.html"); open(hp,"w").write('<!doctype html><html lang="fr"><head><meta charset="utf-8">'+FONTS+'</head><body>'+body+'</body></html>')
        pg.goto("file://"+hp); pg.wait_for_timeout(400); png=os.path.join(OUT,f"c{i}.png"); pg.screenshot(path=png)
        Image.open(png).convert("RGB").save(os.path.join(OUT,f"12h05-0{i}.jpg"),quality=90); os.remove(png); os.remove(hp)
    b.close()
print("done",OUT)
