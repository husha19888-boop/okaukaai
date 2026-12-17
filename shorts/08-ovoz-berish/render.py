# Short: "Buvimga ovoz bering" — Telegram akkauntini o'g'irlash firibgarligi. Jonli kadrlar: NASA (public domain).
# 1) segmentlar -> 2) edit.py (o'tishlar, grade) -> 3) PIL ustki qatlam (telefon kartalari, subtitr) -> 4) ovoz+musiqa+sfx
import subprocess, math, os, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/s/206373103397/scratchpad/ovoz/'; SRC = S + 'src/'; SEG = S + 'seg/'; os.makedirs(SEG, exist_ok=True)
JS = '/tmp/claude-0/s/206373103397/scratchpad/jarvis/src/'   # A.mp4, S.mp4, earth.mp4 (NASA)
SK = '/root/.claude/skills/shorts-edit/scripts/'
if not os.path.exists(SK): SK = '/home/user/okaukaai/tools/skills/shorts-edit/scripts/'
W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; FBo = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
FR = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
F = lambda p, s: ImageFont.truetype(p if os.path.exists(p) else FBo, max(1, int(s)))
RED = (255, 55, 55); WH = (255, 255, 255); YE = (255, 210, 60); GR = (110, 255, 150); TG = (42, 171, 238); DK = (23, 33, 43)
ease = lambda k: 1 - (1 - max(0., min(1., k))) ** 3
NS = 7

# ---------- ovoz vaqtlari ----------
GAP = 0.3; LEAD = 0.25
durs = [sf.info(f'{D}/vo/s{i}.wav').duration for i in range(1, NS + 1)]
starts = [LEAD]
for d in durs[:-1]: starts.append(starts[-1] + d + GAP)
TOTAL = starts[-1] + durs[-1] + 1.6
texts = [open(f'{D}/t{i}.txt').read().strip() for i in range(1, NS + 1)]
SUBFIX = {}

# ---------- kadrlar ----------
A, Sc, E, T = JS + 'A.mp4', JS + 'S.mp4', JS + 'earth.mp4', SRC + 'tash2.jpg'
scenes = [
 # 1 ILMOQ: tez kesishlar
 [(Sc, 82, .75, 'punch', .5, 'glitch'), (T, 0, .75, 'punch', .5, 'flash'), (Sc, 112, .75, 'punch', .5, 'glitch'), (E, 40, .75, 'punch', .5, 'whip_up'),
  (T, 0, 2.6, 'slowzoom', .5, 'glitch'), (Sc, 192, None, 'shake', .5, 'flash')],
 # 2 O'zbekistonda, IIV ogohlantirgan
 [(T, 0, 4.2, 'kb_right', .5, 'flash'), (E, 330, None, 'slowzoom', .5, 'whip_left')],
 # 3 soxta tanlov sahifasi
 [(Sc, 74, 3.4, 'slowzoom', .5, 'whip_left'), (A, 140, 3.4, 'slowzoom', .55, 'whip_left'), (Sc, 192, None, 'kb_left', .5, 'glitch')],
 # 4 kod -> akkaunt o'g'irlandi
 [(Sc, 122, 3.6, 'slowzoom', .5, 'glitch'), (Sc, 104, None, 'shake', .3, 'flash')],
 # 5 yaqinlaringizga pul so'raydi
 [(T, 0, 3.6, 'kb_left', .45, 'whip_up'), (E, 600, None, 'slowzoom', .5, 'glitch')],
 # 6 himoya
 [(E, 60, 3.6, 'slowzoom', .5, 'whip_up'), (A, 280, 3.4, 'kb_left', .5, 'whip_left'), (E, 1100, None, 'slowzoom', .5, 'dissolve')],
 # 7 yakun
 [(T, 0, 3.2, 'punch', .5, 'whip_left'), (E, 900, None, 'slowzoom', .5, 'cut')],
]
TD = 0.22
scene_len = [(starts[i + 1] if i < NS - 1 else TOTAL) - (starts[i] if i else 0) for i in range(NS)]
clips = []
for si, sc in enumerate(scenes):
    fixed = sum(c[2] for c in sc if c[2]); rest = scene_len[si] - fixed
    for c in sc:
        src, t0, ln, mv, fx, tr = c
        ln = ln or rest
        dur = ln + (TD if tr != 'cut' else 0)
        if src.endswith('.mp4'):
            seg = f'{SEG}{os.path.basename(src)[:-4]}_{t0}_{dur:.2f}.mp4'
            if not os.path.exists(seg):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-i', src, '-t', f'{dur + .3:.2f}', '-an',
                                '-vf', 'scale=-2:1080', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', seg], check=True)
            clips.append({'src': seg, 'in': 0, 'dur': round(dur, 3), 'move': mv, 'focus': [fx, .5], 'trans': tr, 'tdur': TD, 'sfx': 'none'})
        else:
            clips.append({'src': src, 'dur': round(dur, 3), 'move': mv, 'focus': [fx, .5], 'trans': tr, 'tdur': TD, 'sfx': 'none'})
