# Short: Bybit (2025) — 1 imzo = 1,5 mlrd $. Jonli kadrlar: NASA (public domain).
# 1) segmentlar -> 2) edit.py (o'tishlar, grade) -> 3) PIL ustki qatlam (telefon kartalari, subtitr) -> 4) ovoz+musiqa+sfx
import subprocess, math, os, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/s/206373103397/scratchpad/bybit/'; SRC = S + 'src/'; SEG = S + 'seg/'; os.makedirs(SEG, exist_ok=True)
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
SUBFIX = {'Bayit': 'Bybit', 'Efir': 'Ethereum'}

# ---------- kadrlar ----------
A, Sc, E = JS + 'A.mp4', JS + 'S.mp4', JS + 'earth.mp4'
scenes = [
 [(Sc, 122, .75, 'punch', .5, 'glitch'), (E, 300, .75, 'punch', .5, 'flash'), (Sc, 104, .75, 'punch', .5, 'glitch'), (A, 140, .75, 'punch', .5, 'whip_up'),
  (Sc, 112, None, 'slowzoom', .5, 'flash')],
 [(E, 450, None, 'slowzoom', .5, 'glitch')],
 [(E, 1700, 4.4, 'kb_right', .5, 'whip_left'), (Sc, 82, None, 'slowzoom', .5, 'glitch')],
 [(Sc, 74, 3.6, 'slowzoom', .5, 'glitch'), (E, 1900, None, 'kb_left', .5, 'flash')],
 [(A, 206, 4.4, 'slowzoom', .5, 'whip_left'), (Sc, 192, None, 'shake', .4, 'glitch')],
 [(E, 2200, 3.6, 'slowzoom', .5, 'whip_up'), (Sc, 112, None, 'kb_right', .5, 'flash')],
 [(E, 2400, 4.4, 'slowzoom', .5, 'glitch'), (E, 2600, None, 'kb_left', .5, 'whip_left')],
 [(Sc, 122, 4.0, 'punch', .5, 'whip_left'), (E, 2800, None, 'slowzoom', .5, 'cut')],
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

def overlay(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # --- 1: ilmoq ---
    if t < starts[1]:
        j = 7 if int(t * 15) % 3 == 0 and t < 1.5 else 0
        s = 1 + 0.3 * math.exp(-t * 6); f = F(FB, 240 * s)
        for dx, c in ((-j, RED + (170,)), (j, TG + (190,))): txt(d, '1 IMZO', W / 2 + dx, 420, f, c, stroke=0)
        txt(d, '1 IMZO', W / 2, 420, f, WH + (255,), stroke=12)
        # imzo chizig'i
        pts = [(260 + x, 640 + 50 * math.sin(x / 40) * math.exp(-x / 600)) for x in range(0, int(560 * ease(t / 1.2)), 6)]
        if len(pts) > 1: d.line(pts, fill=(120, 200, 255, 255), width=10)
        if t > 1.5:
            k = ease((t - 1.5) / .3); kk = 1 + .25 * (1 - k)
            box(d, [150, 780, 930, 940], al(RED, k * .92), r=30)
            txt(d, '= 1,5 MLRD $', W / 2, 860, F(FB, 104 * kk), al(WH, k), stroke=0)
        if t > 3.2:
            k = ease((t - 3.2) / .3)
            txt(d, 'TARIXDAGI ENG KATTA', W / 2, 1020, F(FB, 60), al(YE, k), stroke=8)
            txt(d, "KRIPTO O'G'IRLIGI", W / 2, 1095, F(FB, 60), al(YE, k), stroke=8)
    # --- 2: obuna eslatmasi (ilmoqdan keyin) ---
    if starts[1] - .1 < t < starts[2]:
        l = t - starts[1]; k = ease(l / .3)
        press = 1 - .08 * math.exp(-((l - 1.8) / .08) ** 2)
        done = l > 1.8
        bw, bh = 820 * press, 170 * press
        box(d, [W / 2 - bw / 2, 600 - bh / 2, W / 2 + bw / 2, 600 + bh / 2], al((120, 120, 120) if done else RED, k), r=40)
        txt(d, "OBUNA BO'LDINGIZ" if done else "OBUNA BO'LING", W / 2 + 45, 600, F(FB, 60 * press), al(WH, k), stroke=0)
        # qo'ng'iroqcha
        bx, by = W / 2 - bw / 2 + 70, 600; sw = 12 * math.sin(l * 25) * (1 if done else 0) * math.exp(-(l - 1.8) * 3) if done else 0
        d.pieslice([bx - 34 + sw, by - 40, bx + 34 + sw, by + 30], 180, 360, fill=al(WH, k))
        d.rectangle([bx - 34 + sw, by - 6, bx + 34 + sw, by + 22], fill=al(WH, k))
        d.ellipse([bx - 9 + sw, by + 22, bx + 9 + sw, by + 40], fill=al(WH, k))
        # kursor
        cx = W / 2 + 200 + 200 * (1 - ease(l / 1.6)); cy = 640 + 260 * (1 - ease(l / 1.6))
        d.polygon([(cx, cy), (cx, cy + 90), (cx + 24, cy + 68), (cx + 44, cy + 110), (cx + 60, cy + 102), (cx + 40, cy + 62), (cx + 72, cy + 60)],
                  fill=al(WH, k), outline=(0, 0, 0, int(255 * k)))
        if done and l < 2.3:
            rr = 40 + 300 * (l - 1.8); d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 255, int(200 * (1 - (l - 1.8) / .5))), width=6)
    # --- 3: sana, hamyonlar ---
    if starts[2] - .1 < t < starts[3]:
        l = t - starts[2]; k = ease(l / .4)
        box(d, [240, 280, 840, 390], (0, 0, 0, int(200 * k)), r=40)
        txt(d, '21.02.2025', W / 2, 335, F(FB, 72), al(YE, k), stroke=0)
        nodes = [('OFLAYN HAMYON', 'mijozlar puli', durs[2] * .5), ('ISSIQ HAMYON', 'o\'tkazma', durs[2] * .75)]
        for i, (a_, b_, tb) in enumerate(nodes):
            kk = ease((l - tb) / .35)
            if kk <= 0: continue
            y = 480 + i * 240
            box(d, [190, y, 890, y + 150], (8, 20, 34, int(220 * kk)), r=26, outline=al(TG, kk), w=5)
            txt(d, a_, W / 2, y + 55, F(FB, 60), al(WH, kk), stroke=0)
            txt(d, b_, W / 2, y + 112, F(FBo, 38), (170, 200, 220, int(255 * kk)), stroke=0)
            if i == 1: d.line([(W / 2, y - 90), (W / 2, y - 4)], fill=TG + (230,), width=8)
    # --- 4: soxta ekran ---
    if starts[3] - .1 < t < starts[4]:
        l = t - starts[3]; k = ease(l / .4); fake = l > durs[3] * .55
        j = (8 if int(t * 20) % 2 else -8) if fake else 0
        box(d, [170 + j, 330, 910 + j, 820], (240, 244, 250, int(240 * k)), r=24)
        txt(d, "O'TKAZMA", W / 2 + j, 400, F(FB, 56), (30, 40, 60, int(255 * k)), stroke=0)
        for i_ in range(3): d.rounded_rectangle([240 + j, 470 + i_ * 70, 840 + j, 500 + i_ * 70], radius=10, fill=(180, 190, 205, int(255 * k)))
        if not fake:
            box(d, [300, 700, 780, 790], al((40, 170, 80), k), r=20); txt(d, "✓ TO'G'RI", W / 2, 745, F(FB, 56), al(WH, k), stroke=0)
        else:
            kk = ease((l - durs[3] * .55) / .2)
            box(d, [300 + j, 700, 780 + j, 790], al(RED, kk), r=20); txt(d, 'SOXTA', W / 2 + j, 745, F(FB, 60), al(WH, kk), stroke=0)
    # --- 5: dasturchi aldandi, yashirin kod ---
    if starts[4] - .1 < t < starts[5]:
        l = t - starts[4]; k = ease(l / .4)
        box(d, [140, 300, 940, 440], (0, 0, 0, int(210 * k)), r=30, outline=al(YE, k), w=5)
        txt(d, 'DASTURCHI ALDANDI', W / 2, 370, F(FB, 70), al(YE, k), stroke=0)
        if l > durs[4] * .45:
            kk = ease((l - durs[4] * .45) / .3)
            box(d, [170, 520, 910, 860], (6, 14, 24, int(230 * kk)), r=20, outline=al(GR, kk), w=4)
            for i_ in range(6):
                ww = 200 + 380 * (math.sin(i_ * 2.1) ** 2) * ease((l - durs[4] * .45 - i_ * .15) / .4)
                d.rounded_rectangle([210, 560 + i_ * 48, 210 + ww, 585 + i_ * 48], radius=8, fill=(RED if i_ == 3 else (60, 200, 120)) + (int(230 * kk),))
            txt(d, 'YASHIRIN KOD', W / 2, 950, F(FB, 76), al(RED, kk), stroke=8)
    # --- 6: 400 ming ETH ---
    if starts[5] - .1 < t < starts[6]:
        l = t - starts[5]; k = ease(l / .4)
        n = 401_000 * ease((l - .4) / max(1, durs[5] * .6))
        txt(d, f'{int(n):,}'.replace(',', ' '), W / 2, 450, F(FB, 180), al(WH, k), stroke=10)
        txt(d, 'ETH', W / 2, 600, F(FB, 90), al(TG, k), stroke=8)
        if l > durs[5] * .55:
            kk = ease((l - durs[5] * .55) / .3)
            box(d, [170, 720, 910, 870], al(RED, kk * .92), r=30)
            txt(d, '≈ 1,5 MLRD $', W / 2, 795, F(FB, 92), al(WH, kk), stroke=0)
    # --- 7: FBI ---
    if starts[6] - .1 < t < starts[7]:
        l = t - starts[6]; k = ease(l / .4)
        box(d, [140, 300, 940, 560], (0, 0, 0, int(210 * k)), r=30, outline=al(RED, k), w=6)
        txt(d, 'FBI · 26.02.2025', W / 2, 380, F(FB, 64), al(WH, k), stroke=0)
        txt(d, 'SHIMOLIY KOREYA', W / 2, 460, F(FB, 64), al(RED, k), stroke=0)
        txt(d, '"TraderTraitor" / Lazarus', W / 2, 520, F(FBo, 38), al(YE, k), stroke=0)
        if l > durs[6] * .55:
            kk = ease((l - durs[6] * .55) / .3)
            box(d, [140, 640, 940, 780], (0, 0, 0, int(210 * kk)), r=30, outline=al(GR, kk), w=6)
            txt(d, 'MIJOZLAR PULI QOPLANDI', W / 2, 710, F(FB, 56), al(GR, kk), stroke=0)
    # --- 8: yakun ---
    if starts[7] < t:
        l = t - starts[7]
        if l < durs[7] * .6:
            k = ease(l / .35)
            box(d, [90, 400, 990, 660], (0, 0, 0, int(200 * k)), r=34, outline=al(YE, k), w=6)
            txt(d, 'SABOQ', W / 2, 460, F(FB, 60), al(YE, k), stroke=0)
            txt(d, 'KATTA PULNI', W / 2, 540, F(FB, 64), al(WH, k), stroke=0)
            txt(d, "IKKINCHI YO'L BILAN TEKSHIRING", W / 2, 615, F(FB, 50), al(GR, k), stroke=0)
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
    out = '/home/user/okaukaai/videos/16-bybit-short.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                    '-vf', f'fade=t=out:st={TOTAL - 1.0:.2f}:d=1.0',
                    '-c:v', 'libx264', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print('OK', out, TOTAL)
