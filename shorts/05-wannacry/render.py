import subprocess, math, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
B='/tmp/claude-0/s/206373103397/scratchpad/wcs/'
W,H,FPS=1080,1920,30
FB='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; FBo='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
F=lambda p,s: ImageFont.truetype(p,max(1,int(s)))
GAP=0.25
durs=[sf.info(B+f'vo/s{i}.wav').duration for i in range(1,7)]
starts=[0.0]
for d in durs[:-1]: starts.append(starts[-1]+d+GAP)
TOTAL=starts[-1]+durs[-1]+0.9
subs=["150 dan ortiq davlatda kompyuterlar qulflandi. To'xtatgan odam esa bor-yo'g'i 10 dollar sarfladi.",
 "2017-yil, 12-may. WannaCry to'lov dasturi ekranlarni qulflab, bitkoinda 300 dollar talab qildi.",
 "Germaniyada vokzal avtomatlari, Angliyada kasalxonalar ishdan chiqdi. Minglab bemorlar qabuli bekor qilindi.",
 "22 yoshli tadqiqotchi kod ichidan g'alati sayt nomini topdi va uni 10 dollarga ro'yxatdan o'tkazdi. Hujum to'xtadi.",
 "Eng achinarlisi: Microsoft bu zaiflikni 2 oy oldin yopgan edi. Saboq: tizimingizni yangilab turing.",
 "To'liq filmni kanalimizda ko'ring. Obuna bo'ling!"]
ease=lambda k: 1-(1-max(0.,min(1.,k)))**3
RED=(240,50,50); CY=(110,220,255); WH=(255,255,255)

def vclip(src,ss,dur,zoom0=1.0,zoom1=1.12,slow=1.0):
    """Video manba: markazdan vertikal kesim, sekin zoom (harakatda)."""
    n=int(dur*FPS)+2
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',src,'-t',str(n/FPS/slow+0.2),'-vf',
        f'setpts={slow}*PTS,crop=607:1080:656:0,scale=1080:1920:flags=lanczos,fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,H,W,3)[3:]
    out=[]
    for i in range(n):
        im=Image.fromarray(fr[min(i,len(fr)-1)]); z=zoom0+(zoom1-zoom0)*i/n
        cw,ch=W/z,H/z; out.append(im.crop((int((W-cw)/2),int((H-ch)/2),int((W+cw)/2),int((H+ch)/2))).resize((W,H)))
    return out
def kb(img,dur,c0,c1,z0,z1):
    """Foto: Ken Burns — markaz (fraksiya) va zoom vaqt bo'yicha silliq o'zgaradi."""
    n=int(dur*FPS)+2; iw,ih=img.size; base=max(W/iw,H/ih)
    out=[]
    for i in range(n):
        k=i/n; k=k*k*(3-2*k); z=z0+(z1-z0)*k; cx=c0[0]+(c1[0]-c0[0])*k; cy=c0[1]+(c1[1]-c0[1])*k
        cw,ch=W/(base*z),H/(base*z); x=min(max(cx*iw-cw/2,0),iw-cw); y=min(max(cy*ih-ch/2,0),ih-ch)
        out.append(img.resize((W,H),Image.BICUBIC,box=(x,y,x+cw,y+ch)))
    return out
def grade(im,dark=0.75):
    return ImageEnhance.Brightness(im).enhance(dark)

