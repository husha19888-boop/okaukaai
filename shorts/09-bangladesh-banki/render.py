# Short: Bangladesh banki o'g'irligi (2016) — bitta xato harf. Jonli kadrlar: NASA (public domain).
# 1) segmentlar -> 2) edit.py (o'tishlar, grade) -> 3) PIL ustki qatlam (telefon kartalari, subtitr) -> 4) ovoz+musiqa+sfx
import subprocess, math, os, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/s/206373103397/scratchpad/bank/'; SRC = S + 'src/'; SEG = S + 'seg/'; os.makedirs(SEG, exist_ok=True)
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
SUBFIX = {'Svift': 'SWIFT', 'fondeyshn': '"foundation"'}

# ---------- kadrlar ----------
A, Sc, E, T = JS + 'A.mp4', JS + 'S.mp4', JS + 'earth.mp4', SRC + 'nyc2.jpg'
scenes = [
 # 1 ILMOQ: 1 harf = 1 mlrd $
 [(Sc, 30, .75, 'punch', .5, 'glitch'), (T, 0, .75, 'punch', .5, 'flash'), (Sc, 112, .75, 'punch', .5, 'glitch'), (E, 140, .75, 'punch', .5, 'whip_up'),
  (Sc, 60, 2.6, 'slowzoom', .5, 'glitch'), (T, 0, None, 'shake', .45, 'flash')],
 # 2 Nyu-York Fed, SWIFT
 [(T, 0, 4.4, 'kb_right', .5, 'flash'), (Sc, 92, None, 'slowzoom', .5, 'whip_left')],
 # 3 dam olish kuni, 35 so'rov
 [(E, 250, 3.4, 'slowzoom', .5, 'whip_left'), (Sc, 82, None, 'kb_left', .5, 'glitch')],
 # 4 printer
 [(Sc, 122, 3.6, 'slowzoom', .5, 'glitch'), (Sc, 104, None, 'shake', .3, 'flash')],
 # 5 Filippin / Shri-Lanka
 [(E, 700, 3.6, 'slowzoom', .5, 'whip_up'), (T, 0, 3.6, 'kb_left', .4, 'whip_left'), (E, 820, None, 'slowzoom', .5, 'glitch')],
 # 6 Lazarus
 [(Sc, 192, 3.4, 'shake', .5, 'glitch'), (A, 206, None, 'slowzoom', .5, 'dissolve')],
 # 7 yakun
 [(T, 0, 3.2, 'punch', .5, 'whip_left'), (E, 1000, None, 'slowzoom', .5, 'cut')],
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
        s = 1 + 0.3 * math.exp(-t * 6)
        f = F(FB, 260 * s)
        txt(d, '1 HARF', W / 2 - j, 470, f, RED + (170,), stroke=0); txt(d, '1 HARF', W / 2 + j, 470, f, TG + (190,), stroke=0)
        txt(d, '1 HARF', W / 2, 470, f, WH + (255,), stroke=12)
        if t > .8:
            k = ease((t - .8) / .3); kk = 1 + .25 * (1 - k)
            box(d, [130, 640, 950, 800], al(RED, k * .92), r=30)
            txt(d, '~1 MLRD $', W / 2, 720, F(FB, 110 * kk), al(WH, k), stroke=0)
        if t > 3.0:
            k = ease((t - 3.0) / .35)
            box(d, [140, 880, 940, 1060], (250, 250, 250, int(235 * k)), r=24)
            fw = F(MONO, 92); word = 'fandation'
            x0 = W / 2 - d.textlength(word, font=fw) / 2
            d.text((x0, 970), word, font=fw, fill=(20, 20, 20, int(255 * k)), anchor='lm')
            xa = x0 + d.textlength('f', font=fw); xb = x0 + d.textlength('fa', font=fw)
            d.ellipse([xa - 18, 905, xb + 18, 1035], outline=al(RED, k), width=8)
    # --- 2: Nyu-York, SWIFT zanjiri ---
    if starts[1] - .1 < t < starts[2]:
        l = t - starts[1]; k = ease(l / .4)
        box(d, [110, 270, 970, 370], (0, 0, 0, int(190 * k)), r=40)
        txt(d, 'NYU-YORK · KOSMOSDAN', W / 2, 320, F(FB, 52), al(YE, k), stroke=0)
        nodes = [('BANGLADESH', 'markaziy bank', 1.0), ('SWIFT', 'to\'lov tarmog\'i', durs[1] * .55), ('NYU-YORK FED', 'hisob', durs[1] * .75)]
        for i, (a, b, tb) in enumerate(nodes):
            kk = ease((l - tb) / .35)
            if kk <= 0: continue
            y = 450 + i * 200
            box(d, [190, y, 890, y + 140], (8, 20, 34, int(220 * kk)), r=26, outline=al(TG, kk), w=5)
            txt(d, a, W / 2, y + 52, F(FB, 56), al(WH, kk), stroke=0)
            txt(d, b, W / 2, y + 108, F(FBo, 36), (170, 200, 220, int(255 * kk)), stroke=0)
            if i < 2 and l > nodes[i + 1][2] - .2:
                d.line([(W / 2, y + 142), (W / 2, y + 198)], fill=TG + (230,), width=8)
        if l > durs[1] * .45:
            kk = ease((l - durs[1] * .45) / .25)
            box(d, [600, 420, 1000, 500], al(RED, kk), r=20)
            txt(d, 'XAKERLAR', 800, 460, F(FB, 46), al(WH, kk), stroke=0)
    # --- 3: 35 so'rov, ~951 mln ---
    if starts[2] - .1 < t < starts[3]:
        l = t - starts[2]; k = ease(l / .4)
        box(d, [170, 280, 910, 380], (0, 0, 0, int(190 * k)), r=40)
        txt(d, 'DAM OLISH KUNI', W / 2, 330, F(FB, 56), al(YE, k), stroke=0)
        p = ease((l - .8) / max(1, durs[2] - 2.0))
        n = int(35 * p)
        txt(d, f'{n}', W / 2, 560, F(FB, 220), al(WH, k), stroke=10)
        txt(d, 'TO\'LOV SO\'ROVI', W / 2, 720, F(FB, 64), al(WH, k), stroke=8)
        if l > durs[2] * .55:
            kk = ease((l - durs[2] * .55) / .3)
            v = 951_000_000 * ease((l - durs[2] * .55) / 1.5)
            txt(d, money(v), W / 2, 900, F(FB, 104), al(RED, kk), stroke=10)
    # --- 4: printer ---
    if starts[3] - .1 < t < starts[4]:
        l = t - starts[3]; k = ease(l / .4); x0, y0 = 240, 330
        box(d, [x0, y0 + 120, x0 + 600, y0 + 420], (60, 66, 76, int(240 * k)), r=30)
        box(d, [x0 + 90, y0, x0 + 510, y0 + 140], (235, 238, 242, int(240 * k)), r=10)
        d.rectangle([x0 + 120, y0 + 330, x0 + 480, y0 + 350], fill=(20, 20, 24, int(255 * k)))
        blink = int(l * 4) % 2 == 0
        d.ellipse([x0 + 500, y0 + 180, x0 + 540, y0 + 220], fill=(RED if blink else (90, 30, 30)) + (int(255 * k),))
        if l < durs[3] * .35:   # qog'oz chiqyapti, keyin to'xtaydi
            hh = 40 + 120 * ((l * 2) % 1)
            d.rectangle([x0 + 150, y0 + 345, x0 + 450, y0 + 345 + hh], fill=(250, 250, 250, int(255 * k)))
        if l > durs[3] * .3:
            kk = ease((l - durs[3] * .3) / .25); sh = 8 * math.sin(t * 50) * math.exp(-(l - durs[3] * .3) * 3)
            box(d, [140 + sh, 830, 940 + sh, 980], al(RED, kk), r=26)
            txt(d, 'PRINTER O\'CHIRILDI', W / 2 + sh, 905, F(FB, 70), al(WH, kk), stroke=0)
    # --- 5: Filippin o'tdi / Shri-Lanka to'xtadi ---
    if starts[4] - .1 < t < starts[5]:
        l = t - starts[4]
        k1 = ease((l - .3) / .35)
        if k1 > 0:
            box(d, [100, 300, 980, 470], (0, 0, 0, int(210 * k1)), r=30, outline=al(RED, k1), w=6)
            txt(d, 'FILIPPIN', 150, 360, F(FB, 60), al(WH, k1), anchor='lm', stroke=0)
            txt(d, '$81 mln — O\'G\'IRLANDI', 150, 425, F(FB, 50), al(RED, k1), anchor='lm', stroke=0)
        tb = durs[4] * .38; k2 = ease((l - tb) / .35)
        if k2 > 0:
            box(d, [100, 520, 980, 690], (0, 0, 0, int(210 * k2)), r=30, outline=al(GR, k2), w=6)
            txt(d, 'SHRI-LANKA', 150, 580, F(FB, 60), al(WH, k2), anchor='lm', stroke=0)
            txt(d, '$20 mln — TO\'XTATILDI', 150, 645, F(FB, 50), al(GR, k2), anchor='lm', stroke=0)
            k3 = ease((l - tb - 1.2) / .35)
            if k3 > 0:
                box(d, [140, 750, 940, 1050], (250, 250, 250, int(235 * k3)), r=24)
                fw = F(MONO, 78)
                for i, (w_, c) in enumerate([('foundation', (30, 150, 70)), ('fandation', (220, 40, 40))]):
                    x0 = W / 2 - d.textlength(w_, font=fw) / 2; y = 840 + i * 120
                    d.text((x0, y), w_, font=fw, fill=c + (int(255 * k3),), anchor='lm')
                xa = W / 2 - d.textlength('fandation', font=fw) / 2 + d.textlength('f', font=fw)
                d.ellipse([xa - 14, 905, xa + d.textlength('a', font=fw) + 14, 1015], outline=al(RED, k3), width=7)
    # --- 6: Lazarus ---
    if starts[5] - .1 < t < starts[6]:
        l = t - starts[5]; k = ease(l / .4)
        box(d, [140, 300, 940, 470], (0, 0, 0, int(200 * k)), r=30, outline=al(GR, k), w=5)
        txt(d, 'QOLGANI BAJARILMADI', W / 2, 385, F(FB, 58), al(GR, k), stroke=0)
        if l > durs[5] * .5:
            kk = ease((l - durs[5] * .5) / .3); j = 6 if int(t * 15) % 4 == 0 else 0
            txt(d, 'LAZARUS', W / 2 - j, 640, F(FB, 170), RED + (int(170 * kk),), stroke=0)
            txt(d, 'LAZARUS', W / 2, 640, F(FB, 170), al(WH, kk), stroke=10)
            txt(d, 'tergovchilar xulosasi', W / 2, 770, F(FBo, 48), al(YE, kk), stroke=6)
    # --- 7: yakun ---
    if starts[6] < t:
        l = t - starts[6]
        if l < durs[6] * .5:
            k = ease(l / .35)
            box(d, [120, 420, 960, 620], (0, 0, 0, int(200 * k)), r=34, outline=al(YE, k), w=6)
            txt(d, 'SABOQ', W / 2, 480, F(FB, 60), al(YE, k), stroke=0)
            txt(d, 'KICHIK XATO = KATTA ZARAR', W / 2, 560, F(FB, 58), al(WH, k), stroke=0)
        else:
            ll = l - durs[6] * .5; k = ease(ll / .4); s = 1 + .06 * math.sin(ll * 6)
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
        subprocess.run(['python3', '/home/user/okaukaai/tools/music_doc.py', S + 'mus.wav', str(int(TOTAL) + 2), '96', '13', 'short'], check=True)
    if not os.path.exists(S + 'sfx/whoosh.wav'):
        subprocess.run(['python3', SK + 'sfx.py', 'all', S + 'sfx'], check=True)
    MAP = {'glitch': 'glitch', 'flash': 'impact', 'whip_left': 'whoosh', 'whip_right': 'whoosh', 'whip_up': 'whoosh', 'zoom_in': 'swoosh_rev'}
    ins, fc = ['-i', S + 'video_noaudio.mp4', '-i', S + 'vo_full.wav', '-i', S + 'mus.wav'], []
    fc.append('[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5,asplit[va][vk]')
    fc.append(f'[2:a]aresample=48000,volume=0.42,afade=t=out:st={TOTAL - 1.8:.2f}:d=1.8[m0]')
    fc.append('[m0][vk]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=400[ma]')
    mix = ['[va]', '[ma]']; k = 3
    sfx_list = [(0.0, 'impact'), (0.02, 'riser'), (3.0, 'impact')] + [(m - (0.12 if MAP.get(tr) == 'whoosh' else 0), MAP[tr]) for m, tr in marks if tr in MAP]
    for tt, s in sfx_list:
        ins += ['-i', S + f'sfx/{s}.wav']; ms = max(0, int(tt * 1000))
        fc.append(f'[{k}:a]aresample=48000,volume={-11 if s != "impact" else -8}dB,adelay={ms}|{ms}[s{k}]'); mix.append(f'[s{k}]'); k += 1
    fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0,atrim=0:{TOTAL:.2f},afade=t=out:st={TOTAL - 1.2:.2f}:d=1.2,alimiter=limit=0.95[a]')
    out = '/home/user/okaukaai/videos/14-bangladesh-banki-short.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                    '-vf', f'fade=t=out:st={TOTAL - 1.0:.2f}:d=1.0',
                    '-c:v', 'libx264', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print('OK', out, TOTAL)
