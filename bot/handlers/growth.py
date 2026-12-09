"""O'sish: bepul ovoz sinovi va do'st taklif qilish (20% kupon)."""
import asyncio
import logging
import tempfile
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

import db
from config import ADMIN_IDS
from keyboards import cancel_kb, main_menu
from states import Trial

router = Router()
TTS = Path(__file__).resolve().parents[2] / "tools" / "tts.sh"
TRIAL_MAX_CHARS = 200
TRIAL_DAILY_CAP = 40          # kredit himoyasi: kuniga ko'pi bilan 40 ta bepul sinov
_lock = asyncio.Semaphore(2)  # bir vaqtda 2 ta ovoz


def after_trial_kb():
    b = InlineKeyboardBuilder()
    b.button(text="🎙 To'liq ovozlashtirish — 15 000 so'm", callback_data="svc:voice")
    b.button(text="📣 Shu ovoz bilan reklama video", callback_data="svc:ad")
    b.button(text="👥 Do'stga yuborish (20% chegirma)", callback_data="ref")
    b.button(text="⬅️ Bosh menyu", callback_data="home")
    b.adjust(1)
    return b.as_markup()


@router.callback_query(F.data == "trial")
async def trial_start(cb: CallbackQuery, state: FSMContext):
    if await db.trial_used(cb.from_user.id):
        await cb.message.answer("Siz bepul sinovdan foydalangansiz 🙂 To'liq ovozlashtirish atigi 15 000 so'm.",
                                reply_markup=after_trial_kb())
        return await cb.answer()
    await state.set_state(Trial.text)
    await cb.message.answer(
        "🎁 <b>Bepul ovoz sinovi</b>\n\n"
        f"O'zbekcha matn yozing (≤{TRIAL_MAX_CHARS} belgi) — professional diktor ovozida MP3 qilib qaytaramiz.\n\n"
        "Masalan: <i>«Non-uy novvoyxonasi: har tong issiq non va yangi pishiriqlar. Buyurtma uchun qo'ng'iroq qiling!»</i>",
        reply_markup=cancel_kb())
    await cb.answer()


@router.message(Trial.text)
async def trial_text(msg: Message, state: FSMContext, bot: Bot):
    text = (msg.text or "").strip()
    if not text:
        return await msg.answer("Iltimos, matn yozing.", reply_markup=cancel_kb())
    if len(text) > TRIAL_MAX_CHARS:
        return await msg.answer(f"Matn {TRIAL_MAX_CHARS} belgidan oshmasin (hozir {len(text)}).", reply_markup=cancel_kb())
    if await db.trial_used(msg.from_user.id):
        await state.clear()
        return await msg.answer("Bepul sinov allaqachon ishlatilgan.", reply_markup=after_trial_kb())
    if await db.trials_today() >= TRIAL_DAILY_CAP:
        await state.clear()
        return await msg.answer("Bugungi bepul sinovlar tugadi 🙏 Ertaga qayta urinib ko'ring.", reply_markup=main_menu())
    await state.clear()
    wait = await msg.answer("🎙 Ovoz tayyorlanmoqda… (10–30 soniya)")
    with tempfile.TemporaryDirectory() as d:
        src, wav, mp3 = Path(d, "t.txt"), Path(d, "o.wav"), Path(d, "Oka-uka AI ovoz namunasi.mp3")
        src.write_text(text, encoding="utf-8")
        async with _lock:
            p = await asyncio.create_subprocess_exec("bash", str(TTS), str(src), str(wav),
                                                     stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
            _, err = await asyncio.wait_for(p.communicate(), timeout=180)
            if p.returncode == 0 and wav.exists():
                p2 = await asyncio.create_subprocess_exec("ffmpeg", "-loglevel", "error", "-y", "-i", str(wav),
                                                          "-b:a", "128k", str(mp3))
                await p2.wait()
        if not mp3.exists():
            logging.error("TRIAL fail user=%s: %s", msg.from_user.id, (err or b"")[-300:])
            await wait.edit_text("Kechirasiz, hozir ovoz tayyorlab bo'lmadi. Birozdan so'ng qayta urinib ko'ring.")
            for a in ADMIN_IDS:
                await bot.send_message(a, f"⚠️ Bepul sinov xatosi (user {msg.from_user.id})")
            return
        await db.add_trial(msg.from_user.id, len(text))
        logging.info("TRIAL user_id=%s chars=%s", msg.from_user.id, len(text))
        await msg.answer_audio(FSInputFile(mp3), title="Ovoz namunasi", performer="Oka-uka AI",
                               caption="✅ Tayyor! Yoqdimi? To'liq matn, reklama yoki video uchun buyurtma bering 👇",
                               reply_markup=after_trial_kb())
        await wait.delete()


@router.callback_query(F.data == "ref")
async def ref_info(cb: CallbackQuery, bot: Bot):
    me = await bot.me()
    link = f"https://t.me/{me.username}?start=ref_{cb.from_user.id}"
    u = await db.user(cb.from_user.id)
    n = await db.ref_count(cb.from_user.id)
    await cb.message.answer(
        "👥 <b>Do'stingizni taklif qiling</b>\n\n"
        "1) Do'stingiz shu havola orqali kirsa — unga birinchi buyurtmaga <b>20% chegirma</b>.\n"
        "2) U buyurtma bersa — sizga ham keyingi buyurtmaga <b>20% chegirma</b>.\n\n"
        f"Sizning havolangiz:\n{link}\n\n"
        f"Taklif qilganlaringiz: {n} ta · Kuponlaringiz: {u['coupons'] if u else 0} ta",
        reply_markup=main_menu(), disable_web_page_preview=True)
    await cb.answer()
