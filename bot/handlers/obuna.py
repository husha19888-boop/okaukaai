"""Ovoz ilovasi obunasi (sotib olish): karta -> chek -> admin tasdiqlaydi -> KOD.

Oqim (foydalanuvchi aralashuvisiz, admin bir marta tasdiqlaydi):
 1) Mijoz "Ilovani sotib olish" ni bosadi.
 2) Bot KARTA raqamini (env: CARD_NUMBER) va narxni (OBUNA_NARX) ko'rsatadi.
 3) Mijoz to'laydi, chek rasmini yuboradi.
 4) Bot chekni ADMIN ga yuboradi (Tasdiqlash / Rad etish tugmalari bilan).
 5) Admin "Tasdiqlash" -> server /api/internal/grant (OBUNA_KUN kun obuna + kod) -> kod mijozga boradi.
Men hech qachon parol/karta ma'lumotini kodga yozmayman — karta Railway maxfiy sozlamasida.
"""
import logging
import os
import ssl

import aiohttp
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

import db
from ui import show
from keyboards import main_menu, cancel_kb
from states import Obuna
from config import (ADMIN_IDS, CARD_NUMBER, CARD_OWNER, OBUNA_NARX, OBUNA_KUN,
                    OVOZ_API_URL, PAIR_ADMIN_TOKEN, OVOZ_APP_URL)

router = Router()


def _fmt(n) -> str:
    return f"{int(n):,}".replace(",", " ")


def _initials(name: str) -> str:
    parts = [p for p in (name or "").replace(".", " ").split() if p]
    return ".".join(p[0].upper() for p in parts) if parts else (name or "")


def _ssl_ctx():
    ca = os.getenv("SSL_CERT_FILE") or (os.path.exists("/root/.ccr/ca-bundle.crt") and "/root/.ccr/ca-bundle.crt")
    return ssl.create_default_context(cafile=ca) if ca else None


async def grant_subscription(tid: int, username: str = None, days: int = None) -> dict:
    """To'lov tasdiqlangach: serverda OBUNA_KUN kun obuna ochadi va kod qaytaradi.
    {code, ttl, max_qurilma, days_left} yoki RuntimeError."""
    if not OVOZ_API_URL or not PAIR_ADMIN_TOKEN:
        raise RuntimeError("not_configured")
    url = OVOZ_API_URL + "/api/internal/grant"
    ctx = _ssl_ctx()
    conn = aiohttp.TCPConnector(ssl=ctx) if ctx else None
    timeout = aiohttp.ClientTimeout(total=15)
    body = {"tid": tid, "username": username, "days": int(days or OBUNA_KUN)}
    async with aiohttp.ClientSession(timeout=timeout, connector=conn, trust_env=True) as s:
        async with s.post(url, json=body, headers={"X-Pair-Admin": PAIR_ADMIN_TOKEN}) as r:
            if r.status != 200:
                raise RuntimeError(f"http_{r.status}")
            return await r.json()


def _admin_kb(tid: int, uname: str):
    b = InlineKeyboardBuilder()
    u = (uname or "-")[:24]
    b.button(text="✅ Tasdiqlash", callback_data=f"obok:{tid}:{u}")
    b.button(text="❌ Rad etish", callback_data=f"obno:{tid}")
    b.adjust(2)
    return b.as_markup()


# ---- Admin: qo'lda obuna berish (test / qo'lda sotuv) ----
# /obuna_ber            -> o'zingizga OBUNA_KUN kun
# /obuna_ber 123456789  -> o'sha tid ga
# /obuna_ber 123456789 90 -> 90 kun
@router.message(Command("obuna_ber"))
async def obuna_ber(msg: Message):
    if msg.from_user.id not in ADMIN_IDS:
        return
    qism = (msg.text or "").split()
    tid = int(qism[1]) if len(qism) > 1 and qism[1].lstrip("-").isdigit() else msg.from_user.id
    kun = int(qism[2]) if len(qism) > 2 and qism[2].isdigit() else OBUNA_KUN
    try:
        res = await grant_subscription(tid, None, kun)
    except RuntimeError as e:
        await msg.answer(f"❌ Bo'lmadi: <code>{e}</code>\n(OVOZ_API_URL / server tekshiring)")
        return
    code = res.get("code", "")
    days = res.get("days_left", kun)
    app = OVOZ_APP_URL or "ilova sahifasi"
    await msg.answer(
        f"✅ <b>Obuna berildi</b> (tid <code>{tid}</code>, {days} kun)\n\n"
        f"Kod: <code>{code}</code>\n"
        f"Ilova: {app}\n"
        "«Hisob va qurilmalar» → kodni kiriting.")


