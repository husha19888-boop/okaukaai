"""Pre-launch waitlist for the upcoming Oka-uka AI voice app.

Foydalanuvchi ilova chiqishidan oldin ro'yxatga yoziladi; tayyor bo'lgach
birinchi bo'lib ularga xabar beramiz. Hech qanday oldindan to'lov yo'q.
"""
import logging

from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

import db
from ui import show
from config import ADMIN_IDS, CHANNEL_USERNAME

router = Router()

ANNOUNCE = (
    "🎙 <b>Tez kunda: Oka-uka AI ovoz ilovasi!</b>\n\n"
    "Yangi ilova — matningizni jonli o'zbek ovozida eshitasiz. "
    "Ilova sizга qadamba-qadam, ovoz bilan yo'l ko'rsatadi: qayerni bosishni ko'rsatadi, "
    "siz esa bemalol ishlaysiz.\n\n"
    "✅ Har foydalanuvchiga <b>alohida, maxfiy</b> kirish\n"
    "✅ Ma'lumotlaringiz <b>shifrlangan</b> — begona ko'ra olmaydi\n"
    "✅ Oddiy va qulay — hamma uchun\n\n"
    "📌 <b>Birinchi 10–20 kishiga BEPUL sinov!</b>\n"
    "Ro'yxatdan o'ting — tayyor bo'lganда <b>birinchi bo'lib</b> sizга xabar beramiz.\n\n"
    "<i>Bizni kuzating, obuna bo'ling — yangiliklardan birinchi xabardor bo'ling!</i>"
)


def _menu(joined: bool):
    b = InlineKeyboardBuilder()
    if joined:
        b.button(text="✅ Ro'yxatdasiz", callback_data="voiceapp")
    else:
        b.button(text="📝 Ro'yxatga yozilaman", callback_data="voiceapp:join")
    if CHANNEL_USERNAME:
        b.button(text="📢 Kanalga obuna bo'lish", url=f"https://t.me/{CHANNEL_USERNAME}")
    b.button(text="⬅️ Orqaga", callback_data="home")
    b.adjust(1)
    return b.as_markup()


@router.callback_query(F.data == "voiceapp")
async def voiceapp(cb: CallbackQuery):
    joined = await db.waitlist_has(cb.from_user.id)
    await show(cb, ANNOUNCE, reply_markup=_menu(joined))
    await cb.answer()


@router.callback_query(F.data == "voiceapp:join")
async def voiceapp_join(cb: CallbackQuery, bot: Bot):
    added = await db.waitlist_add(
        cb.from_user.id, cb.from_user.username, cb.from_user.full_name)
    if added:
        logging.info("WAITLIST join user_id=%s username=%s", cb.from_user.id, cb.from_user.username)
        await cb.answer("✅ Ro'yxatga qo'shildingiz!", show_alert=True)
        try:
            total = await db.waitlist_count()
            for aid in ADMIN_IDS:
                try:
                    await bot.send_message(
                        aid, f"🎙 Ovoz ilovasi waitlist: yangi — "
                             f"{cb.from_user.full_name} (@{cb.from_user.username or '—'}). Jami: {total}")
                except Exception:
                    pass
        except Exception:
            pass
    else:
        await cb.answer("Siz allaqachon ro'yxatdasiz 🙂", show_alert=True)
    await show(cb, ANNOUNCE, reply_markup=_menu(True))


@router.message(Command("waitlist"))
async def waitlist_admin(msg: Message):
    if msg.from_user.id not in ADMIN_IDS:
        return
    total = await db.waitlist_count()
    rows = await db.waitlist_all(limit=50)
    lines = [f"🎙 <b>Ovoz ilovasi waitlist</b> — jami: <b>{total}</b>\n"]
    for r in rows:
        uname = f"@{r['username']}" if r["username"] else "—"
        lines.append(f"• {r['full_name']} ({uname})")
    await msg.answer("\n".join(lines) if rows else "Ro'yxat hali bo'sh.")
