#!/usr/bin/env python3
"""Tehron kameralari thumbnail — 1280x720. Fon: Tehron tungi ko'chasi (4K Tour, CC BY 3.0), xiralashtirilgan."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"; FS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720
F = lambda p, s: ImageFont.truetype(p, s)
import subprocess
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "26", "-i", "src/tw_60.mp4", "-frames:v", "1", "-vf",
                "hflip,scale=1280:720,gblur=sigma=5,eq=brightness=-0.12:saturation=0.4", "/tmp/_thbg.png"], check=True)
img = Image.open("/tmp/_thbg.png").convert("RGB")
img = Image.blend(img, Image.new("RGB", (W, H), (10, 4, 6)), 0.35)
d = ImageDraw.Draw(img, "RGBA")
# kamera kadri interfeysi
for (x, y, sx, sy) in [(30, 30, 1, 1), (W - 30, 30, -1, 1), (30, H - 30, 1, -1), (W - 30, H - 30, -1, -1)]:
    d.line([(x, y), (x + 60 * sx, y)], fill=(255, 255, 255, 210), width=5); d.line([(x, y), (x, y + 60 * sy)], fill=(255, 255, 255, 210), width=5)
d.ellipse([60, 62, 86, 88], fill=(240, 40, 40)); d.text((98, 58), "REC  CAM-017", font=F(MONO, 30), fill=(255, 255, 255, 230))
d.text((W - 60, H - 62), "TEHRON · 28.02.2026  08:10", font=F(MONO, 28), fill=(255, 255, 255, 220), anchor="rm")
# nishon belgisi (o'ngda)
cx, cy = 1010, 330
for r, a in [(150, 255), (100, 200)]:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(240, 40, 40, a), width=8)
d.line([(cx - 200, cy), (cx - 60, cy)], fill=(240, 40, 40), width=8); d.line([(cx + 60, cy), (cx + 200, cy)], fill=(240, 40, 40), width=8)
d.line([(cx, cy - 200), (cx, cy - 60)], fill=(240, 40, 40), width=8); d.line([(cx, cy + 60), (cx, cy + 200)], fill=(240, 40, 40), width=8)
d.text((cx, cy), "AI", font=F(FB, 78), fill=(255, 255, 255), anchor="mm")
def sh(x, y, s, f, fill, anchor="lm"):
    d.text((x + 4, y + 4), s, font=f, fill=(0, 0, 0, 220), anchor=anchor); d.text((x, y), s, font=f, fill=fill, anchor=anchor)
sh(70, 210, "SHAHARNING", F(FB, 92), (255, 255, 255))
sh(70, 320, "O'Z KAMERASI", F(FB, 92), (255, 255, 255))
sh(70, 440, "QARSHI ISHLADI", F(FB, 84), (255, 70, 70))
d.rounded_rectangle([70, 520, 70 + 600, 592], radius=14, fill=(255, 70, 70))
sh(92, 556, "Isroil sun'iy intellekti", F(FS, 44), (255, 255, 255))
d.rounded_rectangle([W - 400, 40, W - 40, 96], radius=10, fill=(41, 211, 194))
d.text((W - 220, 68), "KIBER-TARIX", font=F(FB, 32), fill=(8, 12, 18), anchor="mm")
vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse([-260, -260, W + 260, H + 260], fill=255)
img = Image.composite(img, Image.new("RGB", (W, H)), vg.filter(ImageFilter.GaussianBlur(160)))
img.save("thumb.jpg", quality=92); print("thumb.jpg", img.size)
