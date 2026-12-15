#!/usr/bin/env python3
"""O'zimiz yaratadigan montaj tovushlari (litsenziya muammosiz): whoosh, impact, riser, click, glitch, swoosh_rev.
python3 sfx.py all  OUTDIR     -> hammasini yasaydi (48 kHz, mono wav)
python3 sfx.py whoosh out.wav [soniya]
"""
import sys, numpy as np, soundfile as sf
SR = 48000
rng = np.random.default_rng(3)

def env(n, a, r):
    e = np.ones(n); ai = int(a * SR); ri = int(r * SR)
    e[:ai] = np.linspace(0, 1, ai) ** 2
    e[-ri:] *= np.linspace(1, 0, ri) ** 2
    return e

def bandsweep(noise, f0, f1):
    # oddiy rezonans filtr bilan chastota siljishi (whoosh)
    n = len(noise); out = np.zeros(n); y1 = y2 = 0.0
    for i in range(n):
        f = f0 * (f1 / f0) ** (i / n); w = 2 * np.pi * f / SR; q = 2.5
        a = np.sin(w) / (2 * q); b0 = a; a0 = 1 + a; a1 = -2 * np.cos(w); a2 = 1 - a
        y = (b0 * noise[i] - a1 * y1 - a2 * y2) / a0
        y2, y1 = y1, y; out[i] = y
    return out

def norm(x, peak=0.9): return x / (np.abs(x).max() + 1e-9) * peak

def whoosh(d=0.45):
    n = int(d * SR); x = bandsweep(rng.standard_normal(n), 300, 4000)
    return norm(x * np.sin(np.linspace(0, np.pi, n)) ** 1.5)

def swoosh_rev(d=0.6):
    return whoosh(d)[::-1]

def impact(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (55 * t + 40 * (1 - np.exp(-t * 18)) / 18)) * np.exp(-t * 5)
    hit = rng.standard_normal(n) * np.exp(-t * 40) * 0.6
    return norm(np.tanh((boom + hit) * 2.5))

def riser(d=2.0):
    n = int(d * SR); t = np.arange(n) / SR
    f = 200 * (8 ** (t / d)); tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    nz = bandsweep(rng.standard_normal(n), 500, 9000) * 0.5
    return norm((tone * 0.5 + nz) * (t / d) ** 2)

def click(d=0.05):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120))

def glitch(d=0.3):
    n = int(d * SR); x = np.zeros(n); i = 0
    while i < n:
        L = int(rng.integers(300, 2500)); seg = rng.standard_normal(L) if rng.random() < .5 else np.sign(np.sin(np.arange(L) * rng.uniform(.05, .4)))
        x[i:i + L] = seg[: max(0, min(L, n - i))] * rng.uniform(.3, 1); i += L + int(rng.integers(0, 1500))
    return norm(x * env(n, .005, .05)) * 0.7

FX = dict(whoosh=whoosh, swoosh_rev=swoosh_rev, impact=impact, riser=riser, click=click, glitch=glitch)

if __name__ == "__main__":
    if sys.argv[1] == "all":
        import os; os.makedirs(sys.argv[2], exist_ok=True)
        for k, f in FX.items(): sf.write(f"{sys.argv[2]}/{k}.wav", f(), SR)
        print("tayyor:", ", ".join(FX))
    else:
        d = [float(sys.argv[3])] if len(sys.argv) > 3 else []
        sf.write(sys.argv[2], FX[sys.argv[1]](*d), SR)