# ---- 1) Sotib olishni boshlash ----
@router.callback_query(F.data == "obuna_buy")
async def obuna_start(cb: CallbackQuery, state: FSMContext):
    card = await db.get_setting("card_number", CARD_NUMBER)
    owner = await db.get_setting("card_owner", CARD_OWNER)
    if not card:
        await show(cb, "💳 To'lov kartasi hali sozlanmagan. Admin tez orada ulaydi — biroz keyin urinib ko'ring.",
                   reply_markup=main_menu())
        await cb.answer()
        return
    await state.set_state(Obuna.receipt)
    text = (
        "💎 <b>Ovoz ilovasi — obuna</b>\n\n"
        f"Narxi: <b>{_fmt(OBUNA_NARX)} so'm</b> / {OBUNA_KUN} kun\n"
        "To'lagach ilova <b>cheksiz</b> ishlaydi (muddat ichida token cheklovi yo'q).\n\n"
        f"1️⃣ Shu kartaga o'tkazing:\n<code>{card}</code>\nEgasi: {_initials(owner)}\n\n"
        "2️⃣ To'lagach, <b>chek skrinshotini</b> shu yerga yuboring.\n"
        "Admin tasdiqlagach, sizga <b>kod</b> keladi — uni ilovaga kiritasiz."
    )
    await show(cb, text, reply_markup=cancel_kb())
    await cb.answer()


# ---- 2) Chek keldi -> adminga yuborish ----
@router.message(Obuna.receipt, F.photo | F.document)
async def obuna_receipt(msg: Message, state: FSMContext, bot: Bot):
    receipt = msg.photo[-1].file_id if msg.photo else msg.document.file_id
    is_photo = bool(msg.photo)
    await state.clear()
    await msg.answer(
        "✅ Chek qabul qilindi. To'lov tekshirilgach, sizga <b>kod</b> yuboriladi — "
        "odatda tez orada. Rahmat! 🙌", reply_markup=main_menu())
    uname = msg.from_user.username or "-"
    cap = (f"💎 OBUNA to'lovi — tekshiring\n"
           f"Mijoz: @{uname} (id {msg.from_user.id})\n"
           f"Summa: {_fmt(OBUNA_NARX)} so'm / {OBUNA_KUN} kun")
    kb = _admin_kb(msg.from_user.id, uname)
    for admin in ADMIN_IDS:
        try:
            if is_photo:
                await bot.send_photo(admin, receipt, caption=cap, reply_markup=kb)
            else:
                await bot.send_document(admin, receipt, caption=cap, reply_markup=kb)
        except Exception as e:
            logging.warning("obuna chekni adminga yuborish xato: %s", e)


@router.message(Obuna.receipt)
async def obuna_receipt_wrong(msg: Message):
    await msg.answer("Chekni <b>rasm</b> yoki fayl ko'rinishida yuboring.", reply_markup=cancel_kb())


# ---- 3) Admin tasdiqladi -> kod ----
@router.callback_query(F.data.startswith("obok:"))
async def obuna_ok(cb: CallbackQuery, bot: Bot):
    if cb.from_user.id not in ADMIN_IDS:
        return await cb.answer("Faqat admin", show_alert=True)
    parts = cb.data.split(":", 2)
    tid = int(parts[1])
    uname = parts[2] if len(parts) > 2 else None
    try:
        res = await grant_subscription(tid, None if uname in (None, "-") else uname)
    except RuntimeError as e:
        logging.warning("obuna grant xato: %s", e)
        await cb.answer("Server bilan ulanishda xato — qayta urining.", show_alert=True)
        return
    code = res.get("code", "")
    days = res.get("days_left", OBUNA_KUN)
    app = OVOZ_APP_URL or "ilova sahifasi"
    # Mijozga kod
    try:
        await bot.send_message(
            tid,
            "🎉 <b>To'lovingiz tasdiqlandi — rahmat!</b>\n\n"
            f"Kodingiz: <code>{code}</code>\n\n"
            f"1) Ilovani oching: {app}\n"
            "2) «Hisob va qurilmalar» → kodni kiriting.\n"
            f"3) Ilova <b>{days} kun</b> to'liq ishlaydi (telefon + kompyuter bitta hisobda).\n\n"
            "Muddat tugasa, shu yerdan qayta to'lab, yangi kod olasiz.")
    except Exception as e:
        logging.warning("mijozga kod yuborish xato: %s", e)
        await cb.answer("Kod yaratildi, lekin mijozga yuborilmadi (u botni bloklagan bo'lishi mumkin).",
                        show_alert=True)
        return
    try:
        await cb.message.edit_caption((cb.message.caption or "") + f"\n\n✅ TASDIQLANDI — kod yuborildi ({days} kun).")
    except Exception:
        pass
    await cb.answer("Tasdiqlandi, kod yuborildi ✅")


# ---- Admin rad etdi ----
@router.callback_query(F.data.startswith("obno:"))
async def obuna_no(cb: CallbackQuery, bot: Bot):
    if cb.from_user.id not in ADMIN_IDS:
        return await cb.answer("Faqat admin", show_alert=True)
    tid = int(cb.data.split(":", 1)[1].split(":")[0])
    try:
        await bot.send_message(
            tid, "😔 To'lovingiz tasdiqlanmadi. Agar to'lagan bo'lsangiz, chekni qayta yuboring "
                 "yoki admin bilan bog'laning.")
    except Exception:
        pass
    try:
        await cb.message.edit_caption((cb.message.caption or "") + "\n\n❌ RAD ETILDI.")
    except Exception:
        pass
    await cb.answer("Rad etildi")
