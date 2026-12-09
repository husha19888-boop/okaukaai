import sys, subprocess, math, numpy as np, soundfile as sf, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H,FPS=1080,1920,30
FD="/usr/share/fonts/opentype/inter/"
def pick(*names):
    for n in names:
        if os.path.exists(FD+n): return FD+n
    return FD+"Inter-Bold.otf"
FB=pick("InterDisplay-Black.otf","Inter-Black.otf")
FBo=pick("InterDisplay-Bold.otf","Inter-Bold.otf")
FM=pick("InterDisplay-Medium.otf","Inter-Medium.otf")
FSB=pick("InterDisplay-SemiBold.otf","Inter-SemiBold.otf")
def F(p,s): return ImageFont.truetype(p,s)

GAP=0.40
durs=[sf.info(f"s{i}.wav").duration for i in range(1,7)]
starts=[0.0]
for d in durs[:-1]: starts.append(starts[-1]+d+GAP)
TOTAL=starts[-1]+durs[-1]+1.3

# proper-spelling subtitles (two lines each)
subs=[
 ["Bir jumla — tayyor video.","Lekin bu qanday boshlangan?"],
 ["2014: Ian Goodfellow GAN'ni yaratdi —","ikki tarmoq bir-biriga qarshi."],
 ["2022: matndan rasm ommalashdi —","DALL-E 2, Midjourney, Stable Diffusion."],
 ["2024: navbat videoga keldi —","Sora (fevral) va Veo (may)."],
 ["~10 yilda: g'oyadan videogacha.","Endi bu texnologiya hammaga ochiq."],
 ["Biznesingiz uchun ham tayyorlaymiz.","Buyurtma: @okauka_ai_bot"],
]

ease=lambda k: 1-(1-max(0.0,min(1.0,k)))**3
def ctext(d,txt,y,f,fill,cx=W/2):
    w=d.textlength(txt,font=f); d.text((cx-w/2,y),txt,font=f,fill=fill)

# ---- cinematic background: gradient + parallax bokeh + light leak + grain ----
yy=np.mgrid[0:H,0:W][0]/H; xx=np.mgrid[0:H,0:W][1]/W
c1=np.array([7,9,24.]); c2=np.array([20,15,52.]); c3=np.array([58,20,74.])
_s=(yy*0.7+xx*0.18)[...,None]
GRAD=np.clip(np.where(_s<0.55,c1+(c2-c1)*(_s/0.55),c2+(c3-c2)*((_s-0.55)/0.45)),0,255)
# scanline + vignette masks (static)
SCAN=np.ones((H,W,1)); SCAN[::3,:,0]=0.92
VIG=((1-0.55*((yy-0.5)*2)**2)*(1-0.35*((xx-0.5)*2)**2))[...,None]
rng=np.random.default_rng(7)

# parallax bokeh textures (bigger than frame so they can drift)
BW,BH=W+260,H+260
def make_bokeh(nn,rmin,rmax,blur,bright,seed):
    im=Image.new('RGBA',(BW,BH),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.default_rng(seed)
    cols=[(120,200,255),(230,140,195),(150,180,255),(255,215,165)]
    for _ in range(nn):
        x=int(r.integers(0,BW)); y=int(r.integers(0,BH)); rad=int(r.integers(rmin,rmax))
        col=cols[int(r.integers(0,len(cols)))]; a=int(bright*r.uniform(0.3,1.0))
        d.ellipse([x-rad,y-rad,x+rad,y+rad],fill=col+(a,))
    return im.filter(ImageFilter.GaussianBlur(blur))
BOK_FAR=make_bokeh(44,28,78,22,55,11)
BOK_NEAR=make_bokeh(24,54,120,9,85,22)

def base_frame(fi):
    t=fi/FPS
    arr=GRAD.copy()
    # warm light-leak glow that drifts and breathes
    leak=0.5+0.5*math.sin(t*0.35); glowx=0.5+0.33*math.sin(t*0.22)
    glow=(np.exp(-((xx-glowx)**2)/0.08)*np.exp(-((yy-0.28)**2)/0.22))[...,None]
    arr=arr+glow*np.array([42,24,62.])*leak
    base=Image.fromarray(np.clip(arr,0,255).astype('uint8'),'RGB').convert('RGBA')
    # parallax bokeh (two depths, different drift speeds)
    fx=int((t*6)%260); fy=int((t*3)%260); nx=int((t*14)%260); ny=int((t*7)%260)
    base.alpha_composite(BOK_FAR,(-fx,-fy))
    base.alpha_composite(BOK_NEAR,(-nx,-ny))
    a2=np.asarray(base.convert('RGB')).astype('float32')*VIG*SCAN
    g=rng.normal(0,3.0,(H,W,1))  # lighter grain -> smaller file
    return Image.fromarray(np.clip(a2+g,0,255).astype('uint8'),'RGB').convert('RGBA')

avatar=None
ap="/home/user/okaukaai/bot/assets/avatar.png"
if os.path.exists(ap):
    avatar=Image.open(ap).convert("RGBA").resize((360,360))
    amask=Image.new('L',(360,360),0); ImageDraw.Draw(amask).ellipse([0,0,360,360],fill=255)

ACC=(120,220,255)   # cyan accent
ACC2=(230,120,190)  # pink accent
WHITE=(245,247,255)

def year_badge(d,txt,y,k):
    f=F(FB,int(210*(0.7+0.3*k)))
    ctext(d,txt,y,f,(255,255,255,int(255*k)))
    # underline sweep
    w=d.textlength(txt,font=f)
    d.rectangle([W/2-w/2, y+int(210*(0.7+0.3*k))+10, W/2-w/2+w*ease(k*1.3), y+int(210*(0.7+0.3*k))+24],fill=ACC+(int(255*k),))

def node(d,cx,cy,r,col,pulse):
    for rr,aa in ((r+18*pulse,40),(r,180),(r*0.5,255)):
        d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=col+(aa,))

