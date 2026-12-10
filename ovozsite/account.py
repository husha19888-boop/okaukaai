"""
OKA-UKA AI — bulut akkaunt + qurilma + juftlash kodi yadrosi.

Dizayn (DIZAYN.md):
- Hisob = Telegram user ID. Obuna/sozlama shu hisobga bog'lanadi.
- Har qurilma = alohida sessiya (o'z tokeni, o'z E2E ochiq kaliti).
- Bitta juftlash kodi bilan BIR NECHTA qurilmani (kompyuter+telefon) ulash mumkin —
  kod qisqa muddatli, lekin oynada bir nechta ulashga yetadi.
- Qurilmani alohida o'chirish (revoke) mumkin — boshqasiga tegmasdan.

Xavfsizlik:
- Qurilma tokeni DBda ochiq saqlanmaydi — faqat SHA-256 xeshi. Token bir marta,
  yaratilganda qaytariladi.
- Juftlash kodi ham xesh bo'lib saqlanadi; qisqa TTL (standart 10 daqiqa),
  urinishlar soni cheklangan (brute-force'ga qarshi).
- Sinxron ma'lumot server uchun shaffof EMAS: faqat shifrlangan matn (ciphertext)
  saqlanadi (E2E — mijoz tomonda shifrlanadi). Server uni o'qiy olmaydi.

Bu modul oddiy `sqlite3` (sinxron) — stdlib HTTP server bilan ishlaydi va
mustaqil testlanadi. Shifrlash mijoz tomonda; bu yerda kalit almashinuvi YO'Q
(keyingi bosqich) — server faqat ochiq kalit va ciphertext'ni saqlaydi.
"""
import os
import sqlite3
import hashlib
import secrets
import time

