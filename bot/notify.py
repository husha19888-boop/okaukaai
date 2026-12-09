"""Egasi(lar)ga bot orqali xabar/fayl yuborish: python notify.py "matn" [fayl ...]  (Claude vazifa natijasini shu bilan yuboradi)."""
import json
import mimetypes
import os
import sys
import urllib.request
import uuid
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")
TOKEN = os.environ["BOT_TOKEN"]
ADMINS = [x for x in os.getenv("ADMIN_IDS", "").replace(" ", "").split(",") if x]
API = f"https://api.telegram.org/bot{TOKEN}/"


def call(method, fields, file=None):
    if not file:
        data = urllib.request.urlopen(urllib.request.Request(API + method, data=json.dumps(fields).encode(),
                                      headers={"Content-Type": "application/json"}), timeout=120).read()
        return json.loads(data)
    b = uuid.uuid4().hex
    body = b""
    for k, v in fields.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    kind, path = file
    body += (f'--{b}\r\nContent-Disposition: form-data; name="{kind}"; filename="{Path(path).name}"\r\n'
             f'Content-Type: {mimetypes.guess_type(path)[0] or "application/octet-stream"}\r\n\r\n').encode()
    body += Path(path).read_bytes() + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(API + method, data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())


def main():
    text, files = sys.argv[1], sys.argv[2:]
    for a in ADMINS:
        call("sendMessage", {"chat_id": a, "text": text[:4000], "disable_web_page_preview": True})
        for f in files:
            ext = Path(f).suffix.lower()
            kind, method = (("video", "sendVideo") if ext in (".mp4", ".mov") else ("audio", "sendAudio")
                            if ext in (".mp3", ".m4a", ".wav") else ("photo", "sendPhoto") if ext in (".jpg", ".jpeg", ".png")
                            else ("document", "sendDocument"))
            if Path(f).stat().st_size > 49_000_000:
                kind, method = "document", "sendDocument"
            r = call(method, {"chat_id": a}, (kind, f))
            if not r.get("ok"):
                call("sendMessage", {"chat_id": a, "text": f"Fayl yuborilmadi: {Path(f).name} ({r.get('description')})"})
    print("yuborildi")


if __name__ == "__main__":
    main()
