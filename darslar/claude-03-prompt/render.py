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
def check(d,cx,cy,r,a=255):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(80,200,120,a))
    d.line([(cx-r*0.45,cy),(cx-r*0.1,cy+r*0.38),(cx+r*0.48,cy-r*0.38)],fill=(255,255,255,a),width=max(3,int(r*0.22)))
def cross(d,cx,cy,r,a=255):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(235,80,80,a))
    q=r*0.42
    d.line([(cx-q,cy-q),(cx+q,cy+q)],fill=(255,255,255,a),width=int(r*0.22)); d.line([(cx-q,cy+q),(cx+q,cy-q)],fill=(255,255,255,a),width=int(r*0.22))
def sir(d,y,num,title,ex,k,col):
    a=int(255*k); x0=90+int((1-k)*120)
    card(d,(x0,y,x0+W-180,y+380),(255,255,255,int(240*k)),44)
    d.rounded_rectangle([x0+40,y+40,x0+210,y+130],radius=45,fill=col+(a,))
    ctext(d,f"{num}-SIR",y+58,F(FB,46),(255,255,255,a),cx=x0+125)
    d.text((x0+250,y+45),title,font=F(FB,74),fill=(40,30,80,a))
    for j,l in enumerate(wrap(d,ex,F(FM,48),W-320)): d.text((x0+45,y+175+j*64),l,font=F(FM,48),fill=(60,60,80,a))
def scene(i,t,lt,im):
    d=ImageDraw.Draw(im,'RGBA')
    k=ease(lt/0.5)
    if i==0:
        s=1+0.04*math.sin(t*7)
        ctext(d,"CLAUDE YOMON",400,F(FB,int(118*s*(0.6+0.4*k))),(255,255,255))
        ctext(d,"JAVOB BERYAPTIMI?",560,F(FB,int(92*(0.6+0.4*ease((lt-0.25)/0.5)))),ORANGE)
        a=int(255*ease((lt-2.0)/0.5))
        ctext(d,"Muammo — savolda!",760,F(FBo,70),(255,255,255,a))
        kk=ease((lt-3.6)/0.4); sz=int(170*kk)
        if sz>4:
            cx,cy=W/2,1170
            d.ellipse([cx-sz,cy-sz,cx+sz,cy+sz],fill=(120,230,255,235))
            ctext(d,"4 TA",cy-80,F(FB,int(80*kk)+1),(18,18,45)); ctext(d,"SIR",cy+5,F(FB,int(80*kk)+1),(18,18,45))
    elif i==1:
        sir(d,250,1,"ROL","«Sen tajribali marketologsan»",ease(lt/0.5),(255,150,80))
        sir(d,720,2,"MAQSAD","Nima kerak va kim uchun — aniq ayting",ease((lt-4.3)/0.5),(120,90,230))
    elif i==2:
        sir(d,250,3,"FORMAT","Ro'yxat, jadval yoki qisqa matn — necha so'z",ease(lt/0.5),(60,170,220))
        sir(d,720,4,"MISOL","Namuna bering — Claude uslubni tushunadi",ease((lt-4.6)/0.5),(80,200,120))
    elif i==3:
        k1=ease(lt/0.4)
        card(d,(90,230,W-90,420),(255,255,255,int(225*k1)),36)
        d.text((140,262),"Yomon:",font=F(FBo,46),fill=(200,60,60))
        d.text((140,325),"«Post yoz»",font=F(FBo,60),fill=(60,60,80))
        cross(d,W-180,325,55,int(255*k1))
        card(d,(90,470,W-90,1250),(255,255,255,240),44)
        d.text((140,500),"Yaxshi:",font=F(FBo,46),fill=(40,150,80))
        msg="Sen marketologsan. Novvoyxonam uchun Instagramga 3 ta qisqa post yoz. Har biri 50 so'zgacha, quvnoq ohangda."
        n=int(len(msg)*max(0,min(1,(lt-0.8)/5.5)))
        for j,l in enumerate(wrap(d,msg[:n]+("|" if int(t*3)%2==0 else ""),F(FBo,58),W-300)): d.text((140,580+j*80),l,font=F(FBo,58),fill=(30,30,50))
        kk=ease((lt-6.8)/0.4)
        if kk>0: check(d,W-180,1150,int(60*kk))
        tags=[("ROL",(255,150,80)),("MAQSAD",(120,90,230)),("FORMAT",(60,170,220))]
        x=110
        for j,(tg,c) in enumerate(tags):
            a=int(255*ease((lt-7.2-j*0.4)/0.4)); w_=d.textlength(tg,font=F(FB,44))+60
            d.rounded_rectangle([x,1310,x+w_,1400],radius=45,fill=c+(a,)); d.text((x+30,1325),tg,font=F(FB,44),fill=(255,255,255,a)); x+=w_+25
    elif i==4:
        items=[("ROL",(255,150,80)),("MAQSAD",(120,90,230)),("FORMAT",(60,170,220)),("MISOL",(80,200,120))]
        for j,(tg,c) in enumerate(items):
            kk=ease((lt-j*0.45)/0.4); y=260+j*150
            if kk<=0: continue
            check(d,230,y+55,int(50*kk)); d.text((320,y+12),tg,font=F(FB,int(80*kk)+1),fill=c)
        a_=int(255*ease((lt-3.4)/0.5))
        card(d,(110,900,W-110,1120),(255,255,255,int(240*a_/255)),60)
        ctext(d,"Keyingi dars:",925,F(FBo,58),(70,35,170,a_))
        ctext(d,"Claude bilan ssenariy yozish",1010,F(FBo,52),(70,35,170,a_))
        ctext(d,"OBUNA BO'LING",1230,F(FB,90),(120,230,255,int(255*ease((lt-5.5)/0.5))))
        ctext(d,"Tayyor video: @okauka_ai_bot",1360,F(FBo,50),(255,255,255,int(255*ease((lt-6.3)/0.5))))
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
    d=ImageDraw.Draw(im,'RGBA'); d.text((60,70),"OKA-UKA AI  |  CLAUDE DARSI #3",font=F(FBo,44),fill=(255,255,255,200))
    p.stdin.write(im.convert('RGB').tobytes())
p.stdin.close();p.wait()
open('starts.txt','w').write(' '.join(f'{s:.3f}' for s in starts)+f'\n{TOTAL:.3f}\n')
print(TOTAL)
