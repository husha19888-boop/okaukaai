"""Qurilma ulash: foydalanuvchiga juftlash kodini beradi.

Kod ovoz ilovasi serveridan olinadi (OVOZ_API_URL/api/internal/new-code,
X-Pair-Admin bilan). Foydalanuvchi kodni ilovada (OVOZ_APP_URL) kiritadi —
telefon va kompyuterni bitta hisobga ulaydi. Men hech qachon parol so'ramayman.
"""
import logging
import os
import ssl

import aiohttp
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from ui import show
from keyboards import main_menu
from config import OVOZ_API_URL, PAIR_ADMIN_TOKEN, OVOZ_APP_URL, ADMIN_IDS, OBUNA_NARX

router = Router()


def _buy_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=f"💎 Obuna sotib olish ({OBUNA_NARX:,} so'm / oy)".replace(",", " "),
                             callback_data="obuna_buy")]])


def _ssl_ctx():
    ca = os.getenv("SSL_CERT_FILE") or (os.path.exists("/root/.ccr/ca-bundle.crt") and "/root/.ccr/ca-bundle.crt")
    return ssl.create_default_context(cafile=ca) if ca else None


def _not_configured_check():
    if not OVOZ_API_URL or not PAIR_ADMIN_TOKEN:
        yetishmaydi = []
        if not OVOZ_API_URL:
            yetishmaydi.append("OVOZ_API_URL")
        if not PAIR_ADMIN_TOKEN:
            yetishmaydi.append("PAIR_ADMIN_TOKEN")
        logging.warning("Qurilma ulash sozlanmagan — yetishmaydi: %s", ", ".join(yetishmaydi))
        raise RuntimeError("not_configured")


async def _post_internal(path: str, payload: dict) -> dict:
    _not_configured_check()
    url = OVOZ_API_URL + path
    ctx = _ssl_ctx()
    conn = aiohttp.TCPConnector(ssl=ctx) if ctx else None
    timeout = aiohttp.ClientTimeout(total=15)
    async with aiohttp.ClientSession(timeout=timeout, connector=conn, trust_env=True) as s:
        async with s.post(url, json=payload, headers={"X-Pair-Admin": PAIR_ADMIN_TOKEN}) as r:
            if r.status != 200:
                raise RuntimeError(f"http_{r.status}")
            return await r.json()


async def request_pair_code(tid: int, username: str = None) -> dict:
    """Ovoz serveridan juftlash kodi so'raydi. {code, ttl, max_qurilma} yoki xato (RuntimeError)."""
    return await _post_internal("/api/internal/new-code", {"tid": tid, "username": username})


async def check_access(tid: int) -> dict:
    """tid obunasi holati: {has_access, days_left, paid_until}. Xato bo'lsa RuntimeError."""
    return await _post_internal("/api/internal/status", {"tid": tid})


