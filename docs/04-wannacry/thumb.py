#!/usr/bin/env python3
"""WannaCry thumbnail — 1280x720, katta kontrast, mobil ekranda o'qiladi."""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
W, H = 1280, 720
def F(p, s): return ImageFont.truetype(p, s)

img = Image.new("RGB", (W, H), (8, 10, 18))
d = ImageDraw.Draw(img)
# fon: qizil radial yorug'lik o'ngdan
glow = Image.new("RGB", (W, H), (8, 10, 18)); gd = ImageDraw.Draw(glow)
for r in range(520, 0, -8):
    a = (520 - r) / 520
    gd.ellipse([980 - r, 300 - r, 980 + r, 300 + r], fill=(int(40 + 150 * a), int(12 + 18 * a), int(18 + 22 * a)))
glow = glow.filter(ImageFilter.GaussianBlur(40))
img = Image.blend(img, glow, 0.9); d = ImageDraw.Draw(img)
# yengil skan chiziqlari
for y in range(0, H, 4):
    d.line([(0, y), (W, y)], fill=(0, 0, 0), width=1)

# ----- qulf belgisi (o'ng tomonda, katta) -----
cx, cy = 980, 330
bw, bh = 230, 180
bx, by = cx - bw // 2, cy
# shekl (korpus)
d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=26, fill=(220, 40, 46))
d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=26, outline=(255, 120, 120), width=5)
# dug'a (shackle)
d.arc([cx - 70, by - 120, cx + 70, by + 40], start=180, end=360, fill=(230, 60, 66), width=28)
# kalit teshigi
d.ellipse([cx - 22, by + 54, cx + 22, by + 98], fill=(20, 8, 10))
d.polygon([(cx - 10, by + 90), (cx + 10, by + 90), (cx + 20, by + 150), (cx - 20, by + 150)], fill=(20, 8, 10))

# ----- matn (chap tomonda) -----
def text_sh(x, y, s, font, fill, sh=(0, 0, 0), dx=4, dy=4, anchor="lm"):
    d.text((x + dx, y + dy), s, font=font, fill=sh, anchor=anchor)
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)

text_sh(70, 150, "150 DAVLAT", F(FB, 118), (255, 255, 255))
text_sh(70, 275, "1 KUNDA", F(FB, 118), (255, 255, 255))
text_sh(70, 400, "QULFLANDI", F(FB, 130), (255, 70, 70))
# pastki ilmoq
d.rounded_rectangle([70, 510, 70 + 560, 585], radius=14, fill=(255, 70, 70))
text_sh(90, 547, "Kim 10$ ga to'xtatdi?", F(FS, 48), (255, 255, 255), dx=2, dy=2)

# ----- yuqori lenta: KIBER-TARIX -----
d.rounded_rectangle([70, 56, 70 + 430, 116], radius=10, fill=(41, 211, 194))
text_sh(90, 86, "KIBER-TARIX · WANNACRY", F(FB, 30), (8, 12, 18), dx=0, dy=0)

# ----- yil belgisi pastki o'ng -----
text_sh(W - 60, H - 56, "2017", F(FB, 64), (255, 255, 255), anchor="rm")
text_sh(W - 60, H - 108, "RANSOMWARE", F(FS, 30), (180, 190, 205), anchor="rm")

# vinyetka
vg = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(vg)
vd.ellipse([-260, -260, W + 260, H + 260], fill=255)
vg = vg.filter(ImageFilter.GaussianBlur(180))
dark = Image.new("RGB", (W, H), (0, 0, 0))
img = Image.composite(img, dark, vg)

img.save("thumb.jpg", quality=92)
print("thumb.jpg", img.size)
