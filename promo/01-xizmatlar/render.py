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
subs=[open(f's{i}.txt').read().strip() for i in range(1,6)]
# background gradient base
yy,xx=np.mgrid[0:H,0:W]/np.array([H,W])[:,None,None] if False else (np.mgrid[0:H,0:W][0]/H, np.mgrid[0:H,0:W][1]/W)
c1=np.array([10,14,40.]);c2=np.array([70,35,170.]);c3=np.array([210,55,140.])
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
def scene(i,t,lt,im):
    d=ImageDraw.Draw(im,'RGBA')
    k=ease(lt/0.5)
    if i==0:
        s=1+0.04*math.sin(t*6)
        f=F(FB,int(150*s*(0.6+0.4*k)))
        ctext(d,"VIDEONGIZ",520,f,(255,255,255))
        d.polygon([(W/2-60,760),(W/2+60,760),(W/2,850)],fill=(120,230,255))
        ctext(d,"ANIME?",900,F(FB,int(190*(0.6+0.4*ease((lt-0.4)/0.5)))),(120,230,255))
        ctext(d,"3D? KINO?",1140,F(FBo,90),(255,255,255,int(255*ease((lt-1.2)/0.6))))
    elif i==1:
        ctext(d,"VIDEO USLUBI",300,F(FB,110),(255,255,255))
        chips=["ANIME","3D MULTFILM","KINO"]
        for j,c in enumerate(chips):
            kk=ease((lt-0.4-j*0.5)/0.5); y=560+j*260; off=(1-kk)*W
            card(d,(140+off,y,W-140+off,y+200),(255,255,255,int(235*kk)))
            ctext(d,c,y+55,F(FB,90),(70,35,170,int(255*kk)),cx=W/2+off)
        ctext(d,"1 kunda tayyor",1380,F(FBo,70),(120,230,255,int(255*ease((lt-2)/0.5))))
    elif i==2:
        ctext(d,"AI REKLAMA",330,F(FB,120),(255,255,255))
        ctext(d,"VIDEO",470,F(FB,120),(120,230,255))
        items=["Diktor ovozi","Musiqa","Montaj","Subtitr"]
        for j,c in enumerate(items):
            kk=ease((lt-0.5-j*0.4)/0.4); y=720+j*170
            d.ellipse([220,y+20,280,y+80],fill=(120,230,255,int(255*kk)))
            d.line([(235,y+50),(248,y+64),(268,y+36)],fill=(70,35,170,int(255*kk)),width=9)
            d.text((320-60*(1-kk),y+8),c,font=F(FBo,80),fill=(255,255,255,int(255*kk)))
    elif i==3:
        ctext(d,"O'ZBEKCHA",330,F(FB,120),(255,255,255))
        ctext(d,"PROFESSIONAL OVOZ",480,F(FB,84),(120,230,255))
        n=15
        for j in range(n):
            h=60+260*abs(math.sin(t*5+j*0.7))*(0.5+0.5*math.sin(j/ n*math.pi))
            x=W/2-(n*56)/2+j*56
            d.rounded_rectangle([x,1000-h/2,x+34,1000+h/2],radius=17,fill=(255,255,255,230))
    elif i==4:
        kk=ease(lt/0.6); sz=int(420*(0.7+0.3*kk))
        av=avatar.resize((sz,sz)); m=am.resize((sz,sz))
        im.paste(av,(int(W/2-sz/2),int(330+(420-sz)/2)),m)
        d=ImageDraw.Draw(im,'RGBA')
        ctext(d,"BUYURTMA:",820,F(FBo,80),(255,255,255))
        card(d,(110,950,W-110,1130),(255,255,255,240),90)
        ctext(d,"@okauka_ai_bot",995,F(FB,92),(70,35,170))
        ctext(d,"Havola profilda",1210,F(FBo,72),(120,230,255,int(255*ease((lt-1)/0.5))))
        ctext(d,"15 000 so'mdan",1400,F(FBo,64),(255,255,255,int(255*ease((lt-1.6)/0.5))))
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
    d=ImageDraw.Draw(im,'RGBA'); d.text((60,70),"OKA-UKA AI",font=F(FBo,44),fill=(255,255,255,200))
    p.stdin.write(im.convert('RGB').tobytes())
p.stdin.close();p.wait()
open('starts.txt','w').write(' '.join(f'{s:.3f}' for s in starts)+f'\n{TOTAL:.3f}\n')
print(TOTAL)
