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
# background gradient base
yy,xx=np.mgrid[0:H,0:W]/np.array([H,W])[:,None,None] if False else (np.mgrid[0:H,0:W][0]/H, np.mgrid[0:H,0:W][1]/W)
c1=np.array([12,12,30.]);c2=np.array([60,30,120.]);c3=np.array([200,90,60.])
def bg(t):
    s=(xx*0.45+yy*0.55+0.08*math.sin(t*0.7))
    s=np.clip(s,0,1)[...,None]
    img=np.where(s<0.6,c1+(c2-c1)*(s/0.6),c2+(c3-c2)*((s-0.6)/0.4))
    return Image.fromarray(np.clip(img,0,255).astype('uint8'))
BGS=[bg(i/FPS) for i in range(0,int(TOTAL*FPS)+2,15)]
avatar=Image.open('/home/user/okaukaai/bot/assets/avatar.png').resize((420,420))
am=Image.new('L',(420,420),0);ImageDraw.Draw(am).ellipse([0,0,420,420],fill=255)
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
ORANGE=(255,150,80);CY=(120,230,255)
def scene(i,t,lt,im):
    d=ImageDraw.Draw(im,'RGBA')
    k=ease(lt/0.5)
    if i==0:
        s=1+0.03*math.sin(t*6)
        ctext(d,"CLAUDE BILAN",470,F(FB,int(118*s*(0.6+0.4*k))),(255,255,255))
        ctext(d,"VIDEO",660,F(FB,int(230*(0.6+0.4*ease((lt-0.3)/0.5)))),ORANGE)
        ctext(d,"YASASH MUMKINMI?",930,F(FB,86),(255,255,255,int(255*ease((lt-0.8)/0.5))))
        kk=ease((lt-2.2)/0.4); sz=int(200*kk)
        if sz>4:
            d.ellipse([W/2-sz,1160-sz+100,W/2+sz,1160+sz+100],fill=(80,220,120,230))
            ctext(d,"HA!",1160+100-55,F(FB,int(110*kk)+1),(255,255,255))
    elif i==1:
        ctext(d,"1-QADAM",280,F(FB,110),ORANGE)
        ctext(d,"Oddiy tilda yozing",420,F(FBo,72),(255,255,255))
        card(d,(90,620,W-90,1180),(255,255,255,240),50)
        d.text((140,650),"Siz:",font=F(FBo,52),fill=(70,35,170))
        msg="Kompyuter tarixi haqida bir daqiqalik video tayyorla"
        n=int(len(msg)*max(0,min(1,(lt-0.6)/3.0)))
        ls=wrap(d,msg[:n]+("|" if int(t*3)%2==0 else ""),F(FBo,64),W-300)
        for j,l in enumerate(ls): d.text((140,740+j*84),l,font=F(FBo,64),fill=(30,30,50))
        kk=ease((lt-4.2)/0.4)
        d.rounded_rectangle([W-330,1060,W-130,1150],radius=45,fill=(255,150,80,int(255*kk)))
        ctext(d,"Yuborish",1080,F(FBo,42),(255,255,255,int(255*kk)),cx=W-230)
    elif i==2:
        ctext(d,"2-QADAM",280,F(FB,110),ORANGE)
        ctext(d,"Claude ishlaydi",420,F(FBo,72),(255,255,255))
        card(d,(90,580,W-90,1380),(15,18,35,235),40)
        code=["# 1. Ssenariy yozildi","# 2. Faktlar tekshirildi","for kadr in sahnalar:","    chiz(kadr)","    subtitr(kadr)","video.saqla('tayyor.mp4')"]
        cols=[(130,200,130),(130,200,130),CY,(255,255,255),(255,255,255),ORANGE]
        for j,c in enumerate(code):
            m=max(0,min(1,(lt-0.4-j*0.9)/0.7)); s_=c[:int(len(c)*m)]
            d.text((140,630+j*110),s_,font=F(FM,54),fill=cols[j])
    elif i==3:
        ctext(d,"3-QADAM",280,F(FB,110),ORANGE)
        ctext(d,"Ovoz, musiqa, subtitr",420,F(FBo,68),(255,255,255))
        items=["Diktor ovozi","Fon musiqasi","Subtitrlar","Montaj"]
        for j,c in enumerate(items):
            kk=ease((lt-0.5-j*0.9)/0.4); y=640+j*170
            d.ellipse([220,y+20,280,y+80],fill=(120,230,255,int(255*kk)))
            d.line([(235,y+50),(248,y+64),(268,y+36)],fill=(70,35,170,int(255*kk)),width=9)
            d.text((320-60*(1-kk),y+8),c,font=F(FBo,80),fill=(255,255,255,int(255*kk)))
        ctext(d,"Claude Code o'zi bajaradi",1380,F(FBo,60),(255,150,80,int(255*ease((lt-4.5)/0.5))))
    elif i==4:
        kk=ease(lt/0.6)
        card(d,(190,330,W-190,330+(W-380)*9/16+0),(0,0,0,200),30)
        cx,cy=W/2,330+(W-380)*9/32
        r=90*(0.6+0.4*kk)
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,150,80))
        d.polygon([(cx-r*0.35,cy-r*0.5),(cx-r*0.35,cy+r*0.5),(cx+r*0.55,cy)],fill=(255,255,255))
        ctext(d,"TAYYOR VIDEO!",760,F(FB,100),(255,255,255))
        card(d,(110,950,W-110,1170),(255,255,255,int(240*ease((lt-1.5)/0.5))),60)
        a_=int(255*ease((lt-1.5)/0.5))
        ctext(d,"Keyingi dars:",975,F(FBo,58),(70,35,170,a_))
        ctext(d,"Claude'dan foydalanishni boshlash",1060,F(FBo,52),(70,35,170,a_))
        ctext(d,"OBUNA BO'LING",1300,F(FB,90),(120,230,255,int(255*ease((lt-3.5)/0.5))))
