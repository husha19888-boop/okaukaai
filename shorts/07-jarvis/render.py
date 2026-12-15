# Short: "Jarvis haqiqatda bor — firibgarlar ham uni ishlatmoqda". Jonli kadrlar: NASA (public domain).
# 1) segmentlar -> 2) edit.py (jonli kadrlar, o'tishlar, grade) -> 3) PIL ustki qatlam (matn, subtitr, HUD) -> 4) ovoz+musiqa+sfx
import subprocess, math, os, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/s/206373103397/scratchpad/jarvis/'; SRC = S + 'src/'; SEG = S + 'seg/'; os.makedirs(SEG, exist_ok=True)
SK = '/root/.claude/skills/shorts-edit/scripts/'
if not os.path.exists(SK): SK = '/home/user/okaukaai/tools/skills/shorts-edit/scripts/'
W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; FBo = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
F = lambda p, s: ImageFont.truetype(p, max(1, int(s)))
CY = (90, 225, 255); RED = (255, 55, 55); WH = (255, 255, 255); YE = (255, 210, 60); GR = (110, 255, 150)
ease = lambda k: 1 - (1 - max(0., min(1., k))) ** 3

# ---------- ovoz vaqtlari ----------
GAP = 0.3; LEAD = 0.25
durs = [sf.info(f'{D}/vo/s{i}.wav').duration for i in range(1, 9)]
starts = [LEAD]
for d in durs[:-1]: starts.append(starts[-1] + d + GAP)
TOTAL = starts[-1] + durs[-1] + 1.2
texts = [open(f'{D}/t{i}.txt').read().strip() for i in range(1, 9)]
SUBFIX = {'Jarvisi': "JARVIS'i", 'Jarvis': 'JARVIS', 'Saymon': 'CIMON', 'Starkni': 'Starkni'}

# ---------- kadrlar (manba, boshlanish, uzunlik, harakat, fokus x, o'tish) ----------
A, Sc, E = SRC + 'A.mp4', SRC + 'S.mp4', SRC + 'earth.mp4'
CI1, CI2, HK = SRC + 'cimon1.jpg', SRC + 'cimon2.jpg', SRC + 'hk2.jpg'
scenes = [
 # 1 ILMOQ: tez kesishlar
 [(A,150,.75,'punch',.5,'glitch'),(CI1,0,.75,'punch',.52,'flash'),(Sc,82,.75,'punch',.5,'glitch'),(A,128,.75,'punch',.62,'whip_up'),
  (E,40,2.5,'slowzoom',.5,'glitch'),(Sc,112,None,'shake',.5,'flash')],
 # 2 qanday ishlaydi
 [(A,140,3.0,'slowzoom',.55,'whip_left'),(Sc,74,3.0,'kb_left',.5,'whip_left'),(Sc,192,3.0,'zoomout',.5,'zoom_in'),
  (A,122,3.0,'slowzoom',.4,'whip_right'),(A,158,None,'punch',.5,'flash')],
 # 3 kosmosda: CIMON
 [(A,206,3.0,'slowzoom',.5,'zoom_in'),(CI1,0,3.4,'kb_right',.5,'whip_left'),(CI2,0,3.2,'slowzoom',.5,'whip_left'),(A,218,None,'kb_left',.5,'glitch')],
 # 4 qo'rqinchli tomoni (odamlarsiz)
 [(Sc,122,3.2,'slowzoom',.5,'glitch'),(A,186,3.3,'zoomout',.3,'glitch'),(Sc,192,None,'shake',.5,'flash')],
 # 5 Gonkong 25 mln
 [(HK,0,4.2,'kb_right',.5,'flash'),(Sc,104,2.8,'punch',.25,'glitch'),(E,330,2.9,'slowzoom',.5,'zoom_in'),(HK,0,None,'punch',.45,'glitch')],
 # 6 yaqiningiz ovozida qo'ng'iroq
 [(Sc,112,3.0,'shake',.5,'glitch'),(CI1,0,None,'punch',.52,'flash')],
 # 7 himoya
 [(E,60,3.4,'slowzoom',.5,'whip_up'),(A,280,3.3,'kb_left',.5,'whip_left'),(A,292,None,'slowzoom',.5,'dissolve')],
 # 8 yakun
 [(A,262,3.0,'punch',.5,'whip_left'),(CI1,0,3.0,'slowzoom',.52,'dip_black'),(E,600,None,'slowzoom',.5,'cut')],
]
TD = 0.22
scene_len = [(starts[i + 1] if i < 7 else TOTAL) - (starts[i] if i else 0) for i in range(8)]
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

