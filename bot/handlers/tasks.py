"""Egasining shaxsiy yordamchisi: admin botga istalgan vazifani yozadi — navbatga tushadi, Claude bajaradi."""
import logging
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.filters import Command, StateFilter
from aiogram.types import Message

import tasks
from config import ADMIN_IDS

router = Router()
router.message.filter(F.from_user.id.in_(ADMIN_IDS), F.chat.type == "private")
STATUS = {"new": "🆕 navbatda", "in_work": "🛠 bajarilmoqda", "done": "✅ bajarildi", "failed": "⚠️ bajarilmadi"}

HELP = ("🤖 <b>Shaxsiy yordamchi</b>\n\nMenga istalgan vazifani oddiy so'z bilan yozing (matn, ovozli xabar, rasm yoki video ham bo'ladi). "
        "Masalan:\n• «Ertaga non do'koni uchun reklama video qil»\n• «Instagram statistikasini yubor»\n• «Shu videoni anime qil» + video\n\n"
        "Natija shu yerga keladi. /vazifalar — ro'yxat.")


@router.message(Command("yordamchi"))
async def helper_help(msg: Message):
    await msg.answer(HELP)


@router.message(Command("vazifalar"))
async def list_tasks(msg: Message):
    items = tasks.recent(10)
    if not items:
        return await msg.answer("Hali vazifa yo'q.\n\n" + HELP)
    await msg.answer("📋 <b>Oxirgi vazifalar</b>\n\n" + "\n".join(
        f"#{i['id']} {STATUS.get(i['status'], i['status'])} — {i['text'][:60]}" for i in items))


@router.message(StateFilter(None), ~F.text.startswith("/"))
async def new_task(msg: Message, bot: Bot):
    files = []
    media = msg.video or msg.audio or msg.voice or msg.document or (msg.photo[-1] if msg.photo else None)
    if media:
        d = tasks.DIR / "files"
        d.mkdir(parents=True, exist_ok=True)
        ext = {"video": ".mp4", "voice": ".ogg", "audio": ".mp3"}.get(
            "video" if msg.video else "voice" if msg.voice else "audio" if msg.audio else "", "")
        if msg.document and msg.document.file_name:
            ext = Path(msg.document.file_name).suffix
        if msg.photo:
            ext = ".jpg"
        path = d / f"{msg.message_id}{ext}"
        try:
            await bot.download(media, destination=path)
            files.append(str(path))
        except Exception as e:  # >20 MB fayllarni Bot API yuklab bermaydi
            logging.warning("TASK file download failed: %s", e)
            await msg.answer("⚠️ Fayl juda katta (Telegram botlar 20 MB gacha yuklab oladi). Kichikroq fayl yoki havola yuboring.")
    text = msg.text or msg.caption or ("(ovozli xabar)" if msg.voice else "(fayl)")
    tid = tasks.add(msg.from_user.id, text, files)
    logging.info("TASK new id=%s files=%s", tid, len(files))
    await msg.answer(f"✅ Vazifa <b>#{tid}</b> qabul qilindi. Bajarib, natijani shu yerga yuboraman.\n/vazifalar — holati")
