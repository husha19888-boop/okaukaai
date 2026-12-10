#!/usr/bin/env python3
"""Vibi (ElevenLabs eleven_v4, o'zbekcha) TTS.
Foydalanish: vibi_tts.py matn.txt chiqish_raw.wav
Kalit: shu muhitda network secret (api.vibi.pro, xi-api-key) — proxy o'zi qo'yadi.
Tashqi hostda (masalan Railway) VIBI_API_KEY muhit o'zgaruvchisidan olinadi.
Ovoz: VIBI_VOICE (standart: Davronbek agoC45V78njTIxYzwmSb — foydalanuvchi tanlagan doimiy o'zbekcha erkak ovozi). 1 belgi = 1 kredit.
Chiqish kodi 3 = kredit yetmaydi (tts.sh Muxlisa'ga o'tadi)."""
import json, os, pathlib, re, subprocess, sys, tempfile, time, urllib.request, urllib.error
BASE = "https://api.vibi.pro"
# Shu sandboxda proksi kalitni qo'yadi; tashqi hostda VIBI_API_KEY beriladi.
def _toza_kalit(v):
    """Foydalanuvchi butun sarlavhani ('xi-api-key: sk_...' yoki 'Bearer sk_...')
    qo'yib yuborsa ham, faqat kalitning o'zini ajratib olamiz."""
    v = (v or "").strip().strip('"').strip("'").strip()
    # sarlavha nomi qolib ketgan bo'lsa (masalan 'xi-api-key: sk_...') — oxirgi bo'lakni olamiz
    if ":" in v:
        v = v.split(":")[-1].strip()
    # 'Bearer sk_...' yoki boshqa old qo'shimcha bo'lsa — oxirgi so'zni olamiz
    if " " in v:
        v = v.split()[-1].strip()
    return v
_VK = _toza_kalit(os.environ.get("VIBI_API_KEY", "proxy-injected"))
H = {"xi-api-key": _VK,
     "Content-Type": "application/json", "User-Agent": "curl/8.5.0"}
VOICE = os.environ.get("VIBI_VOICE", "agoC45V78njTIxYzwmSb")
MODEL = os.environ.get("VIBI_MODEL", "eleven_v4")

def req(method, path, body=None, raw=False, url=None):
    r = urllib.request.Request(url or BASE + path, data=json.dumps(body).encode() if body else None, headers=H, method=method)
    for t in range(4):
        try:
            with urllib.request.urlopen(r, timeout=120) as f:
                return f.read() if raw else json.load(f)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")[:300]
            if e.code in (402,) or "credit" in msg.lower():
                print("Vibi: kredit yetmaydi:", msg, file=sys.stderr); sys.exit(3)
            if e.code < 500 or t == 3:
                print(f"Vibi HTTP {e.code}: {msg}", file=sys.stderr); sys.exit(1)
        except urllib.error.URLError as e:
            if t == 3: print("Vibi tarmoq xatosi:", e, file=sys.stderr); sys.exit(1)
        time.sleep(5 * (t + 1))

def prep(text, lug_path):
    t = text.replace("ʻ", "'").replace("’", "'").replace("‘", "'").replace("`", "'")
    lug = []
    for ln in pathlib.Path(lug_path).read_text(encoding="utf-8").splitlines():
        if ln.strip() and not ln.startswith("#") and "\t" in ln:
            a, b = ln.split("\t", 1); lug.append((a.strip(), b.strip()))
    for a, b in sorted(lug, key=lambda x: -len(x[0])):
        t = re.sub(r"\b" + re.escape(a) + r"'(?=[a-zA-Z])", b, t, flags=re.I)
        t = re.sub(r"\b" + re.escape(a) + r"\b", b, t, flags=re.I)
    sents = [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", t) if s.strip()]
    chunks, cur = [], ""
    for s in sents:
        if cur and len(cur) + len(s) + 1 > 900: chunks.append(cur); cur = s
        else: cur = (cur + " " + s).strip()
    if cur: chunks.append(cur)
    return chunks

def main():
    src, out = sys.argv[1], sys.argv[2]
    chunks = prep(pathlib.Path(src).read_text(encoding="utf-8"), pathlib.Path(__file__).with_name("talaffuz.tsv"))
    need = sum(map(len, chunks))
    bal = req("GET", "/v1/auth/me").get("credit_balance", 0)
    print(f"Vibi: {len(chunks)} bo'lak, {need} belgi, balans {bal}", file=sys.stderr)
    if bal < need + 50:
        print("Vibi: kredit yetmaydi", file=sys.stderr); sys.exit(3)
    w = pathlib.Path(tempfile.mkdtemp())
    lst = []
    for i, c in enumerate(chunks):
        t = req("POST", f"/v1/text-to-speech/{VOICE}", {"text": c, "model_id": MODEL, "language_code": "uz",
                                                       "voice_settings": {"stability": 0.5, "speed": 1.0}})
        tid = t.get("id") or t.get("task_id")
        for _ in range(200):
            d = req("GET", f"/v1/history/{tid}")
            if d["status"] in ("completed", "failed"): break
            time.sleep(3)
        if d["status"] != "completed":
            print("Vibi vazifa xatosi:", d.get("error"), file=sys.stderr); sys.exit(1)
        mp3 = w / f"c{i:04d}.mp3"; mp3.write_bytes(req("GET", "", raw=True, url=d["result"]["audio_url"]))
        wav = w / f"c{i:04d}.wav"; gap = w / f"g{i:04d}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", "44100", "-ac", "1", str(wav)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.35", str(gap)], check=True)
        lst += [f"file '{wav}'", f"file '{gap}'"]
    (w / "list.txt").write_text("\n".join(lst))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(w / "list.txt"),
                    "-af", "silenceremove=start_periods=1:start_threshold=-50dB", "-c:a", "pcm_s16le", out], check=True)
    print(f"Vibi: tayyor {out}", file=sys.stderr)

main()