def scene(i,t,lt,im):
    d=ImageDraw.Draw(im,'RGBA')
    k=ease(lt/0.6)
    if i==0:
        # hook: SO'Z -> VIDEO with blinking cursor
        ctext(d,"SO'Z",560,F(FB,170),(WHITE+(int(255*k),)))
        ar=int(255*ease((lt-0.5)/0.4))
        d.polygon([(W/2-70,820),(W/2+70,820),(W/2,930)],fill=ACC+(ar,))
        k2=ease((lt-0.9)/0.5)
        ctext(d,"VIDEO",1000,F(FB,220),ACC+(int(255*k2),))
        if int(t*2)%2==0 and lt>1.3:
            d.rectangle([W/2+ d.textlength("VIDEO",font=F(FB,220))/2+14,1010,W/2+ d.textlength("VIDEO",font=F(FB,220))/2+40,1210],fill=WHITE+(230,))
        ctext(d,"AI VIDEO TARIXI",1360,F(FSB,60),(190,200,230,int(255*ease((lt-1.6)/0.5))))
    elif i==1:
        year_badge(d,"2014",360,k)
        # two nodes fighting
        pulse=0.5+0.5*math.sin(t*4)
        cyn=1050
        node(d,W/2-230,cyn,70,ACC,pulse)
        node(d,W/2+230,cyn,70,ACC2,1-pulse)
        d.line([(W/2-160,cyn),(W/2+160,cyn)],fill=(255,255,255,120),width=5)
        ctext(d,"Generator",cyn+120,F(FSB,46),ACC+(int(255*ease((lt-0.6)/0.5)),),cx=W/2-230)
        ctext(d,"Tekshiruvchi",cyn+120,F(FSB,46),ACC2+(int(255*ease((lt-0.6)/0.5)),),cx=W/2+230)
        ctext(d,"GAN",820,F(FB,120),(WHITE+(int(255*ease((lt-1.2)/0.5)),)))
    elif i==2:
        year_badge(d,"2022",360,k)
        labels=["DALL-E 2","Midjourney","Stable Diffusion"]
        cols=[ACC,ACC2,(180,230,160)]
        for j in range(3):
            kk=ease((lt-0.5-j*0.5)/0.5)
            y=760+j*230; off=int((1-kk)*W*0.6)
            d.rounded_rectangle([160+off,y,W-160+off,y+180],radius=36,fill=(255,255,255,int(26*kk)),outline=cols[j]+(int(220*kk),),width=4)
            # little image-tile icon
            d.rounded_rectangle([210+off,y+45,300+off,y+135],radius=14,fill=cols[j]+(int(200*kk),))
            d.text((330+off,y+52),labels[j],font=F(FBo,62),fill=WHITE+(int(255*kk),))
    elif i==3:
        year_badge(d,"2024",360,k)
        # film strip + play
        kk=ease((lt-0.4)/0.5)
        fy=820
        d.rounded_rectangle([200,fy,W-200,fy+260],radius=28,fill=(0,0,0,int(140*kk)),outline=ACC+(int(200*kk),),width=4)
        for sx in range(240,W-240,96):
            d.rectangle([sx,fy+18,sx+30,fy+48],fill=(255,255,255,int(90*kk)))
            d.rectangle([sx,fy+212,sx+30,fy+242],fill=(255,255,255,int(90*kk)))
        pc=(W/2,fy+130)
        d.polygon([(pc[0]-34,pc[1]-44),(pc[0]-34,pc[1]+44),(pc[0]+46,pc[1])],fill=ACC+(int(255*kk),))
        ctext(d,"Sora  •  Veo",1200,F(FB,96),WHITE+(int(255*ease((lt-1.0)/0.5)),))
        ctext(d,"matndan tayyor video",1330,F(FSB,54),(190,200,230,int(255*ease((lt-1.4)/0.5))))
    elif i==4:
        # timeline
        ctext(d,"10 YILDA",420,F(FB,130),WHITE+(int(255*k),))
        ctext(d,"g'oyadan videogacha",580,F(FSB,62),ACC+(int(255*ease((lt-0.4)/0.5)),))
        ty=1050; x0,x1=180,W-180
        d.line([(x0,ty),(x1,ty)],fill=(255,255,255,120),width=6)
        pts=[("2014",0.0),("2022",0.5),("2024",0.8),("bugun",1.0)]
        prog=ease(min(1,lt/2.2))
        for lab,fr in pts:
            px=x0+(x1-x0)*fr; on=prog>=fr-0.02
            col=ACC if on else (120,130,160)
            d.ellipse([px-18,ty-18,px+18,ty+18],fill=col+(255,))
            ctext(d,lab,ty+40,F(FSB,44),(WHITE if on else (150,160,190))+(255,),cx=px)
        # moving dot
        mx=x0+(x1-x0)*prog
        node(d,mx,ty,22,ACC2,0.5+0.5*math.sin(t*6))
    elif i==5:
        kk=ease(lt/0.6)
        if avatar is not None:
            sz=int(360*(0.75+0.25*kk))
            av=avatar.resize((sz,sz)); m=amask.resize((sz,sz))
            im.paste(av,(int(W/2-sz/2),int(470+(360-sz)/2)),m)
            d=ImageDraw.Draw(im,'RGBA')
        ctext(d,"SIZGA HAM",900,F(FB,104),WHITE+(int(255*kk),))
        ctext(d,"VIDEO TAYYORLAYMIZ",1020,F(FBo,66),ACC+(int(255*ease((lt-0.4)/0.5)),))
        # bot pill
        kp=ease((lt-0.8)/0.5)
        txt="@okauka_ai_bot"
        f=F(FB,80); w=d.textlength(txt,font=f)
        pad=44; x0=W/2-w/2-pad; y0=1200
        d.rounded_rectangle([x0,y0,W/2+w/2+pad,y0+150],radius=75,fill=ACC2+(int(235*kp),))
        ctext(d,txt,y0+30,f,(255,255,255,int(255*kp)))
        ctext(d,"Buyurtma — havola profilda",1430,F(FSB,52),(200,210,235,int(255*ease((lt-1.2)/0.5))))

