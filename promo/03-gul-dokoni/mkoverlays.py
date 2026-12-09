from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
FD="/usr/share/fonts/opentype/inter/"
def F(name,sz): return ImageFont.truetype(FD+name,sz)
def new(): return Image.new("RGBA",(W,H),(0,0,0,0))

def draw_center(d,y,txt,font,fill=(255,255,255,255),sh=(0,0,0,170),shoff=4,ls=0):
    bb=d.textbbox((0,0),txt,font=font)
    tw=bb[2]-bb[0]; x=(W-tw)//2 - bb[0]
    d.text((x+shoff,y+shoff),txt,font=font,fill=sh)
    d.text((x,y),txt,font=font,fill=fill)

# --- NAMUNA badge (top-right pill) ---
im=new(); d=ImageDraw.Draw(im)
f=F("Inter-Bold.otf",34)
txt="NAMUNA"
bb=d.textbbox((0,0),txt,font=f); tw=bb[2]-bb[0]; th=bb[3]-bb[1]
pad=22; bw=tw+pad*2; bh=th+pad*2; x0=W-bw-40; y0=70
d.rounded_rectangle([x0,y0,x0+bw,y0+bh],radius=bh//2,fill=(0,0,0,130))
d.text((x0+pad-bb[0],y0+pad-bb[1]),txt,font=f,fill=(255,255,255,235))
im.save("o_badge.png")

# --- hook lines (lower third, white bold + shadow) ---
def line_overlay(fname,l1,l2=None):
    im=new(); d=ImageDraw.Draw(im)
    f1=F("Inter-ExtraBold.otf",74)
    if l2:
        draw_center(d,1380,l1,f1); 
        f2=F("Inter-ExtraBold.otf",74)
        draw_center(d,1480,l2,f2)
    else:
        draw_center(d,1430,l1,f1)
    im.save(fname)

line_overlay("o1.png","Sevgini gul bilan","ayting")
line_overlay("o2.png","Har bir guldasta","qalbdan")
line_overlay("o3.png","Tongdagi yangi gullar")

# --- end card ---
im=new(); d=ImageDraw.Draw(im)
# soft dark scrim for readability handled in ffmpeg; here just text
fbrand=F("Inter-Black.otf",96)
fsub=F("Inter-SemiBold.otf",48)
fbot=F("Inter-Bold.otf",56)
draw_center(d,760,"GUL DO'KONI",fbrand)
draw_center(d,900,"reklama — AI bilan tayyorlandi",fsub,fill=(240,225,230,240))
# bot pill
txt="@okauka_ai_bot"
bb=d.textbbox((0,0),txt,font=fbot); tw=bb[2]-bb[0]; th=bb[3]-bb[1]
pad=30; bw=tw+pad*2; bh=th+pad*2; x0=(W-bw)//2; y0=1080
d.rounded_rectangle([x0,y0,x0+bw,y0+bh],radius=bh//2,fill=(214,51,108,235))
d.text((x0+pad-bb[0],y0+pad-bb[1]),txt,font=fbot,fill=(255,255,255,255))
draw_center(d,1230,"Biznesingizga ham shunday reklama",fsub,fill=(235,235,235,235))
im.save("o_end.png")
print("overlays ok")
