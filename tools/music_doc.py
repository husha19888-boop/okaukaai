#!/usr/bin/env python3
"""O'zimiz yaratgan hujjatli film fon musiqasi (mualliflik huquqi muammosiz).
Telefon dinamigida ham eshitiladi: o'rta chastotali pad, arpedjio, yumshoq ritm.
Foydalanish: python music_doc.py chiqish.wav davomiylik_soniya [bpm] [seed]
"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

out, dur = sys.argv[1], float(sys.argv[2])
bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 84
rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
SHORT = len(sys.argv) > 5 and sys.argv[5] == "short"  # Shorts: intro yo'q, ritm 1-soniyadan
SR = 44100; N = int(dur * SR); t = np.arange(N) / SR
beat = 60 / bpm; bar = beat * 4

def note(m): return 440.0 * 2 ** ((m - 69) / 12)
# qorong'i, sirli progressiya: Am - F - Dm - E  (har biri 2 takt)
CH = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]
BASS = [45, 41, 38, 40]

def lp(x, fc): return sosfilt(butter(2, fc, "low", fs=SR, output="sos"), x)
def hp(x, fc): return sosfilt(butter(2, fc, "high", fs=SR, output="sos"), x)

mix = np.zeros(N, np.float32)
seg = bar * 2
for k in range(int(dur / seg) + 1):
    s0 = int(k * seg * SR); s1 = min(N, int((k + 1) * seg * SR) + int(0.4 * SR))
    if s0 >= N: break
    tt = np.arange(s1 - s0) / SR; ch = CH[k % 4]
    env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, (seg + 0.4 - tt) / 0.8))
    pad = sum(np.sin(2 * np.pi * note(m) * tt + 0.3 * np.sin(2 * np.pi * 0.2 * tt)) +
              0.35 * np.sin(2 * np.pi * 2 * note(m) * tt * 1.003) +
              0.25 * np.sin(2 * np.pi * note(m + 12) * tt * 0.997) for m in ch)
    mix[s0:s1] += (0.06 * env * pad).astype(np.float32)
    b = BASS[k % 4]
    bs = np.sin(2 * np.pi * note(b) * tt) + 0.5 * np.sin(2 * np.pi * note(b + 12) * tt)
    mix[s0:s1] += (0.07 * env * bs).astype(np.float32)

# arpedjio (8-lik notalar), 16 taktdan keyin kiradi, ba'zi joylarda tinadi
step = beat / 2; L = int(0.45 * SR); te = np.arange(L) / SR
pl_env = np.exp(-te * 7)
for k in range(int(dur / step)):
    tk = k * step; seg_i = int(tk / seg)
    if (not SHORT and tk < bar * 4) or (seg_i % 8) in (6,): continue
    ch = CH[seg_i % 4]; m = ch[[0, 1, 2, 1, 0, 2, 1, 2][k % 8]] + 12
    s0 = int(tk * SR); s1 = min(N, s0 + L)
    tone = (np.sin(2 * np.pi * note(m) * te) + 0.3 * np.sin(2 * np.pi * 2 * note(m) * te)) * pl_env
    mix[s0:s1] += (0.045 * tone[: s1 - s0]).astype(np.float32)

# yumshoq ritm: past "puls" va soat tiqillashi
kick_t = np.arange(int(0.35 * SR)) / SR
kick = np.sin(2 * np.pi * (55 + 60 * np.exp(-kick_t * 30)) * kick_t) * np.exp(-kick_t * 9)
tick = hp(rng.standard_normal(int(0.03 * SR)), 5000) * np.exp(-np.arange(int(0.03 * SR)) / SR * 150)
for k in range(int(dur / beat)):
    tk = k * beat; s0 = int(tk * SR)
    if not SHORT and tk < bar * 8: continue
    if k % 4 in (0, 2):
        s1 = min(N, s0 + len(kick)); mix[s0:s1] += (0.10 * kick[: s1 - s0]).astype(np.float32)
    s1 = min(N, s0 + len(tick)); mix[s0:s1] += (0.035 * tick[: s1 - s0]).astype(np.float32)

# havo (filtrlangan shovqin) va umumiy tembr
air = lp(hp(rng.standard_normal(N), 1500), 6000) * 0.008
mix = mix + air.astype(np.float32)
mix = hp(mix, 60)
fade = int((0.05 if SHORT else 3) * SR); mix[:fade] *= np.linspace(0, 1, fade); mix[-fade:] *= np.linspace(1, 0, fade)
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.8
st = np.stack([mix, np.roll(mix, int(0.012 * SR))], 1)  # yengil stereo kenglik
sf.write(out, st, SR)
print("musiqa:", out, round(dur, 1), "s")
