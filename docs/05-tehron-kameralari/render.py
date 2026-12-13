#!/usr/bin/env python3
"""Kiber-tarix hujjatli film renderi: har sahna -> seg/NNN.mp4 (1920x1080, 24 fps).
Foydalanish: python3 render.py plan.json [sahna_indekslari...]
plan.json: [{"i":0,"start":0.0,"dur":7.2,"chapter":"...","subs":[[t0,t1,"matn"],...]}, ...]
"""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes
from scenes import S
HUD = getattr(scenes, "HUD", "KIBER-TARIX")

W, H, FPS = 1920, 1080, 24
FD = "/usr/share/fonts/opentype/inter/"
def F(sz, w="Bold"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
MONO = lambda sz: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", sz)
RED, TEAL, WHITE, GREY, PAPER = (255, 64, 64), (41, 211, 194), (240, 244, 248), (150, 160, 175), (236, 230, 214)

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ein(t, start, d=0.6): return ease((t - start) / d)
def lerp(a, b, k): return a + (b - a) * k

# ---------- fon (uzluksiz, global vaqt bo'yicha) ----------
random.seed(7)
BG_BIG = Image.new("RGB", (W + 240, H + 140))
_d = ImageDraw.Draw(BG_BIG)
for y in range(BG_BIG.height):
    k = y / BG_BIG.height
    _d.line([(0, y), (BG_BIG.width, y)], fill=(int(lerp(8, 4, k)), int(lerp(14, 8, k)), int(lerp(26, 14, k))))
for x in range(0, BG_BIG.width, 60): _d.line([(x, 0), (x, BG_BIG.height)], fill=(16, 26, 44))
for y in range(0, BG_BIG.height, 60): _d.line([(0, y), (BG_BIG.width, y)], fill=(16, 26, 44))
for _ in range(220):
    x, y = random.randrange(BG_BIG.width), random.randrange(BG_BIG.height)
    _d.text((x, y), random.choice("01"), font=MONO(14), fill=(22, 40, 60))
VIG = Image.new("L", (W, H), 0)
_v = ImageDraw.Draw(VIG)
for r in range(60):
    k = r / 60
    _v.ellipse([-W * 0.25 + k * W * 0.25, -H * 0.35 + k * H * 0.35, W * 1.25 - k * W * 0.25, H * 1.35 - k * H * 0.35], fill=int(255 * k))
VIG = VIG.filter(ImageFilter.GaussianBlur(80))
BLACK = Image.new("RGB", (W, H), (0, 0, 0))
GRAIN = [Image.effect_noise((W // 4, H // 4), 18).resize((W, H)).convert("RGB") for _ in range(6)]

def background(gt):
    ox = int(120 + 110 * math.sin(gt / 23.0)); oy = int(70 + 60 * math.cos(gt / 31.0))
    im = BG_BIG.crop((ox, oy, ox + W, oy + H))
    # yugurib o'tuvchi skan chizig'i
    d = ImageDraw.Draw(im)
    sy = int((gt * 90) % (H + 200)) - 100
    for k in range(40):
        c = int(10 * (1 - k / 40))
        d.line([(0, sy + k), (W, sy + k)], fill=(8 + c, 16 + c * 2, 30 + c * 2))
    im = Image.composite(im, BLACK, VIG)
    return Image.blend(im, GRAIN[int(gt * 12) % 6], 0.035)

# ---------- yordamchi chizish ----------
def text_c(d, xy, s, font, fill, anchor="mm", alpha=1.0, base=None):
    if alpha <= 0: return
    if alpha < 1 and base is not None:
        fill = tuple(int(lerp(b, f, alpha)) for f, b in zip(fill, base))
    d.text(xy, s, font=font, fill=fill, anchor=anchor)

def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def rgba(c, a): return (c[0], c[1], c[2], max(0, min(255, int(255 * a))))

def wrap(s, font, maxw, d):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def fit(s, maxw, size, w="ExtraBold", minsz=40):
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    while size > minsz and d.textlength(s, font=F(size, w)) > maxw: size -= 4
    return F(size, w)

# ---------- sahna turlari: fg(t, dur, p) -> RGBA qatlam ----------
def v_big(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.1); d.text((W / 2, 330 - 20 * (1 - a)), p["top"], font=F(40, "SemiBold"), fill=rgba(RED, a), anchor="mm")
    lw = int(220 * ein(t, 0.2, 0.8)); d.rectangle([W / 2 - lw, 372, W / 2 + lw, 376], fill=rgba(RED, 0.9))
    a2 = ein(t, 0.35, 0.8); fnt = fit(p["big"], 1650, 150)
    big = layer(); ImageDraw.Draw(big).text((W / 2, 500), p["big"], font=fnt, fill=rgba(WHITE, a2), anchor="mm")
    sc = lerp(1.08, 1.0, a2)
    if sc != 1.0:
        big = big.resize((int(W * sc), int(H * sc)), Image.BICUBIC).crop((int((W * sc - W) / 2), int((H * sc - H) / 2), int((W * sc - W) / 2) + W, int((H * sc - H) / 2) + H))
    L = Image.alpha_composite(L, big); d = ImageDraw.Draw(L)
    a3 = ein(t, 0.9); d.text((W / 2, 640 + 15 * (1 - a3)), p["sub"], font=F(44, "Medium"), fill=rgba(GREY, a3), anchor="mm")
    return L

def v_title(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.1); d.text((W / 2, 340), p["series"], font=F(46, "SemiBold"), fill=rgba(TEAL, a), anchor="mm")
    a2 = ein(t, 0.4, 0.9)
    jit = int(14 * (1 - a2) * math.sin(t * 90)) if a2 < 1 else (int(6 * math.sin(t * 70)) if (t % 3.1) < 0.08 else 0)
    fnt = fit(p["title"], 1700, 200, "Black")
    d.text((W / 2 + jit + 5, 520), p["title"], font=fnt, fill=rgba(RED, a2 * 0.6), anchor="mm")
    d.text((W / 2 - jit, 515), p["title"], font=fnt, fill=rgba(WHITE, a2), anchor="mm")
    lw = int(600 * ein(t, 0.8, 0.9)); d.rectangle([W / 2 - lw, 640, W / 2 + lw, 644], fill=rgba(RED, 1))
    a3 = ein(t, 1.1); d.text((W / 2, 710), p["sub"], font=F(46, "Medium"), fill=rgba(GREY, a3), anchor="mm")
    return L

def v_chapter(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.05, 0.5); x0 = 260
    d.rectangle([x0, 430, x0 + 12, 650], fill=rgba(RED, a))
    d.text((x0 + 60 - 40 * (1 - a), 470), p["n"], font=F(54, "SemiBold"), fill=rgba(RED, a), anchor="lm")
    a2 = ein(t, 0.25, 0.7)
    d.text((x0 + 60 - 60 * (1 - a2), 580), p["title"], font=fit(p["title"], 1400, 120, "ExtraBold"), fill=rgba(WHITE, a2), anchor="lm")
    return L

def v_term(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.0, 0.5); x0, y0, x1, y1 = 360, 230 + 30 * (1 - a), 1560, 800 + 30 * (1 - a)
    d.rounded_rectangle([x0, y0, x1, y1], 18, fill=(6, 10, 16, int(235 * a)), outline=rgba(TEAL, 0.5 * a), width=2)
    for k, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): d.ellipse([x0 + 26 + k * 34, y0 + 22, x0 + 46 + k * 34, y0 + 42], fill=rgba(c, a))
    lines = p["lines"]; step = max(0.5, (dur - 1.0) / len(lines))
    shown = 0
    for k, ln in enumerate(lines):
        st = 0.5 + k * step
        if t < st: break
        n = int(len(ln) * ein(t, st, 0.35)); shown = k
        col = RED if ln.startswith("!!") else (TEAL if ln.startswith("$") else (220, 230, 225))
        d.text((x0 + 50, y0 + 90 + k * 70), ln[:n], font=MONO(44), fill=rgba(col, a))
    if int(t * 2) % 2 == 0:
        cy = y0 + 90 + (shown + 1) * 70
        d.rectangle([x0 + 50, cy, x0 + 74, cy + 44], fill=rgba(TEAL, a))
    return L

NET_RNG = random.Random(3)
NODES = [(NET_RNG.uniform(260, 1660), NET_RNG.uniform(170, 800)) for _ in range(70)]
EDGES = []
for i, (x, y) in enumerate(NODES):
    near = sorted(range(len(NODES)), key=lambda j: (NODES[j][0] - x) ** 2 + (NODES[j][1] - y) ** 2)[1:4]
    for j in near:
        if (j, i) not in EDGES: EDGES.append((i, j))
ORDER = sorted(range(len(NODES)), key=lambda j: (NODES[j][0] - 300) ** 2 + (NODES[j][1] - 480) ** 2)

def v_net(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.0, 0.8); frac = p.get("infected", 0) * ein(t, 0.3, max(1.0, dur - 1.5))
    ninf = int(len(NODES) * frac); inf = set(ORDER[:ninf])
    for i, j in EDGES:
        hot = i in inf and j in inf
        d.line([NODES[i], NODES[j]], fill=rgba(RED if hot else (60, 90, 120), a * (0.8 if hot else 0.5)), width=3 if hot else 2)
    for k, (x, y) in enumerate(NODES):
        r = 9; hot = k in inf
        if hot:
            pr = 9 + 14 * ((t * 1.3 + k * 0.17) % 1.0)
            d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=rgba(RED, a * (1 - (pr - 9) / 14)), width=2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(RED if hot else TEAL, a))
    a2 = ein(t, 0.5)
    tw = d.textlength(p["label"], font=F(56, "ExtraBold"))
    d.rounded_rectangle([W / 2 - tw / 2 - 40, 845, W / 2 + tw / 2 + 40, 935], 14, fill=(6, 10, 16, int(220 * a2)))
    d.text((W / 2, 890), p["label"], font=F(56, "ExtraBold"), fill=rgba(WHITE, a2), anchor="mm")
    return L

def v_quote(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.1); d.text((300, 300), "“", font=F(260, "Black"), fill=rgba(RED, a * 0.9), anchor="mm")
    fnt = F(64, "SemiBold"); lines = wrap(p["q"], fnt, 1300, d)
    words_total = sum(len(l.split()) for l in lines); shown = words_total * ein(t, 0.3, min(2.5, dur * 0.4))
    y = 540 - (len(lines) - 1) * 46; cnt = 0
    for ln in lines:
        x = 380
        for w in ln.split():
            k = max(0.0, min(1.0, shown - cnt)); cnt += 1
            d.text((x, y), w, font=fnt, fill=rgba(WHITE, k), anchor="lm"); x += d.textlength(w + " ", font=fnt)
        y += 92
    a2 = ein(t, 1.2); d.text((380, y + 40), "— " + p["src"], font=F(40, "Medium"), fill=rgba(TEAL, a2), anchor="lm")
    return L

def v_doc(t, dur, p):
    L = layer(); a = ein(t, 0.0, 0.8)
    card = Image.new("RGBA", (980, 700), (0, 0, 0, 0)); c = ImageDraw.Draw(card)
    c.rounded_rectangle([0, 0, 979, 699], 10, fill=PAPER + (255,))
    for yy in range(0, 700, 4): c.line([(0, yy), (980, yy)], fill=(226, 219, 200, 70))
    c.text((60, 60), p["head"], font=F(32, "SemiBold"), fill=(150, 40, 40))
    c.line([(60, 115), (920, 115)], fill=(40, 40, 40), width=3)
    tf = fit(p["title"], 860, 70, "ExtraBold"); c.text((60, 150), p["title"], font=tf, fill=(25, 25, 30))
    hk = ein(t, 1.0, 0.8)
    c.rectangle([55, 160, 55 + (c.textlength(p["title"], font=tf) + 10) * hk, 235], fill=(255, 220, 60, 110))
    c.text((60, 150), p["title"], font=tf, fill=(25, 25, 30))
    for k, ln in enumerate(p["body"]): c.text((60, 290 + k * 62), ln, font=fit(ln, 860, 42, "Regular", 28), fill=(60, 60, 66))
    c.rectangle([60, 620, 300, 628], fill=(150, 40, 40))
    sh = Image.new("RGBA", (1040, 760), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([30, 40, 1010, 740], 12, fill=(0, 0, 0, 160))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    ang = lerp(-6, -2, a) + 0.4 * math.sin(t * 0.6)
    big = Image.new("RGBA", (1100, 860), (0, 0, 0, 0)); big.alpha_composite(sh, (30, 50)); big.alpha_composite(card, (60, 60))
    big = big.rotate(ang, Image.BICUBIC, expand=False)
    if a < 1: big.putalpha(big.getchannel("A").point(lambda v: int(v * a)))
    L.alpha_composite(big, (int(W / 2 - 550 + 120 * (1 - a)), int(H / 2 - 450)))
    return L

def v_list(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.05); d.text((360, 250), p["title"].upper(), font=F(52, "ExtraBold"), fill=rgba(RED, a), anchor="lm")
    d.rectangle([360, 290, 360 + 300 * ein(t, 0.2), 294], fill=rgba(RED, a))
    step = min(0.9, max(0.4, (dur - 2) / max(1, len(p["items"]))))
    for k, it in enumerate(p["items"]):
        b = ein(t, 0.5 + k * step, 0.5); y = 390 + k * 105
        d.rounded_rectangle([360 - 40 * (1 - b), y - 38, 1560 - 40 * (1 - b), y + 38], 12, fill=(14, 24, 40, int(200 * b)))
        d.rectangle([360 - 40 * (1 - b), y - 38, 368 - 40 * (1 - b), y + 38], fill=rgba(TEAL, b))
        d.text((400 - 40 * (1 - b), y), it, font=F(48, "SemiBold"), fill=rgba(WHITE, b), anchor="lm")
    return L

def v_profile(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.05, 0.7); cx, cy = 560, 520
    d.ellipse([cx - 200, cy - 200, cx + 200, cy + 200], outline=rgba(TEAL, a), width=6)
    d.ellipse([cx - 70, cy - 120, cx + 70, cy + 20], fill=rgba((70, 90, 115), a))
    d.pieslice([cx - 140, cy + 30, cx + 140, cy + 300], 180, 360, fill=rgba((70, 90, 115), a))
    rr = 200 + 18 * ((t * 0.8) % 1.0); d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=rgba(TEAL, a * 0.4 * (1 - (rr - 200) / 18)), width=2)
    a2 = ein(t, 0.3); d.text((860 + 40 * (1 - a2), 380), p["name"], font=fit(p["name"], 950, 74, "ExtraBold"), fill=rgba(WHITE, a2), anchor="lm")
    for k, r in enumerate(p["rows"]):
        b = ein(t, 0.7 + k * 0.35); d.text((860 + 40 * (1 - b), 490 + k * 80), "•  " + r, font=F(46, "Medium"), fill=rgba(GREY, b), anchor="lm")
    return L

def v_compare(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    for side, (name, items, col, x) in enumerate([(p["a"], p["ai"], (120, 140, 170), 560), (p["b"], p["bi"], RED, 1360)]):
        a = ein(t, 0.2 + side * 0.8, 0.7)
        d.rounded_rectangle([x - 360, 260 + 30 * (1 - a), x + 360, 800 + 30 * (1 - a)], 20, fill=(12, 20, 34, int(220 * a)), outline=rgba(col, a), width=4)
        d.text((x, 350 + 30 * (1 - a)), name, font=F(90, "Black"), fill=rgba(col, a), anchor="mm")
        for k, it in enumerate(items): d.text((x, 520 + k * 100 + 30 * (1 - a)), it, font=F(48, "SemiBold"), fill=rgba(WHITE, a), anchor="mm")
    a = ein(t, 0.6); d.text((W / 2, 530), "vs", font=F(60, "Black"), fill=rgba(GREY, a), anchor="mm")
    return L

def v_timeline(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    k = ein(t, 0.0, 1.0); d.line([(200, 540), (200 + 1520 * k, 540)], fill=rgba((60, 90, 120), 1), width=4)
    a = ein(t, 0.5, 0.4); r = 22 * a + (6 * math.sin(t * 4) if a >= 1 else 0)
    d.ellipse([560 - r, 540 - r, 560 + r, 540 + r], fill=rgba(RED, a))
    d.ellipse([560 - r - 14, 540 - r - 14, 560 + r + 14, 540 + r + 14], outline=rgba(RED, a * 0.5), width=3)
    a2 = ein(t, 0.6); d.text((560, 440 - 20 * (1 - a2)), p["time"], font=F(64, "ExtraBold"), fill=rgba(RED, a2), anchor="mm")
    a3 = ein(t, 0.9); d.text((660 + 30 * (1 - a3), 620), p["ev"], font=fit(p["ev"], 1150, 64, "ExtraBold"), fill=rgba(WHITE, a3), anchor="lm")
    a4 = ein(t, 1.3); d.text((660 + 30 * (1 - a4), 710), p["note"], font=F(44, "Medium"), fill=rgba(GREY, a4), anchor="lm")
    return L

def v_lesson(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.05, 0.6); cx, cy = 470, 520
    d.ellipse([cx - 170, cy - 170, cx + 170, cy + 170], fill=rgba(RED, a))
    d.text((cx, cy - 6), p["n"], font=F(220, "Black"), fill=rgba(WHITE, a), anchor="mm")
    a2 = ein(t, 0.35); d.text((760 + 40 * (1 - a2), 440), "SABOQ", font=F(44, "SemiBold"), fill=rgba(TEAL, a2), anchor="lm")
    d.text((760 + 40 * (1 - a2), 530), p["title"], font=fit(p["title"], 1050, 84, "ExtraBold"), fill=rgba(WHITE, a2), anchor="lm")
    a3 = ein(t, 0.9)
    for k, ln in enumerate(wrap("✓ " + p["tip"], F(46, "Medium"), 1050, d)):
        d.text((760 + 40 * (1 - a3), 640 + k * 60), ln, font=F(46, "Medium"), fill=rgba(GREY, a3), anchor="lm")
    return L

def v_end(t, dur, p):
    L = layer(); d = ImageDraw.Draw(L)
    a = ein(t, 0.1); d.text((W / 2, 300), "OKA-UKA AI", font=F(110, "Black"), fill=rgba(WHITE, a), anchor="mm")
    d.text((W / 2, 390), "Kiber-tarix", font=F(52, "SemiBold"), fill=rgba(TEAL, a), anchor="mm")
    a2 = ein(t, 0.6); pulse = 1 + 0.04 * math.sin(t * 5)
    bw, bh = 360 * pulse, 64 * pulse
    d.rounded_rectangle([W / 2 - bw, 520 - bh, W / 2 + bw, 520 + bh], 20, fill=rgba(RED, a2))
    d.text((W / 2, 520), "OBUNA BO'LING  🔔" if False else "OBUNA BO'LING", font=F(68, "Black"), fill=rgba(WHITE, a2), anchor="mm")
    a3 = ein(t, 1.4); d.text((W / 2, 700), p["next"], font=fit(p["next"], 1600, 52, "SemiBold"), fill=rgba(GREY, a3), anchor="mm")
    return L

V = dict(big=v_big, title=v_title, chapter=v_chapter, term=v_term, net=v_net, quote=v_quote, doc=v_doc,
         list=v_list, profile=v_profile, compare=v_compare, timeline=v_timeline, lesson=v_lesson, end=v_end)

# ---------- HUD va subtitr ----------
SUBF = F(46, "SemiBold")
def hud(img, gt, total, chapter, subs, t):
    d = ImageDraw.Draw(img, "RGBA")
    d.text((60, 52), HUD, font=F(26, "SemiBold"), fill=(150, 160, 175, 170), anchor="lm")
    if chapter: d.text((W - 60, 52), chapter.upper(), font=F(26, "SemiBold"), fill=(41, 211, 194, 170), anchor="rm")
    d.text((W - 60, H - 40), "Oka-uka AI", font=F(26, "Bold"), fill=(240, 244, 248, 110), anchor="rm")
    d.rectangle([0, H - 6, W * min(1, gt / total), H], fill=(255, 64, 64, 200))
    for t0, t1, s in subs:
        if t0 <= t < t1:
            a = min(1, (t - t0) / 0.15, (t1 - t) / 0.15)
            lines = wrap(s, SUBF, 1500, d)[:2]
            y = H - 120 - (len(lines) - 1) * 60
            for ln in lines:
                tw = d.textlength(ln, font=SUBF)
                d.rounded_rectangle([W / 2 - tw / 2 - 22, y - 34, W / 2 + tw / 2 + 22, y + 32], 10, fill=(0, 0, 0, int(170 * a)))
                d.text((W / 2, y), ln, font=SUBF, fill=(255, 255, 255, int(255 * a)), anchor="mm"); y += 66
            break

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
TINT = Image.new("RGB", (W, H), (6, 14, 24))
def footage_reader(name, idx, dur):
    """Ochiq manbali fon kadri: sekin harakat, xiralashtirilgan (yuzlar tanilmasin), qoraytirilgan."""
    f = os.path.join(SRC, name + ".mp4")
    if not os.path.exists(f): f = os.path.join(SRC, "tw_60.mp4" if idx % 2 else "tw_600.mp4")
    ss = 9 + (idx * 3.1) % 8
    vf = ("setpts=1.3*PTS,scale=2112:1188,crop=1920:1080:x='96+90*sin(t/4+%d)':y='54+40*cos(t/5)',"
          "gblur=sigma=14,eq=brightness=-0.10:saturation=0.45:contrast=1.05,fps=%d" % (idx, FPS))
    return subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", f"{ss:.2f}", "-i", f, "-t", f"{dur + 1:.2f}",
                             "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
_last = [None]
def footage_frame(rd):
    b = rd.stdout.read(W * H * 3)
    if len(b) == W * H * 3: _last[0] = Image.frombytes("RGB", (W, H), b)
    return _last[0]

def render_scene(sc, total, outdir):
    s = S[sc["i"]]; dur = sc["dur"]; n = int(round(dur * FPS))
    rd = footage_reader(s.get("bg", ""), sc["i"], dur)
    out = os.path.join(outdir, f"{sc['i']:03d}.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    fn = V[s["v"]]
    for f in range(n):
        t = f / FPS; gt = sc["start"] + t
        fr = footage_frame(rd)
        if fr is None: img = background(gt).convert("RGBA")
        else:
            base = Image.blend(fr, TINT, 0.38)
            base = Image.composite(base, BLACK, VIG)
            img = Image.blend(base, GRAIN[int(gt * 12) % 6], 0.04).convert("RGBA")
        fg = fn(t, dur, s["p"])
        # --- o'tishlar: bob/sarlavha = glitch + chaqnash; qolganlari navbat bilan siljish yoki zoom ---
        k_in, k_out = ease(t / 0.45), ease((dur - t) / 0.40)
        style = "glitch" if s["v"] in ("chapter", "title") else ("slide" if sc["i"] % 2 else "zoom")
        z = 1.0 + 0.035 * (t / max(dur, 0.1))  # sekin kamera yaqinlashuvi
        if style == "zoom": z *= lerp(0.93, 1.0, k_in) * lerp(1.06, 1.0, k_out)
        if abs(z - 1.0) > 0.001:
            zw, zh = int(W * z), int(H * z)
            fg = fg.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
        if style == "slide":  # kirishda o'ngdan keladi, chiqishda chapga ketadi
            off = int(110 * (1 - k_in) - 110 * (1 - k_out))
            if off: fg = fg.crop((-off, 0, W - off, H))
        if style == "glitch" and t < 0.32:
            rnd = random.Random(int(t * 1000) + sc["i"]); g = layer()
            for b in range(10):
                y0, y1 = b * H // 10, (b + 1) * H // 10; off = rnd.randint(-60, 60) if rnd.random() < 0.6 else 0
                g.alpha_composite(fg.crop((off, y0, off + W, y1)), (0, y0))
            r = g.getchannel("R").transform(g.size, Image.AFFINE, (1, 0, -12, 0, 1, 0))
            fg = Image.merge("RGBA", (r, g.getchannel("G"), g.getchannel("B"), g.getchannel("A")))
        fa = min(1.0, t / 0.35, (dur - t) / 0.35)
        if fa < 1: fg.putalpha(fg.getchannel("A").point(lambda v: int(v * max(0, fa))))
        img.alpha_composite(fg)
        if style == "glitch" and t < 0.18:  # oq chaqnash
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - t / 0.18)))))
        hud(img, gt, total, sc.get("chapter"), sc["subs"], t)
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait(); rd.kill()
    return out

if __name__ == "__main__":
    plan = json.load(open(sys.argv[1])); total = plan[-1]["start"] + plan[-1]["dur"]
    idx = set(map(int, sys.argv[2:])) if len(sys.argv) > 2 else None
    os.makedirs("seg", exist_ok=True)
    for sc in plan:
        if idx is None or sc["i"] in idx:
            print(render_scene(sc, total, "seg"), flush=True)
