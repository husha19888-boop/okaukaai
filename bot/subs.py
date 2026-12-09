"""Majburiy obuna: bepul xizmatdan foydalanish uchun kanalga a'zolik tekshiruvi.
Bot kanal admini bo'lishi kerak (shunda get_chat_member ishlaydi)."""
import logging
from aiogram.utils.keyboard import InlineKeyboardBuilder

import db
from config import ADMIN_IDS, CHANNEL_ID, CHANNEL_USERNAME, CHANNEL_TITLE

_OK = ("creator", "administrator", "member")


async def is_subscribed(bot, user_id) -> bool:
    if user_id in ADMIN_IDS:
        return True
    ch = await db.get_setting("channel_id") or CHANNEL_ID
    if not ch:
        return True  # kanal sozlanmagan — to'smaymiz
    try:
        chat = int(ch) if str(ch).lstrip("-").isdigit() else ch
        m = await bot.get_chat_member(chat, user_id)
    except Exception as e:
        logging.warning("obuna tekshiruvi xato: %s", e)
        return True  # tekshirib bo'lmasa, hammani to'sib qo'ymaymiz
    return m.status in _OK or bool(getattr(m, "is_member", False))


async def sub_prompt(next_action: str):
    """(matn, keyboard) — obunaga chaqiriq. next_action: obuna bo'lgach qaytiladigan amal."""
    username = await db.get_setting("channel_username") or CHANNEL_USERNAME
    title = await db.get_setting("channel_title") or CHANNEL_TITLE or "kanalimiz"
    b = InlineKeyboardBuilder()
    if username:
        b.button(text="📢 Kanalga obuna bo'lish", url=f"https://t.me/{username}")
    b.button(text="✅ Obuna bo'ldim", callback_data=f"subcheck:{next_action}")
    b.adjust(1)
    text = (f"🔒 Bu bepul xizmatdan foydalanish uchun avval <b>{title}</b> "
            "kanalimizga obuna bo'ling 👇\n\n"
            "Obuna bo'lgach «✅ Obuna bo'ldim» tugmasini bosing.")
    return text, b.as_markup()
