#!/usr/bin/env python3
"""Plan + ovoz + musiqa + render + yig'ish. Ishga tushirish: python3 build.py"""
import json, os, re, subprocess, sys, math
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from scenes import S

PRE, POST, CH_EXTRA = 0.35, 0.55, 0.6
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

# subtitrda TTS talaffuzi o'rniga to'g'ri yozuv (scenes.SUB_FIX bilan to'ldirish mumkin)
import scenes as _sc
SUB_FIX = {"Sert": "CERT", "Vonnakray": "WannaCry", "Kod Red": "Code Red", "Slemmer": "Slammer",
           "Uay Kombinator": "Y Combinator", "Pyordyu": "Purdue", "«vorm»": "«worm»"}
SUB_FIX.update(getattr(_sc, "SUB_FIX", {}))
def disp(s):
    for a, b2 in SUB_FIX.items(): s = s.replace(a, b2)
    return s

def split_subs(text):
    out = []
    for s in re.split(r"(?<=[.!?])\s+", text.strip()):
        if len(s) <= 95: out.append(s); continue
        parts, cur = re.split(r"(?<=[,:—;])\s+", s), ""
        for p in parts:
            if cur and len(cur) + len(p) > 95: out.append(cur); cur = p
            else: cur = (cur + " " + p).strip()
        if cur: out.append(cur)
    return out

plan, t, chapter = [], 0.0, ""
for i, s in enumerate(S):
    vd = dur(f"tts/{i:03d}.wav")
    d = PRE + vd + POST + (CH_EXTRA if s["v"] in ("chapter", "title") else 0)
    if s["v"] == "chapter": chapter = f'{s["p"]["n"]} · {s["p"]["title"]}'
    subs, parts = [], split_subs(s["t"])
    tot = sum(len(p) for p in parts); c = PRE
    for p in parts:
        L = vd * len(p) / tot; subs.append([round(c, 2), round(c + L, 2), disp(p)]); c += L
    plan.append(dict(i=i, start=round(t, 3), dur=round(d, 3), vdur=vd, chapter=chapter, subs=subs, v=s["v"]))
    t += d
total = t
json.dump(plan, open("plan.json", "w"), ensure_ascii=False, indent=0)
print(f"jami {total/60:.1f} daqiqa, {len(plan)} sahna", flush=True)

# ---- ovoz trek: har sahna ovozini o'z vaqtiga qo'yish ----
inputs, filt = [], []
for k, sc in enumerate(plan):
    inputs += ["-i", f"tts/{sc['i']:03d}.wav"]
    ms = int((sc["start"] + PRE) * 1000); filt.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms}[a{k}]")
filt.append("".join(f"[a{k}]" for k in range(len(plan))) + f"amix=inputs={len(plan)}:normalize=0,apad,atrim=0:{total:.3f}[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[v]", "-ac", "1", "-ar", "44100", "voice.wav"], check=True)

# ---- o'zimiz yaratgan fon musiqasi (qorong'i ambient) + o'tish effektlari ----
T = f"{total + 1:.2f}"
subprocess.run(["/home/user/voice/cbvenv/bin/python", "/home/user/okaukaai/tools/music_doc.py", "music_raw.wav", T, "84", str(len(S))], check=True)
# chapter/title boshida "whoosh"
wh = [sc for sc in plan if sc["v"] in ("chapter", "title", "big")]
inputs, filt = ["-i", "music_raw.wav"], []
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.9:c=pink:a=0.5",
                "-af", "highpass=f=400,lowpass=f=5000,afade=t=in:d=0.5,afade=t=out:st=0.5:d=0.4,volume=0.5", "-ac", "1", "-ar", "44100", "whoosh.wav"], check=True)
for k, sc in enumerate(wh):
    inputs += ["-i", "whoosh.wav"]; ms = max(0, int((sc["start"] - 0.25) * 1000))
    filt.append(f"[{k+1}:a]adelay={ms}|{ms},volume={0.9 if sc['v']!='big' else 0.45}[w{k}]")
filt.append("[0:a]" + "".join(f"[w{k}]" for k in range(len(wh))) + f"amix=inputs={len(wh)+1}:normalize=0[m]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[m]", "music.wav"], check=True)
# ovoz ustida musiqani pasaytirish (ducking) + yakuniy loudness
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voice.wav", "-i", "music.wav", "-filter_complex",
                "[0:a]aformat=channel_layouts=stereo,asplit[v1][v2];[1:a]volume=0.27[mu];[mu][v1]sidechaincompress=threshold=0.05:ratio=4:attack=30:release=500:makeup=1[duck];"
                "[v2][duck]amix=inputs=2:normalize=0,afade=t=out:st=%.2f:d=2,loudnorm=I=-14:TP=-1.5:LRA=9[o]" % (total - 2),
                "-map", "[o]", "-ar", "48000", "-ac", "2", "mix.wav"], check=True)
print("audio tayyor", flush=True)

# ---- video render (parallel) ----
def job(i):
    return subprocess.run([sys.executable, "render.py", "plan.json", str(i)], capture_output=True, text=True).returncode
todo = [sc["i"] for sc in plan if not os.path.exists(f"seg/{sc['i']:03d}.mp4")]
todo.sort(key=lambda i: -plan[i]["dur"])
with ProcessPoolExecutor(4) as ex:
    for i, rc in zip(todo, ex.map(job, todo)):
        if rc: print("render xato", i, flush=True)
open("seg/list.txt", "w").write("".join(f"file '{sc['i']:03d}.mp4'\n" for sc in plan))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/list.txt", "-c", "copy", "video_only.mp4"], check=True)
out = sys.argv[1] if len(sys.argv) > 1 else "film.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "video_only.mp4", "-i", "mix.wav", "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "650k", "-bufsize", "1300k", "-tune", "stillimage",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", out], check=True)
print("TAYYOR", out, f"{os.path.getsize(out)/1e6:.1f} MB", flush=True)
