#!/usr/bin/env python3
"""Shorts/Reels montaj dvigateli: JSON montaj ro'yxati -> 1080x1920 video (ffmpeg).

python3 edit.py edl.json out.mp4

edl.json:
{
  "fps": 30, "grade": "punchy",            # punchy | teal_orange | cyber | warm | bw | none
  "music": "mus.wav", "music_db": -14,      # ixtiyoriy
  "voice": "vo.wav", "voice_delay": 0.3,    # ixtiyoriy (musiqa avtomatik duck qilinadi)
  "sfx_dir": "sfx",                         # sfx.py all sfx  (o'tishlarga avtomatik whoosh/impact)
  "clips": [
    {"src": "a.mp4", "in": 3.0, "dur": 2.0, "speed": 1.0,
     "move": "punch",          # none | punch | slowzoom | zoomout | shake | kb_left | kb_right (rasm uchun ham)
     "focus": [0.5, 0.5],      # 16:9 manbadan 9:16 kesishda markaz (x,y 0..1)
     "trans": "whip_left",     # KEYINGI klipga o'tish: cut | fade | dissolve | whip_left | whip_right |
                               #   whip_up | zoom_in | flash | glitch | circle | pixel | blur | slide_left | dip_black
     "tdur": 0.25, "sfx": "auto"},     # auto | none | whoosh | impact | glitch | riser | click
    {"src": "rasm.jpg", "dur": 2.5, "move": "kb_left"}
  ]
}
"""
import json, os, subprocess, sys

W, H = 1080, 1920
XF = {  # bizning nom -> ffmpeg xfade
    "fade": "fade", "dissolve": "dissolve", "whip_left": "smoothleft", "whip_right": "smoothright",
    "whip_up": "smoothup", "zoom_in": "zoomin", "flash": "fadewhite", "circle": "circleopen",
    "pixel": "pixelize", "blur": "hblur", "slide_left": "slideleft", "dip_black": "fadeblack",
    "glitch": "hlslice",
}
AUTO_SFX = {"whip_left": "whoosh", "whip_right": "whoosh", "whip_up": "whoosh", "slide_left": "whoosh",
            "zoom_in": "swoosh_rev", "flash": "impact", "glitch": "glitch", "pixel": "glitch",
            "circle": "whoosh", "cut": None, "fade": None, "dissolve": None, "blur": "whoosh", "dip_black": None}
GRADE = {
    "none": "null",
    "punchy": "eq=contrast=1.12:saturation=1.25:brightness=0.01,unsharp=5:5:0.6",
    "teal_orange": "colorbalance=rs=0.06:bs=-0.06:rh=-0.04:bh=0.06,eq=contrast=1.1:saturation=1.15",
    "cyber": "colorbalance=rs=-0.05:gs=0.02:bs=0.12:rh=0.05:bh=0.08,eq=contrast=1.18:saturation=1.1:gamma=0.95",
    "warm": "colorbalance=rs=0.08:gs=0.03:bs=-0.06,eq=saturation=1.1",
    "bw": "hue=s=0,eq=contrast=1.25",
}
IMG = (".jpg", ".jpeg", ".png", ".webp")


def clip_filter(i, c, fps):
    d, sp = float(c["dur"]), float(c.get("speed", 1.0))
    fx, fy = c.get("focus", [0.5, 0.5])
    mv = c.get("move", "none")
    is_img = c["src"].lower().endswith(IMG)
    big = 1.18 if mv != "none" else 1.0
    BW, BH = int(W * big) // 2 * 2, int(H * big) // 2 * 2
    chain = []
    if not is_img:
        s0 = float(c.get("in", 0))
        chain.append(f"trim=start={s0}:duration={d * sp},setpts=(PTS-STARTPTS)/{sp}")
    else:
        chain.append(f"loop=loop=-1:size=1:start=0,trim=duration={d},setpts=PTS-STARTPTS")
    chain.append(f"fps={fps}")
    # 9:16 "cover" kesish (fokus nuqta bo'yicha)
    chain.append(f"scale={BW}:{BH}:force_original_aspect_ratio=increase")
    chain.append(f"crop={BW}:{BH}:(iw-{BW})*{fx}:(ih-{BH})*{fy}")
    # harakat
    if mv == "punch":      # 1.15 -> 1.0 tez "zarba" + keyin juda sekin yaqinlashish
        z = "(1+0.15*exp(-t*7)+0.02*t/%.3f)" % d
    elif mv == "slowzoom":
        z = "(1+0.08*t/%.3f)" % d
    elif mv == "zoomout":
        z = "(1.12-0.10*t/%.3f)" % d
    else:
        z = "1"
    if mv in ("punch", "slowzoom", "zoomout"):
        chain.append(f"scale=w='{W}*{z}':h='{H}*{z}':eval=frame,crop={W}:{H}")
    elif mv == "shake":
        chain.append(f"crop={W}:{H}:x='(iw-{W})/2+18*sin(t*41)*exp(-t*2)':y='(ih-{H})/2+14*sin(t*53)*exp(-t*2)'")
    elif mv in ("kb_left", "kb_right"):
        sgn = 1 if mv == "kb_left" else -1   # ffmpeg ifodasi "+-(" ni tushunmaydi -> ko'paytuvchi
        chain.append(f"crop={W}:{H}:x='(iw-{W})/2*(1+({sgn})*(1-2*t/{d}))':y='(ih-{H})/2'")
    else:
        chain.append(f"scale={W}:{H}")
    chain.append("setsar=1,format=yuv420p")
    return f"[{i}:v]" + ",".join(chain) + f"[v{i}]"