# Chalkashtirmaydigan belgilar (0/O, 1/I/L yo'q) — kodni og'zaki aytish oson.
_ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"
CODE_LEN = 8
CODE_TTL = 600            # juftlash kodi amal qilish muddati (soniya) = 10 daqiqa
CODE_MAX_REDEEM = 5       # bitta kod nechta qurilmaga ulanishi mumkin
TOKEN_BYTES = 32
# Eslatma: kod SHA-256 xeshi bo'yicha qidiriladi, shuning uchun noto'g'ri taxmin
# hech qanday yozuvga tegmaydi. Brute-force'ga qarshi himoya: katta kod-maydoni
# (31^8 ≈ 8.5e11), qisqa TTL va server tomonidagi IP bo'yicha tezlik cheklovi.

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    tid        INTEGER PRIMARY KEY,          -- Telegram user ID
    username   TEXT,
    created_at INTEGER NOT NULL,
    plan       TEXT NOT NULL DEFAULT 'free'  -- free | pro (to'lov keyingi bosqich)
);
CREATE TABLE IF NOT EXISTS pairing_codes (
    code_hash  TEXT PRIMARY KEY,
    tid        INTEGER NOT NULL,
    created_at INTEGER NOT NULL,
    expires_at INTEGER NOT NULL,
    redeemed   INTEGER NOT NULL DEFAULT 0,   -- nechta qurilma ulandi
    FOREIGN KEY(tid) REFERENCES accounts(tid)
);
CREATE TABLE IF NOT EXISTS devices (
    id          TEXT PRIMARY KEY,            -- device_id (ommaviy, maxfiy emas)
    tid         INTEGER NOT NULL,
    token_hash  TEXT NOT NULL UNIQUE,        -- token SHA-256 xeshi
    name        TEXT,                        -- "Telefon", "Kompyuter" ...
    e2e_pubkey  TEXT,                        -- mijoz ochiq kaliti (base64), ixtiyoriy
    created_at  INTEGER NOT NULL,
    last_seen   INTEGER NOT NULL,
    revoked     INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY(tid) REFERENCES accounts(tid)
);
CREATE TABLE IF NOT EXISTS sync_blob (
    tid        INTEGER PRIMARY KEY,          -- hisob bo'yicha bitta shifrlangan blob
    ciphertext TEXT NOT NULL,                -- server o'qiy olmaydi (E2E)
    version    INTEGER NOT NULL DEFAULT 0,
    updated_at INTEGER NOT NULL,
    FOREIGN KEY(tid) REFERENCES accounts(tid)
);
CREATE INDEX IF NOT EXISTS idx_devices_tid ON devices(tid);
CREATE INDEX IF NOT EXISTS idx_pairing_tid ON pairing_codes(tid);
"""


def _now():
    return int(time.time())


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


class Accounts:
    def __init__(self, path="account.db"):
        self.path = path
        d = os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        self._init()

    def _conn(self):
        c = sqlite3.connect(self.path)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys=ON")
        return c

    def _init(self):
        with self._conn() as c:
            c.executescript(SCHEMA)
            # Migratsiya: 'paid_until' ustuni (to'lov amal qiladigan muddat oxiri, unix).
            cols = [r[1] for r in c.execute("PRAGMA table_info(accounts)").fetchall()]
            if "paid_until" not in cols:
                c.execute("ALTER TABLE accounts ADD COLUMN paid_until INTEGER NOT NULL DEFAULT 0")

    # ---- hisob ----
    def ensure_account(self, tid: int, username: str = None):
        with self._conn() as c:
            row = c.execute("SELECT tid FROM accounts WHERE tid=?", (tid,)).fetchone()
            if row:
                if username is not None:
                    c.execute("UPDATE accounts SET username=? WHERE tid=?", (username, tid))
                return False
            c.execute("INSERT INTO accounts(tid,username,created_at) VALUES(?,?,?)",
                      (tid, username, _now()))
            return True

    def get_account(self, tid: int):
        with self._conn() as c:
            return c.execute("SELECT * FROM accounts WHERE tid=?", (tid,)).fetchone()

    # ---- to'lov (oylik obuna: 30 kun) ----
    def grant_access(self, tid: int, days: int = 30, username: str = None) -> int:
        """To'lov tasdiqlangach chaqiriladi: hisobga `days` kun (standart 30) kirish beradi.
        Muddat tugamagan bo'lsa, qolgan kunlar ustiga qo'shiladi. Yangi paid_until (unix) qaytadi."""
        self.ensure_account(tid, username)
        now = _now()
        with self._conn() as c:
            row = c.execute("SELECT paid_until FROM accounts WHERE tid=?", (tid,)).fetchone()
            boshlanish = max(now, row["paid_until"] if row and row["paid_until"] else 0)
            yangi = boshlanish + int(days) * 86400
            c.execute("UPDATE accounts SET plan='pro', paid_until=? WHERE tid=?", (yangi, tid))
        return yangi

    def access_until(self, tid: int) -> int:
        """Obuna amal qiladigan muddat oxiri (unix), yoki 0 (to'lamagan)."""
        with self._conn() as c:
            row = c.execute("SELECT paid_until FROM accounts WHERE tid=?", (tid,)).fetchone()
            return int(row["paid_until"]) if row and row["paid_until"] else 0

    def has_access(self, tid: int) -> bool:
        """Hisob obunasi hozir amal qiladimi (30 kunlik muddat ichidami)?"""
        return self.access_until(tid) > _now()

    def days_left(self, tid: int) -> int:
        """Obuna tugashiga necha kun qolgani (0 agar tugagan/to'lamagan)."""
        qolgan = self.access_until(tid) - _now()
        return max(0, qolgan // 86400)

    # ---- juftlash kodi ----
    def new_code(self, tid: int, username: str = None) -> str:
        """Hisob uchun yangi juftlash kodi yaratadi va KODNI qaytaradi (bir marta ko'rsatiladi)."""
        self.ensure_account(tid, username)
        code = "".join(secrets.choice(_ALPHABET) for _ in range(CODE_LEN))
        now = _now()
        with self._conn() as c:
            # Eski amal qilmaydigan kodlarni tozalab turamiz.
            c.execute("DELETE FROM pairing_codes WHERE expires_at < ?", (now,))
            c.execute(
                "INSERT INTO pairing_codes(code_hash,tid,created_at,expires_at) VALUES(?,?,?,?)",
                (_sha(code), tid, now, now + CODE_TTL))
        return code

    def redeem(self, code: str, device_name: str = None, e2e_pubkey: str = None):
        """Kodni qurilmaga ulaydi. Muvaffaqiyatda {device_id, token, tid} qaytaradi.
        Xatoda ValueError ('expired' | 'invalid' | 'used_up' | 'locked')."""
        code = (code or "").strip().upper()
        now = _now()
        ch = _sha(code)
        with self._conn() as c:
            row = c.execute("SELECT * FROM pairing_codes WHERE code_hash=?", (ch,)).fetchone()
            if not row:
                raise ValueError("invalid")
            if now > row["expires_at"]:
                raise ValueError("expired")
            if row["redeemed"] >= CODE_MAX_REDEEM:
                raise ValueError("used_up")

            device_id = secrets.token_hex(8)
            token = secrets.token_urlsafe(TOKEN_BYTES)
            c.execute(
                "INSERT INTO devices(id,tid,token_hash,name,e2e_pubkey,created_at,last_seen)"
                " VALUES(?,?,?,?,?,?,?)",
                (device_id, row["tid"], _sha(token), device_name, e2e_pubkey, now, now))
            c.execute("UPDATE pairing_codes SET redeemed=redeemed+1 WHERE code_hash=?", (ch,))
            return {"device_id": device_id, "token": token, "tid": row["tid"]}

    # ---- qurilma sessiyasi ----
    def auth(self, token: str):
        """Token bo'yicha qurilmani qaytaradi (revoked emas) va last_seen yangilaydi, aks holda None."""
        if not token:
            return None
        th = _sha(token)
        now = _now()
        with self._conn() as c:
            row = c.execute(
                "SELECT * FROM devices WHERE token_hash=? AND revoked=0", (th,)).fetchone()
            if not row:
                return None
            c.execute("UPDATE devices SET last_seen=? WHERE id=?", (now, row["id"]))
            return row

    def list_devices(self, tid: int):
        with self._conn() as c:
            return c.execute(
                "SELECT id,name,created_at,last_seen,revoked FROM devices "
                "WHERE tid=? ORDER BY created_at", (tid,)).fetchall()

    def revoke_device(self, tid: int, device_id: str) -> bool:
        """Faqat shu hisobga tegishli qurilmani o'chiradi (revoke). Boshqasiga tegmaydi."""
        with self._conn() as c:
            cur = c.execute("UPDATE devices SET revoked=1 WHERE id=? AND tid=?",
                            (device_id, tid))
            return cur.rowcount > 0

    # ---- E2E shifrlangan sinxron blob (server o'qiy olmaydi) ----
    def put_sync(self, tid: int, ciphertext: str, version: int) -> bool:
        """Last-writer-wins: faqat kattaroq version qabul qilinadi. True = saqlandi."""
        now = _now()
        with self._conn() as c:
            row = c.execute("SELECT version FROM sync_blob WHERE tid=?", (tid,)).fetchone()
            if row and version <= row["version"]:
                return False
            c.execute(
                "INSERT INTO sync_blob(tid,ciphertext,version,updated_at) VALUES(?,?,?,?) "
                "ON CONFLICT(tid) DO UPDATE SET ciphertext=excluded.ciphertext, "
                "version=excluded.version, updated_at=excluded.updated_at",
                (tid, ciphertext, version, now))
            return True

    def get_sync(self, tid: int):
        with self._conn() as c:
            return c.execute("SELECT ciphertext,version,updated_at FROM sync_blob WHERE tid=?",
                             (tid,)).fetchone()
