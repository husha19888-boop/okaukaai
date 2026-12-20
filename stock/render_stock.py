# Stok uchun original motion-grafika (100% kod bilan chizilgan, begona kadr/logotip yo'q).
# Foydalanish: python3 stock/render_stock.py OUT_DIR [nomlar,...]
# Har klip 1920x1080, 30 fps, 12 s, ideal loop (barcha harakat 2*pi*t/T davriy).
import sys, os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, T = 1920, 1080, 30, 12.0
N = int(FPS * T)
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
TAU = 2 * math.pi


def bg(c1, c2):
    y = np.linspace(0, 1, H)[:, None, None]
    g = (np.array(c1) * (1 - y) + np.array(c2) * y) * np.ones((1, W, 1))
    return Image.fromarray(g.astype(np.uint8), 'RGB')


def glow(im, r=8):
    b = im.filter(ImageFilter.GaussianBlur(r))
    return Image.fromarray(np.clip(np.asarray(im, np.int16) + np.asarray(b, np.int16), 0, 255).astype(np.uint8))


R = np.random.default_rng(7)


# 1) ikkilik kod oqimi (ko'k)
def binary_rain():
    base = bg((2, 8, 20), (0, 20, 40)); f = ImageFont.truetype(MONO, 26)
    cols = W // 28; speed = R.integers(1, 4, cols); off = R.random(cols) * H; chars = R.integers(0, 2, (cols, 60))
    def fr(i):
        p = i / N; im = base.copy(); d = ImageDraw.Draw(im)
        for c in range(cols):
            y0 = (off[c] + p * H * speed[c]) % H
            for k in range(22):
                y = (y0 - k * 30) % H; a = max(0, 255 - k * 12)
                d.text((c * 28 + 4, y), str(chars[c, (k + int(p * 60 * speed[c])) % 60]), font=f, fill=(40, 160 + a // 3, 255, ) if k else (220, 250, 255))
        return glow(im, 6)
    return fr


# 2) aylanayotgan nuqtali globus + tarmoq
def network_globe():
    base = bg((3, 6, 18), (8, 16, 40)); n = 900
    u = R.random(n) * TAU; v = np.arccos(R.random(n) * 2 - 1)
    links = R.integers(0, n, (140, 2))
    def fr(i):
        a = TAU * i / N; im = base.copy(); d = ImageDraw.Draw(im)
        x = np.sin(v) * np.cos(u + a); y = np.cos(v); z = np.sin(v) * np.sin(u + a)
        px = W / 2 + 420 * x; py = H / 2 + 420 * y * 0.98
        for (p, q) in links:
            if z[p] > 0 and z[q] > 0 and abs(px[p] - px[q]) < 300:
                d.line([(px[p], py[p]), (px[q], py[q])], fill=(40, 120, 200), width=1)
        for k in range(n):
            s = 2 + 2 * (z[k] > 0); c = (90, 200, 255) if z[k] > 0 else (30, 60, 100)
            d.ellipse([px[k] - s, py[k] - s, px[k] + s, py[k] + s], fill=c)
        d.ellipse([W / 2 - 430, H / 2 - 430, W / 2 + 430, H / 2 + 430], outline=(40, 110, 180), width=2)
        return glow(im, 10)
    return fr


# 3) kiber HUD halqalari
def hud_rings():
    base = bg((2, 10, 16), (2, 20, 28)); f = ImageFont.truetype(MONO, 22)
    def fr(i):
        a = 360 * i / N; im = base.copy(); d = ImageDraw.Draw(im); cx, cy = W / 2, H / 2
        for k, (r, w, sp, seg) in enumerate([(380, 6, 1, 6), (320, 3, -2, 24), (260, 10, 1, 3), (200, 2, 3, 40), (140, 5, -1, 8)]):
            for s in range(seg):
                st = a * sp + s * 360 / seg
                d.arc([cx - r, cy - r, cx + r, cy + r], st, st + 360 / seg * .6, fill=(0, 220, 200), width=w)
        for k in range(60):
            ang = TAU * k / 60; r1 = 420; r2 = 440 if k % 5 else 460
            d.line([(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)), (cx + r2 * math.cos(ang), cy + r2 * math.sin(ang))], fill=(0, 160, 150), width=2)
        sa = TAU * i / N; d.line([(cx, cy), (cx + 380 * math.cos(sa), cy + 380 * math.sin(sa))], fill=(120, 255, 230), width=3)
        for k in range(8):
            val = int(5000 + 4999 * math.sin(TAU * i / N * (k % 3 + 1) + k))
            d.text((120, 200 + k * 60), f'SYS-{k:02d}  {val:04d}', font=f, fill=(0, 200, 180))
            d.text((W - 380, 200 + k * 60), f'NODE {k:02d}  {"OK" if (i // 15 + k) % 5 else "--"}', font=f, fill=(0, 200, 180))
        return glow(im, 8)
    return fr


# 4) oqim maydonidagi zarrachalar
def particles_flow():
    base = bg((6, 2, 18), (20, 4, 40)); n = 1400
    x0 = R.random(n) * W; y0 = R.random(n) * H; ph = R.random(n) * TAU; amp = 40 + R.random(n) * 120
    def fr(i):
        a = TAU * i / N; im = base.copy(); d = ImageDraw.Draw(im)
        x = (x0 + W * i / N) % W; y = y0 + amp * np.sin(a * 2 + ph + x / 300)
        for k in range(n):
            s = 1.5 + (k % 3); c = (180, 80 + k % 120, 255)
            d.ellipse([x[k] - s, y[k] - s, x[k] + s, y[k] + s], fill=c)
        return glow(im, 7)
    return fr


# 5) neon to'lqin chiziqlari
def neon_waves():
    base = bg((4, 2, 12), (10, 4, 26)); xs = np.linspace(0, W, 240)
    def fr(i):
        a = TAU * i / N; im = base.copy(); d = ImageDraw.Draw(im)
        for k in range(14):
            y = H / 2 + (k - 7) * 34 + 120 * np.sin(xs / 260 + a + k * .35) * np.sin(a + k * .2)
            c = (int(255 * (k / 14)), 60, int(255 * (1 - k / 14)))
            d.line(list(zip(xs, y)), fill=c, width=3)
        return glow(im, 12)
    return fr


# 6) gorizontal ma'lumot oqimi
def data_stream():
    base = bg((2, 6, 14), (4, 12, 24)); rows = 36
    L = R.integers(40, 400, (rows, 12)); G = R.integers(20, 160, (rows, 12)); sp = R.integers(1, 4, rows)
    def fr(i):
        p = i / N; im = base.copy(); d = ImageDraw.Draw(im)
        for r in range(rows):
            y = 20 + r * 29; tot = int(L[r].sum() + G[r].sum()); x = -(p * tot * sp[r]) % tot - tot
            while x < W:
                for k in range(12):
                    if x + L[r, k] > 0 and x < W:
                        c = (40, 140, 255) if (r + k) % 7 else (255, 90, 90)
                        d.rectangle([x, y, x + L[r, k], y + 10], fill=c)
                    x += L[r, k] + G[r, k]
        return glow(im, 5)
    return fr


# 7) olti burchakli to'r pulsi
def hex_grid():
    base = bg((2, 10, 14), (2, 18, 22)); s = 46; pts = []
    for r in range(-1, int(H / (s * 1.5)) + 2):
        for c in range(-1, int(W / (s * 1.732)) + 2):
            pts.append((c * s * 1.732 + (r % 2) * s * .866, r * s * 1.5))
    def fr(i):
        a = TAU * i / N; im = base.copy(); d = ImageDraw.Draw(im)
        for (x, y) in pts:
            dist = math.hypot(x - W / 2, y - H / 2)
            v = (math.sin(dist / 90 - a * 2) + 1) / 2
            poly = [(x + s * .95 * math.cos(TAU * k / 6 + TAU / 12), y + s * .95 * math.sin(TAU * k / 6 + TAU / 12)) for k in range(6)]
            d.polygon(poly, outline=(0, int(80 + 170 * v), int(90 + 150 * v)), fill=(0, int(30 * v), int(40 * v)))
        return glow(im, 6)
    return fr


# 8) qulf + qalqon, skaner chizig'i
def lock_shield():
    base = bg((2, 8, 20), (4, 16, 36))
    def fr(i):
        a = TAU * i / N; im = base.copy(); d = ImageDraw.Draw(im); cx, cy = W / 2, H / 2 + 20
        sh = [(cx, cy - 320), (cx + 260, cy - 220), (cx + 240, cy + 80), (cx, cy + 300), (cx - 240, cy + 80), (cx - 260, cy - 220)]
        d.polygon(sh, outline=(0, 200, 255), fill=(0, 30, 60)); d.line(sh + [sh[0]], fill=(0, 200, 255), width=6)
        d.arc([cx - 80, cy - 170, cx + 80, cy - 10], 180, 360, fill=(200, 240, 255), width=22)
        d.rounded_rectangle([cx - 120, cy - 90, cx + 120, cy + 110], radius=20, fill=(200, 240, 255))
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(0, 40, 80)); d.rectangle([cx - 8, cy, cx + 8, cy + 60], fill=(0, 40, 80))
        sy = cy - 330 + 660 * (math.sin(a) + 1) / 2
        d.rectangle([cx - 400, sy - 2, cx + 400, sy + 2], fill=(120, 255, 200))
        for k in range(3):
            r = 360 + ((i / N * 3 + k / 3) % 1) * 300
            c = int(160 * (1 - (r - 360) / 300)); d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, c, c + 20), width=3)
        return glow(im, 10)
    return fr


