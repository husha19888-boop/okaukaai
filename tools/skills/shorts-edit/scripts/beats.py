#!/usr/bin/env python3
"""Musiqa ritmini topish -> kesish nuqtalari (beat-sync montaj).
python3 beats.py music.wav [har_nechta_beatda=2] [boshlanish=0]
Chiqish: BPM, beat vaqtlari va tavsiya etilgan klip davomiyliklari (edl.json "dur" uchun).
"""
import sys, numpy as np
f = sys.argv[1]; every = int(sys.argv[2]) if len(sys.argv) > 2 else 2; t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0
try:
    import librosa
    y, sr = librosa.load(f, sr=22050, mono=True)
    tempo, bt = librosa.beat.beat_track(y=y, sr=sr, units="time")
    beats = [float(b) for b in bt]; bpm = float(np.atleast_1d(tempo)[0])
except ImportError:  # zaxira: energiya cho'qqilari
    import soundfile as sf
    y, sr = sf.read(f); y = y.mean(1) if y.ndim > 1 else y
    hop = 512; e = np.array([np.sum(y[i:i + hop] ** 2) for i in range(0, len(y) - hop, hop)])
    on = np.maximum(0, np.diff(e)); thr = on.mean() + on.std()
    beats, last = [], -1
    for i, v in enumerate(on):
        t = i * hop / sr
        if v > thr and t - last > 0.25: beats.append(t); last = t
    bpm = 60 / np.median(np.diff(beats)) if len(beats) > 2 else 0
beats = [b for b in beats if b >= t0]
cuts = beats[::every]
print(f"BPM ~ {bpm:.1f}; {len(beats)} beat")
print("kesishlar:", ", ".join(f"{c:.2f}" for c in cuts))
print("klip davomiyliklari:", ", ".join(f"{b - a:.2f}" for a, b in zip(cuts, cuts[1:])))
