# Short: Ronin / Axie Infinity (2022) — 1 ish taklifi = 620 mln $. Jonli kadrlar: NASA (public domain).
# 1) segmentlar -> 2) edit.py (o'tishlar, grade) -> 3) PIL ustki qatlam (telefon kartalari, subtitr) -> 4) ovoz+musiqa+sfx
import subprocess, math, os, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/s/206373103397/scratchpad/ronin/'; SRC = S + 'src/'; SEG = S + 'seg/'; os.makedirs(SEG, exist_ok=True)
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
NS = 8

# ---------- ovoz vaqtlari ----------
GAP = 0.3; LEAD = 0.25
durs = [sf.info(f'{D}/vo/s{i}.wav').duration for i in range(1, NS + 1)]
starts = [LEAD]
for d in durs[:-1]: starts.append(starts[-1] + d + GAP)
TOTAL = starts[-1] + durs[-1] + 1.6
texts = [open(f'{D}/t{i}.txt').read().strip() for i in range(1, NS + 1)]
SUBFIX = {'Aksi': 'Axie', 'Infinitining': "Infinity'ning", 'Efir': 'Ethereum', 'Ef-bi-ay': 'FBI'}

# ---------- kadrlar ----------
A, Sc, E = JS + 'A.mp4', JS + 'S.mp4', JS + 'earth.mp4'
scenes = [
 [(Sc, 122, .75, 'punch', .5, 'glitch'), (E, 900, .75, 'punch', .5, 'flash'), (Sc, 104, .75, 'punch', .5, 'glitch'), (A, 140, .75, 'punch', .5, 'whip_up'),
  (E, 1200, None, 'slowzoom', .5, 'flash')],
 [(E, 600, None, 'slowzoom', .5, 'glitch')],
 [(E, 1350, 3.8, 'kb_right', .5, 'whip_left'), (Sc, 82, None, 'slowzoom', .5, 'glitch')],
 [(Sc, 74, None, 'slowzoom', .5, 'glitch')],
 [(A, 206, 4.2, 'slowzoom', .5, 'whip_left'), (E, 1050, None, 'kb_left', .5, 'flash')],
 [(Sc, 192, 3.8, 'shake', .4, 'glitch'), (E, 2500, None, 'slowzoom', .5, 'whip_up')],
 [(E, 2000, 4.6, 'slowzoom', .5, 'glitch'), (E, 750, 4.6, 'kb_right', .5, 'whip_left'), (Sc, 112, None, 'kb_left', .5, 'flash')],
 [(E, 3000, 3.6, 'punch', .5, 'whip_left'), (E, 1500, None, 'slowzoom', .5, 'cut')],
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
        core = w.strip('.,?!:'); w = w.replace(core, SUBFIX[core]) if core in SUBFIX else w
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


def money(n): return '$' + f'{int(n):,}'.replace(',', ' ')

def key(d, x, y, col, k, r=34):
    d.ellipse([x - r, y - r, x + r, y + r], outline=al(col, k), width=9)
    d.rectangle([x + r - 4, y - 7, x + r + 60, y + 7], fill=al(col, k))
    d.rectangle([x + r + 34, y, x + r + 46, y + 24], fill=al(col, k)); d.rectangle([x + r + 50, y, x + r + 60, y + 18], fill=al(col, k))

def keygrid(d, l, k, nred, label=None):
    for i in range(9):
        x = 230 + (i % 3) * 270; y = 520 + (i // 3) * 170
        col = RED if i < nred else ((90, 220, 140) if i < 5 else (150, 160, 175))
        key(d, x, y, col, k)
    if label: txt(d, label, W / 2, 1040, F(FB, 70), al(YE, k), stroke=8)

def overlay(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # --- 1: ilmoq ---
    if t < starts[1]:
        j = 7 if int(t * 15) % 3 == 0 and t < 1.5 else 0
        s = 1 + 0.3 * math.exp(-t * 6)
        for line, y, fs in (('1 ISH', 330, 250), ('TAKLIFI', 540, 200)):
            f = F(FB, fs * s)
            for dx, c in ((-j, RED + (170,)), (j, TG + (190,))): txt(d, line, W / 2 + dx, y, f, c, stroke=0)
            txt(d, line, W / 2, y, f, WH + (255,), stroke=12)
        if t > 1.5:
            k = ease((t - 1.5) / .3); kk = 1 + .25 * (1 - k)
            box(d, [130, 700, 950, 860], al(RED, k * .92), r=30)
            txt(d, '= 620 MLN $', W / 2, 780, F(FB, 110 * kk), al(WH, k), stroke=0)
        if t > durs[0] * .62:
            k = ease((t - durs[0] * .62) / .3)
            txt(d, '6 KUN HECH KIM', W / 2, 960, F(FB, 70), al(YE, k), stroke=8)
            txt(d, 'SEZMADI', W / 2, 1045, F(FB, 70), al(YE, k), stroke=8)
    # --- 2: obuna eslatmasi (ilmoqdan keyin) ---
    if starts[1] - .1 < t < starts[2]:
        l = t - starts[1]; k = ease(l / .3)
        press = 1 - .08 * math.exp(-((l - 1.8) / .08) ** 2)
        done = l > 1.8
        bw, bh = 820 * press, 170 * press
        box(d, [W / 2 - bw / 2, 600 - bh / 2, W / 2 + bw / 2, 600 + bh / 2], al((120, 120, 120) if done else RED, k), r=40)
        txt(d, "OBUNA BO'LDINGIZ" if done else "OBUNA BO'LING", W / 2 + 45, 600, F(FB, 60 * press), al(WH, k), stroke=0)
        bx, by = W / 2 - bw / 2 + 70, 600; sw = 12 * math.sin(l * 25) * math.exp(-(l - 1.8) * 3) if done else 0
        d.pieslice([bx - 34 + sw, by - 40, bx + 34 + sw, by + 30], 180, 360, fill=al(WH, k))
        d.rectangle([bx - 34 + sw, by - 6, bx + 34 + sw, by + 22], fill=al(WH, k))
        d.ellipse([bx - 9 + sw, by + 22, bx + 9 + sw, by + 40], fill=al(WH, k))
        cx = W / 2 + 200 + 200 * (1 - ease(l / 1.6)); cy = 640 + 260 * (1 - ease(l / 1.6))
        d.polygon([(cx, cy), (cx, cy + 90), (cx + 24, cy + 68), (cx + 44, cy + 110), (cx + 60, cy + 102), (cx + 40, cy + 62), (cx + 72, cy + 60)],
                  fill=al(WH, k), outline=(0, 0, 0, int(255 * k)))
        if done and l < 2.3:
            rr = 40 + 300 * (l - 1.8); d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 255, int(200 * (1 - (l - 1.8) / .5))), width=6)
    # --- 3: 2022, o'yin -> ko'prik ---
    if starts[2] - .1 < t < starts[3]:
        l = t - starts[2]; k = ease(l / .4)
        box(d, [340, 280, 740, 390], (0, 0, 0, int(200 * k)), r=40)
        txt(d, '2022', W / 2, 335, F(FB, 80), al(YE, k), stroke=0)
        nodes = [('AXIE INFINITY', 'kripto o\'yin', durs[2] * .35), ("RONIN KO'PRIGI", 'pul shu yerdan o\'tadi', durs[2] * .65)]
        for i, (a_, b_, tb) in enumerate(nodes):
            kk = ease((l - tb) / .35)
            if kk <= 0: continue
            y = 480 + i * 260
            box(d, [170, y, 910, y + 160], (8, 20, 34, int(220 * kk)), r=26, outline=al(TG, kk), w=5)
            txt(d, a_, W / 2, y + 60, F(FB, 64), al(WH, kk), stroke=0)
            txt(d, b_, W / 2, y + 120, F(FBo, 38), (170, 200, 220, int(255 * kk)), stroke=0)
            if i == 1: d.line([(W / 2, y - 100), (W / 2, y - 4)], fill=TG + (230,), width=8)
    # --- 4: 9 kalit, 5 tasi kerak ---
    if starts[3] - .1 < t < starts[4]:
        l = t - starts[3]; k = ease(l / .4)
        box(d, [190, 300, 890, 410], (0, 0, 0, int(200 * k)), r=36)
        txt(d, '9 KALITDAN 5 TASI', W / 2, 355, F(FB, 62), al(WH, k), stroke=0)
        keygrid(d, l, k, 0, "5 IMZO = PUL CHIQADI" if l > durs[3] * .5 else None)
    # --- 5: ish taklifi xati ---
    if starts[4] - .1 < t < starts[5]:
        l = t - starts[4]; k = ease(l / .4)
        box(d, [140, 300, 940, 900], (245, 247, 250, int(245 * k)), r=30)
        txt(d, 'YANGI XAT', 230, 370, F(FB, 44), (120, 130, 150, int(255 * k)), anchor='lm', stroke=0)
        txt(d, 'Sizga ish taklifi!', 230, 450, F(FB, 64), (25, 35, 55, int(255 * k)), anchor='lm', stroke=0)
        txt(d, 'Maosh: juda yuqori', 230, 530, F(FBo, 44), (40, 150, 80, int(255 * k)), anchor='lm', stroke=0)
        for i_ in range(2): d.rounded_rectangle([230, 590 + i_ * 50, 850 - i_ * 160, 615 + i_ * 50], radius=8, fill=(200, 205, 215, int(255 * k)))
        if l > durs[4] * .45:
            kk = ease((l - durs[4] * .45) / .3)
            box(d, [230, 730, 850, 850], (255, 235, 235, int(255 * kk)), r=20, outline=al(RED, kk), w=4)
            d.rectangle([260, 750, 330, 830], fill=al(RED, kk)); txt(d, 'PDF', 295, 790, F(FB, 26), al(WH, kk), stroke=0)
            txt(d, 'taklifnoma.pdf', 360, 790, F(FB, 48), (40, 40, 60, int(255 * kk)), anchor='lm', stroke=0)
        if l > durs[4] * .75:
            ll = l - durs[4] * .75; kk = ease(ll / .3)
            cx = 700 + 150 * (1 - ease(ll / .5)); cy = 790 + 160 * (1 - ease(ll / .5))
            d.polygon([(cx, cy), (cx, cy + 90), (cx + 24, cy + 68), (cx + 44, cy + 110), (cx + 60, cy + 102), (cx + 40, cy + 62), (cx + 72, cy + 60)], fill=al(WH, kk), outline=(0, 0, 0, int(255 * kk)))
            if ll > .5: txt(d, 'OCHILDI', W / 2, 1010, F(FB, 80), al(RED, ease((ll - .5) / .2)), stroke=8)
    # --- 6: josus dastur, kalitlar qizaradi ---
    if starts[5] - .1 < t < starts[6]:
        l = t - starts[5]; k = ease(l / .4)
        j = 6 if int(t * 20) % 2 else -6
        box(d, [170 + j, 300, 910 + j, 410], al(RED, k * .92), r=30)
        txt(d, 'JOSUS DASTUR', W / 2 + j, 355, F(FB, 72), al(WH, k), stroke=0)
        nred = min(4, int(max(0, l - .8) / .45)) + (1 if l > durs[5] * .62 else 0)
        keygrid(d, l, k, nred, 'ESKI RUXSAT = 5-KALIT' if l > durs[5] * .62 else None)
    # --- 7: summa, 6 kun, FBI ---
    if starts[6] - .1 < t < starts[7]:
        l = t - starts[6]; k = ease(l / .4); dd = durs[6]
        if l < dd * .42:
            box(d, [240, 270, 840, 370], (0, 0, 0, int(200 * k)), r=36)
            txt(d, '23.03.2022', W / 2, 320, F(FB, 66), al(YE, k), stroke=0)
            n = 173_600 * ease((l - .3) / max(1, dd * .2))
            txt(d, f'{int(n):,}'.replace(',', ' '), W / 2, 500, F(FB, 170), al(WH, k), stroke=10)
            txt(d, 'ETH  +  25 MLN USDC', W / 2, 640, F(FB, 64), al(TG, k), stroke=8)
            if l > dd * .22:
                kk = ease((l - dd * .22) / .3)
                box(d, [170, 740, 910, 890], al(RED, kk * .92), r=30)
                txt(d, '≈ 620 MLN $', W / 2, 815, F(FB, 100), al(WH, kk), stroke=0)
        elif l < dd * .7:
            kk = ease((l - dd * .42) / .3)
            txt(d, '6 KUN', W / 2, 450, F(FB, 230), al(YE, kk), stroke=12)
            box(d, [130, 620, 950, 760], (0, 0, 0, int(210 * kk)), r=30, outline=al(YE, kk), w=5)
            txt(d, "HECH KIM SEZMADI", W / 2, 690, F(FB, 70), al(WH, kk), stroke=0)
        else:
            kk = ease((l - dd * .7) / .3)
            box(d, [140, 300, 940, 560], (0, 0, 0, int(210 * kk)), r=30, outline=al(RED, kk), w=6)
            txt(d, 'FBI · 14.04.2022', W / 2, 380, F(FB, 64), al(WH, kk), stroke=0)
            txt(d, 'SHIMOLIY KOREYA', W / 2, 460, F(FB, 64), al(RED, kk), stroke=0)
            txt(d, 'Lazarus guruhi', W / 2, 520, F(FBo, 40), al(YE, kk), stroke=0)
    # --- 8: yakun ---
    if starts[7] < t:
        l = t - starts[7]
        if l < durs[7] * .6:
            k = ease(l / .35)
            box(d, [90, 400, 990, 660], (0, 0, 0, int(200 * k)), r=34, outline=al(YE, k), w=6)
            txt(d, 'SABOQ', W / 2, 460, F(FB, 60), al(YE, k), stroke=0)
            txt(d, 'NOTANISH FAYLNI', W / 2, 540, F(FB, 64), al(WH, k), stroke=0)
            txt(d, 'ISHCHI KOMPYUTERDA OCHMANG', W / 2, 615, F(FB, 50), al(GR, k), stroke=0)
        else:
            ll = l - durs[7] * .6; k = ease(ll / .4); s = 1 + .06 * math.sin(ll * 6)
            box(d, [190, 440, 890, 600], al(RED, k * .92), r=40)
            txt(d, 'OBUNA BO\'LING', W / 2, 520, F(FB, 80 * s), al(WH, k), stroke=0)
            txt(d, 'Do\'stlaringizga yuboring', W / 2, 660, F(FB, 58), al(WH, k), stroke=8)
            txt(d, 'Bepul ovoz sinovi: @okauka_ai_bot', W / 2, 1480, F(FBo, 40), al(YE, k), stroke=6)
    for a, b, s in SUBS:
        if a <= t < b:
            k = ease((t - a) / .12); sc = 1 + .12 * (1 - k)
            txt(d, s, W / 2, 1330, F(FB, 68 * sc), WH + (255,), stroke=9)
            break
    d.text((W / 2, 1585), 'Kadrlar: NASA (public domain) · Grafikalar namuna', font=F(FBo, 26), fill=(255, 255, 255, 150), anchor='mm')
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
        subprocess.run(['python3', '/home/user/okaukaai/tools/music_doc.py', S + 'mus.wav', str(int(TOTAL) + 2), '104', '41', 'short'], check=True)
    if not os.path.exists(S + 'sfx/click.wav'):
        subprocess.run(['python3', SK + 'sfx.py', 'all', S + 'sfx'], check=True)
    MAP = {'glitch': 'glitch', 'flash': 'impact', 'whip_left': 'whoosh', 'whip_right': 'whoosh', 'whip_up': 'whoosh', 'zoom_in': 'swoosh_rev'}
    ins, fc = ['-i', S + 'video_noaudio.mp4', '-i', S + 'vo_full.wav', '-i', S + 'mus.wav'], []
    fc.append('[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5,asplit[va][vk]')
    fc.append(f'[2:a]aresample=48000,volume=0.42,afade=t=out:st={TOTAL - 1.8:.2f}:d=1.8[m0]')
    fc.append('[m0][vk]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=400[ma]')
    mix = ['[va]', '[ma]']; k = 3
    sfx_list = [(0.0, 'impact'), (0.02, 'riser'), (1.5, 'impact'), (starts[1] + 1.8, 'click')] + [(m - (0.12 if MAP.get(tr) == 'whoosh' else 0), MAP[tr]) for m, tr in marks if tr in MAP]
    for tt, s in sfx_list:
        ins += ['-i', S + f'sfx/{s}.wav']; ms = max(0, int(tt * 1000))
        fc.append(f'[{k}:a]aresample=48000,volume={-11 if s not in ('impact', 'click') else -6}dB,adelay={ms}|{ms}[s{k}]'); mix.append(f'[s{k}]'); k += 1
    fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0,atrim=0:{TOTAL:.2f},afade=t=out:st={TOTAL - 1.2:.2f}:d=1.2,alimiter=limit=0.95[a]')
    out = '/home/user/okaukaai/videos/21-ronin-short.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                    '-vf', f'fade=t=out:st={TOTAL - 1.0:.2f}:d=1.0',
                    '-c:v', 'libx264', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print('OK', out, TOTAL)
