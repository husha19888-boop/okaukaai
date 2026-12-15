# @kiber_uz_ai Reels #001 — "SMS kodni so'rashdimi?" (firibgarlikdan ogohlantirish)
# python3 render.py -> silent.mp4 (1080x1920, 30 fps); keyin build (pastda README)
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = 11.5
T0 = 0.4  # ovoz boshlanishi
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F = lambda p, s: ImageFont.truetype(p, s)
YEL, RED, GRN, WHT = (255, 196, 0), (235, 45, 45), (40, 200, 110), (245, 245, 245)

SUBS = [  # (boshlanish, tugash, matn) — ovoz vaqtlari + T0
    (0.0, 3.3, "Bank xodimi qo'ng'iroq qilib, SMS kodni so'radimi?"),
    (3.3, 4.5, "Bu firibgar!"),
    (4.5, 6.9, "Haqiqiy bank hech qachon kodni so'ramaydi."),
    (6.9, 8.6, "Darhol go'shakni qo'ying."),
]

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def ctext(d, y, txt, font, fill, stroke=0, sc=(0, 0, 0)):
    bb = d.textbbox((0, 0), txt, font=font, stroke_width=stroke)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sc)
    return bb[3] - bb[1]

def wrap(d, txt, font, maxw):
    lines, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def bg(t):
    im = Image.new("RGB", (W, H), (10, 12, 22)); d = ImageDraw.Draw(im)
    # harakatlanuvchi to'r (HUD)
    off = int(t * 40) % 90
    for y in range(-90, H, 90):
        d.line([(0, y + off), (W, y + off)], fill=(22, 28, 48), width=2)
    for x in range(0, W, 90):
        d.line([(x, 0), (x, H)], fill=(18, 24, 42), width=2)
    # pulsatsiyali dog'
    r = 520 + 40 * math.sin(t * 3)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([W/2-r, 900-r, W/2+r, 900+r], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    col = RED if 3.3 <= t < 4.6 or 7.0 <= t < 8.6 else (GRN if 4.6 <= t < 7.0 else (40, 90, 255))
    im.paste(Image.new("RGB", (W, H), col), (0, 0), glow)
    return im

def phone(im, t, cx, cy, scale, shake):
    d = ImageDraw.Draw(im)
    pw, ph = int(430 * scale), int(820 * scale)
    sx = int(math.sin(t * 60) * 10 * shake)
    x0, y0 = cx - pw // 2 + sx, cy - ph // 2
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=int(60 * scale), fill=(28, 30, 38), outline=(90, 95, 110), width=6)
    d.rounded_rectangle([x0 + 18, y0 + 18, x0 + pw - 18, y0 + ph - 18], radius=int(46 * scale), fill=(14, 16, 24))
    return x0, y0, pw, ph