# 9) qishki abstrakt bokeh (mavsumiy)
def winter_bokeh():
    base = bg((6, 16, 40), (24, 40, 80)); n = 260
    x0 = R.random(n) * W; y0 = R.random(n) * H; sz = R.random(n) ** 2 * 26 + 2; sp = R.integers(1, 3, n); sw = R.random(n) * TAU
    def fr(i):
        p = i / N; im = base.copy(); d = ImageDraw.Draw(im, 'RGBA')
        for k in range(n):
            y = (y0[k] + p * (H + 60) * sp[k]) % (H + 60) - 30; x = x0[k] + 30 * math.sin(TAU * p * sp[k] + sw[k])
            a = 90 if sz[k] > 14 else 220
            d.ellipse([x - sz[k], y - sz[k], x + sz[k], y + sz[k]], fill=(230, 240, 255, a))
        return glow(im, 6)
    return fr


# 10) raqamli glitch bloklari
def glitch_blocks():
    base = bg((4, 4, 10), (10, 10, 20)); seq = R.integers(0, 1 << 30, 60)
    def fr(i):
        im = base.copy(); d = ImageDraw.Draw(im); rr = np.random.default_rng(int(seq[(i // 3) % 60]))
        for _ in range(40):
            x = rr.integers(0, W); y = rr.integers(0, H); w = rr.integers(40, 600); h = rr.integers(4, 60)
            c = [(255, 40, 80), (40, 220, 255), (240, 240, 240), (120, 60, 255)][rr.integers(0, 4)]
            d.rectangle([x, y, x + w, y + h], fill=c)
        for y in range(0, H, 4): d.line([(0, y), (W, y)], fill=(0, 0, 0), width=1)
        return im
    return fr


ALL = {f.__name__: f for f in [binary_rain, network_globe, hud_rings, particles_flow, neon_waves, data_stream, hex_grid, lock_shield, winter_bokeh, glitch_blocks]}

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    names = sys.argv[2].split(',') if len(sys.argv) > 2 else list(ALL)
    for nm in names:
        fr = ALL[nm]()
        if len(sys.argv) > 3 and sys.argv[3] == 'still':
            fr(N // 3).resize((480, 270)).save(f'{out}/{nm}.jpg'); continue
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{nm}.mp4'], stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(fr(i).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); print('OK', nm, flush=True)
