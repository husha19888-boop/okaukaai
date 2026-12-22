"""Rasm sifatini yaxshilash (bepul). Foydalanuvchi rasm yuboradi —
tiniqlangan natija qaytadi + yuz tozalash (retush) va filtrlar.
Har bir rasm nusxasi adminga (nazorat uchun) boradi; admin bloklashi mumkin.
Limit yo'q — admin bloklamaguncha hamma rasm uchun ishlaydi.
"""
import asyncio
import os
import tempfile
import logging

from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, FSInputFile, ChatMemberUpdated

import db
import enhance_img
import subs
from config import ADMIN_IDS
from keyboards import enhance_kb, enhance_filters_kb, admin_enh_kb
from states import Enhance

router = Router()

# Serverni himoya qilish (rad etish EMAS — faqat navbat): bir vaqtda 2 ta ishlov
_SEM = asyncio.Semaphore(2)
MAX_BYTES = 25 * 1024 * 1024

NOTICE = (
    "✨ <b>Rasm sifatini yaxshilash</b> (bepul)\n\n"
    "Xira yoki sifatsiz rasmni yuboring — men uni <b>tiniqroq, aniqroq</b> "
    "qilib, yuz/terini <b>tozalab</b> qaytaraman. So'ng turli <b>filtrlar</b>ni "
    "sinab ko'rishingiz mumkin.\n\n"
    "📌 Eng yaxshi natija uchun rasmni <b>«Fayl»</b> ko'rinishida yuboring.\n\n"
    "⚠️ <i>Eslatma: yuborilgan rasmlar sifat va xavfsizlik uchun ko'rib "
    "chiqilishi va vaqtincha saqlanishi mumkin.</i>"
)


async def _process(bot, file_id, filt="tabiiy"):
    """file_id ni yuklab, yaxshilab, natija yo'lini qaytaradi (tmp bilan birga)."""
    tmp = tempfile.mkdtemp(prefix="enh_")
    in_path = os.path.join(tmp, "in.jpg")
    out_path = os.path.join(tmp, "tiniq.jpg")
    f = await bot.get_file(file_id)
    await bot.download_file(f.file_path, destination=in_path)
    async with _SEM:
        ok, info = await asyncio.to_thread(enhance_img.enhance, in_path, out_path, filt=filt)
    return tmp, in_path, out_path, info


def _cleanup(tmp, *paths):
    for p in paths:
        try:
            os.remove(p)
        except Exception:
            pass
    try:
        os.rmdir(tmp)
    except Exception:
        pass


async def _show_enh_menu(cb, state):
    await state.set_state(Enhance.waiting)
    try:
        await cb.message.edit_text(NOTICE, reply_markup=enhance_kb())
    except Exception:
        await cb.message.answer(NOTICE, reply_markup=enhance_kb())


@router.callback_query(F.data == "enh")
async def enh_start(cb: CallbackQuery, state: FSMContext, bot: Bot):
    if await db.is_blocked(cb.from_user.id):
        return await cb.answer("Kechirasiz, siz bu xizmatdan foydalana olmaysiz.", show_alert=True)
    if not await subs.is_subscribed(bot, cb.from_user.id):
        text, kb = await subs.sub_prompt("enh", bot, cb.from_user.id)
        try:
            await cb.message.edit_text(text, reply_markup=kb)
        except Exception:
            await cb.message.answer(text, reply_markup=kb)
        return await cb.answer()
    await _show_enh_menu(cb, state)
    await cb.answer()


@router.callback_query(F.data.startswith("subcheck:"))
async def subcheck(cb: CallbackQuery, state: FSMContext, bot: Bot):
    action = cb.data.split(":")[1]
    if not await subs.is_subscribed(bot, cb.from_user.id):
        return await cb.answer("Hali obuna bo'lmagansiz. Kanalga obuna bo'lib, qayta bosing 🙂", show_alert=True)
    if action == "enh":
        await _show_enh_menu(cb, state)
    await cb.answer("Rahmat! ✅")


@router.message(F.photo | F.document)
async def enh_do(msg: Message, state: FSMContext, bot: Bot):
    uid = msg.from_user.id
    if await db.is_blocked(uid):
        return await msg.answer("Kechirasiz, siz bu xizmatdan foydalana olmaysiz.")
    if not await subs.is_subscribed(bot, uid):
        text, kb = await subs.sub_prompt("enh", bot, uid)
        return await msg.answer(text, reply_markup=kb)

    if msg.photo:
        file_id = msg.photo[-1].file_id
        size = msg.photo[-1].file_size or 0
        is_doc = False
    else:
        doc = msg.document
        if not (doc.mime_type or "").startswith("image/"):
            return await msg.answer("Iltimos, rasm yuboring (jpg yoki png).", reply_markup=enhance_kb())
        file_id = doc.file_id
        size = doc.file_size or 0
        is_doc = True

    if size and size > MAX_BYTES:
        return await msg.answer("Rasm juda katta (25 MB dan oshmasin).", reply_markup=enhance_kb())

    wait = await msg.answer("⏳ Ishlanmoqda…")
    try:
        tmp, in_path, out_path, info = await _process(bot, file_id, "tabiiy")
        await state.update_data(fid=file_id)
        cap = f"✅ Tayyor! {info.get('in','')} → {info.get('out','')}\nFiltrni tanlab ko'ring 👇"
        await msg.answer_document(FSInputFile(out_path, filename="tiniq.jpg"),
                                  caption=cap, reply_markup=enhance_filters_kb())
        await db.enh_inc(uid, msg.from_user.username, file_id)

        # Adminlarga nazorat uchun (faqat birinchi ishlovda)
        used = await db.enh_count_today(uid)
        acap = (f"🖼 Rasm tiniqlashtirildi\nMijoz: @{msg.from_user.username or '-'} "
                f"(id {uid})\nBugun shu mijozdan: {used}")
        # Ombor kanali sozlangan bo'lsa — o'sha yerga; bo'lmasa adminga (DM)
        store = await db.get_setting("enh_channel_id")
        targets = [int(store)] if store else list(ADMIN_IDS)
        for tgt in targets:
            try:
                if is_doc:
                    await bot.send_document(tgt, file_id, caption="🔸 ASL (mijoz yuborgan)")
                else:
                    await bot.send_photo(tgt, file_id, caption="🔸 ASL (mijoz yuborgan)")
                await bot.send_document(tgt, FSInputFile(out_path, filename="tiniq.jpg"),
                                        caption=acap, reply_markup=admin_enh_kb(uid))
            except Exception as e:
                logging.warning("enh forward fail: %s", e)
        _cleanup(tmp, in_path, out_path)
    except Exception:
        logging.exception("enhance xato")
        await msg.answer("Kechirasiz, rasmni ishlab bo'lmadi. Boshqa rasm (jpg/png) bilan urinib ko'ring.",
                         reply_markup=enhance_kb())
    finally:
        try:
            await wait.delete()
        except Exception:
            pass