# o'tish vaqtlari (sfx uchun)
marks, t = [], 0
for c in clips[:-1]:
    t += c['dur'] - (TD if c['trans'] != 'cut' else 0); marks.append((t, c['trans']))

# ---------- subtitr bo'laklari ----------
def chunks(si):
    words = [SUBFIX.get(w.strip('.,?!:'), None) and w.replace(w.strip('.,?!:'), SUBFIX[w.strip('.,?!:')]) or w for w in texts[si].split()]
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(' '.join(cur)) > 13 or w[-1] in '.?!,:': out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    tot = sum(len(c) + 3 for c in out); t = starts[si]; res = []
    for c in out:
        d = durs[si] * (len(c) + 3) / tot; res.append((t, t + d, c)); t += d
    return res
SUBS = [c for i in range(8) for c in chunks(i)]

def txt(d, s, x, y, f, fill, anchor='mm', stroke=8, sc=(0, 0, 0)):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sc + ((fill[3],) if len(fill) == 4 else ()))
def box(d, xy, fill, r=26, outline=None, w=4): d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=w)

def overlay(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # pastki va yuqori xira gradient (matn o'qilishi uchun)
    # --- 1-sahna ilmoq ---
    l = t - starts[0]
    if t < starts[1]:
        if t < 3.2:
            j = 6 if int(t * 15) % 3 == 0 else 0
            s = 1 + 0.25 * math.exp(-t * 6)
            f = F(FB, 230 * s)
            txt(d, 'JARVIS', W / 2 - j, 620, f, RED + (170,), stroke=0); txt(d, 'JARVIS', W / 2 + j, 620, f, CY + (200,), stroke=0)
            txt(d, 'JARVIS', W / 2, 620, f, WH + (255,), stroke=10)
            if t > 0.9:
                k = ease((t - .9) / .35); txt(d, 'HAQIQATDA BOR', W / 2, 800, F(FB, 96), YE + (int(255 * k),), stroke=8)
            if t > 1.6:
                k = ease((t - 1.6) / .3); box(d, [250, 900, 830, 990], (0, 0, 0, int(180 * k)), r=45)
                txt(d, 'KINO EMAS', W / 2, 945, F(FBo, 56), WH + (int(255 * k),), stroke=0)
        elif t > 5.2:
            k = ease((t - 5.2) / .3); sh = 8 * math.sin(t * 40) * math.exp(-(t - 5.2) * 3)
            box(d, [110 + sh, 560, 970 + sh, 760], RED + (int(225 * k),), r=30)
            txt(d, 'FIRIBGARLAR', W / 2 + sh, 625, F(FB, 104), WH + (int(255 * k),), stroke=0)
            txt(d, 'QO\'LIDA', W / 2 + sh, 712, F(FB, 70), WH + (int(255 * k),), stroke=0)
    # --- 2-sahna: qanday ishlaydi (4 bosqich) ---
    if starts[1] - .1 < t < starts[2]:
        l = t - starts[1]; st = [('OVOZ', 'mikrofon'), ('MATN', 'nutq → matn'), ('AI MIYA', 'til modeli'), ('JAVOB', 'sun\'iy ovoz')]
        tb = [1.6, 4.0, 6.4, 10.0]
        for i, (a, b) in enumerate(st):
            k = ease((l - tb[i]) / .35)
            if k <= 0: continue
            y = 330 + i * 170; x0 = 190 + (1 - k) * 300
            act = i == max(j for j in range(4) if l >= tb[j])
            box(d, [x0, y, x0 + 700, y + 130], (8, 20, 34, int(215 * k)), outline=(CY if act else (90, 110, 130)) + (int(255 * k),), w=5)
            txt(d, f'{i + 1}', x0 + 65, y + 65, F(FB, 70), (CY if act else WH) + (int(255 * k),), stroke=0)
            txt(d, a, x0 + 140, y + 48, F(FB, 58), WH + (int(255 * k),), anchor='lm', stroke=0)
            txt(d, b, x0 + 140, y + 98, F(FBo, 36), (170, 200, 220, int(255 * k)), anchor='lm', stroke=0)
            if i < 3 and l > tb[i + 1] - .2: d.line([(x0 + 350, y + 132), (x0 + 350, y + 168)], fill=CY + (220,), width=6)
    # --- 3-sahna: CIMON yorlig'i ---
    if starts[2] + 3.0 < t < starts[3]:
        k = ease((t - starts[2] - 3.0) / .4)
        box(d, [140, 300, 940, 470], (0, 0, 0, int(190 * k)), r=30, outline=CY + (int(255 * k),))
        txt(d, 'CIMON', W / 2, 360, F(FB, 86), CY + (int(255 * k),), stroke=0)
        txt(d, 'AI yordamchi · Kosmik stansiya · 2018', W / 2, 430, F(FBo, 36), WH + (int(255 * k),), stroke=0)
    # --- 4-sahna: ovoz nusxalash ---
    if starts[3] < t < starts[4]:
        l = t - starts[3]; k = ease(l / .4)
        box(d, [90, 300, 990, 760], (0, 0, 0, int(200 * k)), r=30, outline=RED + (int(255 * k),))
        txt(d, 'OVOZ NUSXALANMOQDA', W / 2, 365, F(FB, 56), RED + (int(255 * k),), stroke=0)
        for b in range(36):
            h = 25 + 120 * abs(math.sin(b * .7 + l * 9)) * (0.4 + 0.6 * abs(math.sin(b * .23)))
            x = 150 + b * 22; c = RED if b / 36 < min(1, l / 6) else (120, 120, 130)
            d.rectangle([x, 545 - h / 2, x + 12, 545 + h / 2], fill=c + (int(255 * k),))
        p = min(100, int(l / 6 * 100))
        txt(d, f'{p}%', W / 2, 700, F(FB, 64), WH + (int(255 * k),), stroke=0)
    # --- 5-sahna: Gonkong 25 mln $ ---
    if starts[4] < t < starts[5]:
        l = t - starts[4]; k = ease(l / .4)
        box(d, [170, 300, 910, 400], (0, 0, 0, int(190 * k)), r=40)
        txt(d, 'GONKONG · 2024', W / 2, 350, F(FB, 56), YE + (int(255 * k),), stroke=0)
        if l > 4.0:
            txt(d, 'SOXTA VIDEOQO\'NG\'IROQ', W / 2, 470, F(FB, 58), WH + (255,), stroke=8)
        if l > 7.5:
            v = int(25_000_000 * ease((l - 7.5) / 2.2)); s = f'${v:,}'.replace(',', ' ')
            kk = 1 + .15 * math.exp(-(l - 9.7) * 6) if l > 9.7 else 1
            txt(d, s, W / 2, 640, F(FB, 118 * kk), RED + (255,), stroke=10)
    # --- 6-sahna: soxta qo'ng'iroq ---
    if starts[5] - .1 < t < starts[6]:
        l = t - starts[5]; k = ease(l / .35); y0 = 260 + (1 - k) * -200
        box(d, [140, y0, 940, y0 + 520], (18, 22, 30, int(235 * k)), r=50)
        txt(d, 'Kiruvchi qo\'ng\'iroq', W / 2, y0 + 70, F(FBo, 40), (180, 190, 200, int(255 * k)), stroke=0)
        r = 85 + 8 * math.sin(l * 10); d.ellipse([W / 2 - r, y0 + 120, W / 2 + r, y0 + 120 + 2 * r], fill=(60, 140, 90, int(255 * k)))
        txt(d, 'U', W / 2, y0 + 120 + r, F(FB, 90), WH + (int(255 * k),), stroke=0)
        txt(d, 'Ukam', W / 2, y0 + 345, F(FB, 70), WH + (int(255 * k),), stroke=0)
        d.ellipse([260, y0 + 400, 360, y0 + 500], fill=(220, 50, 50, int(255 * k))); d.ellipse([720, y0 + 400, 820, y0 + 500], fill=(50, 190, 90, int(255 * k)))
        if l > 3.0:
            kk = ease((l - 3.0) / .25); sc = 1 + .4 * (1 - kk)
            box(d, [180, 820, 900, 960], RED + (int(235 * kk),), r=20)
            txt(d, 'SOXTA OVOZ!', W / 2, 890, F(FB, 92 * sc), WH + (int(255 * kk),), stroke=0)
    # --- 7-sahna: himoya ro'yxati ---
    if starts[6] < t < starts[7]:
        l = t - starts[6]; items = [('Maxfiy so\'z', 1.2), ('O\'zingiz qayta qo\'ng\'iroq', 3.6), ('Kodni hech kimga aytmang', 6.8)]
        k0 = ease(l / .4); txt(d, 'HIMOYA', W / 2, 300, F(FB, 100), GR + (int(255 * k0),), stroke=8)
        for i, (s, tb) in enumerate(items):
            k = ease((l - tb) / .35)
            if k <= 0: continue
            y = 420 + i * 150; x = 120 + (1 - k) * -200
            box(d, [x, y, x + 840, y + 120], (0, 0, 0, int(200 * k)), r=28, outline=GR + (int(255 * k),))
            txt(d, '✓', x + 65, y + 60, F(MONO, 70), GR + (int(255 * k),), stroke=0)
            txt(d, s, x + 130, y + 60, F(FB, 50), WH + (int(255 * k),), anchor='lm', stroke=0)
    # --- 8-sahna: yakun ---
    if t > starts[7] + durs[7] * .55:
        l = t - starts[7] - durs[7] * .55; k = ease(l / .4); s = 1 + .06 * math.sin(l * 6)
        box(d, [190, 520, 890, 680], RED + (int(235 * k),), r=40)
        txt(d, 'OBUNA BO\'LING', W / 2, 600, F(FB, 80 * s), WH + (int(255 * k),), stroke=0)
        txt(d, 'Yaqinlaringizga yuboring', W / 2, 740, F(FB, 56), WH + (int(255 * k),), stroke=8)
    # --- subtitr ---
    for a, b, s in SUBS:
        if a <= t < b:
            k = ease((t - a) / .12); sc = 1 + .12 * (1 - k)
            txt(d, s, W / 2, 1330, F(FB, 68 * sc), WH + (255,), stroke=9)
            break
    # manba (doimiy, kichik)
    d.text((W / 2, 1585), 'Kadrlar: NASA (public domain)', font=F(FBo, 28), fill=(255, 255, 255, 150), anchor='mm')
    return im

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        base = S + 'base.mp4'; os.makedirs(S + 'stills', exist_ok=True)
        for tt in [float(x) for x in sys.argv[2].split(',')]:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(tt), '-i', base, '-frames:v', '1', S + 'stills/b.png'])
            bg = Image.open(S + 'stills/b.png').convert('RGBA'); bg.alpha_composite(overlay(tt))
            bg.convert('RGB').resize((540, 960)).save(f'{S}stills/s{tt:05.1f}.jpg')
        sys.exit()
    # ustki qatlam -> rawvideo
    N = int(TOTAL * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', S + 'base.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]', '-map', '[v]',
                          '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', S + 'video_noaudio.mp4'], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(overlay(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    # ovoz: sahnalarni vaqtiga joylash
    sr = 48000; vo = np.zeros(int((TOTAL + 1) * sr))
    for i in range(8):
        x, r = sf.read(f'{D}/vo/s{i + 1}.wav')
        if x.ndim > 1: x = x.mean(1)
        if r != sr: x = np.interp(np.arange(int(len(x) * sr / r)) * r / sr, np.arange(len(x)), x)
        a = int(starts[i] * sr); vo[a:a + len(x)] += x
    sf.write(S + 'vo_full.wav', vo, sr)
    if not os.path.exists(S + 'mus.wav'):
        subprocess.run(['python3', '/home/user/okaukaai/tools/music_doc.py', S + 'mus.wav', str(int(TOTAL) + 2), '96', '7', 'short'], check=True)
    if not os.path.exists(S + 'sfx/whoosh.wav'):
        subprocess.run(['python3', SK + 'sfx.py', 'all', S + 'sfx'], check=True)
    MAP = {'glitch': 'glitch', 'flash': 'impact', 'whip_left': 'whoosh', 'whip_right': 'whoosh', 'whip_up': 'whoosh', 'zoom_in': 'swoosh_rev'}
    ins, fc, mix = ['-i', S + 'video_noaudio.mp4', '-i', S + 'vo_full.wav', '-i', S + 'mus.wav'], [], []
    fc.append('[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5,asplit[va][vk]')
    fc.append(f'[2:a]aresample=48000,volume=0.42,afade=t=out:st={TOTAL - 1.5:.2f}:d=1.5[m0]')
    fc.append('[m0][vk]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=400[ma]')
    mix = ['[va]', '[ma]']; k = 3
    sfx_list = [(0.0, 'impact'), (0.02, 'riser')] + [(m - (0.12 if MAP.get(tr) == 'whoosh' else 0), MAP[tr]) for m, tr in marks if tr in MAP]
    for tt, s in sfx_list:
        ins += ['-i', S + f'sfx/{s}.wav']; ms = max(0, int(tt * 1000))
        fc.append(f'[{k}:a]aresample=48000,volume={-11 if s != "impact" else -8}dB,adelay={ms}|{ms}[s{k}]'); mix.append(f'[s{k}]'); k += 1
    fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[a]')
    out = '/home/user/okaukaai/videos/07-jarvis-short.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print('OK', out, TOTAL)