def build(edl, out):
    fps = edl.get("fps", 30); clips = edl["clips"]
    inputs, fc = [], []
    for c in clips:
        inputs += ["-i", c["src"]]
    for i, c in enumerate(clips):
        fc.append(clip_filter(i, c, fps))
    # o'tishlar zanjiri
    cur, t_end, sfx_marks = "[v0]", float(clips[0]["dur"]), []
    for i in range(1, len(clips)):
        prev = clips[i - 1]; tr = prev.get("trans", "cut"); td = float(prev.get("tdur", 0.25))
        if tr == "cut" or tr not in XF:
            fc.append(f"{cur}[v{i}]concat=n=2:v=1:a=0[x{i}]")
            mark = t_end
            t_end += float(clips[i]["dur"])
        else:
            off = t_end - td
            fc.append(f"{cur}[v{i}]xfade=transition={XF[tr]}:duration={td}:offset={off:.3f}[x{i}]")
            mark = off
            t_end = off + float(clips[i]["dur"])
        s = prev.get("sfx", "auto"); s = AUTO_SFX.get(tr) if s == "auto" else (None if s == "none" else s)
        if s: sfx_marks.append((max(0, mark - (0.12 if s in ("whoosh", "swoosh_rev") else 0)), s))
        cur = f"[x{i}]"
    fc.append(f"{cur}{GRADE.get(edl.get('grade', 'punchy'), 'null')},fade=t=out:st={t_end - 0.4:.3f}:d=0.4[vout]")
    # audio
    a_in, mix = [], []
    k = len(clips)
    if edl.get("voice"):
        inputs += ["-i", edl["voice"]]; dl = int(edl.get("voice_delay", 0.3) * 1000)
        fc.append(f"[{k}:a]aresample=48000,adelay={dl}|{dl},apad,loudnorm=I=-16:TP=-1.5,asplit[va][vk]"); k += 1
        mix.append("[va]")
    if edl.get("music"):
        inputs += ["-i", edl["music"]]
        m = f"[{k}:a]aresample=48000,volume={edl.get('music_db', -14)}dB,afade=t=out:st={t_end - 1:.2f}:d=1"; k += 1
        if edl.get("voice"):
            fc.append(m + "[mraw]"); fc.append("[mraw][vk]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=400[ma]")
        else:
            fc.append(m + "[ma]")
        mix.append("[ma]")
    elif edl.get("voice"):
        fc.append("[vk]anullsink")
    sd = edl.get("sfx_dir")
    for t, s in sfx_marks:
        f = os.path.join(sd or "", s + ".wav")
        if not sd or not os.path.exists(f): continue
        inputs += ["-i", f]; ms = int(t * 1000)
        fc.append(f"[{k}:a]aresample=48000,volume=-9dB,adelay={ms}|{ms}[s{k}]"); mix.append(f"[s{k}]"); k += 1
    if mix:
        fc.append("".join(mix) + f"amix=inputs={len(mix)}:duration=longest:normalize=0,atrim=0:{t_end:.3f},alimiter=limit=0.95[aout]")
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]"]
    if mix: cmd += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-crf", "21", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p",
            "-r", str(fps), "-t", f"{t_end:.3f}", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(f"tayyor: {out}  ({t_end:.2f} s, {len(clips)} klip, {len(sfx_marks)} sfx)")


if __name__ == "__main__":
    build(json.load(open(sys.argv[1])), sys.argv[2])