json.dump({'fps': FPS, 'grade': 'cyber', 'clips': clips}, open(S + 'edl.json', 'w'), indent=1)
if not os.path.exists(S + 'base.mp4') or os.environ.get('REBASE'):
    subprocess.run(['python3', SK + 'edit.py', S + 'edl.json', S + 'base.mp4'], check=True)

marks, t = [], 0
for c in clips[:-1]:
    t += c['dur'] - (TD if c['trans'] != 'cut' else 0); marks.append((t, c['trans']))

# ---------- subtitr ----------
def chunks(si):
    out, cur = [], []
    for w in texts[si].split():
        cur.append(w)
        if len(' '.join(cur)) > 13 or w[-1] in '.?!,:': out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    tot = sum(len(c) + 3 for c in out); t = starts[si]; res = []
    for c in out:
        d = durs[si] * (len(c) + 3) / tot; res.append((t, t + d, c)); t += d
    return res
SUBS = [c for i in range(NS) for c in chunks(i)]

def txt(d, s, x, y, f, fill, anchor='mm', stroke=8, sc=(0, 0, 0)):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sc + ((fill[3],) if len(fill) == 4 else ()))
def box(d, xy, fill, r=26, outline=None, w=4): d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=w)
def al(c, k): return c + (int(255 * k),)

def chat(d, x, y, name, msg, k, link=None, ava=(230, 120, 70)):
    """Telegram uslubidagi xabar kartasi"""
    a = int(240 * k)
    box(d, [x, y, x + 820, y + (330 if link else 220)], DK + (a,), r=36)
    d.ellipse([x + 30, y + 30, x + 120, y + 120], fill=ava + (a,))
    txt(d, name[0], x + 75, y + 75, F(FB, 50), al(WH, k), stroke=0)
    txt(d, name, x + 145, y + 55, F(FB, 44), al(TG, k), anchor='lm', stroke=0)
    txt(d, msg, x + 145, y + 112, F(FBo, 40), al(WH, k), anchor='lm', stroke=0)
    if link:
        box(d, [x + 140, y + 160, x + 790, y + 300], (35, 52, 68, a), r=20)
        d.rectangle([x + 140, y + 160, x + 150, y + 300], fill=al(TG, k))
        txt(d, link[0], x + 175, y + 200, F(FB, 38), al(TG, k), anchor='lm', stroke=0)
        txt(d, link[1], x + 175, y + 255, F(FBo, 32), (170, 190, 210, a), anchor='lm', stroke=0)