def _mins(ttl):
    try:
        return max(1, int(ttl) // 60)
    except Exception:
        return 10


async def _reply(target, text, kb):
    if isinstance(target, CallbackQuery):
        await show(target, text, reply_markup=kb); await target.answer()
    else:
        await target.answer(text, reply_markup=kb)


async def _send_code(target, tid, username):
    """target: Message yoki CallbackQuery — ikkalasida ham ishlaydi.
    Avval to'lov tekshiriladi: faqat obunachi (yoki admin) kod oladi."""
    # 1) To'lov nazorati — admin chetlab o'tadi
    if tid not in ADMIN_IDS:
        try:
            st = await check_access(tid)
        except RuntimeError as e:
            if str(e) == "not_configured":
                text = ("📱 <b>Qurilma ulash</b>\n\nIlova hali tayyorlanmoqda — tez kunda "
                        "shu yerdan kod olib, telefon va kompyuteringizni ulaysiz. Kuzatib boring! 🎁")
                await _reply(target, text, main_menu()); return
            logging.warning("status xato: %s", e)
            st = None  # server vaqtincha javob bermadi — kod bosqichida yana urinadi
        if st is not None and not st.get("has_access"):
            text = (
                "💎 <b>Obuna kerak</b>\n\n"
                "Qurilmani ulab, ovoz ilovasidan foydalanish uchun avval obuna sotib oling.\n\n"
                f"Narx: <b>{OBUNA_NARX:,} so'm / oy</b> (30 kun).".replace(",", " ") + "\n"
                "To'lovdan so'ng kod olasiz — telefon va kompyuteringizni bitta hisobga ulaysiz."
            )
            await _reply(target, text, _buy_kb()); return
    # 2) Obunachi yoki admin — kod beramiz
    try:
        res = await request_pair_code(tid, username)
    except RuntimeError as e:
        if str(e) == "not_configured":
            text = ("📱 <b>Qurilma ulash</b>\n\nIlova hali tayyorlanmoqda — tez kunda "
                    "shu yerdan kod olib, telefon va kompyuteringizni ulaysiz. "
                    "Kuzatib boring! 🎁")
        else:
            logging.warning("pair code xato: %s", e)
            text = ("Hozircha kod berib bo‘lmadi 😔 Biroz keyin qayta urinib ko‘ring.")
        if isinstance(target, CallbackQuery):
            await show(target, text, reply_markup=main_menu()); await target.answer()
        else:
            await target.answer(text, reply_markup=main_menu())
        return

    code = res.get("code", "")
    mins = _mins(res.get("ttl"))
    maxq = res.get("max_qurilma", 5)
    app = OVOZ_APP_URL or "ilova sahifasi"
    text = (
        "📱 <b>Qurilma ulash kodi</b>\n\n"
        f"Kodingiz: <code>{code}</code>\n\n"
        f"1) Ilovani oching: {app}\n"
        "2) «Hisob va qurilmalar» → kodni kiriting.\n"
        f"3) Xuddi shu kod bilan <b>telefon va kompyuteringizni</b> (jami {maxq} tagacha) "
        "bitta hisobga ulashingiz mumkin.\n\n"
        f"⏱ Kod {mins} daqiqa amal qiladi. Parol so‘ralmaydi — faqat shu kod."
    )
    if isinstance(target, CallbackQuery):
        await show(target, text, reply_markup=main_menu()); await target.answer()
    else:
        await target.answer(text, reply_markup=main_menu())


@router.callback_query(F.data == "pair_device")
async def pair_cb(cb: CallbackQuery):
    await _send_code(cb, cb.from_user.id, cb.from_user.username)


@router.message(Command("ulash"))
async def pair_cmd(msg: Message):
    await _send_code(msg, msg.from_user.id, msg.from_user.username)


@router.message(Command("diag"))
async def diag_cmd(msg: Message):
    """Faqat admin: sozlamalar va serverga ulanishni tekshiradi. Maxfiy qiymat ko'rsatilmaydi."""
    if msg.from_user.id not in ADMIN_IDS:
        return
    satrlar = ["🔎 <b>Tekshiruv (diag)</b>\n"]
    # 1) Sozlamalar bo'sh emasmi
    if OVOZ_API_URL:
        satrlar.append(f"✅ OVOZ_API_URL = <code>{OVOZ_API_URL}</code>")
    else:
        satrlar.append("❌ OVOZ_API_URL = <b>BO'SH</b>")
    if PAIR_ADMIN_TOKEN:
        satrlar.append(f"✅ PAIR_ADMIN_TOKEN o'rnatilgan (uzunligi: {len(PAIR_ADMIN_TOKEN)})")
    else:
        satrlar.append("❌ PAIR_ADMIN_TOKEN = <b>BO'SH</b>")
    satrlar.append(f"ℹ️ OVOZ_APP_URL = <code>{OVOZ_APP_URL or '(bo‘sh)'}</code>")

    # 2) Jonli ulanish testi
    if OVOZ_API_URL and PAIR_ADMIN_TOKEN:
        satrlar.append("\n⏳ Serverga ulanish sinovi...")
        try:
            res = await request_pair_code(msg.from_user.id, msg.from_user.username)
            satrlar.append(f"✅ Server javob berdi. Test kodi: <code>{res.get('code','?')}</code>")
        except RuntimeError as e:
            satrlar.append(f"❌ Server xatosi: <code>{e}</code>")
        except Exception as e:
            satrlar.append(f"❌ Ulanib bo'lmadi: <code>{type(e).__name__}: {e}</code>")
    else:
        satrlar.append("\n⚠️ Yuqoridagi bo'sh sozlamani Railway'da to'ldiring, keyin Redeploy qiling.")

    await msg.answer("\n".join(satrlar), reply_markup=main_menu())
