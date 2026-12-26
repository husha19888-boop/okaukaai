# 3D Short (zach-d-films uslubi) — yakuniy qatlam: ilmoq matni, obuna tugmasi, yakuniy chaqiruv, ovoz+musiqa+sfx.
# Kirish: scratchpad/bk/silent.mp4 (720x1280, three.js render), scratchpad/bk/audio/vo.wav, timing.json
import subprocess, math, os, json
from PIL import Image, ImageDraw, ImageFont
P = '/tmp/claude-0/s/206373103397/scratchpad/bk/'
OUT = '/home/user/okaukaai/videos/32-bankomat-bolalar-short.mp4'
SK = '/root/.claude/skills/shorts-edit/scripts/'
if not os.path.exists(SK): SK = '/home/user/okaukaai/tools/skills/shorts-edit/scripts/'
T = json.load(open(P + 'timing.json')); ST = T['starts']; TOTAL = T['total']
W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; FBo = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
F = lambda p, s: ImageFont.truetype(p, max(1, int(s)))
RED = (235, 45, 45); WH = (255, 255, 255); YE = (255, 210, 60)
ease = lambda k: 1 - (1 - max(0., min(1., k))) ** 3
al = lambda c, k: c + (int(255 * max(0, min(1, k))),)
def txt(d, s, x, y, f, fill, stroke=10):
    d.text((x, y), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=(0, 0, 0, fill[3]))
def box(d, xy, fill, r=30): d.rounded_rectangle(xy, radius=r, fill=fill)

