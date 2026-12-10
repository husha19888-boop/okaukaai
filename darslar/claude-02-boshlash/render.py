import sys, subprocess, math, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
FB='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; FBo='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; FM='/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
import os
if not os.path.exists(FB): FB=FBo
F=lambda p,s: ImageFont.truetype(p,s)
GAP=0.35
durs=[sf.info(f's{i}.wav').duration for i in range(1,6)]
starts=[0];[starts.append(starts[-1]+d+GAP) for d in durs[:-1]]
TOTAL=starts[-1]+durs[-1]+1.2
subs=[open(f"s{i}.txt").read().strip() for i in range(1,6)]
yy=np.mgrid[0:H,0:W][0]/H; xx=np.mgrid[0:H,0:W][1]/W
c1=np.array([12,12,30.]);c2=np.array([60,30,120.]);c3=np.array([200,90,60.])
def bg(t):
    s=(xx*0.45+yy*0.55+0.08*math.sin(t*0.7))
    s=np.clip(s,0,1)[...,None]
    img=np.where(s<0.6,c1+(c2-c1)*(s/0.6),c2+(c3-c2)*((s-0.6)/0.4))
    return Image.fromarray(np.clip(img,0,255).astype('uint8'))
BGS=[bg(i/FPS) for i in range(0,int(TOTAL*FPS)+2,15)]
ease=lambda k: 1-(1-max(0,min(1,k)))**3
def ctext(d,txt,y,f,fill,cx=W/2):
    w=d.textlength(txt,font=f); d.text((cx-w/2,y),txt,font=f,fill=fill)
def wrap(d,txt,f,maxw):
    words=txt.split();lines=[];cur=''
    for w_ in words:
        t=(cur+' '+w_).strip()
        if d.textlength(t,font=f)>maxw and cur: lines.append(cur);cur=w_
        else: cur=t
    lines.append(cur);return lines
def card(d,box,fill=(255,255,255,235),r=48):
    d.rounded_rectangle(box,radius=r,fill=fill)
