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
import json, os, pathlib, socket, subprocess, sys, tempfile, time, traceback, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import account

HERE = pathlib.Path(__file__).resolve().parent
# Avval ovozsite ichidagi tools/ (mustaqil deploy); bo'lmasa repo ildizidagi tools/.
TOOLS = (HERE / "tools") if (HERE / "tools").is_dir() else (HERE.parent / "tools")
INDEX = HERE / "index.html"
MAX_CHARS = int(os.environ.get("MAX_CHARS", "600"))
# Bulut akkaunt (juftlash kodi + qurilma + E2E sinxron).
# DB yo'li ACCOUNT_DB env'dan (Railway'da doimiy /data volume), aks holda ovozsite/account.db.
ACC = account.Accounts(os.environ.get("ACCOUNT_DB", str(HERE / "account.db")))
# Bot/admin kod yaratish uchun ichki token (maxfiy, muhitdan). Bo'sh bo'lsa ichki API o'chiq.
PAIR_ADMIN_TOKEN = os.environ.get("PAIR_ADMIN_TOKEN", "")
# Obuna sharti: "1" bo'lsa /api/tts faqat to'lagan (obunasi amal qiladigan) qurilmaga ishlaydi.
# Standart "0" — hamma narsa tayyor bo'lguncha ilova buzilmaydi. Tayyor bo'lgach yoqamiz.
OBUNA_SHART = os.environ.get("OBUNA_SHART", "0") == "1"
# Admin Telegram id'lari — ular doimiy obunali hisoblanadi (to'lovsiz, cheksiz).
# Bot ADMIN_IDS bilan bir xil qiymat qo'yiladi (vergul bilan).
ADMIN_TIDS = {int(x) for x in os.environ.get("ADMIN_TIDS", "").replace(" ", "").split(",") if x.lstrip("-").isdigit()}
MAX_PUBKEY = 1000          # E2E ochiq kalit (base64) eng ko'p belgi
MAX_CIPHERTEXT = 262144    # sinxron blob eng ko'p (256 KiB)
# 2 doimiy ovoz. Asosiy: Vibi (ElevenLabs eleven_v4, ishonchli). Zaxira: Muxlisa (xizmat uzilsa).
VIBI_VOICE = {"erkak": "agoC45V78njTIxYzwmSb",  # Davronbek
              "ayol": "GZ4PpFJV8ikEGUtBrjK7"}  # Laura (foydalanuvchi tanlagan)
MUXLISA_SPEAKER = {"ayol": "0", "erkak": "1"}  # Maftuna / Asomiddin
VOICES = ("ayol", "erkak")

# oddiy xotira-ichi tezlik cheklovi: IP -> [vaqtlar]
_hits = {}
RATE_N, RATE_WIN = 20, 60.0  # 60 soniyada 20 ta so'rov


def _rate_ok(ip):
    now = time.time()
    xs = [t for t in _hits.get(ip, []) if now - t < RATE_WIN]
    xs.append(now)
    _hits[ip] = xs
    return len(xs) <= RATE_N


