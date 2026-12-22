"""O'z Telegram kanalimizni aniqlash: bot admin qilinganda, kanalga post yozilganda yoki admin kanaldan post forward qilganda."""
import logging

from aiogram import Bot, F, Router
from aiogram.types import ChatMemberUpdated, Message

import db
from config import ADMIN_IDS

router = Router()


async def is_namoz_channel(chat) -> bool:
    """Namoz Vaqtlari ilovasi kanali asosiy (majburiy obuna) kanal o'rnini egallamasin."""
    name = (await db.get_setting("namoz_channel")).lstrip("@").lower()
    return bool(name) and (chat.username or "").lower() == name


async def save_channel(bot: Bot, chat):
    if await is_namoz_channel(chat):
        logging.info("CHANNEL skip (namoz app channel) id=%s", chat.id)
        return
    old = await db.get_setting("channel_id")
    await db.set_setting("channel_id", str(chat.id))
    await db.set_setting("channel_title", chat.title or "")
    await db.set_setting("channel_username", chat.username or "")
    logging.info("CHANNEL saved id=%s title=%s username=%s", chat.id, chat.title, chat.username)
    if old != str(chat.id):
        m = await bot.get_chat_member(chat.id, bot.id)
        can_post = getattr(m, "can_post_messages", False)
        for a in ADMIN_IDS:
            await bot.send_message(a, f"📢 Kanal ulandi: <b>{chat.title}</b> (@{chat.username or '-'})\n"
                                      f"Post yozish ruxsati: {'✅ bor' if can_post else '❌ yo`q — Публикация сообщений ni yoqing'}")


@router.my_chat_member(F.chat.type == "channel")
async def added_to_channel(ev: ChatMemberUpdated, bot: Bot):
    if ev.new_chat_member.status == "administrator" and ev.from_user.id in ADMIN_IDS:
        await save_channel(bot, ev.chat)


@router.channel_post()
async def channel_post(msg: Message, bot: Bot):
    if not await db.get_setting("channel_id"):
        m = await bot.get_chat_member(msg.chat.id, bot.id)
        if m.status == "administrator":
            await save_channel(bot, msg.chat)


@router.message(F.from_user.id.in_(ADMIN_IDS), F.forward_origin.type == "channel")
async def forwarded_from_channel(msg: Message, bot: Bot):
    chat = msg.forward_origin.chat
    try:
        m = await bot.get_chat_member(chat.id, bot.id)
    except Exception:
        return await msg.answer("Bot bu kanalda admin emas. Kanal → Администраторы → @okauka_ai_bot ni qo'shing.")
    if m.status != "administrator":
        return await msg.answer("Bot bu kanalda hali admin emas.")
    await save_channel(bot, chat)
    await msg.answer(f"✅ Kanal saqlandi: {chat.title}")


@router.message(F.chat.type.in_({"group", "supergroup"}), F.from_user.id.in_(ADMIN_IDS))
async def admin_group_message(msg: Message, bot: Bot):
    """Foydalanuvchi kanal o'rniga guruh ochgan bo'lsa ham — bot admin bo'lsa, shu guruhni saqlaymiz."""
    if await db.get_setting("channel_id") == str(msg.chat.id):
        return
    m = await bot.get_chat_member(msg.chat.id, bot.id)
    if m.status == "administrator":
        await save_channel(bot, msg.chat)
    else:
        logging.info("GROUP bot not admin chat=%s", msg.chat.id)
