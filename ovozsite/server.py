#!/usr/bin/env python3
"""OKA-UKA AI — Ovoz ilovasi MVP backend.

Matn -> ovoz (o'zbekcha). 2 doimiy ovoz:
  - voice="ayol"  -> Muxlisa speaker 0 (Maftuna, ayol)
  - voice="erkak" -> Muxlisa speaker 1 (Asomiddin, erkak)

Hech qanday tashqi kutubxona kerak emas (Python standart http.server).
TTS kaliti muhit (network secret, service.muxlisa.uz) orqali — proxy o'zi qo'yadi.
Ishga tushirish:  python3 server.py [PORT]   (standart 8787)
Muhit:
  TTS_SCRIPT  — muxlisa_tts.sh yo'li (standart: ../tools/muxlisa_tts.sh)
  MAX_CHARS   — bir so'rovdagi eng ko'p belgi (standart 600)
"""
import json, os, pathlib, subprocess, sys, tempfile, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
TTS_SCRIPT = pathlib.Path(os.environ.get("TTS_SCRIPT", HERE.parent / "tools" / "muxlisa_tts.sh"))
INDEX = HERE / "index.html"
MAX_CHARS = int(os.environ.get("MAX_CHARS", "600"))
VOICE_SPEAKER = {"ayol": "0", "erkak": "1"}  # Muxlisa speaker raqami

# oddiy xotira-ichi tezlik cheklovi: IP -> [vaqtlar]
_hits = {}
RATE_N, RATE_WIN = 20, 60.0  # 60 soniyada 20 ta so'rov


def _rate_ok(ip):
    now = time.time()
    xs = [t for t in _hits.get(ip, []) if now - t < RATE_WIN]
    xs.append(now)
    _hits[ip] = xs
    return len(xs) <= RATE_N


def synth(text, voice):
    """Matnni ovozga aylantiradi, WAV baytlarini qaytaradi."""
    speaker = VOICE_SPEAKER.get(voice, "1")
    work = pathlib.Path(tempfile.mkdtemp(prefix="ovoz_"))
    try:
        src = work / "matn.txt"
        src.write_text(text, encoding="utf-8")
        out = work / "chiqish.wav"
        r = subprocess.run(
            ["bash", str(TTS_SCRIPT), str(src), str(out), speaker],
            capture_output=True, text=True, timeout=240,
        )
        if r.returncode != 0 or not out.exists():
            raise RuntimeError((r.stderr or r.stdout or "TTS xatosi")[-400:])
        return out.read_bytes()
    finally:
        for p in sorted(work.rglob("*"), reverse=True):
            try:
                p.unlink() if p.is_file() else p.rmdir()
            except OSError:
                pass
        try:
            work.rmdir()
        except OSError:
            pass


class H(BaseHTTPRequestHandler):
    server_version = "OkaUkaOvoz/1.0"

    def log_message(self, *a):
        pass  # tinch

    def _send(self, code, body, ctype="application/json; charset=utf-8", extra=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            if INDEX.exists():
                self._send(200, INDEX.read_bytes(), "text/html; charset=utf-8")
            else:
                self._send(500, {"xato": "index.html topilmadi"})
        elif path == "/salomat":  # health
            self._send(200, {"holat": "ishlayapti"})
        else:
            self._send(404, {"xato": "topilmadi"})

    do_HEAD = do_GET

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/tts":
            self._send(404, {"xato": "topilmadi"})
            return
        ip = self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()
        if not _rate_ok(ip):
            self._send(429, {"xato": "Juda tez-tez. Bir oz kuting."})
            return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > 100_000:
                raise ValueError("bo'sh yoki juda katta so'rov")
            data = json.loads(self.rfile.read(n).decode("utf-8"))
            text = (data.get("text") or "").strip()
            voice = (data.get("voice") or "erkak").strip().lower()
        except Exception as e:
            self._send(400, {"xato": f"Noto'g'ri so'rov: {e}"})
            return
        if not text:
            self._send(400, {"xato": "Matn bo'sh."})
            return
        if voice not in VOICE_SPEAKER:
            voice = "erkak"
        if len(text) > MAX_CHARS:
            self._send(400, {"xato": f"Matn juda uzun. Eng ko'pi {MAX_CHARS} belgi (hozir {len(text)})."})
            return
        try:
            wav = synth(text, voice)
        except Exception as e:
            sys.stderr.write(f"[tts xato] {e}\n")
            self._send(502, {"xato": "Ovoz yaratilmadi. Birozdan keyin qayta urinib ko'ring."})
            return
        fname = f"oka-uka-ovoz-{uuid.uuid4().hex[:8]}.wav"
        self._send(200, wav, "audio/wav", {"Content-Disposition": f'inline; filename="{fname}"'})


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", "8787"))
    srv = ThreadingHTTPServer(("0.0.0.0", port), H)
    print(f"OKA-UKA AI ovoz sayti: http://0.0.0.0:{port}  (TTS: {TTS_SCRIPT.name}, max {MAX_CHARS} belgi)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.shutdown()


if __name__ == "__main__":
    main()
