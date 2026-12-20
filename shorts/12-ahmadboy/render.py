# Short: Ahmadboy moliyaviy piramidasi (Chinoz, 2016–2020). Manbalar: MANBALAR.txt Jonli kadrlar: NASA (public domain).
# 1) segmentlar -> 2) edit.py (o'tishlar, grade) -> 3) PIL ustki qatlam (telefon kartalari, subtitr) -> 4) ovoz+musiqa+sfx
import subprocess, math, os, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/s/206373103397/scratchpad/ahmadboy/'; SRC = S + 'src/'; SEG = S + 'seg/'; os.makedirs(SEG, exist_ok=True)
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
SUBFIX = {}

# ---------- kadrlar ----------
A, Sc, E = JS + 'A.mp4', JS + 'S.mp4', JS + 'earth.mp4'
scenes = [
 [(E, 2950, .75, 'punch', .5, 'glitch'), (Sc, 112, .75, 'punch', .5, 'flash'), (E, 160, .75, 'punch', .5, 'glitch'), (A, 140, .75, 'punch', .5, 'whip_up'),
  (E, 2700, None, 'slowzoom', .5, 'flash')],
 [(E, 520, None, 'slowzoom', .5, 'glitch')],
 [(E, 980, 5.0, 'kb_right', .5, 'whip_left'), (E, 1100, None, 'slowzoom', .5, 'glitch')],
 [(E, 1300, 4.0, 'slowzoom', .5, 'glitch'), (E, 1420, None, 'kb_left', .5, 'flash')],
 [(Sc, 104, 4.6, 'shake', .4, 'whip_left'), (Sc, 192, None, 'shake', .4, 'glitch')],
 [(E, 1600, 5.0, 'slowzoom', .5, 'whip_up'), (E, 1800, None, 'kb_right', .5, 'flash')],
 [(E, 2050, 4.4, 'slowzoom', .5, 'glitch'), (E, 2350, None, 'kb_left', .5, 'whip_left')],
 [(Sc, 122, 4.0, 'punch', .5, 'whip_left'), (E, 2500, None, 'slowzoom', .5, 'cut')],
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
        s = 1 + 0.3 * math.exp(-t * 6); f = F(FB, 150 * s)
        for dx, c in ((-j, RED + (170,)), (j, TG + (190,))): txt(d, 'XAKER EMAS', W / 2 + dx, 400, f, c, stroke=0)
        txt(d, 'XAKER EMAS', W / 2, 400, f, WH + (255,), stroke=12)
        if t > .9:
            k = ease((t - .9) / .3)
            txt(d, 'NA KOMPYUTER, NA VIRUS', W / 2, 560, F(FB, 60), al(YE, k), stroke=8)
        if t > 2.2:
            k = ease((t - 2.2) / .3); kk = 1 + .25 * (1 - k)
            box(d, [170, 680, 910, 860], al(RED, k * .92), r=30)
            txt(d, '1 VA\'DA: 100%', W / 2, 770, F(FB, 104 * kk), al(WH, k), stroke=0)
        if t > 3.6:
            k = ease((t - 3.6) / .3)
            txt(d, "O'N MINGLAB ODAM", W / 2, 960, F(FB, 76), al(WH, k), stroke=10)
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
    # --- 3: Chinoz, 100% ---
    if starts[2] - .1 < t < starts[3]:
        l = t - starts[2]; k = ease(l / .4)
        box(d, [170, 280, 910, 390], (0, 0, 0, int(200 * k)), r=40)
        txt(d, 'CHINOZ · TOSHKENT VIL.', W / 2, 335, F(FB, 54), al(YE, k), stroke=0)
        if l > durs[2] * .3:
            kk = ease((l - durs[2] * .3) / .3)
            txt(d, '"AHMADBOY"', W / 2, 500, F(FB, 110), al(WH, kk), stroke=10)
        if l > durs[2] * .6:
            kk = ease((l - durs[2] * .6) / .3); p = ease((l - durs[2] * .6) / 1.5)
            box(d, [170, 620, 910, 900], (0, 0, 0, int(210 * kk)), r=30, outline=al(GR, kk), w=6)
            txt(d, 'YILIGA', W / 2, 680, F(FB, 52), al(WH, kk), stroke=0)
            txt(d, f'+{int(100 * p)}%', W / 2, 790, F(FB, 150), al(GR, kk), stroke=0)
    # --- 4: pul, mashina, zargarlik ---
    if starts[3] - .1 < t < starts[4]:
        l = t - starts[3]
        for i, (w_, c) in enumerate([("PUL", GR), ("MASHINA", TG), ("ZARGARLIK", YE)]):
            kk = ease((l - i * .7) / .3)
            if kk <= 0: continue
            y = 330 + i * 150
            box(d, [240, y, 840, y + 120], (0, 0, 0, int(210 * kk)), r=30, outline=al(c, kk), w=5)
            txt(d, w_, W / 2, y + 60, F(FB, 72), al(c, kk), stroke=0)
        if l > durs[3] * .55:
            kk = ease((l - durs[3] * .55) / .3)
            box(d, [140, 820, 940, 980], al(RED, kk * .92), r=30)
            txt(d, "O'N MINGLAB OMONATCHI", W / 2, 900, F(FB, 62), al(WH, kk), stroke=0)
    # --- 5: 15.06.2016 tintuv ---
    if starts[4] - .1 < t < starts[5]:
        l = t - starts[4]; k = ease(l / .4)
        box(d, [240, 280, 840, 390], (0, 0, 0, int(200 * k)), r=40)
        txt(d, '15.06.2016', W / 2, 335, F(FB, 72), al(YE, k), stroke=0)
        if l > durs[4] * .25:
            kk = ease((l - durs[4] * .25) / .25); fl = int(t * 6) % 2
            box(d, [190, 450, 890, 570], al(RED if fl else (40, 80, 220), kk), r=24)
            txt(d, 'TINTUV', W / 2, 510, F(FB, 80), al(WH, kk), stroke=0)
        if l > durs[4] * .5:
            kk = ease((l - durs[4] * .5) / .3); v = 13 * ease((l - durs[4] * .5) / 1.6)
            txt(d, f'{v:.0f}+ MLRD SO\'M', W / 2, 700, F(FB, 110), al(WH, kk), stroke=10)
            txt(d, '+ MILLIONLAB $', W / 2, 840, F(FB, 80), al(GR, kk), stroke=8)
    # --- 6: sud ---
    if starts[5] - .1 < t < starts[6]:
        l = t - starts[5]; k = ease(l / .4)
        box(d, [120, 300, 960, 520], (245, 245, 240, int(235 * k)), r=24)
        txt(d, '«Odamlar pulni o\'z', W / 2, 375, F(FB, 56), (30, 30, 40, int(255 * k)), stroke=0)
        txt(d, 'xohishi bilan olib kelgan»', W / 2, 450, F(FB, 56), (30, 30, 40, int(255 * k)), stroke=0)
        if l > durs[5] * .5:
            kk = ease((l - durs[5] * .5) / .3); sh = 8 * math.sin(t * 50) * math.exp(-(l - durs[5] * .5) * 3)
            box(d, [190 + sh, 620, 890 + sh, 820], al(RED, kk), r=30)
            txt(d, 'AYBLI', W / 2 + sh, 680, F(FB, 64), al(WH, kk), stroke=0)
            txt(d, '14+ YIL QAMOQ', W / 2 + sh, 765, F(FB, 72), al(WH, kk), stroke=0)
    # --- 7: 11 700 jabrlanuvchi ---
    if starts[6] - .1 < t < starts[7]:
        l = t - starts[6]; k = ease(l / .4)
        n = 11700 * ease((l - .2) / 1.6)
        txt(d, f'{int(n):,}'.replace(',', ' '), W / 2, 440, F(FB, 190), al(WH, k), stroke=10)
        txt(d, 'JABRLANUVCHI', W / 2, 600, F(FB, 76), al(YE, k), stroke=8)
        if l > durs[6] * .45:
            kk = ease((l - durs[6] * .45) / .3)
            box(d, [170, 720, 910, 860], al(RED, kk * .92), r=30)
            txt(d, 'FAQAT QISMAN QAYTDI', W / 2, 790, F(FB, 62), al(WH, kk), stroke=0)
    # --- 8: yakun ---
    if starts[7] < t:
        l = t - starts[7]
        if l < durs[7] * .55:
            k = ease(l / .35)
            box(d, [90, 400, 990, 660], (0, 0, 0, int(200 * k)), r=34, outline=al(YE, k), w=6)
            txt(d, 'SABOQ', W / 2, 460, F(FB, 60), al(YE, k), stroke=0)
            txt(d, 'YILIGA 100% VA\'DA', W / 2, 540, F(FB, 64), al(WH, k), stroke=0)
            txt(d, '= PIRAMIDA BELGISI', W / 2, 615, F(FB, 60), al(RED, k), stroke=0)
        else:
            ll = l - durs[7] * .55; k = ease(ll / .4); s = 1 + .06 * math.sin(ll * 6)
            box(d, [190, 440, 890, 600], al(RED, k * .92), r=40)
            txt(d, 'OBUNA BO\'LING', W / 2, 520, F(FB, 80 * s), al(WH, k), stroke=0)
            txt(d, 'Yaqinlaringizga yuboring', W / 2, 660, F(FB, 58), al(WH, k), stroke=8)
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
        subprocess.run(['python3', '/home/user/okaukaai/tools/music_doc.py', S + 'mus.wav', str(int(TOTAL) + 2), '92', '53', 'short'], check=True)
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
    out = '/home/user/okaukaai/videos/17-ahmadboy-short.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                    '-vf', f'fade=t=out:st={TOTAL - 1.0:.2f}:d=1.0',
                    '-c:v', 'libx264', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print('OK', out, TOTAL)