def synth(text, voice, speed=1.0, diag=None):
    """Matnni ovozga aylantiradi, WAV baytlarini qaytaradi.
    Avval Vibi (ishonchli), ishlamasa Muxlisa zaxira. Tezlik 0.8–1.2."""
    if diag is None:
        diag = {}
    work = pathlib.Path(tempfile.mkdtemp(prefix="ovoz_"))
    try:
        src = work / "matn.txt"; src.write_text(text, encoding="utf-8")
        out = work / "chiqish.wav"; ok = False
        # 1) Vibi urinishi
        raw = work / "raw.wav"
        env = dict(os.environ, VIBI_VOICE=VIBI_VOICE.get(voice, VIBI_VOICE["erkak"]))
        try:
            r = subprocess.run(["python3", str(TOOLS / "vibi_tts.py"), str(src), str(raw)],
                               capture_output=True, text=True, timeout=180, env=env)
            diag["vibi_rc"] = r.returncode
            diag["vibi_err"] = (r.stderr or r.stdout or "")[-400:]
            diag["raw_bor"] = raw.exists()
            diag["raw_hajm"] = raw.stat().st_size if raw.exists() else 0
            if r.returncode == 0 and raw.exists() and raw.stat().st_size > 1000:
                m = subprocess.run(["bash", str(TOOLS / "master.sh"), str(raw), str(out)],
                                   capture_output=True, text=True, timeout=90)
                diag["master_rc"] = m.returncode
                diag["master_err"] = (m.stderr or "")[-300:]
                ok = m.returncode == 0 and out.exists()
        except Exception as ex:
            diag["vibi_istisno"] = str(ex)[-300:]
            ok = False
        # 2) Muxlisa zaxira (to'g'ri jins bilan)
        if not ok:
            sys.stderr.write("[tts] Vibi ishlamadi -> Muxlisa zaxira\n")
            r = subprocess.run(["bash", str(TOOLS / "muxlisa_tts.sh"), str(src), str(out),
                                MUXLISA_SPEAKER.get(voice, "1")], capture_output=True, text=True, timeout=240)
            if r.returncode != 0 or not out.exists():
                raise RuntimeError((r.stderr or r.stdout or "TTS xatosi")[-400:])
        # 3) tezlik (ixtiyoriy)
        if abs(speed - 1.0) > 0.01:
            sp = out.with_name("sp.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-filter:a",
                            f"atempo={max(0.8, min(1.2, speed)):.2f}", str(sp)], check=True)
            return sp.read_bytes()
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

    def _bearer(self):
        """Authorization: Bearer <token> -> qurilma yozuvi yoki None."""
        h = self.headers.get("Authorization", "")
        if not h.startswith("Bearer "):
            return None
        return ACC.auth(h[7:].strip())

    def _json_body(self, limit=100_000):
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > limit:
            raise ValueError("bo'sh yoki juda katta so'rov")
        return json.loads(self.rfile.read(n).decode("utf-8"))

    # ---- bulut akkaunt API ----
    def _new_code(self):
        """Ichki: bot/admin hisob uchun juftlash kodi so'raydi (X-Pair-Admin bilan)."""
        if not PAIR_ADMIN_TOKEN or self.headers.get("X-Pair-Admin", "") != PAIR_ADMIN_TOKEN:
            self._send(403, {"xato": "ruxsat yo'q"}); return
        try:
            d = self._json_body(10_000)
            tid = int(d["tid"])
            username = (d.get("username") or None)
        except Exception as e:
            self._send(400, {"xato": f"Noto'g'ri so'rov: {e}"}); return
        code = ACC.new_code(tid, username)
        self._send(200, {"code": code, "ttl": account.CODE_TTL, "max_qurilma": account.CODE_MAX_REDEEM})

    def _grant(self):
        """Ichki: to'lov TASDIQLANGACH — hisobga 30 kun obuna beradi va kod qaytaradi.
        Bot admin to'lovni tasdiqlaganda chaqiradi (X-Pair-Admin bilan)."""
        if not PAIR_ADMIN_TOKEN or self.headers.get("X-Pair-Admin", "") != PAIR_ADMIN_TOKEN:
            self._send(403, {"xato": "ruxsat yo'q"}); return
        try:
            d = self._json_body(10_000)
            tid = int(d["tid"])
            username = (d.get("username") or None)
            days = int(d.get("days", 30))
        except Exception as e:
            self._send(400, {"xato": f"Noto'g'ri so'rov: {e}"}); return
        paid_until = ACC.grant_access(tid, days, username)
        code = ACC.new_code(tid, username)
        self._send(200, {"code": code, "ttl": account.CODE_TTL, "max_qurilma": account.CODE_MAX_REDEEM,
                         "paid_until": paid_until, "days_left": ACC.days_left(tid)})

    def _status(self):
        """Ichki: tid obunasi holatini qaytaradi (X-Pair-Admin bilan).
        Bot 'Qurilma ulash'dan oldin shu bilan to'lovni tekshiradi."""
        if not PAIR_ADMIN_TOKEN or self.headers.get("X-Pair-Admin", "") != PAIR_ADMIN_TOKEN:
            self._send(403, {"xato": "ruxsat yo'q"}); return
        try:
            d = self._json_body(10_000)
            tid = int(d["tid"])
        except Exception as e:
            self._send(400, {"xato": f"Noto'g'ri so'rov: {e}"}); return
        if tid in ADMIN_TIDS:
            self._send(200, {"has_access": True, "days_left": 36500, "paid_until": 0, "admin": True}); return
        self._send(200, {"has_access": ACC.has_access(tid), "days_left": ACC.days_left(tid),
                         "paid_until": ACC.access_until(tid)})

    def _pair(self):
        """Qurilma kodni kiritib ulanadi -> token qaytariladi (bir marta)."""
        try:
            d = self._json_body(10_000)
            code = str(d.get("code") or "")
            name = (str(d.get("device_name") or "")[:60] or None)
            pub = d.get("e2e_pubkey")
            if pub is not None:
                pub = str(pub)[:MAX_PUBKEY]
        except Exception as e:
            self._send(400, {"xato": f"Noto'g'ri so'rov: {e}"}); return
        try:
            res = ACC.redeem(code, name, pub)
        except ValueError as e:
            msg = {"invalid": "Kod noto'g'ri.", "expired": "Kod muddati o'tgan — botdan yangi kod oling.",
                   "used_up": "Bu kod bilan qurilmalar soni to'lgan — yangi kod oling."}.get(str(e), "Kod qabul qilinmadi.")
            self._send(400, {"xato": msg, "kod_holati": str(e)}); return
        self._send(200, {"token": res["token"], "device_id": res["device_id"], "tid": res["tid"]})

    def _sync_put(self):
        """E2E shifrlangan blobni saqlash (auth). Server ciphertext'ni o'qiy olmaydi."""
        dev = self._bearer()
        if not dev:
            self._send(401, {"xato": "ruxsat yo'q"}); return
        try:
            d = self._json_body(MAX_CIPHERTEXT + 4096)
            ct = d.get("ciphertext")
            ver = int(d.get("version"))
            if not isinstance(ct, str) or len(ct) > MAX_CIPHERTEXT or ver < 0:
                raise ValueError("ciphertext yoki version yaroqsiz")
        except Exception as e:
            self._send(400, {"xato": f"Noto'g'ri so'rov: {e}"}); return
        saved = ACC.put_sync(dev["tid"], ct, ver)
        cur = ACC.get_sync(dev["tid"])
        self._send(200, {"saqlandi": saved, "version": cur["version"] if cur else ver})

    def _revoke(self):
        """Hisobdagi qurilmani o'chirish (auth). Faqat o'z hisobidagini."""
        dev = self._bearer()
        if not dev:
            self._send(401, {"xato": "ruxsat yo'q"}); return
        try:
            d = self._json_body(10_000)
            did = str(d["device_id"])
        except Exception as e:
            self._send(400, {"xato": f"Noto'g'ri so'rov: {e}"}); return
        done = ACC.revoke_device(dev["tid"], did)
        self._send(200, {"ochirildi": done})

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            if INDEX.exists():
                self._send(200, INDEX.read_bytes(), "text/html; charset=utf-8")
            else:
                self._send(500, {"xato": "index.html topilmadi"})
        elif path in ("/brauzer", "/brauzer.html", "/hisob", "/hisob.html"):
            fp = HERE / ("hisob.html" if "hisob" in path else "brauzer.html")
            if fp.exists():
                self._send(200, fp.read_bytes(), "text/html; charset=utf-8")
            else:
                self._send(404, {"xato": "topilmadi"})
        elif path == "/salomat":  # health
            self._send(200, {"holat": "ishlayapti"})
        elif path == "/api/sync":  # E2E shifrlangan sinxron blobni olish (auth)
            dev = self._bearer()
            if not dev:
                self._send(401, {"xato": "ruxsat yo'q"}); return
            row = ACC.get_sync(dev["tid"])
            if not row:
                self._send(204, b"", "application/json; charset=utf-8"); return
            self._send(200, {"ciphertext": row["ciphertext"], "version": row["version"],
                             "updated_at": row["updated_at"]})
        elif path == "/api/devices":  # hisobdagi qurilmalar ro'yxati (auth)
            dev = self._bearer()
            if not dev:
                self._send(401, {"xato": "ruxsat yo'q"}); return
            devs = [{"id": d["id"], "name": d["name"], "created_at": d["created_at"],
                     "last_seen": d["last_seen"], "revoked": bool(d["revoked"]),
                     "shu_qurilma": d["id"] == dev["id"]} for d in ACC.list_devices(dev["tid"])]
            self._send(200, {"devices": devs})
        elif path.startswith("/assets/"):
            name = path[len("/assets/"):]
            fp = (HERE / "assets" / name).resolve()
            if fp.is_file() and str(fp).startswith(str((HERE / "assets").resolve())):
                ctype = {"mp3": "audio/mpeg", "wav": "audio/wav", "png": "image/png",
                         "jpg": "image/jpeg", "svg": "image/svg+xml"}.get(fp.suffix[1:].lower(), "application/octet-stream")
                self._send(200, fp.read_bytes(), ctype)
            else:
                self._send(404, {"xato": "topilmadi"})
        else:
            self._send(404, {"xato": "topilmadi"})

    do_HEAD = do_GET

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        ip = self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()
        if not _rate_ok(ip):
            self._send(429, {"xato": "Juda tez-tez. Bir oz kuting."})
            return
        if path == "/api/pair":
            return self._pair()
        if path == "/api/sync":
            return self._sync_put()
        if path == "/api/devices/revoke":
            return self._revoke()
        if path == "/api/internal/new-code":
            return self._new_code()
        if path == "/api/internal/grant":
            return self._grant()
        if path == "/api/internal/status":
            return self._status()
        if path != "/api/tts":
            self._send(404, {"xato": "topilmadi"})
            return
        # Obuna cheklovchisi (yoqilgan bo'lsa): faqat to'lagan qurilma ovoz yaratadi.
        if OBUNA_SHART:
            dev = self._bearer()
            if not dev:
                self._send(401, {"xato": "Avval obuna oling. Botdan kod oling va ilovaga kiriting.",
                                 "sabab": "token_yoq"})
                return
            if dev["tid"] not in ADMIN_TIDS and not ACC.has_access(dev["tid"]):
                self._send(402, {"xato": "Obuna muddati tugagan. Botdan qayta to'lang.",
                                 "sabab": "obuna_tugagan"})
                return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > 100_000:
                raise ValueError("bo'sh yoki juda katta so'rov")
            data = json.loads(self.rfile.read(n).decode("utf-8"))
            text = (data.get("text") or "").strip()
            voice = (data.get("voice") or "erkak").strip().lower()
            try: speed = float(data.get("speed", 1.0))
            except (TypeError, ValueError): speed = 1.0
        except Exception as e:
            self._send(400, {"xato": f"Noto'g'ri so'rov: {e}"})
            return
        if not text:
            self._send(400, {"xato": "Matn bo'sh."})
            return
        if voice not in VOICES:
            voice = "erkak"
        if len(text) > MAX_CHARS:
            self._send(400, {"xato": f"Matn juda uzun. Eng ko'pi {MAX_CHARS} belgi (hozir {len(text)})."})
            return
        diag = {}
        try:
            wav = synth(text, voice, speed, diag)
        except Exception as e:
            sys.stderr.write(f"[tts xato] {e}\n")
            resp = {"xato": "Ovoz yaratilmadi. Birozdan keyin qayta urinib ko'ring."}
            if self.headers.get("X-Pair-Admin", "") == PAIR_ADMIN_TOKEN and PAIR_ADMIN_TOKEN:
                resp["sabab"] = str(e)[-300:]
                resp["vibi_key_bor"] = bool(os.environ.get("VIBI_API_KEY"))
                resp["muxlisa_key_bor"] = bool(os.environ.get("MUXLISA_API_KEY"))
            self._send(502, resp)
            return
        fname = f"oka-uka-ovoz-{uuid.uuid4().hex[:8]}.wav"
        self._send(200, wav, "audio/wav", {"Content-Disposition": f'inline; filename="{fname}"'})


class DualStackServer(ThreadingHTTPServer):
    """IPv6 soket, lekin IPv4 ulanishlarni ham qabul qiladi (Railway ichki
    tarmog'i ko'pincha IPv6). V6ONLY o'chirilsa, bitta soket ikkalasini tinglaydi."""
    address_family = socket.AF_INET6
    daemon_threads = True

    def server_bind(self):
        try:
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        except (AttributeError, OSError):
            pass
        super().server_bind()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", "8787"))
    bind = "::"
    try:
        srv = DualStackServer((bind, port), H)
    except OSError as e:
        # IPv6 mavjud bo'lmasa — IPv4 ga qaytamiz.
        print(f"[ogohlik] IPv6 bind xato ({e}); IPv4 0.0.0.0 ga o'tamiz", flush=True)
        bind = "0.0.0.0"
        srv = ThreadingHTTPServer((bind, port), H)
    print(f"OKA-UKA AI ovoz sayti: tinglayapti [{bind}]:{port}  (TTS: Vibi+Muxlisa zaxira, max {MAX_CHARS} belgi)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.shutdown()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("!!! SERVER QULADI — xato izi:", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        raise