def subtitle(im,i,lt,dur):
    d=ImageDraw.Draw(im,'RGBA'); f=F(FSB,50)
    lines=subs[i]
    y0=1640; hh=len(lines)*66+36
    d.rounded_rectangle([60,y0-18,W-60,y0-18+hh],radius=26,fill=(0,0,0,160))
    for j,l in enumerate(lines): ctext(d,l,y0+j*66,f,WHITE+(255,))

if len(sys.argv)>1 and sys.argv[1]=="stills":
    for i in range(6):
        t=starts[i]+min(1.8,durs[i]*0.5); lt=t-starts[i]
        fi=int(t*FPS)
        im=base_frame(fi); scene(i,t,lt,im)
        if lt<durs[i]+GAP: subtitle(im,i,min(lt,durs[i]-0.01),durs[i])
        d=ImageDraw.Draw(im,'RGBA'); d.text((60,70),"OKA-UKA AI",font=F(FBo,42),fill=(255,255,255,190))
        d.text((W-250,70),"HUJJATLI",font=F(FSB,36),fill=ACC+(180,))
        im.convert('RGB').save(f"still_{i}.jpg",quality=88)
    print("stills ok, TOTAL",round(TOTAL,2)); sys.exit(0)

p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),
 '-i','-','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','video2.mp4'],stdin=subprocess.PIPE)
N=int(TOTAL*FPS)
for fi in range(N):
    t=fi/FPS
    i=max(j for j in range(6) if starts[j]<=t+1e-6); lt=t-starts[i]
    im=base_frame(fi)
    scene(i,t,lt,im)
    if lt<durs[i]+GAP: subtitle(im,i,min(lt,durs[i]-0.01),durs[i])
    # white flash on scene change (glitch feel)
    if i>0 and lt<0.14:
        im=Image.blend(im,Image.new('RGBA',(W,H),(255,255,255,255)),0.45*(1-lt/0.14))
    d=ImageDraw.Draw(im,'RGBA'); d.text((60,70),"OKA-UKA AI",font=F(FBo,42),fill=(255,255,255,190))
    d.text((W-250,70),"HUJJATLI",font=F(FSB,36),fill=ACC+(180,))
    p.stdin.write(im.convert('RGB').tobytes())
p.stdin.close(); p.wait()
open('starts.txt','w').write(' '.join(f'{s:.3f}' for s in starts)+f'\n{TOTAL:.3f}\n')
print("TOTAL",round(TOTAL,2))