@router.callback_query(F.data.startswith("enhf:"))
async def enh_filter(cb: CallbackQuery, state: FSMContext, bot: Bot):
    if await db.is_blocked(cb.from_user.id):
        return await cb.answer("Kechirasiz, bloklangansiz.", show_alert=True)
    filt = cb.data.split(":")[1]
    data = await state.get_data()
    fid = data.get("fid")
    if not fid:
        return await cb.answer("Avval rasm yuboring 🙂", show_alert=True)
    await cb.answer("Filtr qo'llanmoqda…")
    try:
        tmp, in_path, out_path, info = await _process(bot, fid, filt)
        label = enhance_img.FILTERS.get(filt, filt)
        await cb.message.answer_document(FSInputFile(out_path, filename="tiniq.jpg"),
                                         caption=f"{label}", reply_markup=enhance_filters_kb())
        _cleanup(tmp, in_path, out_path)
    except Exception:
        logging.exception("filter xato")
        await cb.message.answer("Kechirasiz, bu filtr bilan ishlamadi.", reply_markup=enhance_kb())


@router.message(Enhance.waiting)
async def enh_prompt(msg: Message):
    await msg.answer("Rasm yuboring (jpg yoki png). Yoki menyuga qayting 👇", reply_markup=enhance_kb())


# ---- Admin: bloklash / blokni yechish ----
@router.callback_query(F.data.startswith("enhblock:"))
async def enh_block(cb: CallbackQuery):
    if cb.from_user.id not in ADMIN_IDS:
        return await cb.answer("Faqat admin uchun.", show_alert=True)
    uid = int(cb.data.split(":")[1])
    await db.block_user(uid)
    await cb.answer(f"Foydalanuvchi {uid} bloklandi 🚫", show_alert=True)


@router.callback_query(F.data.startswith("enhunblock:"))
async def enh_unblock(cb: CallbackQuery):
    if cb.from_user.id not in ADMIN_IDS:
        return await cb.answer("Faqat admin uchun.", show_alert=True)
    uid = int(cb.data.split(":")[1])
    await db.unblock_user(uid)
    await cb.answer(f"Foydalanuvchi {uid} blokdan chiqarildi ✅", show_alert=True)


# ---- Rasm ombori: alohida maxfiy kanal ----
@router.my_chat_member()
async def on_bot_added(ev: ChatMemberUpdated, bot: Bot):
    """Bot biror kanalga admin qilib qo'shilsa — uni rasm ombori sifatida ulaymiz
    (asosiy e'lon kanalidan boshqa bo'lsa)."""
    chat = ev.chat
    if chat.type != "channel":
        return
    if ev.new_chat_member.status != "administrator":
        return
    main_ch = await db.get_setting("channel_id")
    if str(chat.id) == str(main_ch):
        return  # bu asosiy e'lon kanali — ombor emas
    await db.set_setting("enh_channel_id", str(chat.id))
    for a in ADMIN_IDS:
        try:
            await bot.send_message(a, f"📁 Rasm ombori ulandi: <b>{chat.title}</b>\n"
                                      "Endi mijozlardan kelgan barcha rasmlar shu kanalga tushadi.")
        except Exception:
            pass


@router.message(Command("ombor"))
async def ombor_cmd(msg: Message):
    if msg.from_user.id not in ADMIN_IDS:
        return
    parts = (msg.text or "").split(maxsplit=1)
    if len(parts) > 1 and parts[1].strip().lower() == "off":
        await db.set_setting("enh_channel_id", "")
        return await msg.answer("📁 Rasm ombori o'chirildi — rasmlar yana shu yerga (admin) keladi.")
    store = await db.get_setting("enh_channel_id")
    if store:
        await msg.answer(f"📁 Joriy rasm ombori (kanal id): <code>{store}</code>\n"
                         "O'chirish: <code>/ombor off</code>")
    else:
        await msg.answer("📁 Rasm ombori hali ulanmagan.\n\nAlohida <b>maxfiy kanal</b> oching, "
                         "botni o'sha kanalga <b>admin</b> qilib qo'shing — ombor avtomatik ulanadi. "
                         "Shu paytgacha rasmlar shu yerga (admin) keladi.")
