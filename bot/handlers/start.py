import logging
from aiogram import Bot, Router, F
from aiogram.filters import CommandStart, Command, CommandObject
from aiogram.fsm.context import FSMContext
from pathlib import Path

from aiogram.types import Message, CallbackQuery, FSInputFile

import db
from ui import show
from catalog import SERVICES
from keyboards import main_menu, partners_menu

router = Router()

WELCOME = (
    "Assalomu alaykum, <b>{name}</b>! 👋\n\n"
    "<b>Oka-uka AI</b> — sun'iy intellekt bilan video va ovoz xizmatlari.\n"
    "Videongizni istalgan uslubga o'zgartiramiz, reklama video va ovoz tayyorlaymiz.\n\n"
    "🎁 Boshlash uchun — <b>bepul ovoz sinovi</b>: matn yozing, diktor ovozida qaytaramiz!"
)
STATUS = {"paid_wait": "⏳ to'lov tekshirilmoqda", "in_work": "🛠 tayyorlanmoqda",
          "done": "✅ tayyor", "rejected": "❌ rad etildi", "new": "🆕 yangi"}


@router.message(CommandStart())
async def start(msg: Message, state: FSMContext, command: CommandObject, bot: Bot):
    await state.clear()
    arg = (command.args or "").strip()
    ref = int(arg[4:]) if arg.startswith("ref_") and arg[4:].isdigit() else None
    new = await db.register_user(msg.from_user.id, msg.from_user.username, ref)
    u = await db.user(msg.from_user.id)
    logging.info("START user_id=%s username=%s new=%s ref=%s src=%s", msg.from_user.id,
                 msg.from_user.username, new, u["ref_by"] if u else None, arg or "-")
    banner = Path(__file__).resolve().parent.parent / "assets" / "banner.jpg"
    if banner.exists():
        await msg.answer_photo(FSInputFile(banner))
    await msg.answer(WELCOME.format(name=msg.from_user.full_name), reply_markup=main_menu())
    if new and u and u["ref_by"]:
        await msg.answer("🎉 Do'stingiz taklifi bilan keldingiz — birinchi buyurtmangizga <b>20% chegirma</b> kuponi berildi!")
        try:
            await bot.send_message(u["ref_by"], "👥 Do'stingiz havolangiz orqali botga qo'shildi! "
                                   "U buyurtma bersa, sizga ham 20% chegirma kuponi beriladi.")
        except Exception:
            pass


@router.callback_query(F.data == "home")
async def home(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await show(cb, WELCOME.format(name=cb.from_user.full_name), reply_markup=main_menu())
    await cb.answer()


@router.callback_query(F.data == "partners")
async def partners(cb: CallbackQuery):
    await show(cb, 
        "🔗 <b>Rasmiy AI dasturlar</b>\n\nAkkauntni o'zingiz, o'z nomingizga ochasiz — "
        "bloklanish xavfi yo'q.", reply_markup=partners_menu())
    await cb.answer()


@router.callback_query(F.data == "about")
async def about(cb: CallbackQuery):
    await show(cb, 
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
    await show(cb, text, reply_markup=main_menu())
    await cb.answer()


@router.message(Command("help"))
async def help_cmd(msg: Message):
    await msg.answer("/start — bosh menyu\nSavol bo'lsa, shu yerga yozing.")


@router.message(Command("id"))
async def whoami(msg: Message):
    """Diagnostika: foydalanuvchi ID'si va admin holati."""
    from config import ADMIN_IDS
    uid = msg.from_user.id
    await msg.answer(
        f"🆔 Sizning ID: <code>{uid}</code>\n"
        f"Admin: {'✅ ha' if uid in ADMIN_IDS else '❌ yoq'}\n"
        f"Yuklangan adminlar soni: {len(ADMIN_IDS)}")
