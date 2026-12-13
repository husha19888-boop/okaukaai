# Kiber-tarix Short: Tehron kameralari. Fon: Tehron tungi ko'chalari (4K Tour, CC BY 3.0, Wikimedia Commons) — xiralashtirilgan.
import subprocess, math, os, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
D=os.path.dirname(os.path.abspath(__file__)); SRC='/home/user/okaukaai/docs/05-tehron-kameralari/src/'
OUT='/tmp/claude-0/s/206373103397/scratchpad/teh_short/'; os.makedirs(OUT,exist_ok=True)
W,H,FPS=1080,1920,30
FB='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; FBo='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
F=lambda p,s: ImageFont.truetype(p,max(1,int(s)))
GAP=0.25
durs=[sf.info(f'{D}/vo/s{i}.wav').duration for i in range(1,7)]
starts=[0.0]
for d in durs[:-1]: starts.append(starts[-1]+d+GAP)
TOTAL=starts[-1]+durs[-1]+0.9
subs=["Isroil Eronning Oliy rahbarini qanday topdi? Xabarlarga ko'ra — Tehronning o'z ko'cha kameralari orqali.",
 "AP: 2021-yildan beri shahardagi deyarli barcha yo'l kameralari buzib kirilgan. Tasvirlar Isroildagi serverlarga ketgan.",
 "Financial Times: sun'iy intellekt qo'riqchilarning uy manzili, navbatchiligi va yo'llarini tahlil qilib, «hayot tarzi xaritasi»ni tuzgan.",
 "Zarba kuni ~12 ta aloqa minorasi buzilib, telefonlar «band» ko'ringan. 28-fevral, soat 08:10 — zarba.",
 "Saboq: internetga ulangan har bir kamera — kompyuter. Parolni o'zgartiring, dasturni yangilang.",
 "To'liq filmni kanalimizda ko'ring. Obuna bo'ling!"]
ease=lambda k: 1-(1-max(0.,min(1.,k)))**3
RED=(240,50,50); CY=(110,220,255); WH=(255,255,255); GR=(120,255,160)

class vclip:
    """Video manba (oqim bilan, xotirani tejaydi): vertikal kesim, xiralashtirish, sekin zoom."""
    def __init__(self,src,ss,dur,z0=1.0,z1=1.12,slow=1.3,x=656):
        self.args=(src,ss,dur,z0,z1,slow,x); self.n=int(dur*FPS)+2; self.i=-1; self.last=None; self.p=None
    def start(self):
        src,ss,dur,z0,z1,slow,x=self.args
        self.p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss),'-i',src,'-t',str(self.n/FPS/slow+0.3),'-vf',
            f'setpts={slow}*PTS,crop=607:1080:{x}:0,scale=1080:1920:flags=lanczos,gblur=sigma=9,eq=saturation=0.5:brightness=-0.06,fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    def get(self,k):
        if self.p is None: self.start()
        k=min(k,self.n-1)
        while self.i<k:
            b=self.p.stdout.read(W*H*3)
            if len(b)==W*H*3:
                im=Image.frombytes('RGB',(W,H),b)
                src,ss,dur,z0,z1,slow,x=self.args; z=z0+(z1-z0)*(self.i+1)/self.n
                cw,ch=W/z,H/z; self.last=im.crop((int((W-cw)/2),int((H-ch)/2),int((W+cw)/2),int((H+ch)/2))).resize((W,H))
            self.i+=1
        return self.last
BG=[vclip(SRC+'tw_60.mp4',10,durs[0]+GAP,1.0,1.15,x=400),
    vclip(SRC+'tw_600.mp4',12,durs[1]+GAP,1.05,1.2,x=900),
    vclip(SRC+'tw_1140.mp4',25,durs[2]+GAP,1.1,1.0),
    vclip(SRC+'tw_60.mp4',24,durs[3]+GAP,1.0,1.2,x=1000),
    vclip(SRC+'tw_1140.mp4',12,durs[4]+GAP,1.15,1.0),
    vclip(SRC+'tw_600.mp4',26,durs[5]+0.9,1.0,1.1,x=500)]

def T(d,txt,y,f,fill,cx=W/2,sh=True):
    w=d.textlength(txt,font=f)
    if sh: d.text((cx-w/2+4,y+5),txt,font=f,fill=(0,0,0,int(fill[3]*0.6) if len(fill)==4 else 150))
    d.text((cx-w/2,y),txt,font=f,fill=fill)