def subtitle(im,i,lt,dur):
    d=ImageDraw.Draw(im,'RGBA'); f=F(FBo,52)
    lines=wrap(d,subs[i],f,W-200)
    # show 2 lines at a time, advance by time
    chunks=[lines[j:j+2] for j in range(0,len(lines),2)]
    c=chunks[min(int(lt/dur*len(chunks)),len(chunks)-1)]
    y0=1620
    hh=len(c)*68+40
    d.rounded_rectangle([70,y0-20,W-70,y0-20+hh],radius=30,fill=(0,0,0,150))
    for j,l in enumerate(c): ctext(d,l,y0+j*68,f,(255,255,255))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','video.mp4'],stdin=subprocess.PIPE)
N=int(TOTAL*FPS)
for fi in range(N):
    t=fi/FPS
    i=max(j for j in range(5) if starts[j]<=t+1e-6); lt=t-starts[i]
    im=BGS[min(fi//15,len(BGS)-1)].copy().convert('RGBA')
    # transition: slide in first 0.25s
    scene(i,t,lt,im)
    if i<5 and lt<durs[i]+GAP: subtitle(im,i,min(lt,durs[i]-0.01),durs[i])
    # flash on scene change
    if 0<i and lt<0.12:
        im=Image.blend(im,Image.new('RGBA',(W,H),(255,255,255,255)),0.5*(1-lt/0.12))
    # small top brand
    d=ImageDraw.Draw(im,'RGBA'); d.text((60,70),"OKA-UKA AI  |  CLAUDE DARSI #1",font=F(FBo,44),fill=(255,255,255,200))
    p.stdin.write(im.convert('RGB').tobytes())
p.stdin.close();p.wait()
open('starts.txt','w').write(' '.join(f'{s:.3f}' for s in starts)+f'\n{TOTAL:.3f}\n')
print(TOTAL)