def overlay(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if t < ST[1]:
        s_ = 1 + 0.35 * math.exp(-t * 7)
        box(d, [60, 120, 1020, 560], (0, 0, 0, 175), r=40)
        txt(d, '2 BOLA', W / 2, 250, F(FB, 200 * s_), al(WH, 1), 14)
        k = ease((t - 0.5) / .3); kk = 1 + .25 * (1 - k)
        if t > 0.5:
            box(d, [110, 360, 970, 520], al(RED, k * .95))
            txt(d, 'BANKOMATNI BUZDI', W / 2, 440, F(FB, 82 * kk), al(WH, k), 0)
    if ST[1] <= t < ST[2]:
        l = t - ST[1]; k = ease(l / .25)
        txt(d, 'LEKIN...', W / 2, 250, F(FB, 120), al(YE, k), 12)
        if l > 1.3:
            k2 = ease((l - 1.3) / .25)
            txt(d, '0 $ ?', W / 2, 430, F(FB, 210 * (1 + .05 * math.sin(l * 9))), al(WH, k2), 14)
    if ST[2] - .05 < t < ST[3]:
        l = t - ST[2]; k = ease(l / .3)
        press = 1 - .08 * math.exp(-((l - 1.7) / .08) ** 2); done = l > 1.7
        bw, bh = 820 * press, 170 * press; cy = 330
        box(d, [W / 2 - bw / 2, cy - bh / 2, W / 2 + bw / 2, cy + bh / 2], al((120, 120, 120) if done else RED, k), r=44)
        txt(d, "OBUNA BO'LDINGIZ" if done else "OBUNA BO'LING", W / 2 + 45, cy, F(FB, 62 * press), al(WH, k), 0)
        bx, by = W / 2 - bw / 2 + 72, cy; sw = 12 * math.sin(l * 25) * math.exp(-(l - 1.7) * 3) if done else 0
        d.pieslice([bx - 34 + sw, by - 40, bx + 34 + sw, by + 30], 180, 360, fill=al(WH, k)); d.rectangle([bx - 34 + sw, by - 6, bx + 34 + sw, by + 22], fill=al(WH, k)); d.ellipse([bx - 9 + sw, by + 22, bx + 9 + sw, by + 40], fill=al(WH, k))
        cx = W / 2 + 200 + 200 * (1 - ease(l / 1.5)); cyy = cy + 40 + 260 * (1 - ease(l / 1.5))
        d.polygon([(cx, cyy), (cx, cyy + 90), (cx + 24, cyy + 68), (cx + 44, cyy + 110), (cx + 60, cyy + 102), (cx + 40, cyy + 62), (cx + 72, cyy + 60)], fill=al(WH, k), outline=(0, 0, 0, int(255 * k)))
    if ST[3] <= t < ST[3] + 2.2:
        l = t - ST[3]; k = ease(l / .3) * (1 - ease((l - 1.9) / .3))
        box(d, [300, 200, 780, 310], (0, 0, 0, int(190 * k)), r=40); txt(d, 'KANADA · 2014', W / 2, 255, F(FB, 60), al(YE, k), 0)
    if ST[8] <= t < ST[8] + 4.3:
        l = t - ST[8]; k = ease((l - 1.4) / .3)
        if l > 1.4:
            box(d, [90, 200, 990, 420], (0, 0, 0, int(200 * k)), r=36)
            txt(d, 'ZAVOD PAROLI =', W / 2, 262, F(FB, 64), al(WH, k), 0); txt(d, 'OCHIQ ESHIK', W / 2, 355, F(FB, 86), al(YE, k), 0)
    if t >= ST[8] + 4.3:
        l = t - ST[8] - 4.3; k = ease(l / .35); s_ = 1 + .05 * math.sin(l * 6)
        box(d, [190, 220, 890, 380], al(RED, k * .95), r=44); txt(d, "OBUNA BO'LING", W / 2, 300, F(FB, 80 * s_), al(WH, k), 0)
        box(d, [150, 405, 930, 495], (0, 0, 0, int(170 * k)), r=30); txt(d, "Do'stlaringizga yuboring", W / 2, 450, F(FB, 58), al(WH, k), 6)
        txt(d, 'Bepul ovoz sinovi: @okauka_ai_bot', W / 2, 1640, F(FBo, 40), al(YE, k), 6)
    return im

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for tt in [float(x) for x in sys.argv[2].split(',')]:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(tt), '-i', P + 'silent.mp4', '-frames:v', '1', '-vf', 'scale=1080:1920', P + 'b.png'])
            bg = Image.open(P + 'b.png').convert('RGBA'); bg.alpha_composite(overlay(tt)); bg.convert('RGB').resize((360, 640)).save(f'{P}post_{tt:05.1f}.jpg')
        sys.exit()
    N = int(TOTAL * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', P + 'silent.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-filter_complex', '[0:v]scale=1080:1920:flags=lanczos[b];[b][1:v]overlay=0:0:shortest=1,format=yuv420p[v]', '-map', '[v]', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', P + 'video_noaudio.mp4'], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(overlay(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    if not os.path.exists(P + 'mus.wav'):
        subprocess.run(['python3', '/home/user/okaukaai/tools/music_doc.py', P + 'mus.wav', str(int(TOTAL) + 2), '112', '57', 'short'], check=True)
    if not os.path.exists(P + 'sfx/click.wav'):
        subprocess.run(['python3', SK + 'sfx.py', 'all', P + 'sfx'], check=True)
    cuts = [2.25, ST[1], ST[2], ST[3], ST[4], ST[4] + 3.2, ST[5], ST[6], ST[6] + 3.6, ST[7], ST[8]]
    sfx = [(0.0, 'impact', -5), (0.02, 'riser', -12), (0.5, 'impact', -7), (ST[1] + 1.3, 'impact', -7), (ST[2] + 1.7, 'click', -5), (ST[4] + 3.5, 'impact', -8), (ST[8] + 1.4, 'impact', -4)] + [(c - 0.12, 'whoosh', -13) for c in cuts]
    ins = ['-i', P + 'video_noaudio.mp4', '-i', P + 'audio/vo.wav', '-i', P + 'mus.wav']
    fc = ['[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5,asplit[va][vk]', f'[2:a]aresample=48000,volume=0.42,afade=t=out:st={TOTAL - 1.8:.2f}:d=1.8[m0]', '[m0][vk]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=400[ma]']
    mix = ['[va]', '[ma]']; k = 3
    for tt, s, db in sfx:
        ins += ['-i', P + f'sfx/{s}.wav']; ms = max(0, int(tt * 1000))
        fc.append(f'[{k}:a]aresample=48000,volume={db}dB,adelay={ms}|{ms}[s{k}]'); mix.append(f'[s{k}]'); k += 1
    fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0,atrim=0:{TOTAL:.2f},afade=t=out:st={TOTAL - 1.0:.2f}:d=1.0,alimiter=limit=0.95[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]', '-vf', f'fade=t=out:st={TOTAL - 0.8:.2f}:d=0.8',
                    '-c:v', 'libx264', '-crf', '22', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)
    print('OK', OUT, TOTAL)