ORANGE=(255,150,80);CY=(120,230,255);GRN=(80,200,120)
def scene(i,t,lt,im):
    d=ImageDraw.Draw(im,'RGBA')
    k=ease(lt/0.5)
    if i==0:
        s=1+0.03*math.sin(t*6)
        ctext(d,"CLAUDE'DAN",440,F(FB,int(120*s*(0.6+0.4*k))),(255,255,255))
        ctext(d,"FOYDALANISH",640,F(FB,int(140*(0.6+0.4*ease((lt-0.3)/0.5)))),ORANGE)
        ctext(d,"QANDAY BOSHLANADI?",840,F(FB,76),(255,255,255,int(255*ease((lt-0.8)/0.5))))
        kk=ease((lt-2.0)/0.4); sz=int(140*kk)
        if sz>4:
            cx,cy=W/2,1230
            d.ellipse([cx-sz,cy-sz,cx+sz,cy+sz],fill=(120,230,255,235))
            ctext(d,"OSON",cy-45,F(FB,int(64*kk)+1),(18,18,45))
    elif i==1:
        ctext(d,"1-QADAM",270,F(FB,110),ORANGE)
        ctext(d,"Saytga kiring",410,F(FBo,74),(255,255,255))
        card(d,(90,560,W-90,1000),(255,255,255,240),40)
        d.rounded_rectangle([130,600,W-130,700],radius=30,fill=(235,235,245))
        d.ellipse([160,632,192,664],fill=(255,110,110)); d.ellipse([208,632,240,664],fill=(255,200,90)); d.ellipse([256,632,288,664],fill=(120,220,130))
        d.text((330,620),"claude.ai",font=F(FBo,58),fill=(40,40,70))
        kk=ease((lt-1.2)/0.5)
        d.rounded_rectangle([200,790,W-200,910],radius=55,fill=(255,150,80,int(255*kk)))
        ctext(d,"Bepul ro'yxatdan o'tish",828,F(FBo,50),(255,255,255,int(255*kk)))
        ctext(d,"Elektron pochtangiz yetarli",1090,F(FBo,56),(255,255,255,int(255*ease((lt-2.2)/0.5))))
    elif i==2:
        ctext(d,"2-QADAM",270,F(FB,110),ORANGE)
        ctext(d,"Savolingizni yozing",410,F(FBo,74),(255,255,255))
        card(d,(90,580,W-90,1160),(255,255,255,240),50)
        d.text((140,615),"Siz:",font=F(FBo,52),fill=(70,35,170))
        msg="Menga 3 kunlik sayohat rejasini tuzib ber"
        n=int(len(msg)*max(0,min(1,(lt-0.6)/3.0)))
        ls=wrap(d,msg[:n]+("|" if int(t*3)%2==0 else ""),F(FBo,62),W-300)
        for j,l in enumerate(ls): d.text((140,710+j*84),l,font=F(FBo,62),fill=(30,30,50))
        kk=ease((lt-4.2)/0.4)
        d.rounded_rectangle([W-350,1030,W-130,1120],radius=45,fill=(255,150,80,int(255*kk)))
        ctext(d,"Yuborish",1050,F(FBo,42),(255,255,255,int(255*kk)),cx=W-240)
    elif i==3:
        ctext(d,"3-QADAM",270,F(FB,110),ORANGE)
        ctext(d,"Rejani tanlang",410,F(FBo,74),(255,255,255))
        k1=ease((lt-0.5)/0.5); k2=ease((lt-1.4)/0.5)
        card(d,(90,580,W/2-30,1210),(255,255,255,int(240*k1)),40)
        ctext(d,"BEPUL",650,F(FB,68),(80,200,120,int(255*k1)),cx=(90+W/2-30)/2)
        for j,l in enumerate(["— Kundalik ish","— Savol-javob","— Boshlash uchun"]):
            d.text((135,770+j*95),l,font=F(FM,44),fill=(40,40,60,int(255*k1)))
        card(d,(W/2+30,580,W-90,1210),(255,240,225,int(245*k2)),40)
        ctext(d,"PULLIK",650,F(FB,68),(255,150,80,int(255*k2)),cx=(W/2+30+W-90)/2)
        for j,l in enumerate(["— Ko'proq imkoniyat","— Tezroq ishlash","— Kengaytirilgan"]):
            d.text((W/2+75,770+j*95),l,font=F(FM,44),fill=(60,40,30,int(255*k2)))
        ctext(d,"Narxlarni rasmiy saytdan tekshiring",1320,F(FBo,46),(255,255,255,int(255*ease((lt-2.6)/0.5))))
    elif i==4:
        kk=ease(lt/0.6)
        cx,cy=W/2,640
        r=130*(0.6+0.4*kk)
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=GRN)
        d.line([(cx-r*0.4,cy),(cx-r*0.08,cy+r*0.38),(cx+r*0.46,cy-r*0.38)],fill=(255,255,255),width=24)
        ctext(d,"TAYYOR!",830,F(FB,110),(255,255,255))
        card(d,(110,990,W-110,1210),(255,255,255,int(240*ease((lt-1.5)/0.5))),60)
        a_=int(255*ease((lt-1.5)/0.5))
        ctext(d,"Keyingi dars:",1015,F(FBo,58),(70,35,170,a_))
        ctext(d,"Yaxshi so'rov (prompt) yozish",1100,F(FBo,52),(70,35,170,a_))
        ctext(d,"OBUNA BO'LING",1350,F(FB,90),(120,230,255,int(255*ease((lt-3.5)/0.5))))
def subtitle(im,i,lt,dur):
    d=ImageDraw.Draw(im,'RGBA'); f=F(FBo,52)
    lines=wrap(d,subs[i],f,W-200)
    chunks=[lines[j:j+2] for j in range(0,len(lines),2)]
    c=chunks[min(int(lt/dur*len(chunks)),len(chunks)-1)]
    y0=1600
    hh=len(c)*68+40
    d.rounded_rectangle([70,y0-20,W-70,y0-20+hh],radius=30,fill=(0,0,0,150))
    for j,l in enumerate(c): ctext(d,l,y0+j*68,f,(255,255,255))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','video.mp4'],stdin=subprocess.PIPE)
N=int(TOTAL*FPS)
for fi in range(N):
    t=fi/FPS
    i=max(j for j in range(5) if starts[j]<=t+1e-6); lt=t-starts[i]
    im=BGS[min(fi//15,len(BGS)-1)].copy().convert('RGBA')
    scene(i,t,lt,im)
    if i<5 and lt<durs[i]+GAP: subtitle(im,i,min(lt,durs[i]-0.01),durs[i])
    if 0<i and lt<0.12:
        im=Image.blend(im,Image.new('RGBA',(W,H),(255,255,255,255)),0.5*(1-lt/0.12))
    d=ImageDraw.Draw(im,'RGBA'); d.text((60,70),"OKA-UKA AI  |  CLAUDE DARSI #2",font=F(FBo,44),fill=(255,255,255,200))
    p.stdin.write(im.convert('RGB').tobytes())
p.stdin.close();p.wait()
open('starts.txt','w').write(' '.join(f'{s:.3f}' for s in starts)+f'\n{TOTAL:.3f}\n')
print(TOTAL)
