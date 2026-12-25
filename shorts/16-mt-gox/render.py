# Short: Mt. Gox (2014) — 850 000 bitkoin g'oyib bo'ldi. Jonli kadrlar: NASA (public domain).
# 1) segmentlar -> 2) edit.py (o'tishlar, grade) -> 3) PIL ustki qatlam (telefon kartalari, subtitr) -> 4) ovoz+musiqa+sfx
import subprocess, math, os, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/s/206373103397/scratchpad/mtgox/'; SRC = S + 'src/'; SEG = S + 'seg/'; os.makedirs(SEG, exist_ok=True)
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
SUBFIX = {'Maunt': 'Mt.', 'Goks.': 'Gox.', 'Goks': 'Gox'}

# ---------- kadrlar ----------
A, Sc, E = JS + 'A.mp4', JS + 'S.mp4', JS + 'earth.mp4'
scenes = [
 [(E, 420, .75, 'punch', .5, 'glitch'), (E, 1320, .75, 'punch', .5, 'flash'), (E, 2480, .75, 'punch', .5, 'glitch'), (E, 1880, .75, 'punch', .5, 'whip_up'),
  (Sc, 104, None, 'slowzoom', .5, 'flash')],
 [(E, 760, None, 'slowzoom', .5, 'glitch')],
 [(E, 1560, None, 'kb_left', .5, 'whip_left')],
 [(Sc, 74, 3.8, 'slowzoom', .5, 'glitch'), (E, 2780, None, 'kb_right', .5, 'flash')],
 [(E, 2950, 4.6, 'slowzoom', .5, 'whip_left'), (Sc, 122, None, 'shake', .4, 'glitch')],
 [(A, 140, 4.5, 'slowzoom', .5, 'whip_up'), (E, 250, None, 'kb_left', .5, 'flash')],
 [(E, 1080, 5.0, 'slowzoom', .5, 'glitch'), (Sc, 192, None, 'kb_right', .5, 'flash')],
 [(E, 2240, 3.6, 'punch', .5, 'whip_left'), (E, 3050, None, 'slowzoom', .5, 'cut')],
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


def btc(d, x, y, r, k, col=(247, 147, 26)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=al(col, k), outline=al(WH, k), width=6)
    txt(d, 'B', x, y + 2, F(FB, r * 1.25), al(WH, k), stroke=0)

def overlay(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    OR = (247, 147, 26)
    # --- 1: ilmoq ---
    if t < starts[1]:
        j = 7 if int(t * 15) % 3 == 0 and t < 1.5 else 0
        s_ = 1 + 0.3 * math.exp(-t * 6); f = F(FB, 200 * s_)
        for dx, c in ((-j, RED + (170,)), (j, TG + (190,))): txt(d, '850 000', W / 2 + dx, 380, f, c, stroke=0)
        txt(d, '850 000', W / 2, 380, f, WH + (255,), stroke=12)
        txt(d, 'BITKOIN', W / 2, 545, F(FB, 110 * s_), OR + (255,), stroke=10)
        if t > 1.3:
            k = ease((t - 1.3) / .3); kk = 1 + .25 * (1 - k)
            box(d, [210, 650, 870, 800], al(RED, k * .92), r=30)
            txt(d, "G'OYIB!", W / 2, 727, F(FB, 110 * kk), al(WH, k), stroke=0)
        if t > durs[0] * .55:
            k = ease((t - durs[0] * .55) / .3)
            txt(d, 'YILLAB HECH KIM', W / 2, 900, F(FB, 78), al(YE, k), stroke=8)
            txt(d, 'SEZMADI?', W / 2, 1010, F(FB, 100 * (1 + .06 * math.sin(t * 8))), al(YE, k), stroke=8)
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
    # --- 3: Tokio, 70% ---
    if starts[2] - .1 < t < starts[3]:
        l = t - starts[2]; k = ease(l / .4)
        box(d, [150, 300, 930, 470], (8, 20, 34, int(220 * k)), r=26, outline=al(OR, k), w=5)
        txt(d, 'MT. GOX', W / 2, 365, F(FB, 86), al(WH, k), stroke=0)
        txt(d, 'Tokio · bitkoin birjasi', W / 2, 435, F(FBo, 40), (200, 210, 220, int(255 * k)), stroke=0)
        if l > durs[2] * .45:
            kk = ease((l - durs[2] * .45) / .35); p = min(1, (l - durs[2] * .45) / 1.2)
            box(d, [150, 560, 930, 640], (0, 0, 0, int(200 * kk)), r=40)
            box(d, [158, 568, 158 + int(764 * .7 * ease(p)), 632], al(OR, kk), r=34)
            txt(d, f'~{int(70 * ease(p))}%', W / 2, 740, F(FB, 110), al(YE, kk), stroke=9)
            txt(d, 'dunyo savdosi (2013)', W / 2, 840, F(FBo, 44), al(WH, kk), stroke=6)
    # --- 4: fevral 2014, yechish to'xtadi ---
    if starts[3] - .1 < t < starts[4]:
        l = t - starts[3]; k = ease(l / .4); dd = durs[3]
        box(d, [240, 300, 840, 410], (0, 0, 0, int(200 * k)), r=40)
        txt(d, 'FEVRAL 2014', W / 2, 355, F(FB, 72), al(YE, k), stroke=0)
        if l > dd * .3:
            kk = ease((l - dd * .3) / .3)
            box(d, [130, 500, 950, 660], (40, 8, 8, int(225 * kk)), r=30, outline=al(RED, kk), w=6)
            txt(d, 'PUL YECHISH TO\'XTATILDI', W / 2, 580, F(FB, 56), al((255, 170, 80), kk), stroke=0)
        if l > dd * .68:
            kk = ease((l - dd * .68) / .3)
            box(d, [230, 730, 850, 870], (20, 20, 24, int(230 * kk)), r=24, outline=al((150, 150, 160), kk), w=4)
            txt(d, 'SAYT O\'CHDI', W / 2, 800, F(FB, 70), al(WH, kk), stroke=0)
    # --- 5: bankrot, 850k, ~0.5 mlrd ---
    if starts[4] - .1 < t < starts[5]:
        l = t - starts[4]; k = ease(l / .4); dd = durs[4]
        box(d, [170, 300, 910, 430], al(RED, k * .92), r=30)
        txt(d, 'BANKROT · 28.02.2014', W / 2, 365, F(FB, 58), al(WH, k), stroke=0)
        if l > dd * .3:
            kk = ease((l - dd * .3) / .3)
            n = 850000 * ease((l - dd * .3) / max(.5, dd * .3))
            btc(d, 210, 560, 60, kk)
            txt(d, f'-{int(n):,}'.replace(',', ' '), 600, 560, F(FB, 110), al(WH, kk), stroke=10)
        if l > dd * .7:
            kk = ease((l - dd * .7) / .3)
            box(d, [140, 700, 940, 860], (0, 0, 0, int(210 * kk)), r=30, outline=al(YE, kk), w=6)
            txt(d, '≈ 0,5 MLRD $', W / 2, 780, F(FB, 96), al(YE, kk), stroke=0)
    # --- 6: 2011 dan beri, 200k topildi ---
    if starts[5] - .1 < t < starts[6]:
        l = t - starts[5]; k = ease(l / .4); dd = durs[5]
        box(d, [110, 300, 970, 470], (8, 20, 34, int(220 * k)), r=26, outline=al(TG, k), w=5)
        txt(d, '2011 → 2014', W / 2, 365, F(FB, 80), al(WH, k), stroke=0)
        txt(d, "asta-sekin o'g'irlangan", W / 2, 435, F(FBo, 42), (180, 210, 230, int(255 * k)), stroke=0)
        if l > dd * .55:
            kk = ease((l - dd * .55) / .3)
            box(d, [140, 580, 940, 760], (10, 40, 20, int(225 * kk)), r=30, outline=al(GR, kk), w=6)
            btc(d, 250, 670, 52, kk)
            txt(d, '200 000', 600, 640, F(FB, 86), al(WH, kk), stroke=0)
            txt(d, 'eski hamyonda topildi', 600, 715, F(FBo, 38), al(GR, kk), stroke=0)
    # --- 7: 2023 ayblov, 10 yil ---
    if starts[6] - .1 < t < starts[7]:
        l = t - starts[6]; k = ease(l / .4); dd = durs[6]
        if l < dd * .55:
            box(d, [90, 360, 990, 600], (0, 0, 0, int(210 * k)), r=30, outline=al(TG, k), w=5)
            txt(d, '2023 · AQSh', W / 2, 430, F(FB, 70), al(YE, k), stroke=0)
            txt(d, 'PUL YUVISH AYBLOVI', W / 2, 525, F(FB, 60), al(WH, k), stroke=0)
        else:
            kk = ease((l - dd * .55) / .35)
            box(d, [140, 380, 940, 620], (0, 0, 0, int(210 * kk)), r=30, outline=al(GR, kk), w=5)
            txt(d, 'PUL QAYTARISH', W / 2, 450, F(FB, 64), al(WH, kk), stroke=0)
            txt(d, '10 YILDAN KEYIN', W / 2, 545, F(FB, 70), al(GR, kk), stroke=0)
    # --- 8: yakun ---
    if starts[7] < t:
        l = t - starts[7]
        if l < durs[7] * .6:
            k = ease(l / .35)
            box(d, [90, 400, 990, 660], (0, 0, 0, int(200 * k)), r=34, outline=al(YE, k), w=6)
            txt(d, 'SABOQ', W / 2, 460, F(FB, 60), al(YE, k), stroke=0)
            txt(d, 'PULNI BIRJADA', W / 2, 540, F(FB, 64), al(WH, k), stroke=0)
            txt(d, 'UZOQ SAQLAMANG', W / 2, 615, F(FB, 60), al(GR, k), stroke=0)
        else:
            ll = l - durs[7] * .6; k = ease(ll / .4); s_ = 1 + .06 * math.sin(ll * 6)
            box(d, [190, 440, 890, 600], al(RED, k * .92), r=40)
            txt(d, 'OBUNA BO\'LING', W / 2, 520, F(FB, 80 * s_), al(WH, k), stroke=0)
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
    out = '/home/user/okaukaai/videos/30-mt-gox-short.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                    '-vf', f'fade=t=out:st={TOTAL - 1.0:.2f}:d=1.0',
                    '-c:v', 'libx264', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print('OK', out, TOTAL)