def frame(t):
    im = bg(t); d = ImageDraw.Draw(im)
    # --- 1-sahna: qo'ng'iroq + SMS kod (0–3.3)
    if t < 3.3:
        a = ease(t / 0.35)
        x0, y0, pw, ph = phone(im, t, W // 2, 960, 0.9 + 0.1 * a, 1.0 if t < 1.8 else 0.3)
        d.ellipse([W/2-70, y0+120, W/2+70, y0+260], fill=(60, 120, 255))
        ctext(d, y0 + 150, "🏦"[:0] + "B", F(BLACK, 90), WHT)
        ctext(d, y0 + 290, "\"BANK\"", F(BLACK, 54), WHT)
        ctext(d, y0 + 360, "kiruvchi qo'ng'iroq...", F(BOLD, 34), (170, 175, 190))
        # qo'ng'iroq to'lqinlari
        for k in range(3):
            rr = 90 + ((t * 120 + k * 50) % 150)
            d.ellipse([W/2-rr, y0+190-rr, W/2+rr, y0+190+rr], outline=(60, 120, 255), width=4)
        if t > 1.5:  # SMS kod pufakchasi
            b = ease((t - 1.5) / 0.3)
            by = y0 + 520 + int((1 - b) * 80)
            d.rounded_rectangle([x0 + 40, by, x0 + pw - 40, by + 190], radius=30, fill=(245, 245, 245))
            d.text((x0 + 70, by + 22), "SMS:", font=F(BOLD, 34), fill=(90, 90, 90))
            d.text((x0 + 70, by + 70), "Kod: 4827", font=F(BLACK, 56), fill=(20, 20, 20))
    # --- 2-sahna: FIRIBGAR! (3.3–4.6)
    elif t < 4.6:
        x0, y0, pw, ph = phone(im, t, W // 2, 960, 1.0, 0)
        s = 1.6 - 0.6 * ease((t - 3.3) / 0.25)
        f = F(BLACK, int(150 * s))
        st = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        bb = sd.textbbox((0, 0), "FIRIBGAR!", font=f)
        tw = bb[2] - bb[0]; th = bb[3] - bb[1]
        sd.rounded_rectangle([(W - tw) / 2 - 40, 200 - th / 2 - 50, (W + tw) / 2 + 40, 200 + th / 2 + 40], radius=24, fill=RED, outline=WHT, width=8)
        sd.text(((W - tw) / 2 - bb[0], 200 - th / 2 - bb[1]), "FIRIBGAR!", font=f, fill=WHT)
        st = st.rotate(-8, resample=Image.BICUBIC)
        im.paste(st, (0, 760), st)
    # --- 3-sahna: bank kodni so'ramaydi (4.6–7.0)
    elif t < 7.0:
        a = ease((t - 4.6) / 0.3)
        r = int(170 * a)
        d.ellipse([W/2-r, 620-r, W/2+r, 620+r], fill=GRN)
        if a > 0.6:
            d.line([(W/2-75, 620), (W/2-20, 680), (W/2+85, 560)], fill=WHT, width=28, joint="curve")
        y = 860
        for line, col in (("HAQIQIY BANK", WHT), ("KODNI HECH QACHON", YEL), ("SO'RAMAYDI", YEL)):
            k = ease((t - 4.8 - (y - 860) / 900) / 0.25)
            if k > 0:
                ctext(d, y + int((1 - k) * 60), line, F(BLACK, 84), col, 4)
            y += 125
    # --- 4-sahna: go'shakni qo'ying (7.0–8.6)
    elif t < 8.6:
        a = ease((t - 7.0) / 0.3)
        r = int(190 * a); cy = 760
        d.ellipse([W/2-r, cy-r, W/2+r, cy+r], fill=RED)
        if a > 0.5:  # go'shak belgisi (pastga qaragan)
            d.rounded_rectangle([W/2-110, cy-22, W/2+110, cy+22], radius=22, fill=WHT)
            d.rounded_rectangle([W/2-120, cy-10, W/2-60, cy+55], radius=14, fill=WHT)
            d.rounded_rectangle([W/2+60, cy-10, W/2+120, cy+55], radius=14, fill=WHT)
        ctext(d, 1020, "GO'SHAKNI", F(BLACK, 120), WHT, 5)
        ctext(d, 1160, "QO'YING!", F(BLACK, 120), YEL, 5)
    # --- yakun (8.6–11.5)
    else:
        a = ease((t - 8.6) / 0.4)
        ctext(d, 640 + int((1 - a) * 50), "Yaqinlaringizga", F(BLACK, 92), WHT, 4)
        ctext(d, 760 + int((1 - a) * 50), "yuboring 👇"[:-2], F(BLACK, 92), YEL, 4)
        ctext(d, 940, "ota-onangizni himoya qiladi", F(BOLD, 46), (200, 205, 215))
        p = 1 + 0.05 * math.sin(t * 6)
        bw, bh = int(560 * p), int(130 * p)
        d.rounded_rectangle([W/2-bw/2, 1150-bh/2, W/2+bw/2, 1150+bh/2], radius=bh//2, fill=YEL)
        ctext(d, 1150 - 38, "OBUNA BO'LING", F(BLACK, 62), (15, 15, 15))
        ctext(d, 1270, "@kiber_uz_ai", F(BOLD, 54), WHT)
        fade = max(0.0, (t - (DUR - 1.0)) / 1.0)
        if fade > 0:
            im = Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), fade); d = ImageDraw.Draw(im)
    # --- doimiy ilmoq sarlavha (birinchi kadrdan)
    if t < 8.6:
        d.rounded_rectangle([60, 150, W - 60, 380], radius=36, fill=(0, 0, 0))
        ctext(d, 175, "SMS KODNI", F(BLACK, 92), YEL)
        ctext(d, 280, "SO'RASHDIMI?", F(BLACK, 82), WHT)
    # --- subtitr
    for s0, s1, txt in SUBS:
        if s0 <= t < s1:
            f = F(BOLD, 52); lines = wrap(d, txt, f, W - 200)
            h = 70 * len(lines) + 40; y = 1540
            d.rounded_rectangle([70, y, W - 70, y + h], radius=26, fill=(0, 0, 0))
            for i, ln in enumerate(lines):
                ctext(d, y + 22 + i * 70, ln, f, WHT)
    return im

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        ts = [0.0, 1.0, 2.2, 3.6, 5.5, 7.6, 9.5]
        ims = [frame(t).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * len(ims), 480))
        for i, x in enumerate(ims): sheet.paste(x, (270 * i, 0))
        sheet.save("stills.jpg"); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "silent.mp4"], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
