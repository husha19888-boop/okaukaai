"""Majburiy obuna: bepul xizmatdan foydalanish uchun kanallarga a'zolik tekshiruvi.
Asosiy kanal + Namoz Vaqtlari ilovasi kanali (sozlangan bo'lsa).
Bot har bir kanalda admin bo'lishi kerak (shunda get_chat_member ishlaydi)."""
import logging
from aiogram.utils.keyboard import InlineKeyboardBuilder

import db
from config import ADMIN_IDS, CHANNEL_ID, CHANNEL_USERNAME, CHANNEL_TITLE

_OK = ("creator", "administrator", "member")


async def _channels():
    """[(chat_ref, username, title)] — tekshiriladigan kanallar ro'yxati."""
    out = []
    ch = await db.get_setting("channel_id") or CHANNEL_ID
    if ch:
        chat = int(ch) if str(ch).lstrip("-").isdigit() else ch
        out.append((chat,
                    await db.get_setting("channel_username") or CHANNEL_USERNAME,
                    await db.get_setting("channel_title") or CHANNEL_TITLE or "kanalimiz"))
    namoz = (await db.get_setting("namoz_channel") or "").lstrip("@")
    if namoz:
        out.append(("@" + namoz, namoz, "Namoz Vaqtlari ilovasi"))
    return out


async def _member(bot, chat, user_id) -> bool:
    try:
        m = await bot.get_chat_member(chat, user_id)
    except Exception as e:
        logging.warning("obuna tekshiruvi xato (%s): %s", chat, e)
        return True  # tekshirib bo'lmasa, hammani to'sib qo'ymaymiz
    return m.status in _OK or bool(getattr(m, "is_member", False))


async def missing(bot, user_id):
    """Foydalanuvchi hali a'zo bo'lmagan kanallar."""
    if user_id in ADMIN_IDS:
        return []
    return [c for c in await _channels() if not await _member(bot, c[0], user_id)]


async def is_subscribed(bot, user_id) -> bool:
    return not await missing(bot, user_id)


async def sub_prompt(next_action: str, bot=None, user_id=None):
    """(matn, keyboard) — obunaga chaqiriq. next_action: obuna bo'lgach qaytiladigan amal.
    bot/user_id berilsa — faqat hali a'zo bo'linmagan kanallar ko'rsatiladi."""
    chans = await missing(bot, user_id) if bot and user_id else await _channels()
    chans = chans or await _channels()
    b = InlineKeyboardBuilder()
    for _, username, title in chans:
        if username:
            b.button(text=f"📢 {title}", url=f"https://t.me/{username}")
    b.button(text="✅ Obuna bo'ldim", callback_data=f"subcheck:{next_action}")
    b.adjust(1)
    names = ", ".join(f"<b>{t}</b>" for _, _, t in chans)
    one = len(chans) == 1
    text = (f"🔒 Bu bepul xizmatdan foydalanish uchun avval {names} "
            f"{'kanalimizga' if one else 'kanallarimizga'} obuna bo'ling 👇\n\n"
            "Obuna bo'lgach «✅ Obuna bo'ldim» tugmasini bosing.")
    return text, b.as_markup()