def pill(d,txt,y,f,bg,fg=WH,a=255,cx=W/2,pad=34):
    w=d.textlength(txt,font=f); h=f.size
    d.rounded_rectangle([cx-w/2-pad,y-14,cx+w/2+pad,y+h+18],radius=(h+32)//2,fill=bg+(a,)); d.text((cx-w/2,y),txt,font=f,fill=fg+(a,))
def A(k): return int(255*ease(k))

def cctv(d,t,cam):
    """Kuzatuv kamerasi interfeysi (odamlarga ramka chizilmaydi)."""
    for (x,y,sx,sy) in [(50,150,1,1),(W-50,150,-1,1),(50,1500,1,-1),(W-50,1500,-1,-1)]:
        d.line([(x,y),(x+70*sx,y)],fill=(255,255,255,170),width=5); d.line([(x,y),(x,y+70*sy)],fill=(255,255,255,170),width=5)
    if int(t*2)%2==0: d.ellipse([80,185,108,213],fill=RED+(230,))
    d.text((122,182),"REC",font=F(MONO,34),fill=(255,255,255,210))
    d.text((W-80,182),f"CAM-{cam:03d}",font=F(MONO,34),fill=(255,255,255,190),anchor="ra")
    d.text((W-80,1440),"ILLYUSTRATIV KADR · TEHRON",font=F(MONO,28),fill=(255,255,255,170),anchor="ra")
    sy=int((t*260)%H); d.rectangle([0,sy,W,sy+3],fill=(255,255,255,28))

def overlay(i,lt,im):
    d=ImageDraw.Draw(im,'RGBA')
    if i==0:
        cctv(d,lt,17)
        s=1+0.03*math.sin(lt*7)
        T(d,"QUROL —",330,F(FB,90),(255,255,255,A(lt/0.3)))
        T(d,"KO'CHA",440,F(FB,int(150*s)),(255,255,255,A((lt-0.2)/0.3)))
        T(d,"KAMERALARI",610,F(FB,int(128*s)),RED+(A((lt-0.45)/0.35),))
        k=ease((lt-3.6)/0.4)
        if k>0: pill(d,"TEHRON · 2026",1120,F(FBo,56),(20,20,28),fg=CY,a=int(255*k))
    elif i==1:
        cctv(d,lt+9,42)
        pill(d,"2021-YILDAN BERI",330,F(FBo,54),(20,20,28),fg=CY,a=A(lt/0.4))
        T(d,"DEYARLI BARCHA",460,F(FB,96),(255,255,255,A((lt-0.4)/0.35)))
        T(d,"KAMERALAR BUZILGAN",580,F(FB,80),RED+(A((lt-0.7)/0.35),))
        k=ease((lt-4.5)/0.4)
        if k>0:
            y=1040; d.rounded_rectangle([110,y,W-110,y+200],radius=30,fill=(10,14,24,int(225*k)))
            n=int(14*max(0,min(1,(lt-4.7)/3)))
            d.text((150,y+40),"TEHRON  ──▶  SERVER",font=F(MONO,52),fill=GR+(int(255*k),))
            d.text((150,y+120),"█"*n+"░"*(14-n)+f" {int(100*n/14)}%",font=F(MONO,44),fill=(255,255,255,int(230*k)))
    elif i==2:
        cctv(d,lt+19,8)
        T(d,"SUN'IY INTELLEKT",300,F(FB,96),(255,255,255,A(lt/0.35)))
        T(d,"TAHLIL QILDI",420,F(FB,96),CY+(A((lt-0.3)/0.35),))
        items=["UY MANZILI","NAVBATCHILIK","YO'NALISHLAR","MASHINA JOYI"]
        for k_,it in enumerate(items):
            k=ease((lt-1.6-k_*0.9)/0.35)
            if k>0:
                y=950+k_*120; d.rounded_rectangle([170+int(60*(1-k)),y,W-170,y+96],radius=24,fill=(10,14,24,int(215*k)))
                d.text((210+int(60*(1-k)),y+22),"✓ "+it,font=F(FBo,52),fill=GR+(int(255*k),))
    elif i==3:
        cctv(d,lt+29,3)
        pill(d,"TELEFONLAR «BAND»",320,F(FB,64),(150,10,10),a=A(lt/0.4))
        k=ease((lt-4.8)/0.4)
        if k>0:
            T(d,"28-FEVRAL",1000,F(FB,int(110*(0.7+0.3*k))),(255,255,255,int(255*k)))
            T(d,"08:10",1130,F(FB,int(190*(0.7+0.3*k))),RED+(int(255*k),))
        if 4.8<lt<5.0: d.rectangle([0,0,W,H],fill=(255,255,255,int(160*(1-(lt-4.8)/0.2))))
    elif i==4:
        T(d,"SABOQ",300,F(FB,110),(255,255,255,A(lt/0.35)))
        for k_,(it,c) in enumerate([("PAROLNI O'ZGARTIRING",WH),("DASTURNI YANGILANG",WH),("HAR KAMERA — KOMPYUTER",RED)]):
            k=ease((lt-0.8-k_*1.6)/0.4)
            if k>0: pill(d,it,980+k_*140,F(FB,54),(20,20,28) if c==WH else (150,10,10),fg=WH,a=int(255*k))
    elif i==5:
        T(d,"TO'LIQ FILM",520,F(FB,118),(255,255,255,A(lt/0.3)))
        T(d,"KANALDA",670,F(FB,118),RED+(A((lt-0.15)/0.3),))
        k=ease((lt-0.8)/0.3); s=1+0.04*math.sin(lt*9)
        if k>0: pill(d,"OBUNA BO'LING",900,F(FB,int(80*s)),(230,30,30),a=int(255*k))
        T(d,"Kiber-tarix · Oka-uka AI",1110,F(FBo,50),CY+(A((lt-1.3)/0.4),))

def wrap(d,txt,f,maxw):
    ws=txt.split(); ls=[]; cur=''
    for w_ in ws:
        t=(cur+' '+w_).strip()
        if d.textlength(t,font=f)>maxw and cur: ls.append(cur); cur=w_
        else: cur=t
    return ls+[cur]
def subtitle(im,i,lt):
    if i==5: return
    d=ImageDraw.Draw(im,'RGBA'); f=F(FBo,48)
    ls=wrap(d,subs[i],f,W-190); ch=[ls[j:j+2] for j in range(0,len(ls),2)]
    c=ch[min(int(lt/durs[i]*len(ch)),len(ch)-1)]; y0=1600
    d.rounded_rectangle([70,y0-22,W-70,y0-22+len(c)*64+42],radius=28,fill=(0,0,0,170))
    for j,l in enumerate(c): T(d,l,y0+j*64,f,(255,255,255,255),sh=False)

vign=Image.new('L',(W,H),0); vd=ImageDraw.Draw(vign)
for r in range(60): vd.rectangle([r*6,r*10,W-r*6,H-r*10],outline=int(170*(1-r/60)))
vign=vign.filter(ImageFilter.GaussianBlur(60)); black=Image.new('RGB',(W,H),(0,0,0))
rng=np.random.default_rng(3)
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','22','-pix_fmt','yuv420p',OUT+'video.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
N=int(TOTAL*FPS); print('kadrlar',N,flush=True)
for fi in range(N):
    t=fi/FPS; i=max(j for j in range(6) if starts[j]<=t+1e-6); lt=t-starts[i]
    fr=BG[i].get(int(lt*FPS))
    im=ImageEnhance.Brightness(fr).enhance(0.6)
    im=Image.composite(black,im,vign).convert('RGBA')
    if i>0 and lt<0.22:
        k=ease(lt/0.22); prev=BG[i-1].last.convert('RGB')
        off=int(W*(1-k)); canvas=Image.new('RGBA',(W,H)); canvas.paste(ImageEnhance.Brightness(prev).enhance(0.6).convert('RGBA'),(off-W,0)); canvas.paste(im,(off,0)); im=canvas.filter(ImageFilter.BoxBlur(int(18*(1-k))))
        im=Image.blend(im,Image.new('RGBA',(W,H),(255,255,255,255)),0.3*(1-k))
    overlay(i,lt,im); subtitle(im,i,min(lt,durs[i]-0.01))
    d=ImageDraw.Draw(im,'RGBA'); d.text((56,70),"KIBER-TARIX  |  TEHRON KAMERALARI",font=F(FBo,40),fill=(255,255,255,200))
    d.text((56,H-60),"Video: 4K Tour, CC BY 3.0 (Wikimedia Commons) · manbalar: FT, AP",font=F(FBo,24),fill=(255,255,255,150))
    a=np.array(im.convert('RGB'),np.int16); a+=rng.integers(-7,8,(H,W,1),dtype=np.int16)
    p.stdin.write(np.clip(a,0,255).astype(np.uint8).tobytes())
    if fi%300==0: print(fi,flush=True)
p.stdin.close(); p.wait()
open(OUT+'starts.txt','w').write(' '.join(f'{s:.3f}' for s in starts)+f'\n{TOTAL:.3f}\n'); print('TOTAL',TOTAL)
