"""Rasm sifatini yaxshilash (bepul). Foydalanuvchi rasm yuboradi —
tiniqlangan natija qaytadi. Har bir rasm nusxasi adminga (nazorat uchun)
boradi; admin bloklashi mumkin. Rasmlar yashirin emas — ochiq eslatma bor.
"""
import asyncio
import os
import tempfile
import logging

from aiogram import Router, F, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, FSInputFile

import db
import enhance_img
from config import ADMIN_IDS
from keyboards import enhance_kb, admin_enh_kb, main_menu
from states import Enhance

router = Router()

# Serverni himoya qilish uchun: bir vaqtda ko'pi bilan 2 ta rasm ishlanadi + kunlik limit
_SEM = asyncio.Semaphore(2)
DAILY_LIMIT = int(os.getenv("ENH_DAILY_LIMIT", "20"))
MAX_BYTES = 20 * 1024 * 1024

NOTICE = (
    "✨ <b>Rasm sifatini yaxshilash</b> (bepul)\n\n"
    "Xira yoki sifatsiz rasmni yuboring — men uni <b>tiniqroq, aniqroq</b> "
    "qilib qaytaraman.\n\n"
    "📌 Eng yaxshi natija uchun rasmni <b>«Fayl»</b> ko'rinishida yuboring "
    "(Telegram siqmaydi).\n"
    f"📌 Kuniga {DAILY_LIMIT} tagacha bepul.\n\n"
    "⚠️ <i>Eslatma: yuborilgan rasmlar sifat va xavfsizlik uchun ko'rib "
    "chiqilishi va vaqtincha saqlanishi mumkin.</i>"
)


@router.callback_query(F.data == "enh")
async def enh_start(cb: CallbackQuery, state: FSMContext):
    if await db.is_blocked(cb.from_user.id):
        return await cb.answer("Kechirasiz, siz bu xizmatdan foydalana olmaysiz.", show_alert=True)
    await state.set_state(Enhance.waiting)
    try:
        await cb.message.edit_text(NOTICE, reply_markup=enhance_kb())
    except Exception:
        await cb.message.answer(NOTICE, reply_markup=enhance_kb())
    await cb.answer()


@router.message(Enhance.waiting, F.photo | F.document)
async def enh_do(msg: Message, state: FSMContext, bot: Bot):
    uid = msg.from_user.id
    if await db.is_blocked(uid):
        return await msg.answer("Kechirasiz, siz bu xizmatdan foydalana olmaysiz.")

    # Kunlik limit
    used = await db.enh_count_today(uid)
    if used >= DAILY_LIMIT:
        return await msg.answer(
            f"Bugungi bepul limit ({DAILY_LIMIT} ta) tugadi. Ertaga yana urinib ko'ring 🙂",
            reply_markup=enhance_kb())

    # Fayl aniqlash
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
        return await msg.answer("Rasm juda katta (20 MB dan oshmasin).", reply_markup=enhance_kb())

    wait = await msg.answer("⏳ Ishlanmoqda…")
    tmp = tempfile.mkdtemp(prefix="enh_")
    in_path = os.path.join(tmp, "in.jpg")
    out_path = os.path.join(tmp, "tiniq.jpg")
    try:
        f = await bot.get_file(file_id)
        await bot.download_file(f.file_path, destination=in_path)

        async with _SEM:
            ok, info = await asyncio.to_thread(enhance_img.enhance, in_path, out_path)

        cap = f"✅ Tayyor! {info.get('in','')} → {info.get('out','')}"
        await msg.answer_document(FSInputFile(out_path, filename="tiniq.jpg"),
                                  caption=cap, reply_markup=enhance_kb())
        await db.enh_inc(uid, msg.from_user.username, file_id)

        # Adminlarga nazorat uchun: asl + natija + bloklash tugmasi
        acap = (f"🖼 Rasm tiniqlashtirildi\nMijoz: @{msg.from_user.username or '-'} "
                f"(id {uid})\nBugun: {used+1}/{DAILY_LIMIT}")
        for admin in ADMIN_IDS:
            try:
                if is_doc:
                    await bot.send_document(admin, file_id, caption="🔸 ASL (mijoz yuborgan)")
                else:
                    await bot.send_photo(admin, file_id, caption="🔸 ASL (mijoz yuborgan)")
                await bot.send_document(admin, FSInputFile(out_path, filename="tiniq.jpg"),
                                        caption=acap, reply_markup=admin_enh_kb(uid))
            except Exception as e:
                logging.warning("enh admin forward fail: %s", e)
    except Exception as e:
        logging.exception("enhance xato")
        await msg.answer("Kechirasiz, rasmни ishlab bo'lmadi. Boshqa rasm (jpg/png) bilan urinib ko'ring.",
                         reply_markup=enhance_kb())
    finally:
        try:
            await wait.delete()
        except Exception:
            pass
        for p in (in_path, out_path):
            try:
                os.remove(p)
            except Exception:
                pass
        try:
            os.rmdir(tmp)
        except Exception:
            pass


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
