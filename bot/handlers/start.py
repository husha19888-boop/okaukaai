import logging
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from pathlib import Path

from aiogram.types import Message, CallbackQuery, FSInputFile

import db
from catalog import SERVICES
from keyboards import main_menu, partners_menu

router = Router()

WELCOME = (
    "Assalomu alaykum, <b>{name}</b>! 👋\n\n"
    "<b>Oka-uka AI</b> — sun'iy intellekt bilan video va ovoz xizmatlari.\n"
    "Videongizni istalgan uslubga o'zgartiramiz, reklama video va ovoz tayyorlaymiz."
)
STATUS = {"paid_wait": "⏳ to'lov tekshirilmoqda", "in_work": "🛠 tayyorlanmoqda",
          "done": "✅ tayyor", "rejected": "❌ rad etildi", "new": "🆕 yangi"}


@router.message(CommandStart())
async def start(msg: Message, state: FSMContext):
    await state.clear()
    logging.info("START user_id=%s username=%s", msg.from_user.id, msg.from_user.username)
    banner = Path(__file__).resolve().parent.parent / "assets" / "banner.jpg"
    if banner.exists():
        await msg.answer_photo(FSInputFile(banner))
    await msg.answer(WELCOME.format(name=msg.from_user.full_name), reply_markup=main_menu())


@router.callback_query(F.data == "home")
async def home(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.message.edit_text(WELCOME.format(name=cb.from_user.full_name), reply_markup=main_menu())
    await cb.answer()


@router.callback_query(F.data == "partners")
async def partners(cb: CallbackQuery):
    await cb.message.edit_text(
        "🔗 <b>Rasmiy AI dasturlar</b>\n\nAkkauntni o'zingiz, o'z nomingizga ochasiz — "
        "bloklanish xavfi yo'q.", reply_markup=partners_menu())
    await cb.answer()


@router.callback_query(F.data == "about")
async def about(cb: CallbackQuery):
    await cb.message.edit_text(
        "ℹ️ <b>Oka-uka AI</b>\nYouTube: Oka_uka_ai\nInstagram: @oka_uka_ai_video\n\n"
        "Buyurtma → to'lov cheki → biz tasdiqlaymiz → natija shu botga keladi.",
        reply_markup=main_menu())
    await cb.answer()


@router.callback_query(F.data == "my")
async def my_orders(cb: CallbackQuery):
    rows = await db.by_user(cb.from_user.id)
    if not rows:
        text = "Sizda hali buyurtma yo'q."
    else:
        text = "📦 <b>Buyurtmalaringiz</b>\n\n" + "\n".join(
            f"#{r['id']} {SERVICES[r['service']][0]} — {STATUS.get(r['status'], r['status'])}"
            for r in rows)
    await cb.message.edit_text(text, reply_markup=main_menu())
    await cb.answer()


@router.message(Command("help"))
async def help_cmd(msg: Message):
    await msg.answer("/start — bosh menyu\nSavol bo'lsa, shu yerga yozing.")
