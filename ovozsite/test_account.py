"""account.py yadrosi uchun testlar. Ishga tushirish: python3 test_account.py"""
import os
import tempfile
import time

import account
from account import Accounts

PASS = 0
FAIL = 0


def ok(cond, name):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  OK  {name}")
    else:
        FAIL += 1
        print(f" XATO {name}")


def fresh():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.unlink(path)  # Accounts o'zi yaratadi
    return Accounts(path), path


def main():
    a, path = fresh()
    try:
        TID = 777001

        # 1) Kod yaratish + bitta qurilmani ulash
        code = a.new_code(TID, "ali")
        ok(len(code) == account.CODE_LEN, "kod uzunligi 8")
        ok(all(ch in account._ALPHABET for ch in code), "kod faqat ruxsat etilgan belgilar")
        r1 = a.redeem(code, "Telefon", "pub_telefon")
        ok(r1["tid"] == TID and r1["token"] and r1["device_id"], "1-qurilma ulandi")

        # 2) ENG MUHIM: o'sha kod bilan IKKINCHI qurilma (kompyuter) ham ulanadi
        r2 = a.redeem(code, "Kompyuter", "pub_komp")
        ok(r2["tid"] == TID and r2["device_id"] != r1["device_id"], "2-qurilma o'sha kod bilan ulandi (bitta hisob)")
        ok(r1["token"] != r2["token"], "har qurilma o'z tokeni")

        # 3) Auth ishlaydi, har biri to'g'ri hisobga
        d1 = a.auth(r1["token"])
        d2 = a.auth(r2["token"])
        ok(d1 and d1["tid"] == TID and d1["name"] == "Telefon", "1-token auth")
        ok(d2 and d2["name"] == "Kompyuter", "2-token auth")
        ok(a.auth("yolgon-token") is None, "yolg'on token rad etildi")

        # 4) Qurilmalar ro'yxati
        devs = a.list_devices(TID)
        ok(len(devs) == 2, "2 ta qurilma ro'yxatda")

        # 5) Bitta qurilmani o'chirish boshqasiga tegmaydi
        ok(a.revoke_device(TID, r1["device_id"]) is True, "1-qurilma revoke")
        ok(a.auth(r1["token"]) is None, "revoke qilingan token endi ishlamaydi")
        ok(a.auth(r2["token"]) is not None, "2-qurilma hali ham ishlaydi")
        # boshqa hisob begona qurilmani o'chira olmaydi
        ok(a.revoke_device(999999, r2["device_id"]) is False, "begona hisob revoke qila olmaydi")
        ok(a.auth(r2["token"]) is not None, "2-qurilma begona revoke'dan keyin ham ishlaydi")

        # 6) Kodni ishlatib tugatish (CODE_MAX_REDEEM)
        code2 = a.new_code(TID)
        for i in range(account.CODE_MAX_REDEEM):
            a.redeem(code2, f"q{i}")
        try:
            a.redeem(code2, "ortiqcha")
            ok(False, "ishlatib tugagan kod rad etilishi kerak edi")
        except ValueError as e:
            ok(str(e) == "used_up", "ishlatib tugagan kod -> used_up")

        # 7) Noto'g'ri kod
        try:
            a.redeem("ZZZZZZZZ", "x")
            ok(False, "noto'g'ri kod rad etilishi kerak edi")
        except ValueError as e:
            ok(str(e) == "invalid", "noto'g'ri kod -> invalid")

        # 8) Muddati o'tgan kod
        code3 = a.new_code(TID)
        # expires_at ni o'tmishga surib qo'yamiz
        import sqlite3
        with sqlite3.connect(path) as raw:
            raw.execute("UPDATE pairing_codes SET expires_at=? WHERE code_hash=?",
                        (int(time.time()) - 5, account._sha(code3)))
        try:
            a.redeem(code3, "kech")
            ok(False, "muddati o'tgan kod rad etilishi kerak edi")
        except ValueError as e:
            ok(str(e) == "expired", "muddati o'tgan kod -> expired")

        # 9) E2E sinxron blob: server o'qiy olmaydi (faqat ciphertext), version LWW
        ok(a.get_sync(TID) is None, "boshida sinxron blob yo'q")
        ok(a.put_sync(TID, "CIPHER_v1", 1) is True, "v1 saqlandi")
        ok(a.put_sync(TID, "CIPHER_v1b", 1) is False, "bir xil version rad etildi (LWW)")
        ok(a.put_sync(TID, "CIPHER_v0", 0) is False, "eski version rad etildi")
        ok(a.put_sync(TID, "CIPHER_v2", 2) is True, "v2 saqlandi")
        blob = a.get_sync(TID)
        ok(blob["ciphertext"] == "CIPHER_v2" and blob["version"] == 2, "oxirgi ciphertext+version to'g'ri")

        # 10) Hisob bir marta yaratiladi
        ok(a.ensure_account(TID) is False, "mavjud hisob qayta yaratilmaydi")
        ok(a.ensure_account(555) is True, "yangi hisob yaratildi")

    finally:
        if os.path.exists(path):
            os.unlink(path)

    print(f"\nNATIJA: {PASS} o'tdi, {FAIL} xato")
    raise SystemExit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