def overlay(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # --- 1: ilmoq ---
    if t < starts[1]:
        j = 7 if int(t * 15) % 3 == 0 and t < 1.4 else 0
        s = 1 + 0.3 * math.exp(-t * 6)
        f = F(FB, 118 * s)
        if t < 2.9:
            txt(d, 'BU HAVOLANI', W / 2 - j, 330, f, RED + (170,), stroke=0); txt(d, 'BU HAVOLANI', W / 2 + j, 330, f, TG + (190,), stroke=0)
            txt(d, 'BU HAVOLANI', W / 2, 330, f, WH + (255,), stroke=10)
            txt(d, 'BOSMANG!', W / 2, 470, F(FB, 150 * s), RED + (255,), stroke=12)
            k = ease((t - .35) / .35)
            if k > 0:
                y = 610 + (1 - k) * 120
                chat(d, 130, y, 'Dilnoza', 'Buvimga ovoz bering, iltimos!', k, ('ENG YAXSHI BUVI - 2026', 'https://••••••••/ovoz'))
                if 1.6 < t < 2.6:   # barmoq bosishi
                    r = 40 + 60 * ((t - 1.6) / 1.0)
                    d.ellipse([560 - r, y + 230 - r, 560 + r, y + 230 + r], outline=(255, 255, 255, int(255 * (1 - (t - 1.6)))), width=8)
                    d.ellipse([535, y + 205, 585, y + 255], fill=(255, 255, 255, 200))
        else:
            k = ease((t - 2.9) / .25); sh = 10 * math.sin(t * 45) * math.exp(-(t - 2.9) * 3)
            box(d, [100 + sh, 520, 980 + sh, 800], RED + (int(230 * k),), r=34)
            txt(d, '1 BOSISH', W / 2 + sh, 600, F(FB, 120), al(WH, k), stroke=0)
            txt(d, '= AKKAUNT YO\'Q', W / 2 + sh, 725, F(FB, 80), al(WH, k), stroke=0)
    # --- 2: IIV ogohlantirishi ---
    if starts[1] - .1 < t < starts[2]:
        l = t - starts[1]; k = ease(l / .4)
        box(d, [160, 280, 920, 380], (0, 0, 0, int(180 * k)), r=40)
        txt(d, 'TOSHKENT · KOSMOSDAN', W / 2, 330, F(FB, 50), al(YE, k), stroke=0)
        if l > 2.6:
            kk = ease((l - 2.6) / .35); y = 470 + (1 - kk) * 80
            box(d, [90, y, 990, y + 300], (0, 0, 0, int(210 * kk)), r=30, outline=al(YE, kk), w=6)
            d.polygon([(190, y + 70), (250, y + 175), (130, y + 175)], fill=al(YE, kk))
            txt(d, '!', 190, y + 135, F(FB, 70), (0, 0, 0, int(255 * kk)), stroke=0)
            txt(d, 'OGOHLANTIRISH', 290, y + 95, F(FB, 72), al(YE, kk), anchor='lm', stroke=0)
            txt(d, 'IIV Kiberxavfsizlik markazi', 290, y + 175, F(FBo, 44), al(WH, kk), anchor='lm', stroke=0)
            txt(d, 'Telegram: soxta "ovoz berish"', 290, y + 235, F(FBo, 40), (200, 210, 220, int(255 * kk)), anchor='lm', stroke=0)
    # --- 3: soxta sahifa ---
    if starts[2] - .1 < t < starts[3]:
        l = t - starts[2]; k = ease(l / .4); x0, y0 = 150, 260 + (1 - k) * 150
        box(d, [x0, y0, x0 + 780, y0 + 880], (250, 250, 252, int(245 * k)), r=40)
        box(d, [x0, y0, x0 + 780, y0 + 120], al(TG, k), r=40); d.rectangle([x0, y0 + 80, x0 + 780, y0 + 120], fill=al(TG, k))
        txt(d, 'ENG YAXSHI BUVI', x0 + 390, y0 + 62, F(FB, 56), al(WH, k), stroke=0)
        txt(d, 'tanlovi · 2026', x0 + 390, y0 + 170, F(FBo, 40), (90, 100, 110, int(255 * k)), stroke=0)
        for i, (n, p) in enumerate([('1-ishtirokchi', .64), ('2-ishtirokchi', .21), ('3-ishtirokchi', .15)]):
            y = y0 + 240 + i * 120; kk = ease((l - .5 - i * .25) / .5)
            txt(d, n, x0 + 60, y, F(FBo, 38), (40, 50, 60, int(255 * k)), anchor='lm', stroke=0)
            box(d, [x0 + 60, y + 35, x0 + 720, y + 70], (225, 230, 235, int(255 * k)), r=17)
            box(d, [x0 + 60, y + 35, x0 + 60 + 660 * p * kk + 1, y + 70], al(TG, k), r=17)
        bk = 1 + .05 * math.sin(l * 8)
        box(d, [x0 + 60, y0 + 640, x0 + 720, y0 + 770], al(TG, k), r=60)
        txt(d, 'Telegram orqali ovoz berish', x0 + 390, y0 + 705, F(FB, 42 * bk), al(WH, k), stroke=0)
        if l > 5.0:
            kk = ease((l - 5.0) / .2); sc = 1 + .5 * (1 - kk)
            st = Image.new('RGBA', (900, 240), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([20, 20, 880, 220], radius=20, outline=al(RED, kk), width=14)
            txt(sd, 'SOXTA SAHIFA', 450, 120, F(FB, 110 * sc), al(RED, kk), stroke=0)
            st = st.rotate(-12, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(st, (int(W / 2 - st.width / 2), int(y0 + 330 - st.height / 2)))
    # --- 4: kod kiritish ---
    if starts[3] - .1 < t < starts[4]:
        l = t - starts[3]; k = ease(l / .4); x0, y0 = 150, 280
        box(d, [x0, y0, x0 + 780, y0 + 640], (250, 250, 252, int(245 * k)), r=40)
        txt(d, 'Telefon raqamingiz', x0 + 60, y0 + 80, F(FBo, 40), (90, 100, 110, int(255 * k)), anchor='lm', stroke=0)
        num = '+998 90 ••• •• ••'; n = int(min(len(num), max(0, (l - .3) * 12)))
        box(d, [x0 + 60, y0 + 120, x0 + 720, y0 + 220], (235, 238, 242, int(255 * k)), r=20)
        txt(d, num[:n], x0 + 90, y0 + 170, F(FB, 50), (30, 40, 50, int(255 * k)), anchor='lm', stroke=0)
        if l > 2.0:
            kk = ease((l - 2.0) / .3)
            txt(d, 'Telegram kodi', x0 + 60, y0 + 290, F(FBo, 40), (90, 100, 110, int(255 * kk)), anchor='lm', stroke=0)
            code = '52817'; m = int(min(5, max(0, (l - 3.6) * 3.5)))
            for i in range(5):
                bx = x0 + 60 + i * 135
                box(d, [bx, y0 + 330, bx + 115, y0 + 460], (235, 238, 242, int(255 * kk)), r=18, outline=al(TG if i == m else (200, 205, 210), kk), w=5)
                if i < m: txt(d, code[i], bx + 57, y0 + 395, F(FB, 70), (30, 40, 50, 255), stroke=0)
            if m >= 5:
                box(d, [x0 + 60, y0 + 500, x0 + 720, y0 + 600], al(TG, kk), r=50)
                txt(d, 'Tasdiqlash', x0 + 390, y0 + 550, F(FB, 46), al(WH, kk), stroke=0)
        if l > durs[3] * .78:
            kk = ease((l - durs[3] * .78) / .2); sh = 10 * math.sin(t * 50) * math.exp(-(l - durs[3] * .78) * 3)
            box(d, [70 + sh, 980, 1010 + sh, 1170], al(RED, kk), r=30)
            txt(d, 'AKKAUNT O\'G\'IRLANDI', W / 2 + sh, 1075, F(FB, 76), al(WH, kk), stroke=0)
    # --- 5: yaqinlarga xabar ---
    if starts[4] - .1 < t < starts[5]:
        l = t - starts[4]
        items = [('Onam', (200, 90, 160)), ('Akam', (90, 160, 220)), ('Do\'stim', (120, 190, 100))]
        for i, (nm, c) in enumerate(items):
            k = ease((l - 1.2 - i * .8) / .35)
            if k <= 0: continue
            chat(d, 130 + (1 - k) * 300, 260 + i * 250, nm, 'Tezda pul kerak, o\'tkazib tur!', k, ava=c)
        n = int(min(48, max(0, (l - 1.2) * 10)))
        if n:
            box(d, [250, 1040, 830, 1150], (0, 0, 0, 200), r=50, outline=RED + (255,))
            txt(d, f'{n} ta kontaktga', W / 2, 1095, F(FB, 56), RED + (255,), stroke=0)
    # --- 6: himoya ---
    if starts[5] < t < starts[6]:
        l = t - starts[5]; items = [('Kodni saytga kiritmang', 1.0), ('Ikki bosqichli tekshiruv', 3.4), ('Faol seanslarni tekshiring', 5.8)]
        k0 = ease(l / .4); txt(d, 'HIMOYA', W / 2, 300, F(FB, 100), al(GR, k0), stroke=8)
        for i, (s, tb) in enumerate(items):
            k = ease((l - tb) / .35)
            if k <= 0: continue
            y = 420 + i * 150; x = 100 + (1 - k) * -200
            box(d, [x, y, x + 880, y + 120], (0, 0, 0, int(200 * k)), r=28, outline=al(GR, k))
            txt(d, '✓', x + 65, y + 60, F(MONO, 70), al(GR, k), stroke=0)
            txt(d, s, x + 130, y + 60, F(FB, 48), al(WH, k), anchor='lm', stroke=0)
    # --- 7: yakun ---
    if starts[6] < t:
        l = t - starts[6]
        if l < durs[6] * .45:
            k = ease(l / .35)
            box(d, [120, 420, 960, 620], (0, 0, 0, int(200 * k)), r=34, outline=al(YE, k), w=6)
            txt(d, 'AVVAL', W / 2, 480, F(FB, 60), al(YE, k), stroke=0)
            txt(d, 'QO\'NG\'IROQ QILING', W / 2, 560, F(FB, 72), al(WH, k), stroke=0)
        else:
            ll = l - durs[6] * .45; k = ease(ll / .4); s = 1 + .06 * math.sin(ll * 6)
            box(d, [190, 440, 890, 600], al(RED, k * .92), r=40)
            txt(d, 'OBUNA BO\'LING', W / 2, 520, F(FB, 80 * s), al(WH, k), stroke=0)
            txt(d, 'Buvingizga ham yuboring', W / 2, 660, F(FB, 58), al(WH, k), stroke=8)
            txt(d, 'Bepul ovoz sinovi: @okauka_ai_bot', W / 2, 1480, F(FBo, 40), al(YE, k), stroke=6)
    # --- subtitr ---
    for a, b, s in SUBS:
        if a <= t < b:
            k = ease((t - a) / .12); sc = 1 + .12 * (1 - k)
            txt(d, s, W / 2, 1330, F(FB, 68 * sc), WH + (255,), stroke=9)
            break
    d.text((W / 2, 1585), 'Kadrlar: NASA (public domain) · Sahifalar namuna, haqiqiy emas', font=F(FBo, 26), fill=(255, 255, 255, 150), anchor='mm')
    return im

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        base = S + 'base.mp4'; os.makedirs(S + 'stills', exist_ok=True)
        for tt in [float(x) for x in sys.argv[2].split(',')]:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(tt), '-i', base, '-frames:v', '1', S + 'stills/b.png'])
            bg = Image.open(S + 'stills/b.png').convert('RGBA'); bg.alpha_composite(overlay(tt))
            bg.convert('RGB').resize((360, 640)).save(f'{S}stills/s{tt:05.1f}.jpg')
        sys.exit()
    N = int(TOTAL * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', S + 'base.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]', '-map', '[v]',
                          '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', S + 'video_noaudio.mp4'], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(overlay(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    sr = 48000; vo = np.zeros(int((TOTAL + 1) * sr))
    for i in range(NS):
        x, r = sf.read(f'{D}/vo/s{i + 1}.wav')
        if x.ndim > 1: x = x.mean(1)
        if r != sr: x = np.interp(np.arange(int(len(x) * sr / r)) * r / sr, np.arange(len(x)), x)
        a = int(starts[i] * sr); vo[a:a + len(x)] += x
    sf.write(S + 'vo_full.wav', vo, sr)
    if not os.path.exists(S + 'mus.wav'):
        subprocess.run(['python3', '/home/user/okaukaai/tools/music_doc.py', S + 'mus.wav', str(int(TOTAL) + 2), '96', '11', 'short'], check=True)
    if not os.path.exists(S + 'sfx/whoosh.wav'):
        subprocess.run(['python3', SK + 'sfx.py', 'all', S + 'sfx'], check=True)
    MAP = {'glitch': 'glitch', 'flash': 'impact', 'whip_left': 'whoosh', 'whip_right': 'whoosh', 'whip_up': 'whoosh', 'zoom_in': 'swoosh_rev'}
    ins, fc = ['-i', S + 'video_noaudio.mp4', '-i', S + 'vo_full.wav', '-i', S + 'mus.wav'], []
    fc.append('[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5,asplit[va][vk]')
    fc.append(f'[2:a]aresample=48000,volume=0.42,afade=t=out:st={TOTAL - 1.8:.2f}:d=1.8[m0]')
    fc.append('[m0][vk]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=400[ma]')
    mix = ['[va]', '[ma]']; k = 3
    sfx_list = [(0.0, 'impact'), (0.02, 'riser'), (2.9, 'impact')] + [(m - (0.12 if MAP.get(tr) == 'whoosh' else 0), MAP[tr]) for m, tr in marks if tr in MAP]
    for tt, s in sfx_list:
        ins += ['-i', S + f'sfx/{s}.wav']; ms = max(0, int(tt * 1000))
        fc.append(f'[{k}:a]aresample=48000,volume={-11 if s != "impact" else -8}dB,adelay={ms}|{ms}[s{k}]'); mix.append(f'[s{k}]'); k += 1
    fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0,atrim=0:{TOTAL:.2f},afade=t=out:st={TOTAL - 1.2:.2f}:d=1.2,alimiter=limit=0.95[a]')
    out = '/home/user/okaukaai/videos/12-ovoz-berish-short.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                    '-vf', f'fade=t=out:st={TOTAL - 1.0:.2f}:d=1.0',
                    '-c:v', 'libx264', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print('OK', out, TOTAL)