# --- manbalar ---
earth=B+'clips/earth.mp4'
p1=Image.open(B+'photos/p1.jpg').convert('RGB')
p4=Image.open(B+'photos/p4.jpg').convert('RGB')
m=np.array(Image.open(B+'photos/p2.png').convert('RGB')).astype(int)
isred=(m[...,0]>180)&(m[...,1]<90); isgray=(abs(m[...,0]-m[...,1])<15)&(m[...,0]<230)&(m[...,0]>120)
mp=np.zeros_like(m); mp[:]=(8,10,18); mp[isgray]=(45,50,64); mp[isred]=(230,40,40)
mapimg=Image.fromarray(mp.astype(np.uint8)); glow=mapimg.filter(ImageFilter.GaussianBlur(14))
mapimg=Image.blend(mapimg,Image.fromarray(np.clip(np.array(mapimg,int)+np.array(glow,int),0,255).astype(np.uint8)),0.6)
mapimg=mapimg.resize((mapimg.width*2,mapimg.height*2),Image.LANCZOS)
mapcanvas=Image.new('RGB',(mapimg.width,int(mapimg.width*16/9*0.62)),(8,10,18)); mapcanvas.paste(mapimg,(0,(mapcanvas.height-mapimg.height)//2))

print('fonlar...',flush=True)
BG=[]
BG.append(vclip(earth,12.7,durs[0]+GAP,1.0,1.18,slow=1.62))                         # aylanayotgan Yer
BG.append(kb(p1,durs[1]+GAP,(0.42,0.6),(0.43,0.52),1.2,1.6))            # München avtomati -> ekranga yaqinlashish
BG.append(kb(mapcanvas,durs[2]+GAP,(0.30,0.45),(0.62,0.42),2.2,1.6))     # xarita: Yevropadan dunyoga
BG.append(vclip(earth,22.3,durs[3]+GAP,1.05,1.25))                       # tungi Yevropa chiroqlari
BG.append(kb(p4,durs[4]+GAP,(0.30,0.5),(0.75,0.5),1.25,1.45))            # server zali panorama
BG.append(kb(p4,durs[5]+0.9,(0.7,0.5),(0.55,0.5),1.6,1.35))              # CTA foni

def T(d,txt,y,f,fill,cx=W/2,sh=True):
    w=d.textlength(txt,font=f)
    if sh: d.text((cx-w/2+4,y+5),txt,font=f,fill=(0,0,0,int(fill[3]*0.6) if len(fill)==4 else 150))
    d.text((cx-w/2,y),txt,font=f,fill=fill)
def pill(d,txt,y,f,bg,fg=WH,a=255,cx=W/2,pad=34):
    w=d.textlength(txt,font=f); h=f.size
    d.rounded_rectangle([cx-w/2-pad,y-14,cx+w/2+pad,y+h+18],radius=(h+32)//2,fill=bg+(a,)); d.text((cx-w/2,y),txt,font=f,fill=fg+(a,))
def A(k): return int(255*ease(k))

def overlay(i,lt,im):
    d=ImageDraw.Draw(im,'RGBA')
    if i==0:
        s=1+0.035*math.sin(lt*7)
        T(d,"150+ DAVLAT",300,F(FB,130*s*(0.7+0.3*ease(lt/0.35))),(255,255,255,A(lt/0.3)))
        T(d,"1 KUNDA QULFLANDI",460,F(FB,82),RED+(A((lt-0.4)/0.35),))
        k=ease((lt-4.2)/0.35)
        if k>0:
            T(d,"TO'XTATISH NARXI:",1080,F(FBo,58),(255,255,255,int(255*k)))
            T(d,"10 DOLLAR",1160,F(FB,int(150*(0.6+0.4*k))),CY+(int(255*k),))
    elif i==1:
        pill(d,"MÜNCHEN VOKZALI · 14-MAY 2017",260,F(FBo,46),(20,20,28),a=A(lt/0.4))
        k=ease((lt-2.6)/0.4)
        if k>0:
            y=1050+int((1-k)*80)
            d.rounded_rectangle([140,y,W-140,y+330],radius=36,fill=(150,10,10,int(225*k)))
            T(d,"FAYLLAR QULFLANDI",y+40,F(FB,66),(255,255,255,int(255*k)),sh=False)
            T(d,"$300",y+130,F(FB,130),(255,230,120,int(255*k)),sh=False)
            T(d,"bitkoinda to'lang",y+270,F(FBo,40),(255,220,220,int(255*k)),sh=False)
    elif i==2:
        T(d,"ZARAR KO'RGAN DAVLATLAR",250,F(FB,64),(255,255,255,A(lt/0.4)))
        pill(d,"GERMANIYA: VOKZALLAR",1060,F(FBo,50),RED,a=A((lt-0.9)/0.4))
        pill(d,"ANGLIYA: KASALXONALAR",1180,F(FBo,50),RED,a=A((lt-2.2)/0.4))
        k=ease((lt-4.2)/0.4)
        if k>0: T(d,"MINGLAB QABUL BEKOR",1320,F(FB,72),(255,255,255,int(255*k)))
    elif i==3:
        T(d,"22 YOSHLI",280,F(FB,120),(255,255,255,A(lt/0.35)))
        T(d,"TADQIQOTCHI",420,F(FB,96),CY+(A((lt-0.3)/0.35),))
        k=ease((lt-3.2)/0.4)
        if k>0:
            y=1040; d.rounded_rectangle([120,y,W-120,y+150],radius=30,fill=(10,14,24,int(220*k)))
            msg="iuqerfsodp9ifjaposdfjhgos…com"; n=int(len(msg)*max(0,min(1,(lt-3.4)/1.6)))
            d.text((165,y+48),msg[:n]+("_" if int(lt*4)%2==0 else ""),font=F(FBo,46),fill=(120,255,160,int(255*k)))
        k2=ease((lt-6.0)/0.35)
        if k2>0: pill(d,"HUJUM TO'XTADI",1260,F(FB,74),(30,170,90),a=int(255*k2))
    elif i==4:
        pill(d,"YAMOQ: MART 2017",300,F(FB,62),(20,20,28),fg=CY,a=A(lt/0.4))
        T(d,"2 OY OLDIN",420,F(FB,100),(255,255,255,A((lt-0.6)/0.4)))
        k=ease((lt-4.3)/0.4)
        if k>0:
            T(d,"SABOQ:",1030,F(FBo,60),(255,255,255,int(255*k)))
            T(d,"TIZIMNI",1110,F(FB,int(120*(0.7+0.3*k))),(255,255,255,int(255*k)))
            T(d,"YANGILANG",1250,F(FB,int(120*(0.7+0.3*k))),RED+(int(255*k),))
    elif i==5:
        T(d,"TO'LIQ FILM",520,F(FB,118),(255,255,255,A(lt/0.3)))
        T(d,"KANALDA",670,F(FB,118),RED+(A((lt-0.15)/0.3),))
        k=ease((lt-0.8)/0.3); s=1+0.04*math.sin(lt*9)
        if k>0: pill(d,"OBUNA BO'LING",900,F(FB,int(80*s)),(230,30,30),a=int(255*k))
        T(d,"Kiber-tarix · Oka-uka AI",1110,F(FBo,50),CY+(A((lt-1.3)/0.4),))
        T(d,"AI video xizmati: @okauka_ai_bot",1210,F(FBo,46),(220,220,230,A((lt-1.6)/0.4)))

def wrap(d,txt,f,maxw):
    ws=txt.split(); ls=[]; cur=''
    for w_ in ws:
        t=(cur+' '+w_).strip()
        if d.textlength(t,font=f)>maxw and cur: ls.append(cur); cur=w_
        else: cur=t
    return ls+[cur]
def subtitle(im,i,lt):
    if i==5: return
    d=ImageDraw.Draw(im,'RGBA'); f=F(FBo,50)
    ls=wrap(d,subs[i],f,W-190); ch=[ls[j:j+2] for j in range(0,len(ls),2)]
    c=ch[min(int(lt/durs[i]*len(ch)),len(ch)-1)]; y0=1590
    d.rounded_rectangle([70,y0-22,W-70,y0-22+len(c)*66+42],radius=28,fill=(0,0,0,165))
    for j,l in enumerate(c): T(d,l,y0+j*66,f,(255,255,255,255),sh=False)

vign=Image.new('L',(W,H),0); vd=ImageDraw.Draw(vign)
for r in range(60): vd.rectangle([r*6,r*10,W-r*6,H-r*10],outline=int(150*(1-r/60)))
vign=vign.filter(ImageFilter.GaussianBlur(60)); black=Image.new('RGB',(W,H),(0,0,0))
rng=np.random.default_rng(3)
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',B+'build/video.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
N=int(TOTAL*FPS); print('kadrlar',N,flush=True)
for fi in range(N):
    t=fi/FPS; i=max(j for j in range(6) if starts[j]<=t+1e-6); lt=t-starts[i]
    fr=BG[i][min(int(lt*FPS),len(BG[i])-1)]
    im=grade(fr,0.62 if i in (1,4,5) else 0.85)
    im=Image.composite(black,im,vign).convert('RGBA')
    if i>0 and lt<0.22:   # tez "whip" o'tish: oldingi sahnadan surilib kirish + oq chaqnash
        k=ease(lt/0.22); prev=BG[i-1][-1].convert('RGBA')
        off=int(W*(1-k)); canvas=Image.new('RGBA',(W,H)); canvas.paste(prev,(off-W,0)); canvas.paste(im,(off,0)); im=canvas.filter(ImageFilter.BoxBlur(int(18*(1-k))))
        im=Image.blend(im,Image.new('RGBA',(W,H),(255,255,255,255)),0.35*(1-k))
    overlay(i,lt,im); subtitle(im,i,min(lt,durs[i]-0.01))
    d=ImageDraw.Draw(im,'RGBA'); d.text((56,70),"KIBER-TARIX  |  WANNACRY",font=F(FBo,42),fill=(255,255,255,200))
    if i in (1,2,4): d.text((56,H-60),["","Foto: freddy2001, CC BY-SA 3.0","Xarita: Wikimedia Commons, CC BY-SA 3.0","","Foto: BalticServers.com, CC BY-SA 3.0",""][i],font=F(FBo,26),fill=(255,255,255,150))
    if i in (0,3): d.text((56,H-60),"Video: NASA (public domain)",font=F(FBo,26),fill=(255,255,255,150))
    a=np.array(im.convert('RGB'),np.int16); a+=rng.integers(-7,8,(H,W,1),dtype=np.int16)
    p.stdin.write(np.clip(a,0,255).astype(np.uint8).tobytes())
    if fi%150==0: print(fi,flush=True)
p.stdin.close(); p.wait()
open(B+'build/starts.txt','w').write(' '.join(f'{s:.3f}' for s in starts)+f'\n{TOTAL:.3f}\n'); print('TOTAL',TOTAL)
